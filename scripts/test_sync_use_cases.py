#!/usr/bin/env python3
# ---
# title: scripts.test_sync_use_cases
# description: '코드-유즈케이스 양방향 커버리지·정규화 AST 지문 드리프트·상태 모순·삼각 문서 동기화 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 코드 변경 시 유즈케이스 명세가 뒤처지거나 유즈케이스 없는 신규 모듈·API가 유입되는 드리프트를
#   scripts/sync_use_cases.py가 반증 가능한 방식으로 차단하는지 단위 테스트로 검증한다.
# [동작] 입력: 임시 모의 저장소(주석 변경·로직 변경·미매핑 모듈·미매핑 라우트·상태 모순) 및 실저장소 ->
#   처리: build_code_sync_lock, compare_code_sync_lock, sync_or_check_use_cases 실행 ->
#   출력: PASS/FAIL 및 정확한 위반 코드 단언.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_sync_use_cases.py -v.
# [한계] 파이썬 AST 기반 구조·시그니처 변경을 검증하며 자연어 서술 품질은 코드 리뷰에서 확인한다.

"""Unit tests for bidirectional code-to-use-case synchronization and AST drift detection."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from sync_use_cases import (  # noqa: E402
    build_code_sync_lock,
    compare_code_sync_lock,
    extract_symbol_fingerprint,
    sync_or_check_use_cases,
)


def _write_sample_repo(base_dir: Path, *, function_body: str = "return amount + 1") -> None:
    (base_dir / "src" / "basisbook" / "domain" / "sample_engine").mkdir(parents=True, exist_ok=True)
    (base_dir / "src" / "basisbook" / "api").mkdir(parents=True, exist_ok=True)
    (base_dir / "docs" / "use-cases").mkdir(parents=True, exist_ok=True)
    (base_dir / "tests" / "unit").mkdir(parents=True, exist_ok=True)

    (base_dir / "src" / "basisbook" / "domain" / "sample_engine" / "core.py").write_text(
        f'def calculate_sample(amount: int) -> int:\n    """Original docstring."""\n    {function_body}\n',
        encoding="utf-8",
    )
    (base_dir / "src" / "basisbook" / "api" / "app.py").write_text(
        '@app.get("/health")\ndef get_health():\n    return {"ok": True}\n\n'
        '@app.post("/api/v1/sample")\ndef post_sample(amount: int) -> int:\n    return amount\n',
        encoding="utf-8",
    )
    (base_dir / "tests" / "unit" / "test_sample.py").write_text("assert True\n", encoding="utf-8")
    catalog = {
        "schema_version": 1,
        "categories": [{"id": "sample", "label": "샘플"}],
        "use_cases": [
            {
                "id": "UC-01",
                "order": 1,
                "category": "sample",
                "category_label": "샘플",
                "status": "구현·검증 완료",
                "implementation_state": "IMPLEMENTED",
                "primary_module": "src/basisbook/domain/sample_engine",
                "target_module": "src/basisbook/domain/sample_engine",
                "api_routes": ["POST /api/v1/sample"],
                "target_api_routes": [],
                "actor": "담당자",
                "title": "샘플 계산",
                "test_path": "tests/unit/test_sample.py",
                "logic_flow": [
                    {
                        "step": 1,
                        "label": "계산",
                        "plain_explanation": "샘플 계산",
                        "code_path": "src/basisbook/domain/sample_engine/core.py",
                        "symbol_name": "calculate_sample",
                    }
                ],
            }
        ],
    }
    (base_dir / "docs" / "use-cases" / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (base_dir / "docs" / "use-cases" / "README.md").write_text(
        '<!-- use-case-sync:start id="readme.table" -->\nplaceholder\n<!-- use-case-sync:end -->\n',
        encoding="utf-8",
    )
    (base_dir / "docs" / "use-cases" / "00-complete-user-use-case-specification.md").write_text(
        '<!-- use-case-sync:start id="spec.code-map" -->\nplaceholder\n<!-- use-case-sync:end -->\n',
        encoding="utf-8",
    )


class TestSyncUseCases(unittest.TestCase):
    """Verify forward/reverse coverage, AST drift detection, and real repo sync parity."""

    def test_docstring_and_whitespace_edits_do_not_trigger_false_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            repo_root = Path(tmp_dir)
            _write_sample_repo(repo_root)
            sync_result = sync_or_check_use_cases(repo_root, write=True)
            self.assertEqual(sync_result["verdict"], "PASS")

            core_file = repo_root / "src" / "basisbook" / "domain" / "sample_engine" / "core.py"
            core_file.write_text(
                '\n\n# comment only change\ndef calculate_sample(amount: int) -> int:\n'
                '    """Updated docstring only."""\n    return amount + 1\n',
                encoding="utf-8",
            )
            check_result = sync_or_check_use_cases(repo_root, write=False)
            self.assertEqual(check_result["verdict"], "PASS", check_result["findings"])

    def test_behavior_change_triggers_code_behavior_drift_with_affected_uc(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            repo_root = Path(tmp_dir)
            _write_sample_repo(repo_root, function_body="return amount + 1")
            self.assertEqual(sync_or_check_use_cases(repo_root, write=True)["verdict"], "PASS")

            _write_sample_repo(repo_root, function_body="return amount + 2")
            check_result = sync_or_check_use_cases(repo_root, write=False)
            self.assertEqual(check_result["verdict"], "FAIL")
            codes = {finding["code"] for finding in check_result["findings"]}
            self.assertIn("CODE_BEHAVIOR_DRIFT", codes)
            self.assertTrue(any("UC-01" in finding["message"] for finding in check_result["findings"]))

    def test_unmapped_domain_module_and_api_route_and_planned_status_are_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            repo_root = Path(tmp_dir)
            _write_sample_repo(repo_root)
            (repo_root / "src" / "basisbook" / "domain" / "orphan_engine").mkdir(parents=True)
            (repo_root / "src" / "basisbook" / "api" / "app.py").write_text(
                '@app.post("/api/v1/sample")\ndef post_sample():\n    return 1\n'
                '@app.post("/api/v1/unmapped")\ndef post_unmapped():\n    return 2\n',
                encoding="utf-8",
            )
            catalog_path = repo_root / "docs" / "use-cases" / "catalog.json"
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            catalog["use_cases"].append({
                "id": "UC-02",
                "order": 2,
                "category": "sample",
                "category_label": "샘플",
                "status": "명세 확정",
                "implementation_state": "PLANNED",
                "primary_module": "src/basisbook/domain/sample_engine",
                "target_module": "src/basisbook/domain/orphan_engine",
                "api_routes": [],
                "target_api_routes": [],
                "actor": "담당자",
                "title": "이미 생성된 목표 모듈",
                "test_path": "tests/unit/test_sample.py",
                "logic_flow": [],
            })
            _, findings = build_code_sync_lock(repo_root, catalog)
            codes = {finding["code"] for finding in findings}
            self.assertIn("UNMAPPED_DOMAIN_MODULE", codes)
            self.assertIn("UNMAPPED_API_ROUTE", codes)
            self.assertIn("PLANNED_TARGET_ALREADY_EXISTS", codes)

    def test_real_repository_passes_strict_bidirectional_use_case_sync(self) -> None:
        fingerprint = extract_symbol_fingerprint(
            REPOSITORY_ROOT, "src/basisbook/domain/estimation/engine.py", "compute_preliminary_estimate"
        )
        self.assertIsNotNone(fingerprint)
        result = sync_or_check_use_cases(REPOSITORY_ROOT, write=False)
        self.assertEqual(result["verdict"], "PASS", result["findings"])
        self.assertEqual(result["summary"]["use_case_count"], 28)
        self.assertGreaterEqual(result["summary"]["tracked_route_count"], 6)
        self.assertEqual(compare_code_sync_lock({"symbols": {}, "api_routes": {}}, {"symbols": {}, "api_routes": {}}), [])


if __name__ == "__main__":
    unittest.main()
