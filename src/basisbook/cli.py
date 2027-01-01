#!/usr/bin/env python3
# ---
# title: basisbook.cli
# description: '로컬 전용 실행(127.0.0.1)·SQLite 3 데이터베이스 상태 조회·기준 팩 만료 감사를 제공하는 표준 라이브러리 CLI 진입점'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 로컬에서만 실행하는 사용자가 별도 셸 옵션을 외우지 않고 명령 하나로 로컬 서버(127.0.0.1:8000),
#   SQLite 3 데이터베이스 상태·해시 체인 무결성, 2027년 기준 팩 만료 현황을 즉시 점검할 수 있어야 한다.
# [동작] 입력: basisbook {serve | db status | ref-packs audit} [--db PATH] [--json] ->
#   처리: LocalSqliteDatabase 초기화·상태 조회·만료 감사 또는 uvicorn 127.0.0.1 기동 ->
#   출력: 텍스트/JSON 상태 요약 및 결정론적 종료 코드(0 PASS, 1 FAIL).
# [확인] tests/unit/test_local_sqlite_storage.py 및 make check-local-db.
# [한계] serve 서브커맨드는 uvicorn·fastapi가 설치된 로컬 가상환경(.venv)을 필요로 한다.

"""Local-first command-line interface for basisbook server, SQLite database diagnostics, and reference packs."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Sequence
from dataclasses import asdict
from datetime import date
from typing import Any

from basisbook.ref_packs import audit_all_reference_packs
from basisbook.storage import LocalSqliteDatabase


def _run_serve(parsed_args: argparse.Namespace) -> int:
    if parsed_args.db:
        os.environ["BASISBOOK_DB_PATH"] = str(parsed_args.db)
    database = LocalSqliteDatabase(parsed_args.db or None)
    status = database.get_database_status()
    database.close()

    base_url = f"http://{parsed_args.host}:{parsed_args.port}"
    print(f"basisbook local server: {base_url}")
    print(f"  launcher:  {base_url}/hub")
    print(f"  shop:      {base_url}/shop")
    print(f"  ops:       {base_url}/ops")
    print(f"  partner:   {base_url}/partner")
    print(f"  audit:     {base_url}/audit")
    print(f"  openapi:   {base_url}/docs")
    print(
        f"  sqlite3:   {status.display_path} (v{status.sqlite_version}, schema=v{status.schema_version}, "
        f"audit_entries={status.audit_entry_count}, runs={status.calculation_run_count}, "
        f"ref_packs={status.reference_pack_count}, chain_valid={status.is_audit_chain_valid})"
    )

    try:
        import uvicorn
    except ImportError:
        sys.stderr.write("uvicorn is not installed in the active Python environment. Use .venv/bin/python3.\n")
        return 1

    uvicorn.run(
        "basisbook.api.app:app",
        host=parsed_args.host,
        port=parsed_args.port,
        log_level="info",
    )
    return 0


def _run_db_status(parsed_args: argparse.Namespace) -> int:
    database = LocalSqliteDatabase(parsed_args.db or None)
    try:
        status = database.get_database_status()
    finally:
        database.close()

    payload = asdict(status)
    if parsed_args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(
            f"[{'PASS' if status.is_audit_chain_valid else 'FAIL'}] sqlite3 "
            f"path={status.display_path} schema=v{status.schema_version} "
            f"audit_entries={status.audit_entry_count} calculation_runs={status.calculation_run_count} "
            f"reference_packs={status.reference_pack_count} chain_valid={status.is_audit_chain_valid}"
        )
    return 0 if status.is_audit_chain_valid else 1


def _run_db_backup(parsed_args: argparse.Namespace) -> int:
    database = LocalSqliteDatabase(parsed_args.db or None)
    try:
        report = database.backup_to_file(parsed_args.destination)
    finally:
        database.close()
    if parsed_args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"[PASS] sqlite3 backup written: {report['backup_display_path']} ({report['bytes']} bytes)")
    return 0


def _run_db_restore(parsed_args: argparse.Namespace) -> int:
    database = LocalSqliteDatabase(parsed_args.db or None)
    try:
        status = database.restore_from_backup(parsed_args.source)
    finally:
        database.close()
    payload = asdict(status)
    if parsed_args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(
            f"[PASS] sqlite3 restored: path={status.display_path} "
            f"audit_entries={status.audit_entry_count} runs={status.calculation_run_count} "
            f"chain_valid={status.is_audit_chain_valid}"
        )
    return 0 if status.is_audit_chain_valid else 1


def _run_ref_packs_audit(parsed_args: argparse.Namespace) -> int:
    target_date = date.fromisoformat(parsed_args.date) if parsed_args.date else date.today()
    database = LocalSqliteDatabase(parsed_args.db or None)
    try:
        packs = database.list_reference_packs()
    finally:
        database.close()

    summary = audit_all_reference_packs(target_date, packs=packs)
    payload: dict[str, Any] = {
        "reference_date": summary.reference_date.isoformat(),
        "total_packs": summary.total_packs,
        "active_pack_ids": list(summary.active_pack_ids),
        "expiring_soon_pack_ids": list(summary.expiring_soon_pack_ids),
        "expired_pack_ids": list(summary.expired_pack_ids),
        "not_yet_effective_pack_ids": list(summary.not_yet_effective_pack_ids),
    }
    if parsed_args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(
            f"ref-packs audit ({payload['reference_date']}): total={summary.total_packs} "
            f"active={len(summary.active_pack_ids)} expiring_soon={len(summary.expiring_soon_pack_ids)} "
            f"expired={len(summary.expired_pack_ids)}"
        )
    return 0


def build_argument_parser() -> argparse.ArgumentParser:
    """Build deterministic argparse CLI tree for local basisbook operations."""
    parser = argparse.ArgumentParser(prog="basisbook", description="basisbook local-first CLI.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    serve_parser = subparsers.add_parser("serve", help="Start local FastAPI workspaces bound to 127.0.0.1.")
    serve_parser.add_argument("--host", default="127.0.0.1")
    serve_parser.add_argument("--port", type=int, default=8000)
    serve_parser.add_argument("--db", default="")
    serve_parser.set_defaults(handler=_run_serve)

    db_parser = subparsers.add_parser("db", help="Inspect local SQLite 3 database health and hash chain.")
    db_subparsers = db_parser.add_subparsers(dest="db_command", required=True)
    db_status_parser = db_subparsers.add_parser("status", help="Show SQLite schema, counts, and chain validity.")
    db_status_parser.add_argument("--db", default="")
    db_status_parser.add_argument("--json", action="store_true")
    db_status_parser.set_defaults(handler=_run_db_status)

    db_backup_parser = db_subparsers.add_parser("backup", help="Create a WAL-consistent SQLite backup snapshot.")
    db_backup_parser.add_argument("destination", help="Destination backup .db file path.")
    db_backup_parser.add_argument("--db", default="")
    db_backup_parser.add_argument("--json", action="store_true")
    db_backup_parser.set_defaults(handler=_run_db_backup)

    db_restore_parser = db_subparsers.add_parser("restore", help="Verify hash chain and restore a SQLite backup.")
    db_restore_parser.add_argument("source", help="Source backup .db file path to restore.")
    db_restore_parser.add_argument("--db", default="")
    db_restore_parser.add_argument("--json", action="store_true")
    db_restore_parser.set_defaults(handler=_run_db_restore)

    packs_parser = subparsers.add_parser("ref-packs", help="Audit SQLite-persisted statutory reference packs.")
    packs_subparsers = packs_parser.add_subparsers(dest="packs_command", required=True)
    packs_audit_parser = packs_subparsers.add_parser("audit", help="Audit reference pack freshness for a date.")
    packs_audit_parser.add_argument("--date", default="")
    packs_audit_parser.add_argument("--db", default="")
    packs_audit_parser.add_argument("--json", action="store_true")
    packs_audit_parser.set_defaults(handler=_run_ref_packs_audit)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point returning POSIX exit code."""
    parser = build_argument_parser()
    parsed_args = parser.parse_args(argv)
    return int(parsed_args.handler(parsed_args))


if __name__ == "__main__":
    raise SystemExit(main())
