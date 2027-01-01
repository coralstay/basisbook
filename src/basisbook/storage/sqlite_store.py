# ---
# title: basisbook.storage.sqlite_store
# description: '파이썬 표준 라이브러리 sqlite3(WAL 모드 · 버전 마이그레이션 · 0600 권한) 기반 로컬 영속 데이터베이스 및 감사 해시 원장 어댑터'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 프로세스 메모리 전용 원장은 로컬 서버 재기동 시 UC-54 비식별 해시 체인·계산 이력·사용자 갱신 기준 팩이
#   전부 소실되므로, 별도 데몬 설치 없이 ACID 트랜잭션을 보장하는 내장 SQLite 3 데이터베이스로 영속화한다.
# [동작] 입력: db_path(BASISBOOK_DB_PATH 또는 ~/.local/share/basisbook/basisbook.db 또는 ':memory:') ->
#   처리: 0700/0600 권한 생성 -> WAL 모드·외래키 활성화 -> schema_migrations v1 적용 ->
#   기본 기준 팩 시드 -> 감사 해시 체인(BEGIN IMMEDIATE), 비식별 계산 이력, 버전 기준 팩 CRUD 제공 ->
#   출력: 재기동 후에도 보존·변조 탐지 가능한 영속 레코드 및 DatabaseStatusSummary.
# [확인] tests/unit/test_local_sqlite_storage.py 및 tests/integration/test_api_http_integration.py.
# [한계] 단일 로컬 머신 전용 저장소이며, 개인식별정보는 입구 게이트에서 사전 차단되므로 비식별 요약·해시만 적재한다.

"""Local SQLite 3 relational database adapter (stdlib sqlite3, WAL mode, versioned schema migrations)."""

from __future__ import annotations

import atexit
import contextlib
import hashlib
import json
import os
import re
import sqlite3
import tempfile
import threading
import uuid
import weakref
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from basisbook.domain.audit_ledger.engine import (
    DEFAULT_BUCKET_LOCK_RETENTION_YEARS,
    GENESIS_CHAIN_HASH_HEX,
    AuditEvidenceEntry,
    DeidentifiedAuditHashLedger,
    verify_audit_hash_chain,
)
from basisbook.ref_packs.registry import (
    DEFAULT_REFERENCE_PACKS,
    ReferencePackEntry,
    compute_reference_pack_sha256,
)

SCHEMA_VERSION = 2
DEFAULT_DB_RELATIVE_PATH = Path(".local") / "share" / "basisbook" / "basisbook.db"
_SHA256_HEX_PATTERN = re.compile(r"^[0-9a-f]{64}$")
_HOME_PATH_RE = re.compile(r"^/(?:Users|home)/[^/]+")
_MAX_HISTORY_QUERY_LIMIT = 500
_MAX_SUMMARY_JSON_CHARS = 8_000
_MAX_INPUT_JSON_CHARS = 16_000

_MIGRATION_V1_STATEMENTS: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS schema_migrations (
        version INTEGER PRIMARY KEY,
        applied_at_utc TEXT NOT NULL,
        description TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS audit_evidence_entries (
        sequence_number INTEGER PRIMARY KEY,
        request_id TEXT NOT NULL,
        domain_key TEXT NOT NULL,
        route_path TEXT NOT NULL,
        notice_version TEXT NOT NULL,
        data_effective_date TEXT NOT NULL,
        artifact_sha256_hex TEXT NOT NULL,
        recorded_at_utc TEXT NOT NULL,
        retention_policy_years INTEGER NOT NULL,
        previous_chain_sha256 TEXT NOT NULL,
        entry_chain_sha256 TEXT NOT NULL
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_audit_evidence_artifact_hash
    ON audit_evidence_entries (artifact_sha256_hex)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_audit_evidence_domain_key
    ON audit_evidence_entries (domain_key)
    """,
    """
    CREATE TABLE IF NOT EXISTS calculation_runs (
        run_id TEXT PRIMARY KEY,
        request_id TEXT NOT NULL,
        domain_key TEXT NOT NULL,
        route_path TEXT NOT NULL,
        notice_version TEXT NOT NULL,
        data_effective_date TEXT NOT NULL,
        artifact_sha256_hex TEXT NOT NULL,
        payload_summary_json TEXT NOT NULL,
        created_at_utc TEXT NOT NULL
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_calculation_runs_domain_created
    ON calculation_runs (domain_key, created_at_utc DESC)
    """,
    """
    CREATE TABLE IF NOT EXISTS reference_packs (
        pack_id TEXT PRIMARY KEY,
        domain_key TEXT NOT NULL,
        version TEXT NOT NULL,
        effective_from TEXT NOT NULL,
        effective_to TEXT NOT NULL,
        authority_name TEXT NOT NULL,
        source_reference TEXT NOT NULL,
        payload_json TEXT NOT NULL,
        pack_sha256_hex TEXT NOT NULL,
        updated_at_utc TEXT NOT NULL
    )
    """,
)


@dataclass(frozen=True, slots=True)
class CalculationRunRecord:
    """Single persisted de-identified calculation history record with replayable input and scenario metadata."""

    run_id: str
    request_id: str
    domain_key: str
    route_path: str
    notice_version: str
    data_effective_date: str
    artifact_sha256_hex: str
    payload_summary: dict[str, Any]
    created_at_utc: str
    scenario_name: str = ""
    tags: tuple[str, ...] = ()
    input_payload: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class DatabaseStatusSummary:
    """Health and diagnostic summary of the local SQLite 3 database."""

    engine: str
    sqlite_version: str
    schema_version: int
    storage_mode: str
    display_path: str
    audit_entry_count: int
    calculation_run_count: int
    reference_pack_count: int
    is_audit_chain_valid: bool
    latest_chain_sha256: str


def _sanitize_display_path(raw_path: str) -> str:
    if raw_path == ":memory:":
        return ":memory:"
    return _HOME_PATH_RE.sub("~", raw_path)


def _compute_chain_hash(
    *,
    sequence_number: int,
    request_id: str,
    domain_key: str,
    route_path: str,
    notice_version: str,
    data_effective_date: str,
    artifact_sha256_hex: str,
    recorded_at_utc: str,
    retention_policy_years: int,
    previous_chain_sha256: str,
) -> str:
    canonical = json.dumps(
        {
            "sequence_number": sequence_number,
            "request_id": request_id,
            "domain_key": domain_key,
            "route_path": route_path,
            "notice_version": notice_version,
            "data_effective_date": data_effective_date,
            "artifact_sha256_hex": artifact_sha256_hex,
            "recorded_at_utc": recorded_at_utc,
            "retention_policy_years": retention_policy_years,
            "previous_chain_sha256": previous_chain_sha256,
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def resolve_default_db_path(explicit_path: str | Path | None = None) -> str:
    """Resolve SQLite database path from explicit argument, BASISBOOK_DB_PATH, or ~/.local/share/basisbook."""
    if explicit_path is not None:
        raw_value = str(explicit_path).strip()
        if raw_value:
            return raw_value
    env_override = os.environ.get("BASISBOOK_DB_PATH", "").strip()
    if env_override:
        return env_override
    preferred_path = Path.home() / DEFAULT_DB_RELATIVE_PATH
    try:
        preferred_path.parent.mkdir(parents=True, exist_ok=True)
        os.chmod(preferred_path.parent, 0o700)
        return str(preferred_path)
    except OSError:
        fallback_dir = Path(tempfile.gettempdir()) / "basisbook"
        fallback_dir.mkdir(parents=True, exist_ok=True)
        return str(fallback_dir / "basisbook.db")


def _summarize_payload_safely(payload: Mapping[str, Any]) -> str:
    compact: dict[str, Any] = {}
    for key, value in payload.items():
        if key == "markdown":
            compact["has_markdown"] = True
            compact["markdown_chars"] = len(str(value))
            continue
        compact[str(key)] = value
    serialized = json.dumps(compact, ensure_ascii=False, sort_keys=True, default=str)
    if len(serialized) <= _MAX_SUMMARY_JSON_CHARS:
        return serialized
    trimmed = {
        "top_level_keys": sorted(compact.keys()),
        "truncated_preview": serialized[: _MAX_SUMMARY_JSON_CHARS - 200],
    }
    return json.dumps(trimmed, ensure_ascii=False, sort_keys=True)


def _serialize_input_safely(input_payload: Mapping[str, Any] | None) -> str:
    if not input_payload:
        return "{}"
    serialized = json.dumps(dict(input_payload), ensure_ascii=False, sort_keys=True, default=str)
    if len(serialized) <= _MAX_INPUT_JSON_CHARS:
        return serialized
    trimmed = {"truncated": True, "top_level_keys": sorted(str(key) for key in input_payload)}
    return json.dumps(trimmed, ensure_ascii=False, sort_keys=True)


def _try_parse_decimal(raw_value: Any) -> Decimal | None:
    if isinstance(raw_value, bool) or raw_value is None:
        return None
    if isinstance(raw_value, (int, float, Decimal)):
        return Decimal(str(raw_value))
    if isinstance(raw_value, str):
        candidate = raw_value.strip()
        if not candidate or len(candidate) > 40:
            return None
        try:
            parsed = Decimal(candidate)
            return parsed if parsed.is_finite() else None
        except InvalidOperation:
            return None
    return None


def _flatten_metrics(prefix: str, value: Any, out: dict[str, Any]) -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            key_str = str(key)
            if key_str in {"deterministic_hash_sha256", "artifact_sha256_hex", "markdown"}:
                continue
            next_prefix = f"{prefix}.{key_str}" if prefix else key_str
            _flatten_metrics(next_prefix, child, out)
    elif isinstance(value, list):
        out[f"{prefix}._count"] = len(value)
    else:
        out[prefix] = value


def _build_run_record_from_row(row: sqlite3.Row) -> CalculationRunRecord:
    raw_tags = json.loads(str(row["tags_json"])) if row["tags_json"] else []
    raw_input = json.loads(str(row["input_payload_json"])) if row["input_payload_json"] else {}
    return CalculationRunRecord(
        run_id=str(row["run_id"]),
        request_id=str(row["request_id"]),
        domain_key=str(row["domain_key"]),
        route_path=str(row["route_path"]),
        notice_version=str(row["notice_version"]),
        data_effective_date=str(row["data_effective_date"]),
        artifact_sha256_hex=str(row["artifact_sha256_hex"]),
        payload_summary=json.loads(str(row["payload_summary_json"])),
        created_at_utc=str(row["created_at_utc"]),
        scenario_name=str(row["scenario_name"] or ""),
        tags=tuple(str(tag) for tag in raw_tags),
        input_payload=raw_input if isinstance(raw_input, dict) else {},
    )


class LocalSqliteDatabase:
    """Thread-safe local SQLite 3 database with WAL mode, versioned migrations, and ACID persistence."""

    def __init__(
        self,
        db_path: str | Path | None = None,
        *,
        retention_policy_years: int = DEFAULT_BUCKET_LOCK_RETENTION_YEARS,
    ) -> None:
        if not 3 <= retention_policy_years <= 10:
            raise ValueError("retention_policy_years must be between 3 and 10.")
        self._resolved_path = resolve_default_db_path(db_path)
        self._is_memory = self._resolved_path == ":memory:"
        self._retention_policy_years = retention_policy_years
        self._lock = threading.RLock()

        if not self._is_memory:
            db_file = Path(self._resolved_path)
            db_file.parent.mkdir(parents=True, exist_ok=True)
            with contextlib.suppress(OSError):
                os.chmod(db_file.parent, 0o700)

        self._connection = sqlite3.connect(
            self._resolved_path,
            check_same_thread=False,
            isolation_level=None,
            timeout=15.0,
        )
        self._connection.row_factory = sqlite3.Row
        self._is_closed = False
        self._initialize_database()
        db_weak_ref = weakref.ref(self)

        def _close_on_exit() -> None:
            instance = db_weak_ref()
            if instance is not None:
                instance.close()

        atexit.register(_close_on_exit)

    @property
    def db_path(self) -> str:
        """Return resolved filesystem path or ':memory:'."""
        return self._resolved_path

    @property
    def display_path(self) -> str:
        """Return privacy-sanitized display path replacing user home prefix with '~'."""
        return _sanitize_display_path(self._resolved_path)

    @property
    def retention_policy_years(self) -> int:
        """Return configured audit hash retention horizon in years."""
        return self._retention_policy_years

    def _initialize_database(self) -> None:
        with self._lock:
            self._connection.execute("PRAGMA foreign_keys = ON")
            if not self._is_memory:
                self._connection.execute("PRAGMA journal_mode = WAL")
                self._connection.execute("PRAGMA synchronous = NORMAL")
            self._apply_migrations()
            self._seed_default_reference_packs()
            if not self._is_memory:
                with contextlib.suppress(OSError):
                    os.chmod(self._resolved_path, 0o600)

    def _apply_migrations(self) -> None:
        now_utc = datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        self._connection.execute("BEGIN IMMEDIATE")
        try:
            for statement in _MIGRATION_V1_STATEMENTS:
                self._connection.execute(statement)
            self._connection.execute(
                """
                INSERT OR IGNORE INTO schema_migrations (version, applied_at_utc, description)
                VALUES (?, ?, ?)
                """,
                (1, now_utc, "Initial audit_evidence_entries, calculation_runs, reference_packs schema"),
            )
            existing_columns = {
                str(row["name"])
                for row in self._connection.execute("PRAGMA table_info(calculation_runs)").fetchall()
            }
            for col_name, col_ddl in (
                ("scenario_name", "TEXT NOT NULL DEFAULT ''"),
                ("tags_json", "TEXT NOT NULL DEFAULT '[]'"),
                ("input_payload_json", "TEXT NOT NULL DEFAULT '{}'"),
            ):
                if col_name not in existing_columns:
                    self._connection.execute(f"ALTER TABLE calculation_runs ADD COLUMN {col_name} {col_ddl}")
            self._connection.execute(
                """
                INSERT OR IGNORE INTO schema_migrations (version, applied_at_utc, description)
                VALUES (?, ?, ?)
                """,
                (SCHEMA_VERSION, now_utc, "Add scenario_name, tags_json, and input_payload_json to calculation_runs"),
            )
            self._connection.execute("COMMIT")
        except Exception:
            self._connection.execute("ROLLBACK")
            raise

    def _seed_default_reference_packs(self) -> None:
        now_utc = datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        self._connection.execute("BEGIN IMMEDIATE")
        try:
            for pack in DEFAULT_REFERENCE_PACKS:
                self._connection.execute(
                    """
                    INSERT OR IGNORE INTO reference_packs (
                        pack_id, domain_key, version, effective_from, effective_to,
                        authority_name, source_reference, payload_json, pack_sha256_hex, updated_at_utc
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        pack.pack_id,
                        pack.domain_key,
                        pack.version,
                        pack.effective_from.isoformat(),
                        pack.effective_to.isoformat(),
                        pack.authority_name,
                        pack.source_reference,
                        json.dumps(dict(pack.payload), ensure_ascii=False, sort_keys=True),
                        compute_reference_pack_sha256(pack),
                        now_utc,
                    ),
                )
            self._connection.execute("COMMIT")
        except Exception:
            self._connection.execute("ROLLBACK")
            raise

    def append_audit_evidence(
        self,
        *,
        request_id: str,
        domain_key: str,
        route_path: str,
        notice_version: str,
        data_effective_date: str,
        artifact_sha256_hex: str,
        recorded_at_utc: str | None = None,
    ) -> AuditEvidenceEntry:
        """Persist one chained de-identified audit hash entry inside an ACID SQLite transaction."""
        cleaned_hash = artifact_sha256_hex.strip().lower()
        if not _SHA256_HEX_PATTERN.match(cleaned_hash):
            raise ValueError("artifact_sha256_hex must be a 64-character lowercase hexadecimal SHA-256 string.")
        cleaned_request_id = request_id.strip() or "req-anonymous"
        cleaned_domain = domain_key.strip() or "unknown"
        cleaned_route = route_path.strip() or "/api/v1/unknown"
        timestamp_utc = recorded_at_utc or datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

        with self._lock:
            self._connection.execute("BEGIN IMMEDIATE")
            try:
                latest_row = self._connection.execute(
                    """
                    SELECT sequence_number, entry_chain_sha256
                    FROM audit_evidence_entries
                    ORDER BY sequence_number DESC
                    LIMIT 1
                    """
                ).fetchone()
                sequence_number = int(latest_row["sequence_number"]) + 1 if latest_row else 1
                previous_hash = str(latest_row["entry_chain_sha256"]) if latest_row else GENESIS_CHAIN_HASH_HEX
                entry_chain_hash = _compute_chain_hash(
                    sequence_number=sequence_number,
                    request_id=cleaned_request_id,
                    domain_key=cleaned_domain,
                    route_path=cleaned_route,
                    notice_version=notice_version,
                    data_effective_date=data_effective_date,
                    artifact_sha256_hex=cleaned_hash,
                    recorded_at_utc=timestamp_utc,
                    retention_policy_years=self._retention_policy_years,
                    previous_chain_sha256=previous_hash,
                )
                self._connection.execute(
                    """
                    INSERT INTO audit_evidence_entries (
                        sequence_number, request_id, domain_key, route_path, notice_version,
                        data_effective_date, artifact_sha256_hex, recorded_at_utc,
                        retention_policy_years, previous_chain_sha256, entry_chain_sha256
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        sequence_number,
                        cleaned_request_id,
                        cleaned_domain,
                        cleaned_route,
                        notice_version,
                        data_effective_date,
                        cleaned_hash,
                        timestamp_utc,
                        self._retention_policy_years,
                        previous_hash,
                        entry_chain_hash,
                    ),
                )
                self._connection.execute("COMMIT")
            except Exception:
                self._connection.execute("ROLLBACK")
                raise

        return AuditEvidenceEntry(
            sequence_number=sequence_number,
            request_id=cleaned_request_id,
            domain_key=cleaned_domain,
            route_path=cleaned_route,
            notice_version=notice_version,
            data_effective_date=data_effective_date,
            artifact_sha256_hex=cleaned_hash,
            recorded_at_utc=timestamp_utc,
            retention_policy_years=self._retention_policy_years,
            previous_chain_sha256=previous_hash,
            entry_chain_sha256=entry_chain_hash,
        )

    def list_audit_evidence_entries(self) -> tuple[AuditEvidenceEntry, ...]:
        """Return all persisted audit hash entries ordered by ascending sequence number."""
        with self._lock:
            rows = self._connection.execute(
                """
                SELECT sequence_number, request_id, domain_key, route_path, notice_version,
                       data_effective_date, artifact_sha256_hex, recorded_at_utc,
                       retention_policy_years, previous_chain_sha256, entry_chain_sha256
                FROM audit_evidence_entries
                ORDER BY sequence_number ASC
                """
            ).fetchall()
        return tuple(
            AuditEvidenceEntry(
                sequence_number=int(row["sequence_number"]),
                request_id=str(row["request_id"]),
                domain_key=str(row["domain_key"]),
                route_path=str(row["route_path"]),
                notice_version=str(row["notice_version"]),
                data_effective_date=str(row["data_effective_date"]),
                artifact_sha256_hex=str(row["artifact_sha256_hex"]),
                recorded_at_utc=str(row["recorded_at_utc"]),
                retention_policy_years=int(row["retention_policy_years"]),
                previous_chain_sha256=str(row["previous_chain_sha256"]),
                entry_chain_sha256=str(row["entry_chain_sha256"]),
            )
            for row in rows
        )

    def record_calculation_run(
        self,
        *,
        request_id: str,
        domain_key: str,
        route_path: str,
        notice_version: str,
        data_effective_date: str,
        artifact_sha256_hex: str,
        payload_summary: Mapping[str, Any],
        created_at_utc: str | None = None,
        scenario_name: str = "",
        tags: Sequence[str] = (),
        input_payload: Mapping[str, Any] | None = None,
    ) -> CalculationRunRecord:
        """Persist a de-identified calculation summary and replayable input into calculation_runs."""
        run_id = f"run-{uuid.uuid4().hex[:16]}"
        timestamp_utc = created_at_utc or datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        summary_json = _summarize_payload_safely(payload_summary)
        cleaned_scenario = scenario_name.strip()[:120]
        cleaned_tags = tuple(tag.strip()[:40] for tag in tags if tag.strip())[:10]
        tags_json = json.dumps(list(cleaned_tags), ensure_ascii=False)
        input_json = _serialize_input_safely(input_payload)
        with self._lock:
            self._connection.execute("BEGIN IMMEDIATE")
            try:
                self._connection.execute(
                    """
                    INSERT INTO calculation_runs (
                        run_id, request_id, domain_key, route_path, notice_version,
                        data_effective_date, artifact_sha256_hex, payload_summary_json,
                        created_at_utc, scenario_name, tags_json, input_payload_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        run_id,
                        request_id.strip() or "req-anonymous",
                        domain_key.strip() or "unknown",
                        route_path.strip() or "/api/v1/unknown",
                        notice_version,
                        data_effective_date,
                        artifact_sha256_hex.strip().lower(),
                        summary_json,
                        timestamp_utc,
                        cleaned_scenario,
                        tags_json,
                        input_json,
                    ),
                )
                self._connection.execute("COMMIT")
            except Exception:
                self._connection.execute("ROLLBACK")
                raise
        return CalculationRunRecord(
            run_id=run_id,
            request_id=request_id.strip() or "req-anonymous",
            domain_key=domain_key.strip() or "unknown",
            route_path=route_path.strip() or "/api/v1/unknown",
            notice_version=notice_version,
            data_effective_date=data_effective_date,
            artifact_sha256_hex=artifact_sha256_hex.strip().lower(),
            payload_summary=json.loads(summary_json),
            created_at_utc=timestamp_utc,
            scenario_name=cleaned_scenario,
            tags=cleaned_tags,
            input_payload=json.loads(input_json),
        )

    def get_calculation_run(self, run_id: str) -> CalculationRunRecord | None:
        """Fetch a single persisted calculation run by run_id."""
        with self._lock:
            row = self._connection.execute(
                """
                SELECT run_id, request_id, domain_key, route_path, notice_version,
                       data_effective_date, artifact_sha256_hex, payload_summary_json,
                       created_at_utc, scenario_name, tags_json, input_payload_json
                FROM calculation_runs
                WHERE run_id = ?
                """,
                (run_id.strip(),),
            ).fetchone()
        return _build_run_record_from_row(row) if row else None

    def query_calculation_runs(
        self,
        *,
        domain_key: str | None = None,
        limit: int = 50,
    ) -> tuple[CalculationRunRecord, ...]:
        """Query persisted de-identified calculation runs ordered newest-first."""
        if limit <= 0 or limit > _MAX_HISTORY_QUERY_LIMIT:
            raise ValueError(f"limit must be between 1 and {_MAX_HISTORY_QUERY_LIMIT}.")
        with self._lock:
            if domain_key is not None and domain_key.strip():
                rows = self._connection.execute(
                    """
                    SELECT run_id, request_id, domain_key, route_path, notice_version,
                           data_effective_date, artifact_sha256_hex, payload_summary_json,
                           created_at_utc, scenario_name, tags_json, input_payload_json
                    FROM calculation_runs
                    WHERE LOWER(domain_key) = LOWER(?)
                    ORDER BY rowid DESC
                    LIMIT ?
                    """,
                    (domain_key.strip(), limit),
                ).fetchall()
            else:
                rows = self._connection.execute(
                    """
                    SELECT run_id, request_id, domain_key, route_path, notice_version,
                           data_effective_date, artifact_sha256_hex, payload_summary_json,
                           created_at_utc, scenario_name, tags_json, input_payload_json
                    FROM calculation_runs
                    ORDER BY rowid DESC
                    LIMIT ?
                    """,
                    (limit,),
                ).fetchall()
        return tuple(_build_run_record_from_row(row) for row in rows)

    def compare_calculation_runs(self, baseline_run_id: str, target_run_id: str) -> dict[str, Any]:
        """Compute deterministic field-by-field and Decimal numeric deltas between two saved runs."""
        baseline = self.get_calculation_run(baseline_run_id)
        if baseline is None:
            raise KeyError(f"Unknown baseline run_id: {baseline_run_id}")
        target = self.get_calculation_run(target_run_id)
        if target is None:
            raise KeyError(f"Unknown target run_id: {target_run_id}")

        base_flat: dict[str, Any] = {}
        target_flat: dict[str, Any] = {}
        _flatten_metrics("", baseline.payload_summary, base_flat)
        _flatten_metrics("", target.payload_summary, target_flat)

        diffs: list[dict[str, Any]] = []
        for field_key in sorted(set(base_flat.keys()) | set(target_flat.keys())):
            left_val = base_flat.get(field_key)
            right_val = target_flat.get(field_key)
            if left_val == right_val:
                continue
            entry: dict[str, Any] = {
                "field": field_key,
                "baseline_value": left_val,
                "target_value": right_val,
            }
            left_dec = _try_parse_decimal(left_val)
            right_dec = _try_parse_decimal(right_val)
            if left_dec is not None and right_dec is not None:
                entry["numeric_delta"] = str(right_dec - left_dec)
            diffs.append(entry)

        return {
            "baseline_run_id": baseline.run_id,
            "baseline_scenario_name": baseline.scenario_name,
            "baseline_route": baseline.route_path,
            "target_run_id": target.run_id,
            "target_scenario_name": target.scenario_name,
            "target_route": target.route_path,
            "same_route": baseline.route_path == target.route_path,
            "changed_field_count": len(diffs),
            "differences": diffs[:200],
        }

    def backup_to_file(self, destination_path: str | Path) -> dict[str, Any]:
        """Create an ACID WAL-consistent SQLite backup snapshot with 0600 permissions and SHA-256 digest."""
        dest_file = Path(destination_path).expanduser().resolve()
        dest_file.parent.mkdir(parents=True, exist_ok=True)
        with contextlib.suppress(OSError):
            os.chmod(dest_file.parent, 0o700)
        with self._lock:
            backup_conn = sqlite3.connect(str(dest_file))
            try:
                self._connection.backup(backup_conn)
            finally:
                backup_conn.close()
        with contextlib.suppress(OSError):
            os.chmod(dest_file, 0o600)
        digest = hashlib.sha256(dest_file.read_bytes()).hexdigest()
        return {
            "status": "BACKED_UP",
            "source_display_path": self.display_path,
            "backup_display_path": _sanitize_display_path(str(dest_file)),
            "bytes": dest_file.stat().st_size,
            "sha256_hex": digest,
        }

    def restore_from_backup(self, backup_path: str | Path) -> DatabaseStatusSummary:
        """Verify backup SQLite integrity and SHA-256 hash chain before atomically restoring into this DB."""
        source_file = Path(backup_path).expanduser().resolve()
        if not source_file.is_file():
            raise FileNotFoundError(f"Backup SQLite file not found: {source_file}")
        probe_conn = sqlite3.connect(str(source_file))
        probe_conn.row_factory = sqlite3.Row
        try:
            integrity = probe_conn.execute("PRAGMA integrity_check").fetchone()
            if not integrity or str(integrity[0]).lower() != "ok":
                raise ValueError(f"Backup SQLite failed PRAGMA integrity_check: {integrity}")
            probe_rows = probe_conn.execute(
                """
                SELECT sequence_number, request_id, domain_key, route_path, notice_version,
                       data_effective_date, artifact_sha256_hex, recorded_at_utc,
                       retention_policy_years, previous_chain_sha256, entry_chain_sha256
                FROM audit_evidence_entries
                ORDER BY sequence_number ASC
                """
            ).fetchall()
            probe_entries = tuple(
                AuditEvidenceEntry(
                    sequence_number=int(row["sequence_number"]),
                    request_id=str(row["request_id"]),
                    domain_key=str(row["domain_key"]),
                    route_path=str(row["route_path"]),
                    notice_version=str(row["notice_version"]),
                    data_effective_date=str(row["data_effective_date"]),
                    artifact_sha256_hex=str(row["artifact_sha256_hex"]),
                    recorded_at_utc=str(row["recorded_at_utc"]),
                    retention_policy_years=int(row["retention_policy_years"]),
                    previous_chain_sha256=str(row["previous_chain_sha256"]),
                    entry_chain_sha256=str(row["entry_chain_sha256"]),
                )
                for row in probe_rows
            )
            chain_check = verify_audit_hash_chain(probe_entries)
            if not chain_check.is_chain_valid:
                raise ValueError(
                    f"Refusing to restore tampered backup: broken sequences {chain_check.broken_sequence_numbers}"
                )
            with self._lock:
                probe_conn.backup(self._connection)
                self._apply_migrations()
        finally:
            probe_conn.close()
        return self.get_database_status()

    def list_reference_packs(self) -> tuple[ReferencePackEntry, ...]:
        """Load all persisted effective-date versioned reference packs from SQLite."""
        with self._lock:
            rows = self._connection.execute(
                """
                SELECT pack_id, domain_key, version, effective_from, effective_to,
                       authority_name, source_reference, payload_json
                FROM reference_packs
                ORDER BY pack_id ASC
                """
            ).fetchall()
        return tuple(
            ReferencePackEntry(
                pack_id=str(row["pack_id"]),
                domain_key=str(row["domain_key"]),
                version=str(row["version"]),
                effective_from=date.fromisoformat(str(row["effective_from"])),
                effective_to=date.fromisoformat(str(row["effective_to"])),
                authority_name=str(row["authority_name"]),
                source_reference=str(row["source_reference"]),
                payload=json.loads(str(row["payload_json"])),
            )
            for row in rows
        )

    def upsert_reference_pack(self, entry: ReferencePackEntry) -> tuple[ReferencePackEntry, str]:
        """Insert or update a versioned reference pack persistently in SQLite."""
        if entry.effective_to < entry.effective_from:
            raise ValueError("effective_to must be on or after effective_from.")
        pack_digest = compute_reference_pack_sha256(entry)
        now_utc = datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        payload_json = json.dumps(dict(entry.payload), ensure_ascii=False, sort_keys=True)
        with self._lock:
            self._connection.execute("BEGIN IMMEDIATE")
            try:
                self._connection.execute(
                    """
                    INSERT INTO reference_packs (
                        pack_id, domain_key, version, effective_from, effective_to,
                        authority_name, source_reference, payload_json, pack_sha256_hex, updated_at_utc
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(pack_id) DO UPDATE SET
                        domain_key = excluded.domain_key,
                        version = excluded.version,
                        effective_from = excluded.effective_from,
                        effective_to = excluded.effective_to,
                        authority_name = excluded.authority_name,
                        source_reference = excluded.source_reference,
                        payload_json = excluded.payload_json,
                        pack_sha256_hex = excluded.pack_sha256_hex,
                        updated_at_utc = excluded.updated_at_utc
                    """,
                    (
                        entry.pack_id,
                        entry.domain_key,
                        entry.version,
                        entry.effective_from.isoformat(),
                        entry.effective_to.isoformat(),
                        entry.authority_name,
                        entry.source_reference,
                        payload_json,
                        pack_digest,
                        now_utc,
                    ),
                )
                self._connection.execute("COMMIT")
            except Exception:
                self._connection.execute("ROLLBACK")
                raise
        return entry, pack_digest

    def get_database_status(self) -> DatabaseStatusSummary:
        """Return live SQLite row counts, schema version, and SHA-256 chain integrity status."""
        with self._lock:
            schema_row = self._connection.execute(
                "SELECT COALESCE(MAX(version), 0) AS current_version FROM schema_migrations"
            ).fetchone()
            runs_row = self._connection.execute("SELECT COUNT(*) AS cnt FROM calculation_runs").fetchone()
            packs_row = self._connection.execute("SELECT COUNT(*) AS cnt FROM reference_packs").fetchone()
            audit_entries = self.list_audit_evidence_entries()

        chain_report = verify_audit_hash_chain(audit_entries)
        return DatabaseStatusSummary(
            engine="sqlite3",
            sqlite_version=sqlite3.sqlite_version,
            schema_version=int(schema_row["current_version"]) if schema_row else 0,
            storage_mode="memory" if self._is_memory else "local_file",
            display_path=self.display_path,
            audit_entry_count=len(audit_entries),
            calculation_run_count=int(runs_row["cnt"]) if runs_row else 0,
            reference_pack_count=int(packs_row["cnt"]) if packs_row else 0,
            is_audit_chain_valid=chain_report.is_chain_valid,
            latest_chain_sha256=chain_report.latest_chain_sha256,
        )

    def close(self) -> None:
        """Close the underlying SQLite connection safely and idempotently."""
        with self._lock:
            if not self._is_closed:
                self._connection.close()
                self._is_closed = True


class SqliteAuditHashLedger(DeidentifiedAuditHashLedger):
    """SQLite-backed drop-in DeidentifiedAuditHashLedger persisting UC-54 SHA-256 hash chains across restarts."""

    def __init__(self, database: LocalSqliteDatabase) -> None:
        super().__init__(retention_policy_years=database.retention_policy_years)
        self._database = database

    def append_evidence(
        self,
        *,
        request_id: str,
        domain_key: str,
        route_path: str,
        notice_version: str,
        data_effective_date: str,
        artifact_sha256_hex: str,
        recorded_at_utc: str | None = None,
    ) -> AuditEvidenceEntry:
        """Persist evidence entry into SQLite with chained SHA-256 integrity."""
        return self._database.append_audit_evidence(
            request_id=request_id,
            domain_key=domain_key,
            route_path=route_path,
            notice_version=notice_version,
            data_effective_date=data_effective_date,
            artifact_sha256_hex=artifact_sha256_hex,
            recorded_at_utc=recorded_at_utc,
        )

    def snapshot_entries(self) -> tuple[AuditEvidenceEntry, ...]:
        """Load full ordered hash-chain snapshot directly from SQLite."""
        return self._database.list_audit_evidence_entries()
