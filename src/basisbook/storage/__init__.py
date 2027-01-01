# ---
# title: basisbook.storage
# description: '로컬 SQLite 3 영속 데이터베이스(감사 해시 체인 원장 · 계산 실행 이력 · 버전 기준 팩) 패키지 진입점'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 순수 도메인 코어(src/basisbook/domain/)의 외부 입출력 0건 경계를 유지하면서
#   로컬 전용 실행 환경에서 재기동 후에도 감사 해시 원장·계산 이력·기준 팩이 영속 저장되는 실제 관계형 데이터베이스를 제공한다.
# [동작] LocalSqliteDatabase, SqliteAuditHashLedger, CalculationRunRecord, DatabaseStatusSummary, resolve_default_db_path를 재노출한다.
# [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_local_sqlite_storage.py -v.
# [한계] 단일 호스트 로컬 SQLite 3(WAL 모드) 전용이며 다중 노드 수평 복제는 포함하지 않는다.

"""Local SQLite 3 persistent storage adapters for basisbook."""

from basisbook.storage.sqlite_store import (
    DEFAULT_DB_RELATIVE_PATH,
    SCHEMA_VERSION,
    CalculationRunRecord,
    DatabaseStatusSummary,
    LocalSqliteDatabase,
    SqliteAuditHashLedger,
    resolve_default_db_path,
)

__all__ = [
    "DEFAULT_DB_RELATIVE_PATH",
    "SCHEMA_VERSION",
    "CalculationRunRecord",
    "DatabaseStatusSummary",
    "LocalSqliteDatabase",
    "SqliteAuditHashLedger",
    "resolve_default_db_path",
]
