#!/usr/bin/env python3
# ---
# title: scripts.capture_evidence
# description: '단위 테스트·반증 실험·ruff·source-header·gitleaks 원시 실측 결과를 docs/reports/raw/에 결정론적 JSON·JUnit XML로 캡처하는 CLI'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 온보딩 페이지 실험 카드와 docsync VERIFICATION.md가 수기 문장이 아니라
#   실제 실행된 테스트·린트·보안 스캔 원시 산출물에서 1:1 파생되도록 단일 캡처 진입점을 제공한다.
# [동작] 입력: [--ci] [--json] ->
#   처리: tests/unit · scripts 단위 테스트를 JUnit XML과 실험별 로그 JSON으로 기록하고,
#   ruff · gitleaks · source-header · generate_tech_stack_docs 원시 결과를 docs/reports/raw/에 원자적 저장 ->
#   출력: 텍스트 또는 JSON 요약 보고서 및 종료 코드(0 PASS, 1 FAIL).
# [확인] python3 -B scripts/capture_evidence.py --json, scripts/test_capture_evidence.py, ~/githubs/bin/docsync sync ..
# [한계] --ci 모드에서는 로컬 전용 도구(~/githubs/bin/source-header, gitleaks)가 없으면 기존 커밋 원시값을 유지하거나 건너뛴다.

"""Deterministic evidence capture CLI writing raw test, lint, and security artifacts for docsync and site_data."""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from collections.abc import Sequence
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
RAW_REPORTS_DIR = REPOSITORY_ROOT / "docs" / "reports" / "raw"
WORKSPACE_BIN_DIR = REPOSITORY_ROOT.parent / "bin"
_HOME_PATH_RE = re.compile(r"/(?:Users|home)/[A-Za-z0-9][A-Za-z0-9._-]*")

EXPERIMENT_TEST_TARGETS: tuple[tuple[str, str], ...] = (
    (
        "01-comparison-basis-guard",
        "tests.unit.test_domain_policies.TestDomainPolicies.test_comparison_blocks_currency_period_and_basis_mismatch",
    ),
    (
        "02-claim-evidence-verifier",
        "tests.unit.test_domain_policies.TestDomainPolicies.test_claim_verifier_passes_grounded_facts_and_blocks_hallucinated_numbers",
    ),
    (
        "03-budget-and-tenant-guard",
        "tests.unit.test_domain_policies.TestDomainPolicies.test_budget_circuit_breaker_and_ownership_authorization",
    ),
    (
        "04-domain-purity-ast-gate",
        "tests.unit.test_domain_policies.TestDomainPolicies.test_domain_core_imports_only_stdlib_and_domain_modules",
    ),
    (
        "05-onboarding-ssot-security-gate",
        "scripts.test_tech_stack_docs.TestTechStackDocs.test_real_catalog_passes_validation_and_cli_check",
    ),
    (
        "06-estimation-four-strategies",
        "tests.unit.test_estimation_engine.TestEstimationEngine.test_003_supports_all_four_unit_price_selection_strategies",
    ),
    (
        "07-estimation-decimal-rollup-approval",
        "tests.unit.test_estimation_engine.TestEstimationEngine.test_007_triggers_human_approval_on_ungrounded_expired_or_threshold",
    ),
    (
        "08-hotel-p0-knapsack-optimizer",
        "tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_104_knapsack_matches_brute_force_global_optimum_with_multiple_options",
    ),
    (
        "09-hotel-remodeling-2026-rates",
        "tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_105_and_106_remodeling_composite_rate_and_2026_pps_overhead",
    ),
    (
        "10-hotel-ops-usali-payroll-par",
        "tests.unit.test_hotel_operations_engine.TestHotelOperationsEngine.test_110_housekeeping_and_front_desk_night_shift_50pct_premium",
    ),
    (
        "11-hotel-star-rating-compliance-audit",
        "tests.unit.test_hotel_operations_engine.TestHotelOperationsEngine.test_112_star_rating_and_legionella_compliance_audit",
    ),
    (
        "12-strict-input-format-and-csv-json-parser",
        "tests.unit.test_input_format_and_parsers.TestInputFormatAndParsers.test_012_parses_csv_tsv_json_jsonl_yaml_markdown_and_txt_with_provenance",
    ),
    (
        "13-expenditure-taxonomy-opex-capex-split",
        "tests.unit.test_expenditure_taxonomy.TestExpenditureTaxonomy.test_017_classifies_all_five_domains_and_strictly_splits_opex_from_capex",
    ),
)


def sanitize_output_text(raw_text: str) -> str:
    """Replace local user home paths with ~ before persisting raw logs."""
    return _HOME_PATH_RE.sub("~", raw_text).strip()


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


def _resolve_tool(tool_name: str) -> str | None:
    workspace_candidate = WORKSPACE_BIN_DIR / tool_name
    if workspace_candidate.is_file() and os.access(workspace_candidate, os.X_OK):
        return str(workspace_candidate)
    return shutil.which(tool_name)


def _ensure_import_paths() -> None:
    for path_str in (str(REPOSITORY_ROOT / "src"), str(REPOSITORY_ROOT)):
        if path_str not in sys.path:
            sys.path.insert(0, path_str)


def run_unittest_suite_to_junit(
    start_directory: Path,
    suite_name: str,
    exclude_patterns: tuple[str, ...] = (),
) -> tuple[ElementTree.Element, dict[str, int]]:
    """Run unittest discovery in-process and build a JUnit testsuite XML element."""
    _ensure_import_paths()
    loader = unittest.TestLoader()
    discovered_suite = loader.discover(start_dir=str(start_directory), pattern="test_*.py")
    filtered_tests: list[unittest.TestCase] = []

    def _collect_cases(node: unittest.TestSuite | unittest.TestCase) -> None:
        if isinstance(node, unittest.TestSuite):
            for child in node:
                _collect_cases(child)
        else:
            case_id = node.id()
            if not any(pattern in case_id for pattern in exclude_patterns):
                filtered_tests.append(node)

    _collect_cases(discovered_suite)
    runner_stream = io.StringIO()
    started_at = time.perf_counter()
    test_result = unittest.TextTestRunner(stream=runner_stream, verbosity=2).run(
        unittest.TestSuite(filtered_tests)
    )
    elapsed_seconds = round(time.perf_counter() - started_at, 4)

    failures_map = {case.id(): trace for case, trace in test_result.failures}
    errors_map = {case.id(): trace for case, trace in test_result.errors}
    skipped_map = {case.id(): reason for case, reason in test_result.skipped}

    suite_element = ElementTree.Element(
        "testsuite",
        attrib={
            "name": suite_name,
            "tests": str(test_result.testsRun),
            "failures": str(len(test_result.failures)),
            "errors": str(len(test_result.errors)),
            "skipped": str(len(test_result.skipped)),
            "time": f"{elapsed_seconds:.4f}",
        },
    )
    for test_case in filtered_tests:
        case_id = test_case.id()
        class_name, _, method_name = case_id.rpartition(".")
        case_element = ElementTree.SubElement(
            suite_element,
            "testcase",
            attrib={"classname": class_name or suite_name, "name": method_name or case_id},
        )
        if case_id in failures_map:
            failure_node = ElementTree.SubElement(case_element, "failure", attrib={"message": "AssertionError"})
            failure_node.text = sanitize_output_text(failures_map[case_id])
        elif case_id in errors_map:
            error_node = ElementTree.SubElement(case_element, "error", attrib={"message": "Error"})
            error_node.text = sanitize_output_text(errors_map[case_id])
        elif case_id in skipped_map:
            ElementTree.SubElement(case_element, "skipped", attrib={"message": skipped_map[case_id]})

    passed_count = test_result.testsRun - len(test_result.failures) - len(test_result.errors) - len(test_result.skipped)
    summary = {
        "tests": test_result.testsRun,
        "passed": passed_count,
        "failures": len(test_result.failures),
        "errors": len(test_result.errors),
        "skipped": len(test_result.skipped),
    }
    return suite_element, summary


def capture_experiment_logs() -> dict[str, dict[str, Any]]:
    """Execute targeted falsification tests and record sanitized live outputs per experiment id."""
    _ensure_import_paths()
    captured: dict[str, dict[str, Any]] = {}
    loader = unittest.TestLoader()
    for experiment_id, dotted_target in EXPERIMENT_TEST_TARGETS:
        started_at = time.perf_counter()
        output_buffer = io.StringIO()
        suite = loader.loadTestsFromName(dotted_target)
        result = unittest.TextTestRunner(stream=output_buffer, verbosity=2).run(suite)
        duration_millis = int(round((time.perf_counter() - started_at) * 1000))
        is_passed = result.wasSuccessful() and result.testsRun > 0
        captured[experiment_id] = {
            "status": "PASS" if is_passed else "FAIL",
            "tests_run": result.testsRun,
            "duration_millis": duration_millis,
            "output": sanitize_output_text(output_buffer.getvalue()),
        }
    return captured


def _run_subprocess(argv: Sequence[str]) -> tuple[int, str, str]:
    merged_env = {**os.environ, "NO_COLOR": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    completed = subprocess.run(
        list(argv),
        cwd=str(REPOSITORY_ROOT),
        env=merged_env,
        capture_output=True,
        text=True,
        check=False,
    )
    return completed.returncode, completed.stdout, completed.stderr


def capture_tool_artifacts(ci_mode: bool) -> dict[str, int]:
    """Capture ruff, gitleaks, source-header, and tech-stack check raw JSON outputs."""
    exit_codes: dict[str, int] = {}

    tech_code, _, _ = _run_subprocess([sys.executable, "-B", "scripts/generate_tech_stack_docs.py", "--check"])
    exit_codes["tech_stack"] = tech_code
    _atomic_write_text(RAW_REPORTS_DIR / "tech-stack.json", json.dumps({"exit_code": tech_code}, indent=2) + "\n")

    ruff_binary = _resolve_tool("ruff")
    if ruff_binary:
        ruff_targets = ["src", "tests", "scripts", "references", "infra/terraform/check_cost_guardrails.py", ".githooks/pre-commit"]
        if (REPOSITORY_ROOT / ".githooks" / "pre-push").is_file():
            ruff_targets.append(".githooks/pre-push")
        ruff_code, ruff_stdout, _ = _run_subprocess([ruff_binary, "check", "--output-format", "json", *ruff_targets])
        exit_codes["ruff"] = ruff_code
        parsed_ruff = json.loads(ruff_stdout) if ruff_stdout.strip() else []
        _atomic_write_text(RAW_REPORTS_DIR / "ruff.json", json.dumps(parsed_ruff, ensure_ascii=False, indent=2) + "\n")
    elif not ci_mode:
        exit_codes["ruff"] = 1

    header_binary = _resolve_tool("source-header")
    if header_binary:
        header_code, _, _ = _run_subprocess([header_binary, "lint", "--strict", "."])
        exit_codes["source_header"] = header_code
        _atomic_write_text(
            RAW_REPORTS_DIR / "source-header.json",
            json.dumps({"exit_code": header_code}, indent=2) + "\n",
        )
    elif not ci_mode:
        exit_codes["source_header"] = 1

    gitleaks_binary = _resolve_tool("gitleaks")
    if gitleaks_binary:
        gitleaks_target = RAW_REPORTS_DIR / "gitleaks.json"
        RAW_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        leaks_code, _, _ = _run_subprocess(
            [gitleaks_binary, "detect", "--source", ".", "--no-git", "--redact", "--report-format", "json", "--report-path", str(gitleaks_target)]
        )
        exit_codes["gitleaks"] = leaks_code
        if not gitleaks_target.is_file():
            _atomic_write_text(gitleaks_target, "[]\n")
    elif not ci_mode:
        exit_codes["gitleaks"] = 1

    return exit_codes


def main(argv: Sequence[str] | None = None) -> int:
    """Execute unit suites and tool checks, writing raw evidence into docs/reports/raw/."""
    parser = argparse.ArgumentParser(description="Capture raw test, lint, and security evidence for basisbook.")
    parser.add_argument("--ci", action="store_true", help="Allow skipping local-only workspace tools in GitHub Actions")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary on stdout")
    parsed_args = parser.parse_args(argv)

    domain_suite_xml, domain_summary = run_unittest_suite_to_junit(
        REPOSITORY_ROOT / "tests" / "unit",
        "basisbook.domain",
    )
    scripts_suite_xml, scripts_summary = run_unittest_suite_to_junit(
        REPOSITORY_ROOT / "scripts",
        "basisbook.scripts",
        exclude_patterns=("test_showcase_site", "test_capture_evidence"),
    )
    references_suite_xml, references_summary = run_unittest_suite_to_junit(
        REPOSITORY_ROOT / "references",
        "basisbook.references",
    )
    testsuites_root = ElementTree.Element("testsuites")
    testsuites_root.append(domain_suite_xml)
    testsuites_root.append(scripts_suite_xml)
    testsuites_root.append(references_suite_xml)
    xml_bytes = ElementTree.tostring(testsuites_root, encoding="utf-8", xml_declaration=True)
    _atomic_write_text(RAW_REPORTS_DIR / "unit-tests.xml", xml_bytes.decode("utf-8") + "\n")

    experiment_logs = capture_experiment_logs()
    _atomic_write_text(
        RAW_REPORTS_DIR / "experiments.json",
        json.dumps({"schema_version": 1, "experiments": experiment_logs}, ensure_ascii=False, indent=2) + "\n",
    )

    tool_exit_codes = capture_tool_artifacts(ci_mode=parsed_args.ci)
    tests_failed = (
        domain_summary["failures"]
        + domain_summary["errors"]
        + scripts_summary["failures"]
        + scripts_summary["errors"]
        + references_summary["failures"]
        + references_summary["errors"]
    )
    experiments_failed = sum(1 for item in experiment_logs.values() if item["status"] != "PASS")
    tools_failed = sum(1 for code in tool_exit_codes.values() if code != 0)
    overall_pass = tests_failed == 0 and experiments_failed == 0 and tools_failed == 0

    summary_payload = {
        "verdict": "PASS" if overall_pass else "FAIL",
        "domain_tests": domain_summary,
        "script_tests": scripts_summary,
        "reference_tests": references_summary,
        "experiments_captured": len(experiment_logs),
        "tool_exit_codes": tool_exit_codes,
    }
    if parsed_args.json:
        print(json.dumps(summary_payload, ensure_ascii=False, indent=2))
    else:
        print(f"[{summary_payload['verdict']}] capture_evidence: {json.dumps(summary_payload, ensure_ascii=False)}")
    return 0 if overall_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
