#!/usr/bin/env python3
# ---
# title: scripts.test_measure_coverage
# description: '결정론적 커버리지 정규화(measure_coverage.normalize_coverage_payload) 및 커밋된 coverage.json 정합성 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] coverage.py JSON 정규화기가 타임스탬프·절대 경로를 제거하면서 줄·분기 통계를 정확히 보존하는지 검증해야 한다.
# [동작] 입력: 타임스탬프와 로컬 절대 경로가 포함된 모의 coverage JSON ->
#   처리: normalize_coverage_payload 실행 -> 출력: 결정론적 정규화 JSON과 임계치 수치 단언.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_measure_coverage.py -v.
# [한계] 실제 coverage.py 계측 실행은 make measure-test-coverage(.venv/CI)에서 수행한다.

"""Unit tests for deterministic Python coverage JSON normalization."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
REPOSITORY_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from measure_coverage import normalize_coverage_payload  # noqa: E402


class TestMeasureCoverage(unittest.TestCase):
    """Verify deterministic stripping of volatile metadata from coverage.py JSON reports."""

    def test_normalize_strips_timestamps_and_absolute_paths_deterministically(self) -> None:
        raw_sample = {
            "meta": {"timestamp": "2027-01-01T12:00:00", "version": "7.18.1"},
            "totals": {
                "num_statements": 100,
                "covered_lines": 90,
                "missing_lines": 10,
                "num_branches": 20,
                "covered_branches": 16,
                "num_partial_branches": 2,
                "missing_branches": 4,
            },
            "files": {
                "/Users/example/githubs/basisbook/src/basisbook/cli.py": {
                    "summary": {
                        "num_statements": 100,
                        "covered_lines": 90,
                        "num_branches": 20,
                        "covered_branches": 16,
                        "percent_covered": 88.3333,
                    }
                }
            },
        }
        normalized = normalize_coverage_payload(raw_sample)
        self.assertNotIn("timestamp", normalized["meta"])
        self.assertIn("src/basisbook/cli.py", normalized["files"])
        self.assertEqual(normalized["totals"]["line_percent"], 90.0)
        self.assertEqual(normalized["totals"]["branch_percent"], 80.0)
        self.assertEqual(normalized["totals"]["percent_covered"], 88.33)

    def test_committed_coverage_snapshot_meets_80_percent_gate(self) -> None:
        cov_path = REPOSITORY_ROOT / "docs" / "reports" / "raw" / "coverage.json"
        if not cov_path.is_file():
            self.skipTest("docs/reports/raw/coverage.json not generated yet")
        payload = json.loads(cov_path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(float(payload["totals"]["percent_covered"]), 80.0)


if __name__ == "__main__":
    unittest.main()
