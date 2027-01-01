#!/usr/bin/env python3
# ---
# title: tests.unit.test_local_sqlite_storage
# description: '로컬 SQLite 3 영속 데이터베이스(스키마 마이그레이션·재기동 해시 체인 영속성·변조 탐지·계산 이력·2027 기준 팩·CLI) 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 로컬 전용 실행 환경에서 서버를 재시작해도 UC-54 비식별 SHA-256 해시 체인, 계산 이력,
#   2027년 기준 팩과 사용자 갱신 팩이 손실 없이 유지되고 파일 직접 변조 시 즉시 탐지되는지 검증한다.
# [동작] 입력: 임시 디렉터리 SQLite 파일 경로, 합성 계산·감사·기준 팩 페이로드, CLI 인자 ->
#   처리: LocalSqliteDatabase 열기/기록/닫기/재오픈, sqlite3 직접 행 변조, CLI 실행 ->
#   출력: 영속성·무결성·만료 판정·종료 코드 단언.
# [확인] PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests/unit/test_local_sqlite_storage.py -v.
# [한계] FastAPI HTTP 왕복 및 미들웨어 통합은 tests/integration/test_api_http_integration.py에서 검증한다.

"""Unit and falsification tests for local SQLite 3 database persistence, 2027 reference packs, and CLI."""

from __future__ import annotations

import contextlib
import io
import json
import sqlite3
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPOSITORY_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from basisbook.cli import main as cli_main  # noqa: E402
from basisbook.domain.audit_ledger import (  # noqa: E402
    query_audit_evidence_hashes,
    record_audit_evidence_entry,
)
from basisbook.ref_packs import (  # noqa: E402
    ReferencePackEntry,
    ReferencePackStatus,
    audit_all_reference_packs,
    resolve_reference_pack,
)
from basisbook.storage import (  # noqa: E402
    SCHEMA_VERSION,
    LocalSqliteDatabase,
    SqliteAuditHashLedger,
)


class TestLocalSqliteStorageAndCli(unittest.TestCase):
    """Verify real SQLite 3 persistence across restarts, tamper detection, 2027 packs, and CLI."""

    def test_audit_hash_chain_and_calculation_history_survive_database_restart(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            db_file = Path(tmp_dir) / "basisbook_test.db"
            first_db = LocalSqliteDatabase(db_file)
            first_ledger = SqliteAuditHashLedger(first_db)

            first_entry = record_audit_evidence_entry(
                first_ledger,
                request_id="req-restart-01",
                domain_key="valuation",
                route_path="/api/v1/valuation/simulate",
                notice_version="2027.01-v1",
                data_effective_date="2027-01-01",
                artifact_sha256_hex="a" * 64,
            )
            second_entry = record_audit_evidence_entry(
                first_ledger,
                request_id="req-restart-02",
                domain_key="commerce",
                route_path="/api/v1/commerce/bundle/estimate",
                notice_version="2027.01-v1",
                data_effective_date="2027-01-01",
                artifact_sha256_hex="b" * 64,
            )
            first_db.record_calculation_run(
                request_id="req-restart-01",
                domain_key="valuation",
                route_path="/api/v1/valuation/simulate",
                notice_version="2027.01-v1",
                data_effective_date="2027-01-01",
                artifact_sha256_hex="a" * 64,
                payload_summary={"enterprise_value_krw": "12000000000"},
            )
            first_db.close()

            reopened_db = LocalSqliteDatabase(db_file)
            try:
                reopened_ledger = SqliteAuditHashLedger(reopened_db)
                query_result = query_audit_evidence_hashes(reopened_ledger)
                self.assertEqual(query_result.total_recorded_entries, 2)
                self.assertTrue(query_result.chain_verification.is_chain_valid)
                self.assertEqual(query_result.chain_verification.latest_chain_sha256, second_entry.entry_chain_sha256)
                self.assertEqual(first_entry.sequence_number, 1)

                runs = reopened_db.query_calculation_runs(domain_key="valuation", limit=10)
                self.assertEqual(len(runs), 1)
                self.assertEqual(runs[0].artifact_sha256_hex, "a" * 64)
                self.assertEqual(runs[0].payload_summary["enterprise_value_krw"], "12000000000")

                status = reopened_db.get_database_status()
                self.assertEqual(status.engine, "sqlite3")
                self.assertEqual(status.schema_version, SCHEMA_VERSION)
                self.assertEqual(status.audit_entry_count, 2)
                self.assertEqual(status.calculation_run_count, 1)
                self.assertGreaterEqual(status.reference_pack_count, 12)
                self.assertTrue(status.is_audit_chain_valid)
            finally:
                reopened_db.close()

    def test_direct_sqlite_row_tampering_breaks_audit_hash_chain(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            db_file = Path(tmp_dir) / "tamper_test.db"
            db = LocalSqliteDatabase(db_file)
            ledger = SqliteAuditHashLedger(db)
            record_audit_evidence_entry(
                ledger,
                request_id="req-tamper-01",
                domain_key="tax_accounting_kr",
                route_path="/api/v1/tax/korea-five-taxes",
                notice_version="2027.01-v1",
                data_effective_date="2027-01-01",
                artifact_sha256_hex="c" * 64,
            )
            db.close()

            raw_conn = sqlite3.connect(str(db_file))
            try:
                raw_conn.execute(
                    "UPDATE audit_evidence_entries SET artifact_sha256_hex = ? WHERE sequence_number = 1",
                    ("f" * 64,),
                )
                raw_conn.commit()
            finally:
                raw_conn.close()

            reopened_db = LocalSqliteDatabase(db_file)
            try:
                reopened_ledger = SqliteAuditHashLedger(reopened_db)
                report = query_audit_evidence_hashes(reopened_ledger)
                self.assertFalse(report.chain_verification.is_chain_valid)
                self.assertEqual(report.chain_verification.broken_sequence_numbers, (1,))
                self.assertFalse(reopened_db.get_database_status().is_audit_chain_valid)
            finally:
                reopened_db.close()

    def test_2027_reference_packs_active_and_custom_pack_upsert_persists(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            db_file = Path(tmp_dir) / "packs_test.db"
            db = LocalSqliteDatabase(db_file)
            seeded_packs = db.list_reference_packs()
            audit_2027 = audit_all_reference_packs(date(2027, 1, 1), packs=seeded_packs)
            for pack_id in (
                "kr_min_wage_2027",
                "kr_social_insurance_2027",
                "kr_pps_building_overhead_2027",
                "kr_five_taxes_2027",
            ):
                self.assertIn(pack_id, audit_2027.active_pack_ids)
                resolved = resolve_reference_pack(pack_id, date(2027, 1, 1), packs=seeded_packs)
                self.assertEqual(resolved.status, ReferencePackStatus.ACTIVE)

            custom_pack = ReferencePackEntry(
                pack_id="kr_custom_local_2027",
                domain_key="hotel_operations",
                version="2027.01-local",
                effective_from=date(2027, 1, 1),
                effective_to=date(2027, 12, 31),
                authority_name="사내 재무위원회",
                source_reference="2027년 로컬 확정 단가 스냅샷",
                payload={"linen_wash_unit_krw": "2400"},
            )
            _, digest = db.upsert_reference_pack(custom_pack)
            self.assertEqual(len(digest), 64)

            with self.assertRaises(ValueError):
                db.upsert_reference_pack(
                    ReferencePackEntry(
                        pack_id="kr_bad_dates",
                        domain_key="hotel_operations",
                        version="2027.01",
                        effective_from=date(2027, 6, 1),
                        effective_to=date(2027, 1, 1),
                        authority_name="test",
                        source_reference="test",
                        payload={},
                    )
                )
            db.close()

            reopened_db = LocalSqliteDatabase(db_file)
            try:
                reloaded = reopened_db.list_reference_packs()
                resolved_custom = resolve_reference_pack("kr_custom_local_2027", date(2027, 3, 1), packs=reloaded)
                self.assertEqual(resolved_custom.status, ReferencePackStatus.ACTIVE)
                self.assertEqual(resolved_custom.pack.payload["linen_wash_unit_krw"], "2400")
            finally:
                reopened_db.close()

    def test_cli_db_status_and_ref_packs_audit_commands(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            db_file = Path(tmp_dir) / "cli_test.db"

            status_buffer = io.StringIO()
            with contextlib.redirect_stdout(status_buffer):
                status_rc = cli_main(["db", "status", "--db", str(db_file), "--json"])
            self.assertEqual(status_rc, 0)
            status_payload = json.loads(status_buffer.getvalue())
            self.assertEqual(status_payload["engine"], "sqlite3")
            self.assertTrue(status_payload["is_audit_chain_valid"])

            audit_buffer = io.StringIO()
            with contextlib.redirect_stdout(audit_buffer):
                audit_rc = cli_main(["ref-packs", "audit", "--date", "2027-01-01", "--db", str(db_file), "--json"])
            self.assertEqual(audit_rc, 0)
            audit_payload = json.loads(audit_buffer.getvalue())
            self.assertIn("kr_social_insurance_2027", audit_payload["active_pack_ids"])

    def test_v1_to_v2_migration_scenario_diff_and_verified_backup_restore(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            db_file = Path(tmp_dir) / "v1_upgrade.db"
            backup_file = Path(tmp_dir) / "backup_snapshot.db"

            # Create a genuine legacy v1 schema database before opening LocalSqliteDatabase
            raw = sqlite3.connect(str(db_file))
            try:
                raw.execute(
                    "CREATE TABLE schema_migrations (version INTEGER PRIMARY KEY, applied_at_utc TEXT NOT NULL, description TEXT NOT NULL)"
                )
                raw.execute(
                    """CREATE TABLE calculation_runs (
                        run_id TEXT PRIMARY KEY, request_id TEXT NOT NULL, domain_key TEXT NOT NULL,
                        route_path TEXT NOT NULL, notice_version TEXT NOT NULL, data_effective_date TEXT NOT NULL,
                        artifact_sha256_hex TEXT NOT NULL, payload_summary_json TEXT NOT NULL, created_at_utc TEXT NOT NULL
                    )"""
                )
                raw.execute(
                    "INSERT INTO schema_migrations VALUES (1, '2027-01-01T00:00:00Z', 'v1')"
                )
                raw.commit()
            finally:
                raw.close()

            db = LocalSqliteDatabase(db_file)
            try:
                self.assertEqual(db.get_database_status().schema_version, SCHEMA_VERSION)
                run_a = db.record_calculation_run(
                    request_id="req-a",
                    domain_key="valuation",
                    route_path="/api/v1/valuation/simulate",
                    notice_version="2027.01-v1",
                    data_effective_date="2027-01-01",
                    artifact_sha256_hex="1" * 64,
                    payload_summary={"direct_cap_krw": "30000000000"},
                    scenario_name="A안 기준",
                    tags=("baseline",),
                    input_payload={"room_count": 100},
                )
                run_b = db.record_calculation_run(
                    request_id="req-b",
                    domain_key="valuation",
                    route_path="/api/v1/valuation/simulate",
                    notice_version="2027.01-v1",
                    data_effective_date="2027-01-01",
                    artifact_sha256_hex="2" * 64,
                    payload_summary={"direct_cap_krw": "36000000000"},
                    scenario_name="B안 증축",
                    tags=("expansion",),
                    input_payload={"room_count": 120},
                )
                diff = db.compare_calculation_runs(run_a.run_id, run_b.run_id)
                self.assertTrue(diff["same_route"])
                self.assertEqual(diff["changed_field_count"], 1)
                self.assertEqual(diff["differences"][0]["numeric_delta"], "6000000000")

                ledger = SqliteAuditHashLedger(db)
                record_audit_evidence_entry(
                    ledger,
                    request_id="req-a",
                    domain_key="valuation",
                    route_path="/api/v1/valuation/simulate",
                    notice_version="2027.01-v1",
                    data_effective_date="2027-01-01",
                    artifact_sha256_hex="1" * 64,
                )

                backup_buf = io.StringIO()
                with contextlib.redirect_stdout(backup_buf):
                    self.assertEqual(cli_main(["db", "backup", str(backup_file), "--db", str(db_file), "--json"]), 0)
                backup_info = json.loads(backup_buf.getvalue())
                self.assertEqual(backup_info["status"], "BACKED_UP")
                self.assertEqual(len(backup_info["sha256_hex"]), 64)
            finally:
                db.close()

            target_db_file = Path(tmp_dir) / "restored.db"
            restore_buf = io.StringIO()
            with contextlib.redirect_stdout(restore_buf):
                self.assertEqual(cli_main(["db", "restore", str(backup_file), "--db", str(target_db_file), "--json"]), 0)
            restored_status = json.loads(restore_buf.getvalue())
            self.assertEqual(restored_status["calculation_run_count"], 2)
            self.assertEqual(restored_status["audit_entry_count"], 1)
            self.assertTrue(restored_status["is_audit_chain_valid"])

            # Tamper backup and confirm fail-closed restore rejection
            tamper_conn = sqlite3.connect(str(backup_file))
            try:
                tamper_conn.execute(
                    "UPDATE audit_evidence_entries SET artifact_sha256_hex = ? WHERE sequence_number = 1",
                    ("9" * 64,),
                )
                tamper_conn.commit()
            finally:
                tamper_conn.close()

            restored_db = LocalSqliteDatabase(target_db_file)
            try:
                with self.assertRaises(ValueError):
                    restored_db.restore_from_backup(backup_file)
            finally:
                restored_db.close()


if __name__ == "__main__":
    unittest.main()
