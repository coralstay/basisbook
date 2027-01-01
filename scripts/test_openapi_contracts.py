#!/usr/bin/env python3
# ---
# title: scripts.test_openapi_contracts
# description: 'OpenAPI 3.1 계약 갱신기(update_openapi_contract) 및 공변·반공변 하위 호환성 Diff 게이트(check_openapi_compat) 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] OpenAPI 3.1 계약 스냅샷과 파괴적 변경 Diff 게이트가 경로 삭제·필수 입력 추가·응답 필드 삭제·
#   null 허용 전환·허용 목록 예외를 정확히 판정하는지 회귀 테스트로 보증해야 한다.
# [동작] 입력: 합성 OpenAPI 3.1 base/head 문서 및 실제 저장소 계약 파일 ->
#   처리: render_openapi_contract, compare_openapi_specs, CLI --check 실행 -> 출력: PASS/FAIL 및 규칙 코드 단언.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_openapi_contracts.py -v.
# [한계] 실제 FastAPI 스키마 일치 여부는 make check-openapi-compat(.venv)에서 실행한다.

"""Unit tests for OpenAPI 3.1 contract snapshot updater and backward-compatibility gate."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
REPOSITORY_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from check_openapi_compat import compare_openapi_specs  # noqa: E402
from update_openapi_contract import main as update_contract_main  # noqa: E402
from update_openapi_contract import render_openapi_contract  # noqa: E402


def _sample_openapi_document() -> dict[str, Any]:
    return {
        "openapi": "3.1.0",
        "info": {"title": "basisbook", "version": "0.1.0"},
        "servers": [{"url": "http://127.0.0.1:8000"}],
        "paths": {
            "/api/v1/estimates/compute": {
                "post": {
                    "parameters": [
                        {
                            "name": "mode",
                            "in": "query",
                            "required": False,
                            "schema": {"type": "string", "enum": ["fast", "strict"]},
                        }
                    ],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/EstimateRequest"}
                            }
                        },
                    },
                    "responses": {
                        "200": {
                            "description": "OK",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/EstimateResponse"}
                                }
                            },
                        }
                    },
                }
            }
        },
        "components": {
            "schemas": {
                "EstimateRequest": {
                    "type": "object",
                    "required": ["amount"],
                    "properties": {
                        "amount": {"type": "integer"},
                        "label": {"type": ["string", "null"]},
                    },
                },
                "EstimateResponse": {
                    "type": "object",
                    "required": ["total_krw"],
                    "properties": {
                        "total_krw": {"type": "string"},
                        "status": {"type": "string", "enum": ["PASS", "WARN"]},
                    },
                },
            }
        },
    }


class TestOpenApiContracts(unittest.TestCase):
    """Verify deterministic OpenAPI rendering and contravariant/covariant compatibility checks."""

    def test_render_strips_environment_servers_and_cli_check_detects_drift(self) -> None:
        raw_doc = _sample_openapi_document()
        rendered = render_openapi_contract(raw_doc)
        parsed = json.loads(rendered)
        self.assertNotIn("servers", parsed)
        self.assertEqual(parsed["openapi"], "3.1.0")

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            live_file = temp_root / "live.json"
            contract_file = temp_root / "contract.json"
            live_file.write_text(json.dumps(raw_doc), encoding="utf-8")

            self.assertEqual(
                update_contract_main(["--live", str(live_file), "--contract", str(contract_file)]),
                0,
            )
            self.assertEqual(
                update_contract_main(["--live", str(live_file), "--contract", str(contract_file), "--check"]),
                0,
            )
            contract_file.write_text("{}\n", encoding="utf-8")
            self.assertEqual(
                update_contract_main(["--live", str(live_file), "--contract", str(contract_file), "--check"]),
                1,
            )

    def test_compatible_additive_changes_pass(self) -> None:
        base_doc = _sample_openapi_document()
        head_doc = copy.deepcopy(base_doc)
        head_doc["components"]["schemas"]["EstimateRequest"]["properties"]["amount"] = {"type": "number"}
        head_doc["components"]["schemas"]["EstimateRequest"]["properties"]["optional_note"] = {"type": "string"}
        head_doc["components"]["schemas"]["EstimateResponse"]["properties"]["extra_hash"] = {"type": "string"}
        head_doc["paths"]["/api/v1/health"] = {"get": {"responses": {"200": {"description": "OK"}}}}

        report = compare_openapi_specs(base_doc, head_doc)
        self.assertEqual(report["verdict"], "PASS")
        self.assertEqual(report["summary"]["breaking_changes"], 0)

    def test_breaking_changes_detected_and_allowlist_honored(self) -> None:
        base_doc = _sample_openapi_document()
        head_doc = copy.deepcopy(base_doc)
        head_doc["components"]["schemas"]["EstimateRequest"]["required"].append("new_required")
        head_doc["components"]["schemas"]["EstimateRequest"]["properties"]["new_required"] = {"type": "string"}
        head_doc["components"]["schemas"]["EstimateResponse"]["properties"]["total_krw"] = {
            "type": ["string", "null"]
        }
        head_doc["components"]["schemas"]["EstimateResponse"]["properties"]["status"]["enum"].append("UNKNOWN")

        report = compare_openapi_specs(base_doc, head_doc)
        self.assertEqual(report["verdict"], "FAIL")
        detected_rules = {item["rule"] for item in report["breaking_changes"]}
        self.assertIn("REQUEST_REQUIRED_FIELD_ADDED", detected_rules)
        self.assertIn("RESPONSE_NULLABLE_ADDED", detected_rules)
        self.assertIn("RESPONSE_ENUM_WIDENED", detected_rules)

        allowlist = [
            {
                "rule": item["rule"],
                "location": item["location"],
                "reason": "Reviewed in test allowlist",
            }
            for item in report["breaking_changes"]
        ]
        allowlisted_report = compare_openapi_specs(base_doc, head_doc, allowlist_entries=allowlist)
        self.assertEqual(allowlisted_report["verdict"], "PASS")
        self.assertEqual(allowlisted_report["summary"]["allowlisted_changes"], len(allowlist))

    def test_committed_basisbook_openapi_contract_is_valid_json_with_paths(self) -> None:
        contract_path = REPOSITORY_ROOT / "contracts" / "openapi" / "basisbook-v1.openapi.json"
        if not contract_path.is_file():
            self.skipTest("OpenAPI contract snapshot not generated yet")
        document = json.loads(contract_path.read_text(encoding="utf-8"))
        self.assertTrue(str(document.get("openapi", "")).startswith("3.1"))
        self.assertGreaterEqual(len(document.get("paths", {})), 50)
        self_diff = compare_openapi_specs(document, document)
        self.assertEqual(self_diff["verdict"], "PASS")


if __name__ == "__main__":
    unittest.main()
