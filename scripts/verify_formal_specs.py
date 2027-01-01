#!/usr/bin/env python3
# ---
# title: scripts.verify_formal_specs
# description: 'Alloy 6(관계·규제 불변식), TLA+ TLC(승인·정산·API 멱등성·VPC JWT 키회전 3대 상태 머신), Z3 SMT(회계·로스 산술 보존) 통합 정형검증 실행기'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-02'
# ---
# [왜] 15대 액터와 상품 8군 × 연계 장소 8군 × 4대 직교 속성의 조합 폭발과 승인·정산 우회 결함을
#   Alloy, TLA+ TLC, Z3 세 정형 엔진으로 기계 반증하고 그 실측 결과를 단일 JSON 증거로 봉인한다.
# [동작] 입력: --write-evidence [--json] ->
#   처리: alloy exec(receipt.json 반례 0건 + witness 충족 확인) -> tlc(불변식 위반·데드락 0건 확인) ->
#   z3(SMT-LIB2 산술·K-IFRS 1115 보존식 UNSAT 확인) ->
#   출력: 통합 검증 JSON/텍스트 보고서 및 종료 코드(0 PASS, 1 FAIL).
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/verify_formal_specs.py --write-evidence.
# [한계] Alloy·TLC·Z3 바이너리가 없는 환경(예: 기본 CI 러너)에서는 --allow-missing-tools가 없으면 실패한다.

"""Unified formal verification runner for Alloy 6, TLA+ TLC, and Z3 SMT specifications."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
ALLOY_SPEC_PATH = REPOSITORY_ROOT / "formal" / "alloy" / "CommerceAndVenueModel.als"
TLA_SPEC_PATH = REPOSITORY_ROOT / "formal" / "tla" / "CommerceApprovalAndSettlement.tla"
TLA_CFG_PATH = REPOSITORY_ROOT / "formal" / "tla" / "CommerceApprovalAndSettlement.cfg"
TLA_MODELS: tuple[tuple[str, Path, Path], ...] = (
    (
        "CommerceApprovalAndSettlement",
        TLA_SPEC_PATH,
        TLA_CFG_PATH,
    ),
    (
        "ApiIdempotencyAndLedger",
        REPOSITORY_ROOT / "formal" / "tla" / "ApiIdempotencyAndLedger.tla",
        REPOSITORY_ROOT / "formal" / "tla" / "ApiIdempotencyAndLedger.cfg",
    ),
    (
        "VpcJwtKeyRotationAndRevocation",
        REPOSITORY_ROOT / "formal" / "tla" / "VpcJwtKeyRotationAndRevocation.tla",
        REPOSITORY_ROOT / "formal" / "tla" / "VpcJwtKeyRotationAndRevocation.cfg",
    ),
)
EVIDENCE_OUT_PATH = REPOSITORY_ROOT / "docs" / "reports" / "raw" / "formal-verification.json"

Z3_SMT_CONSTRAINTS = """
; K-IFRS 1115 Agent vs Principal Conservation & Landed Cost Monotonicity
(set-logic QF_NRA)

; Property 1: Agent Commission Conservation
; Given gross > 0, 0 <= rate <= 1, commission = gross * rate, partner_payout = gross - commission
; Assert negation of (0 <= commission <= gross AND partner_payout >= 0 AND commission + partner_payout = gross)
(push)
(declare-const gross Real)
(declare-const rate Real)
(declare-const commission Real)
(declare-const payout Real)
(assert (> gross 0.0))
(assert (>= rate 0.0))
(assert (<= rate 1.0))
(assert (= commission (* gross rate)))
(assert (= payout (- gross commission)))
(assert (not (and (>= commission 0.0) (<= commission gross) (>= payout 0.0) (= (+ commission payout) gross))))
(check-sat)
(pop)

; Property 2: Wastage-Adjusted Landed Cost Monotonicity
; Given base_cost > 0, packaging >= 0, wastage_factor > 0 (rate > 0), landed = (base_cost + packaging) * (1 + wastage_factor)
; Assert negation of (landed > base_cost)
(push)
(declare-const base_cost Real)
(declare-const packaging Real)
(declare-const wastage_rate Real)
(declare-const landed Real)
(assert (> base_cost 0.0))
(assert (>= packaging 0.0))
(assert (> wastage_rate 0.0))
(assert (= landed (* (+ base_cost packaging) (+ 1.0 wastage_rate))))
(assert (not (> landed base_cost)))
(check-sat)
(pop)

; Property 3: VAT Exclusive/Inclusive Exact Round-Trip Identity (rate = 0.1)
; Assert negation of (price_excl * 1.1 / 1.1 = price_excl)
(push)
(declare-const price_excl Real)
(declare-const price_incl Real)
(assert (> price_excl 0.0))
(assert (= price_incl (* price_excl 1.1)))
(assert (not (= (/ price_incl 1.1) price_excl)))
(check-sat)
(pop)

; Property 4: Refinancing Triple Constraint Safety (UC-50)
; binding_loan = min(ltv_max, dscr_max, debt_yield_max) must never exceed any limit and stays positive
(push)
(declare-const ltv_max Real)
(declare-const dscr_max Real)
(declare-const dy_max Real)
(declare-const binding Real)
(assert (> ltv_max 0.0))
(assert (> dscr_max 0.0))
(assert (> dy_max 0.0))
(assert (= binding (ite (<= ltv_max dscr_max) (ite (<= ltv_max dy_max) ltv_max dy_max) (ite (<= dscr_max dy_max) dscr_max dy_max))))
(assert (not (and (> binding 0.0) (<= binding ltv_max) (<= binding dscr_max) (<= binding dy_max))))
(check-sat)
(pop)

; Property 5: Acquisition Tax 85% Minimum Tax Gate (UC-51)
; When base_tax > 2,000,000 KRW and reduction <= 0.85 * base_tax, net_tax >= 0.15 * base_tax > 0
(push)
(declare-const base_tax Real)
(declare-const reduction Real)
(declare-const net_tax Real)
(assert (> base_tax 2000000.0))
(assert (>= reduction 0.0))
(assert (<= reduction (* 0.85 base_tax)))
(assert (= net_tax (- base_tax reduction)))
(assert (not (and (>= net_tax (* 0.15 base_tax)) (> net_tax 0.0))))
(check-sat)
(pop)

; Property 6: Tourism Fund Statutory Cap Split Conservation (UC-49)
; eligible = min(requested, cap), overflow = max(0, requested - cap) => eligible + overflow = requested
(push)
(declare-const requested Real)
(declare-const fund_cap Real)
(declare-const eligible Real)
(declare-const overflow Real)
(assert (> requested 0.0))
(assert (> fund_cap 0.0))
(assert (= eligible (ite (<= requested fund_cap) requested fund_cap)))
(assert (= overflow (ite (> requested fund_cap) (- requested fund_cap) 0.0)))
(assert (not (and (= (+ eligible overflow) requested) (<= eligible fund_cap) (>= overflow 0.0))))
(check-sat)
(pop)
""".strip()


def _resolve_binary(candidates: Sequence[str]) -> str | None:
    for candidate in candidates:
        found = shutil.which(candidate)
        if found:
            return found
        if Path(candidate).is_file() and os.access(candidate, os.X_OK):
            return candidate
    return None


def _evaluate_alloy_receipt(receipt: dict[str, Any], spec_path: Path) -> dict[str, Any]:
    commands = receipt.get("commands") or {}
    checks_passed = 0
    checks_failed: list[str] = []
    runs_satisfied = 0
    runs_unsatisfied: list[str] = []
    for cmd_name, cmd_data in commands.items():
        cmd_type = str(cmd_data.get("type", "")).lower()
        solutions = cmd_data.get("solution") or []
        if cmd_type == "check":
            if len(solutions) == 0:
                checks_passed += 1
            else:
                checks_failed.append(cmd_name)
        else:
            if len(solutions) >= 1:
                runs_satisfied += 1
            else:
                runs_unsatisfied.append(cmd_name)

    passed = checks_passed >= 1 and not checks_failed and runs_satisfied >= 1 and not runs_unsatisfied
    return {
        "tool": "alloy",
        "spec": str(spec_path.relative_to(REPOSITORY_ROOT)),
        "status": "PASS" if passed else "FAIL",
        "passed": passed,
        "checks_passed": checks_passed,
        "checks_failed": checks_failed,
        "runs_satisfied": runs_satisfied,
        "runs_unsatisfied": runs_unsatisfied,
    }


def verify_alloy_model(spec_path: Path) -> dict[str, Any]:
    """Run Alloy 6 exec on all check/run commands and verify 0 counterexamples + >=1 witness."""
    alloy_bin = _resolve_binary(("alloy", "/opt/homebrew/bin/alloy"))
    if not alloy_bin:
        return {"tool": "alloy", "status": "MISSING_TOOL", "passed": False, "details": "alloy binary not found"}

    with tempfile.TemporaryDirectory(prefix="basisbook-alloy-") as temp_dir:
        out_dir = Path(temp_dir) / "out"
        proc = subprocess.run(
            [alloy_bin, "exec", "-f", "-o", str(out_dir), str(spec_path)],
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )
        receipt_path = out_dir / "receipt.json"
        if proc.returncode != 0 or not receipt_path.is_file():
            return {
                "tool": "alloy",
                "status": "EXEC_FAILED",
                "passed": False,
                "returncode": proc.returncode,
                "stderr": (proc.stderr or proc.stdout).strip()[:1000],
            }
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        return _evaluate_alloy_receipt(receipt, spec_path)


def verify_tla_model(spec_path: Path, cfg_path: Path) -> dict[str, Any]:
    """Run TLA+ TLC model checker and verify 0 invariant violations and 0 deadlocks."""
    tlc_bin = _resolve_binary(("tlc", str(Path.home() / ".local" / "bin" / "tlc")))
    if not tlc_bin:
        return {"tool": "tlc", "status": "MISSING_TOOL", "passed": False, "details": "tlc binary not found"}

    with tempfile.TemporaryDirectory(prefix="basisbook-tlc-") as temp_dir:
        proc = subprocess.run(
            [
                tlc_bin,
                "-cleanup",
                "-metadir",
                temp_dir,
                "-workers",
                "auto",
                "-config",
                str(cfg_path),
                str(spec_path),
            ],
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )
        combined = f"{proc.stdout}\n{proc.stderr}"
        no_error = "Model checking completed. No error has been found." in combined
        states_match = re.search(r"(\d+)\s+states generated,\s+(\d+)\s+distinct states found", combined)
        generated_states = int(states_match.group(1)) if states_match else 0
        distinct_states = int(states_match.group(2)) if states_match else 0
        passed = proc.returncode == 0 and no_error and distinct_states > 0
        return {
            "tool": "tlc",
            "spec": str(spec_path.relative_to(REPOSITORY_ROOT)),
            "status": "PASS" if passed else "FAIL",
            "passed": passed,
            "returncode": proc.returncode,
            "generated_states": generated_states,
            "distinct_states": distinct_states,
            "error_excerpt": "" if passed else combined.strip()[-1000:],
        }


def _run_z3_via_python_api() -> dict[str, Any] | None:
    try:
        import z3  # type: ignore[import-not-found]
    except ImportError:
        return None
    blocks = [segment.strip() for segment in Z3_SMT_CONSTRAINTS.split("(push)") if "(check-sat)" in segment]
    verdicts: list[str] = []
    for block in blocks:
        snippet = "(set-logic QF_NRA)\n" + block.replace("(pop)", "").strip()
        solver = z3.Solver()
        solver.from_string(snippet)
        verdicts.append(str(solver.check()))
    passed = len(verdicts) == 6 and all(verdict == "unsat" for verdict in verdicts)
    return {
        "tool": "z3-python",
        "status": "PASS" if passed else "FAIL",
        "passed": passed,
        "properties_checked": len(verdicts),
        "verdicts": verdicts,
        "stderr": "",
    }


def verify_z3_invariants() -> dict[str, Any]:
    """Run Z3 SMT solver over K-IFRS 1115 and landed-cost arithmetic invariants (all MUST be unsat)."""
    z3_bin = _resolve_binary(("z3", "/opt/homebrew/bin/z3"))
    if not z3_bin:
        py_result = _run_z3_via_python_api()
        if py_result is not None:
            return py_result
        return {"tool": "z3", "status": "MISSING_TOOL", "passed": False, "details": "z3 binary or z3-solver not found"}

    with tempfile.TemporaryDirectory(prefix="basisbook-z3-") as temp_dir:
        smt_file = Path(temp_dir) / "commerce_invariants.smt2"
        smt_file.write_text(Z3_SMT_CONSTRAINTS + "\n", encoding="utf-8")
        proc = subprocess.run([z3_bin, "-smt2", str(smt_file)], capture_output=True, text=True, check=False, timeout=30)
        verdicts = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
        passed = proc.returncode == 0 and len(verdicts) == 6 and all(verdict == "unsat" for verdict in verdicts)
        return {
            "tool": "z3",
            "status": "PASS" if passed else "FAIL",
            "passed": passed,
            "properties_checked": len(verdicts),
            "verdicts": verdicts,
            "stderr": proc.stderr.strip(),
        }


def verify_all_tla_models() -> dict[str, Any]:
    """Run TLA+ TLC over all registered basisbook state-machine models and aggregate state counts."""
    model_results: list[dict[str, Any]] = []
    for model_name, spec_path, cfg_path in TLA_MODELS:
        result = verify_tla_model(spec_path, cfg_path)
        model_results.append({"name": model_name, **result})
    all_passed = bool(model_results) and all(item["passed"] for item in model_results)
    total_generated = sum(int(item.get("generated_states", 0)) for item in model_results)
    total_distinct = sum(int(item.get("distinct_states", 0)) for item in model_results)
    first_error = next((str(item.get("error_excerpt", "")) for item in model_results if not item["passed"]), "")
    return {
        "tool": "tlc",
        "spec": ", ".join(str(item.get("spec", "")) for item in model_results),
        "status": "PASS" if all_passed else "FAIL",
        "passed": all_passed,
        "models_verified": len(model_results),
        "generated_states": total_generated,
        "distinct_states": total_distinct,
        "models": model_results,
        "error_excerpt": first_error,
    }


def run_all_formal_checks() -> dict[str, Any]:
    """Execute Alloy, TLA+ TLC (all 3 models), and Z3 formal verification checks and aggregate verdict."""
    alloy_result = verify_alloy_model(ALLOY_SPEC_PATH)
    tla_result = verify_all_tla_models()
    z3_result = verify_z3_invariants()
    overall_passed = bool(alloy_result["passed"] and tla_result["passed"] and z3_result["passed"])
    return {
        "schema_version": 1,
        "tool": "basisbook-formal-verifier",
        "verdict": "PASS" if overall_passed else "FAIL",
        "engines": {
            "alloy": alloy_result,
            "tla_tlc": tla_result,
            "z3": z3_result,
        },
    }


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for Alloy, TLA+ TLC, and Z3 formal verification."""
    parser = argparse.ArgumentParser(description="Verify basisbook Alloy, TLA+ TLC, and Z3 formal specs.")
    parser.add_argument("--write-evidence", action="store_true", help="Write evidence JSON to docs/reports/raw/")
    parser.add_argument("--z3-only", action="store_true", help="Run only Z3 SMT invariant solver (for CI runners)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parsed_args = parser.parse_args(argv)

    if parsed_args.z3_only:
        z3_result = verify_z3_invariants()
        if parsed_args.json:
            print(json.dumps(z3_result, ensure_ascii=False, indent=2))
        else:
            print(
                f"[{z3_result['status']}] formal_verify_z3: "
                f"properties={z3_result.get('properties_checked', 0)} verdicts={z3_result.get('verdicts', [])}"
            )
        return 0 if z3_result["passed"] else 1

    report = run_all_formal_checks()
    if parsed_args.write_evidence and report["verdict"] == "PASS":
        EVIDENCE_OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        EVIDENCE_OUT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if parsed_args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        engines = report["engines"]
        print(
            f"[{report['verdict']}] formal_verify: "
            f"alloy={engines['alloy']['status']} (checks={engines['alloy'].get('checks_passed', 0)}, runs={engines['alloy'].get('runs_satisfied', 0)}), "
            f"tlc={engines['tla_tlc']['status']} (distinct_states={engines['tla_tlc'].get('distinct_states', 0)}), "
            f"z3={engines['z3']['status']} (properties={engines['z3'].get('properties_checked', 0)})"
        )
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
