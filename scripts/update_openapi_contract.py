#!/usr/bin/env python3
# ---
# title: scripts.update_openapi_contract
# description: 'FastAPI 라이브 OpenAPI 3.1 스키마로 contracts/openapi/basisbook-v1.openapi.json을 결정론적으로 갱신·검증하는 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] OpenAPI 3.1 계약 스냅샷을 수동 편집하면 키 순서·환경별 서버 주소·스키마 불일치가 생기므로,
#   FastAPI 앱이 실제로 생성하는 OpenAPI 3.1 JSON에서 결정론적으로 갱신하고 드리프트를 차단해야 한다.
# [동작] 입력: basisbook.api.app.create_app().openapi() 또는 --live JSON ->
#   처리: 실행 환경 종속 키(servers)를 제거하고 키 정렬·2칸 들여쓰기 JSON으로 직렬화 ->
#   출력: contracts/openapi/basisbook-v1.openapi.json 덮어쓰기 또는 --check 시 일치 여부 판정(0/1).
# [확인] scripts/test_openapi_contracts.py 및 make update-openapi-contract / make check-openapi-compat.
# [한계] 라이브 FastAPI 스키마 추출은 FastAPI/Pydantic이 설치된 파이썬 환경(.venv 또는 CI)이 필요하다.

"""Deterministic OpenAPI 3.1 contract snapshot generator and verifier for basisbook."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONTRACT_PATH = REPOSITORY_ROOT / "contracts" / "openapi" / "basisbook-v1.openapi.json"
ENVIRONMENT_KEYS: tuple[str, ...] = ("servers",)


def render_openapi_contract(live_schema: dict[str, Any]) -> str:
    """Serialize an OpenAPI 3.1 mapping deterministically without environment-specific keys."""
    filtered_document = {
        key: value for key, value in live_schema.items() if key not in ENVIRONMENT_KEYS
    }
    return json.dumps(filtered_document, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def extract_live_fastapi_schema(repository_root: Path = REPOSITORY_ROOT) -> dict[str, Any]:
    """Load FastAPI application in-memory with a temporary SQLite store and return its OpenAPI schema."""
    source_dir = str(repository_root / "src")
    if source_dir not in sys.path:
        sys.path.insert(0, source_dir)
    from basisbook.api.app import create_app

    with tempfile.TemporaryDirectory(prefix="basisbook-openapi-") as temp_dir:
        temp_db_path = Path(temp_dir) / "openapi_snapshot.db"
        application = create_app(db_path=temp_db_path)
        return dict(application.openapi())


def _atomic_write_text(target_path: Path, content: str) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    file_descriptor, temp_name = tempfile.mkstemp(prefix=f".{target_path.name}.", dir=str(target_path.parent))
    try:
        with os.fdopen(file_descriptor, "w", encoding="utf-8") as handle:
            handle.write(content)
        os.chmod(temp_name, 0o644)
        os.replace(temp_name, target_path)
    except Exception:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
        raise


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Update or verify basisbook OpenAPI 3.1 contract snapshot.")
    parser.add_argument("--live", type=Path, default=None, help="Optional pre-exported live OpenAPI JSON path")
    parser.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT_PATH)
    parser.add_argument("--check", action="store_true", help="Exit 1 when contract differs from live schema")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    parsed_args = parse_args(argv)
    if parsed_args.live is not None:
        if not parsed_args.live.is_file():
            sys.stderr.write(f"[FAIL] live OpenAPI file not found: {parsed_args.live}\n")
            return 2
        live_schema = json.loads(parsed_args.live.read_text(encoding="utf-8"))
    else:
        try:
            live_schema = extract_live_fastapi_schema()
        except ModuleNotFoundError as missing_error:
            sys.stderr.write(
                f"[FAIL] cannot import FastAPI runtime ({missing_error}); run with .venv/bin/python3 or --live\n"
            )
            return 2

    rendered_contract = render_openapi_contract(live_schema)
    contract_path = parsed_args.contract
    current_contract = contract_path.read_text(encoding="utf-8") if contract_path.is_file() else ""

    if parsed_args.check:
        if rendered_contract != current_contract:
            sys.stderr.write(
                f"[FAIL] OpenAPI contract drift detected: {contract_path}. Run make update-openapi-contract.\n"
            )
            return 1
        path_count = len(live_schema.get("paths", {}))
        print(f"[PASS] update_openapi_contract --check: paths={path_count}, drift=0")
        return 0

    _atomic_write_text(contract_path, rendered_contract)
    status_word = "updated" if rendered_contract != current_contract else "unchanged"
    print(f"[PASS] update_openapi_contract: {contract_path} ({status_word}, paths={len(live_schema.get('paths', {}))})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
