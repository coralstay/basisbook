# ---
# title: basisbook.domain.audit_ledger.engine
# description: '비식별 계산·승인 증적 SHA-256 해시 체인 원장 기록·조회·변조 탐지 엔진(UC-54)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 개인식별정보를 일절 저장하지 않고도 모든 계산 응답의 ComplianceGuardedArtifact SHA-256 지문과
#   고지 버전·데이터 기준일·연쇄 체인 해시를 감사 조회 및 변조 검증할 수 있어야 한다.
# [동작] record_audit_evidence_entry: 64자 SHA-256 형식 검증 후 직전 체인 해시와 결합해 불변 항목 추가.
#   query_audit_evidence_hashes: artifact_hash·domain_key 필터 조회 및 체인 무결성 리포트 반환.
#   verify_audit_hash_chain: 제네시스 해시부터 전체 원장 항목의 연쇄 SHA-256 재계산 검증.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 GET /api/v1/audit/evidence-hashes.
# [한계] 로컬 프로세스 수명 주기 인메모리 원장이며, GCS Bucket Lock(3~5년) 영구 보관은 배포 어댑터에서 연동한다.

"""Pure stdlib append-only de-identified SHA-256 hash-chain audit ledger (UC-54)."""

from __future__ import annotations

import hashlib
import json
import re
import threading
from dataclasses import dataclass
from datetime import UTC, datetime

GENESIS_CHAIN_HASH_HEX = "0" * 64
DEFAULT_BUCKET_LOCK_RETENTION_YEARS = 5
_SHA256_HEX_PATTERN = re.compile(r"^[0-9a-f]{64}$")
_MAX_QUERY_LIMIT = 500


@dataclass(frozen=True, slots=True)
class AuditEvidenceEntry:
    """Single immutable de-identified audit hash entry (zero PII, WORM retention contract)."""

    sequence_number: int
    request_id: str
    domain_key: str
    route_path: str
    notice_version: str
    data_effective_date: str
    artifact_sha256_hex: str
    recorded_at_utc: str
    retention_policy_years: int
    previous_chain_sha256: str
    entry_chain_sha256: str


@dataclass(frozen=True, slots=True)
class AuditChainVerificationReport:
    """Integrity verification summary across the de-identified SHA-256 hash chain."""

    is_chain_valid: bool
    checked_entry_count: int
    broken_sequence_numbers: tuple[int, ...]
    latest_chain_sha256: str


@dataclass(frozen=True, slots=True)
class AuditHashQueryResult:
    """Response payload for de-identified audit evidence hash lookup (UC-54)."""

    total_recorded_entries: int
    matched_entry_count: int
    bucket_lock_retention_years: int
    storage_contract_mode: str
    chain_verification: AuditChainVerificationReport
    entries: tuple[AuditEvidenceEntry, ...]


def _compute_entry_chain_hash(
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


class DeidentifiedAuditHashLedger:
    """Thread-safe append-only in-memory ledger storing de-identified artifact SHA-256 hashes (UC-54)."""

    def __init__(self, *, retention_policy_years: int = DEFAULT_BUCKET_LOCK_RETENTION_YEARS) -> None:
        if not 3 <= retention_policy_years <= 10:
            raise ValueError("retention_policy_years must be between 3 and 10.")
        self._lock = threading.Lock()
        self._entries: list[AuditEvidenceEntry] = []
        self._retention_policy_years = retention_policy_years

    @property
    def retention_policy_years(self) -> int:
        """Return configured WORM Bucket Lock retention horizon in years."""
        return self._retention_policy_years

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
        """Validate 64-char hex digest and append a chained de-identified entry."""
        cleaned_hash = artifact_sha256_hex.strip().lower()
        if not _SHA256_HEX_PATTERN.match(cleaned_hash):
            raise ValueError("artifact_sha256_hex must be a 64-character lowercase hexadecimal SHA-256 string.")
        cleaned_request_id = request_id.strip() or "req-anonymous"
        cleaned_domain = domain_key.strip() or "unknown"
        cleaned_route = route_path.strip() or "/api/v1/unknown"
        timestamp_utc = recorded_at_utc or datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

        with self._lock:
            sequence_number = len(self._entries) + 1
            previous_hash = self._entries[-1].entry_chain_sha256 if self._entries else GENESIS_CHAIN_HASH_HEX
            entry_chain_hash = _compute_entry_chain_hash(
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
            entry = AuditEvidenceEntry(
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
            self._entries.append(entry)
            return entry

    def snapshot_entries(self) -> tuple[AuditEvidenceEntry, ...]:
        """Return an immutable snapshot tuple of all recorded entries."""
        with self._lock:
            return tuple(self._entries)


def record_audit_evidence_entry(
    ledger: DeidentifiedAuditHashLedger,
    *,
    request_id: str,
    domain_key: str,
    route_path: str,
    notice_version: str,
    data_effective_date: str,
    artifact_sha256_hex: str,
) -> AuditEvidenceEntry:
    """Append one de-identified compute artifact hash to the audit ledger (UC-54)."""
    return ledger.append_evidence(
        request_id=request_id,
        domain_key=domain_key,
        route_path=route_path,
        notice_version=notice_version,
        data_effective_date=data_effective_date,
        artifact_sha256_hex=artifact_sha256_hex,
    )


def verify_audit_hash_chain(entries: tuple[AuditEvidenceEntry, ...]) -> AuditChainVerificationReport:
    """Recompute and verify every chained SHA-256 link from genesis (UC-54)."""
    expected_previous = GENESIS_CHAIN_HASH_HEX
    broken_sequences: list[int] = []
    for index, entry in enumerate(entries, start=1):
        recomputed = _compute_entry_chain_hash(
            sequence_number=entry.sequence_number,
            request_id=entry.request_id,
            domain_key=entry.domain_key,
            route_path=entry.route_path,
            notice_version=entry.notice_version,
            data_effective_date=entry.data_effective_date,
            artifact_sha256_hex=entry.artifact_sha256_hex,
            recorded_at_utc=entry.recorded_at_utc,
            retention_policy_years=entry.retention_policy_years,
            previous_chain_sha256=entry.previous_chain_sha256,
        )
        if entry.sequence_number != index or entry.previous_chain_sha256 != expected_previous or recomputed != entry.entry_chain_sha256:
            broken_sequences.append(entry.sequence_number)
        expected_previous = entry.entry_chain_sha256

    latest_hash = entries[-1].entry_chain_sha256 if entries else GENESIS_CHAIN_HASH_HEX
    return AuditChainVerificationReport(
        is_chain_valid=len(broken_sequences) == 0,
        checked_entry_count=len(entries),
        broken_sequence_numbers=tuple(broken_sequences),
        latest_chain_sha256=latest_hash,
    )


def query_audit_evidence_hashes(
    ledger: DeidentifiedAuditHashLedger,
    *,
    artifact_hash: str | None = None,
    domain_key: str | None = None,
    limit: int = 50,
) -> AuditHashQueryResult:
    """Query de-identified evidence hashes with live hash-chain integrity verification (UC-54)."""
    if limit <= 0 or limit > _MAX_QUERY_LIMIT:
        raise ValueError(f"limit must be between 1 and {_MAX_QUERY_LIMIT}.")
    all_entries = ledger.snapshot_entries()
    verification = verify_audit_hash_chain(all_entries)

    filtered = list(all_entries)
    if artifact_hash is not None and artifact_hash.strip():
        target_hash = artifact_hash.strip().lower()
        filtered = [entry for entry in filtered if entry.artifact_sha256_hex == target_hash]
    if domain_key is not None and domain_key.strip():
        target_domain = domain_key.strip().lower()
        filtered = [entry for entry in filtered if entry.domain_key.lower() == target_domain]

    recent_slice = tuple(reversed(filtered))[:limit]
    return AuditHashQueryResult(
        total_recorded_entries=len(all_entries),
        matched_entry_count=len(filtered),
        bucket_lock_retention_years=ledger.retention_policy_years,
        storage_contract_mode="deidentified_hash_chain_worm_contract",
        chain_verification=verification,
        entries=recent_slice,
    )
