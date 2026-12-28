#!/usr/bin/env python3
# ---
# title: scripts.test_tech_stack_docs
# description: '기술 스택 정본(catalog.json) 스키마·경로 탈출 차단·pyproject 역방향 커버리지 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] pyproject.toml에 새 라이브러리가 추가되거나 catalog.json에 깨진/탈출 경로가 들어왔을 때
#   생성기와 검증기가 정확히 차단하는지 자동 검증한다.
# [동작] 입력: 합성 catalog 변이 및 실저장소 docs/tech-stack/catalog.json ->
#   처리: validate_catalog, render_tech_stack_documents 및 CLI --check 실행 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_tech_stack_docs.py -v.
# [한계] 오프라인 정합성과 매니페스트 커버리지 계약만 검증한다.

"""Unit tests for the basisbook tech stack catalog generator and verifier."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from generate_tech_stack_docs import (  # noqa: E402
    DEFAULT_CATALOG_PATH,
    extract_pyproject_packages,
    main,
    validate_catalog,
)


class TestTechStackDocs(unittest.TestCase):
    """Verify catalog schema, path safety, and pyproject reverse coverage."""

    def test_real_catalog_passes_validation_and_cli_check(self) -> None:
        catalog = json.loads(DEFAULT_CATALOG_PATH.read_text(encoding="utf-8"))
        self.assertEqual(validate_catalog(REPOSITORY_ROOT, catalog), [])
        self.assertEqual(main(["--check"]), 0)

    def test_blocks_path_traversal_and_uncovered_pyproject_package(self) -> None:
        catalog = json.loads(DEFAULT_CATALOG_PATH.read_text(encoding="utf-8"))
        mutated_traversal = copy.deepcopy(catalog)
        mutated_traversal["technologies"][0]["used_in"][0]["path"] = "../../etc/passwd"
        traversal_errors = validate_catalog(REPOSITORY_ROOT, mutated_traversal)
        self.assertTrue(any("Path traversal blocked" in error for error in traversal_errors))

        mutated_missing_package = copy.deepcopy(catalog)
        for tech_entry in mutated_missing_package["technologies"]:
            if "langgraph" in tech_entry.get("manifest_packages", []):
                tech_entry["manifest_packages"] = [
                    name for name in tech_entry["manifest_packages"] if name != "langgraph"
                ]
        coverage_errors = validate_catalog(REPOSITORY_ROOT, mutated_missing_package)
        self.assertTrue(any("Uncovered packages" in error and "langgraph" in error for error in coverage_errors))

    def test_extract_pyproject_packages_reads_runtime_and_dev_groups(self) -> None:
        declared_packages = extract_pyproject_packages(REPOSITORY_ROOT / "pyproject.toml")
        self.assertIn("langgraph", declared_packages)
        self.assertIn("temporalio", declared_packages)
        self.assertIn("deepeval", declared_packages)


if __name__ == "__main__":
    unittest.main()
