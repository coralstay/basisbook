#!/usr/bin/env python3
# ---
# title: scripts.test_capture_evidence
# description: '원시 실측 캡처 스크립트(scripts/capture_evidence.py)의 경로 살균·JUnit XML 생성·실험 로그 캡처 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 원시 테스트 캡처 단계에서 로컬 홈 경로가 누출되거나 JUnit XML·실험 로그 구조가 깨지는 것을 사전에 차단한다.
# [동작] 입력: sanitize_output_text, run_unittest_suite_to_junit, capture_experiment_logs ->
#   처리: 경로 살균, JUnit XML 속성 정합성, 5종 반증 실험 PASS 캡처 검증 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_capture_evidence.py -v.
# [한계] 외부 바이너리(gitleaks, source-header) 실행 자체는 make capture-evidence-snapshots 통합 실행에서 검증한다.

"""Unit tests for scripts/capture_evidence.py."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from capture_evidence import (  # noqa: E402
    EXPERIMENT_TEST_TARGETS,
    capture_experiment_logs,
    run_unittest_suite_to_junit,
    sanitize_output_text,
)


class TestCaptureEvidence(unittest.TestCase):
    """Verify output sanitization, JUnit XML generation, and experiment log capture."""

    def test_sanitize_output_text_removes_home_paths(self) -> None:
        raw_log = "File /Users/alice/githubs/basisbook/tests/a.py and /home/runner/work/basisbook"
        sanitized = sanitize_output_text(raw_log)
        self.assertNotIn("/Users/alice", sanitized)
        self.assertNotIn("/home/runner", sanitized)
        self.assertIn("~/githubs/basisbook/tests/a.py", sanitized)

    def test_domain_junit_and_experiments_capture_pass(self) -> None:
        suite_xml, summary = run_unittest_suite_to_junit(REPOSITORY_ROOT / "tests" / "unit", "basisbook.domain")
        self.assertEqual(suite_xml.tag, "testsuite")
        self.assertGreaterEqual(summary["tests"], 7)
        self.assertEqual(summary["failures"], 0)
        self.assertEqual(summary["errors"], 0)

        experiment_logs = capture_experiment_logs()
        self.assertEqual(len(experiment_logs), len(EXPERIMENT_TEST_TARGETS))
        self.assertGreaterEqual(len(experiment_logs), 11)
        for experiment_id, record in experiment_logs.items():
            self.assertEqual(record["status"], "PASS", f"Experiment {experiment_id} failed: {record}")
            self.assertTrue(record["output"])


if __name__ == "__main__":
    unittest.main()
