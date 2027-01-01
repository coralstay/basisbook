#!/usr/bin/env python3
# ---
# title: scripts.test_verify_formal_specs
# description: 'Alloy 6 · TLA+ TLC · Z3 SMT 통합 정형검증 실행기(verify_formal_specs.py) 반증·영수증 파싱·제약 수량 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-02'
# ---
# [왜] 정형명세 실행기가 Alloy 반례 발견이나 Witness 미충족을 잘못 PASS로 판정하거나
#   Z3 6개 핵심 보존 제약이 누락되는 회귀를 단위 테스트로 차단한다.
# [동작] 입력: 합성 Alloy receipt.json(정상·반례·미충족) 및 실제 Z3 SMT 제약 원문 ->
#   처리: _evaluate_alloy_receipt 평가 및 Z3 check-sat 6건 검증, docs/reports/raw/formal-verification.json 스키마 확인 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] python3 -B -m unittest scripts/test_verify_formal_specs.py -v.
# [한계] 실제 Alloy·TLC 자바 바이너리 실행은 make verify-formal-specs에서 수행한다.

"""Unit tests for the unified Alloy 6, TLA+ TLC, and Z3 formal specification verifier."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from verify_formal_specs import (  # noqa: E402
    ALLOY_SPEC_PATH,
    EVIDENCE_OUT_PATH,
    TLA_CFG_PATH,
    TLA_MODELS,
    TLA_SPEC_PATH,
    Z3_SMT_CONSTRAINTS,
    _evaluate_alloy_receipt,
)


class TestVerifyFormalSpecs(unittest.TestCase):
    """Verify Alloy receipt evaluation, Z3 constraint integrity, and committed formal evidence."""

    def test_formal_specification_source_files_and_evidence_exist(self) -> None:
        self.assertTrue(ALLOY_SPEC_PATH.is_file())
        self.assertTrue(TLA_SPEC_PATH.is_file())
        self.assertTrue(TLA_CFG_PATH.is_file())
        self.assertEqual(len(TLA_MODELS), 3)
        for _model_name, spec_path, cfg_path in TLA_MODELS:
            self.assertTrue(spec_path.is_file(), f"Missing TLA+ spec: {spec_path}")
            self.assertTrue(cfg_path.is_file(), f"Missing TLA+ cfg: {cfg_path}")
        self.assertTrue(EVIDENCE_OUT_PATH.is_file())
        evidence = json.loads(EVIDENCE_OUT_PATH.read_text(encoding="utf-8"))
        self.assertEqual(evidence.get("verdict"), "PASS")
        self.assertEqual(evidence["engines"]["tla_tlc"]["models_verified"], 3)
        self.assertGreaterEqual(evidence["engines"]["tla_tlc"]["distinct_states"], 30_000)
        self.assertEqual(evidence["engines"]["z3"]["properties_checked"], 6)

    def test_z3_smt_constraints_declare_six_check_sat_obligations(self) -> None:
        self.assertEqual(Z3_SMT_CONSTRAINTS.count("(check-sat)"), 6)
        self.assertIn("(set-logic QF_NRA)", Z3_SMT_CONSTRAINTS)

    def test_alloy_receipt_passes_only_with_zero_counterexamples_and_witness(self) -> None:
        clean_receipt = {
            "commands": {
                "NoViolation": {"type": "check", "solution": []},
                "ValidScenario": {"type": "run", "solution": [{"instances": 1}]},
            }
        }
        pass_result = _evaluate_alloy_receipt(clean_receipt, ALLOY_SPEC_PATH)
        self.assertTrue(pass_result["passed"])
        self.assertEqual(pass_result["checks_passed"], 1)
        self.assertEqual(pass_result["runs_satisfied"], 1)

        counterexample_receipt = {
            "commands": {
                "BrokenInvariant": {"type": "check", "solution": [{"counterexample": True}]},
                "ValidScenario": {"type": "run", "solution": [{"instances": 1}]},
            }
        }
        fail_result = _evaluate_alloy_receipt(counterexample_receipt, ALLOY_SPEC_PATH)
        self.assertFalse(fail_result["passed"])
        self.assertEqual(fail_result["checks_failed"], ["BrokenInvariant"])

        empty_witness_receipt = {
            "commands": {
                "NoViolation": {"type": "check", "solution": []},
                "UnsatWitness": {"type": "run", "solution": []},
            }
        }
        unsat_result = _evaluate_alloy_receipt(empty_witness_receipt, ALLOY_SPEC_PATH)
        self.assertFalse(unsat_result["passed"])
        self.assertEqual(unsat_result["runs_unsatisfied"], ["UnsatWitness"])


if __name__ == "__main__":
    unittest.main()
