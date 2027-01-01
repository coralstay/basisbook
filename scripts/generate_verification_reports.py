#!/usr/bin/env python3
# ---
# title: scripts.generate_verification_reports
# description: 'docs/reports/raw/ 원시 실측 파일 SHA-256 봉인(summary.json) 및 기계 생성 VERIFICATION_REPORT.md 생성·무결성 검증 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 단위 테스트·커버리지·정형명세·린트·비밀 스캔 원시 산출물과 요약 리포트가 수동 편집으로 어긋나는 변조를
#   SHA-256 해시 봉인과 --check 대조로 차단한다.
# [동작] 입력: docs/reports/raw/* ->
#   처리: JUnit XML·coverage·formal-verification·ruff·gitleaks·source-header·tech-stack 파싱 및 파일별 SHA-256 산출 ->
#   출력: docs/reports/summary.json, docs/reports/VERIFICATION_REPORT.md(또는 --check 시 무결성 판정·Step Summary 기록).
# [확인] python3 -B scripts/generate_verification_reports.py --check 및 scripts/test_pipeline_and_reports.py.
# [한계] 원시 산출물 자체의 재생성은 capture_evidence.py, measure_coverage.py, verify_formal_specs.py가 선행한다.

"""SHA-256 sealed machine verification report generator and integrity verifier."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_RAW_ARTIFACTS: tuple[str, ...] = (
    "unit-tests.xml",
    "coverage.json",
    "formal-verification.json",
    "ruff.json",
    "gitleaks.json",
    "source-header.json",
    "tech-stack.json",
    "experiments.json",
)


def _sha256_file(file_path: Path) -> str:
    return hashlib.sha256(file_path.read_bytes()).hexdigest()


def _parse_junit_metrics(junit_path: Path) -> dict[str, Any]:
    root = ET.fromstring(junit_path.read_text(encoding="utf-8"))
    suites = list(root.findall("testsuite")) if root.tag == "testsuites" else [root]
    tests_total = sum(int(suite.attrib.get("tests", "0")) for suite in suites)
    failures = sum(int(suite.attrib.get("failures", "0")) for suite in suites)
    errors = sum(int(suite.attrib.get("errors", "0")) for suite in suites)
    skipped = sum(int(suite.attrib.get("skipped", "0")) for suite in suites)
    passed = max(0, tests_total - failures - errors - skipped)
    verdict = "PASS" if (tests_total > 0 and failures == 0 and errors == 0) else "FAIL"
    return {
        "verdict": verdict,
        "tests": tests_total,
        "passed": passed,
        "failures": failures,
        "errors": errors,
        "suites": len(suites),
    }


def _parse_coverage_metrics(coverage_path: Path) -> dict[str, Any]:
    payload = json.loads(coverage_path.read_text(encoding="utf-8"))
    totals = payload.get("totals") or {}
    line_percent = round(float(totals.get("percent_covered_lines") or totals.get("percent_covered") or 0.0), 2)
    branch_percent = round(float(totals.get("percent_covered_branches") or 0.0), 2)
    combined_percent = round(float(totals.get("percent_covered") or 0.0), 2)
    return {
        "verdict": "PASS" if combined_percent >= 80.0 else "FAIL",
        "line_percent": line_percent,
        "branch_percent": branch_percent,
        "combined_percent": combined_percent,
    }


def _parse_formal_metrics(formal_path: Path) -> dict[str, Any]:
    payload = json.loads(formal_path.read_text(encoding="utf-8"))
    engines = payload.get("engines") or {}
    alloy = engines.get("alloy") or {}
    tla_tlc = engines.get("tla_tlc") or {}
    z3_engine = engines.get("z3") or {}
    return {
        "verdict": str(payload.get("verdict") or "FAIL"),
        "alloy_checks_passed": int(alloy.get("checks_passed") or 0),
        "tla_distinct_states": int(tla_tlc.get("distinct_states") or 0),
        "z3_properties_checked": int(z3_engine.get("properties_checked") or 0),
    }


def _parse_list_findings_count(json_path: Path) -> int:
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    return len(payload) if isinstance(payload, list) else 1


def _parse_exit_code(json_path: Path) -> int:
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    return int(payload.get("exit_code", 1))


def build_verification_summary(repository_root: Path) -> dict[str, Any]:
    """Read docs/reports/raw artifacts, compute SHA-256 digests, and build canonical summary payload."""
    raw_dir = repository_root / "docs" / "reports" / "raw"
    raw_hashes: dict[str, str] = {}
    missing_artifacts: list[str] = []
    for filename in EXPECTED_RAW_ARTIFACTS:
        artifact_path = raw_dir / filename
        if artifact_path.is_file():
            raw_hashes[f"docs/reports/raw/{filename}"] = _sha256_file(artifact_path)
        else:
            missing_artifacts.append(f"docs/reports/raw/{filename}")

    unit_metrics = _parse_junit_metrics(raw_dir / "unit-tests.xml") if (raw_dir / "unit-tests.xml").is_file() else {"verdict": "MISSING", "tests": 0, "passed": 0, "suites": 0}
    coverage_metrics = _parse_coverage_metrics(raw_dir / "coverage.json") if (raw_dir / "coverage.json").is_file() else {"verdict": "MISSING", "line_percent": 0.0, "branch_percent": 0.0, "combined_percent": 0.0}
    formal_metrics = _parse_formal_metrics(raw_dir / "formal-verification.json") if (raw_dir / "formal-verification.json").is_file() else {"verdict": "MISSING", "alloy_checks_passed": 0, "tla_distinct_states": 0, "z3_properties_checked": 0}
    ruff_violations = _parse_list_findings_count(raw_dir / "ruff.json") if (raw_dir / "ruff.json").is_file() else -1
    gitleaks_findings = _parse_list_findings_count(raw_dir / "gitleaks.json") if (raw_dir / "gitleaks.json").is_file() else -1
    source_header_exit = _parse_exit_code(raw_dir / "source-header.json") if (raw_dir / "source-header.json").is_file() else 1
    tech_stack_exit = _parse_exit_code(raw_dir / "tech-stack.json") if (raw_dir / "tech-stack.json").is_file() else 1

    all_passed = (
        not missing_artifacts
        and unit_metrics["verdict"] == "PASS"
        and coverage_metrics["verdict"] == "PASS"
        and formal_metrics["verdict"] == "PASS"
        and ruff_violations == 0
        and gitleaks_findings == 0
        and source_header_exit == 0
        and tech_stack_exit == 0
    )
    body: dict[str, Any] = {
        "schema_version": 2,
        "repository": "coralstay/basisbook",
        "overall_status": "PASS" if all_passed else "FAIL",
        "missing_artifacts": missing_artifacts,
        "metrics": {
            "unit_tests": unit_metrics,
            "coverage": coverage_metrics,
            "formal_verification": formal_metrics,
            "ruff_violations": ruff_violations,
            "gitleaks_findings": gitleaks_findings,
            "source_header_exit_code": source_header_exit,
            "tech_stack_exit_code": tech_stack_exit,
        },
        "raw_artifacts_sha256": raw_hashes,
    }
    canonical_bytes = json.dumps(body, ensure_ascii=False, sort_keys=True).encode("utf-8")
    body["seal_sha256"] = hashlib.sha256(canonical_bytes).hexdigest()
    return body


def render_verification_markdown(summary: dict[str, Any]) -> str:
    """Render deterministic VERIFICATION_REPORT.md from the sealed verification summary."""
    metrics = summary["metrics"]
    unit = metrics["unit_tests"]
    cov = metrics["coverage"]
    formal = metrics["formal_verification"]
    lines = [
        "# basisbook 기계 실측 검증 리포트 (`VERIFICATION_REPORT.md`)",
        "",
        f"> 본 리포트는 `docs/reports/raw/` 원시 산출물에서 자동 생성되며, `scripts/generate_verification_reports.py --check`가 `summary.json`의 `SHA-256` 봉인(`{summary['seal_sha256'][:16]}`)을 검증합니다.",
        "",
        f"- **종합 판정**: `{summary['overall_status']}` · **원시 파일 해시 봉인**: `{len(summary['raw_artifacts_sha256'])}`건",
        "",
        "| 검증 영역 | 원시 산출물 | 판정 | 요약 |",
        "| :--- | :--- | :---: | :--- |",
        f"| 단위 테스트 (JUnit XML) | `docs/reports/raw/unit-tests.xml` | `{unit['verdict']}` | `{unit['passed']}/{unit['tests']}` 통과 (`{unit['suites']}` 스위트) |",
        f"| 줄 · 분기 커버리지 | `docs/reports/raw/coverage.json` | `{cov['verdict']}` | 줄 `{cov['line_percent']}%` · 분기 `{cov['branch_percent']}%` · 통합 `{cov['combined_percent']}%` (`>= 80%`) |",
        f"| 3계층 정형명세 | `docs/reports/raw/formal-verification.json` | `{formal['verdict']}` | `Alloy 6` {formal['alloy_checks_passed']}건 + `TLA+ TLC` {formal['tla_distinct_states']:,}상태 + `Z3` {formal['z3_properties_checked']}건 `unsat` |",
        f"| 정적 린트 (`ruff`) | `docs/reports/raw/ruff.json` | `{'PASS' if metrics['ruff_violations'] == 0 else 'FAIL'}` | 위반 `{metrics['ruff_violations']}건` (`CC <= 10`) |",
        f"| 비밀 유출 감사 (`gitleaks`) | `docs/reports/raw/gitleaks.json` | `{'PASS' if metrics['gitleaks_findings'] == 0 else 'FAIL'}` | 유출 `{metrics['gitleaks_findings']}건` |",
        f"| 4절 소스 헤더 (`source-header`) | `docs/reports/raw/source-header.json` | `{'PASS' if metrics['source_header_exit_code'] == 0 else 'FAIL'}` | 종료 코드 `{metrics['source_header_exit_code']}` |",
        f"| 기술 스택 역방향 커버리지 | `docs/reports/raw/tech-stack.json` | `{'PASS' if metrics['tech_stack_exit_code'] == 0 else 'FAIL'}` | 종료 코드 `{metrics['tech_stack_exit_code']}` |",
        "",
    ]
    return "\n".join(lines)


def verify_committed_reports(repository_root: Path) -> tuple[bool, list[str]]:
    """Verify committed summary.json and VERIFICATION_REPORT.md match current raw artifacts byte-for-byte."""
    expected_summary = build_verification_summary(repository_root)
    expected_markdown = render_verification_markdown(expected_summary)
    summary_path = repository_root / "docs" / "reports" / "summary.json"
    markdown_path = repository_root / "docs" / "reports" / "VERIFICATION_REPORT.md"
    errors: list[str] = []

    if expected_summary["overall_status"] != "PASS":
        errors.append(f"Verification summary status is {expected_summary['overall_status']} (missing={expected_summary['missing_artifacts']})")
    if not summary_path.is_file():
        errors.append("Missing docs/reports/summary.json")
    else:
        committed_summary = json.loads(summary_path.read_text(encoding="utf-8"))
        if committed_summary != expected_summary:
            errors.append("docs/reports/summary.json SHA-256 seal or metrics drifted from docs/reports/raw/")
    if not markdown_path.is_file():
        errors.append("Missing docs/reports/VERIFICATION_REPORT.md")
    elif markdown_path.read_text(encoding="utf-8") != expected_markdown:
        errors.append("docs/reports/VERIFICATION_REPORT.md drifted from summary.json")
    return not errors, errors


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for generating or verifying machine verification reports."""
    parser = argparse.ArgumentParser(description="Generate or verify basisbook SHA-256 sealed verification reports.")
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--write", action="store_true", help="Write summary.json and VERIFICATION_REPORT.md")
    parser.add_argument("--check", action="store_true", help="Verify committed reports match raw SHA-256 seal")
    parser.add_argument("--preserve-missing", action="store_true", help="Compatible flag for weekly report workflow")
    parser.add_argument("--ci-summary", action="store_true", help="Print concise CI summary")
    parser.add_argument("--step-summary", type=Path, default=None, help="Append markdown summary to GITHUB_STEP_SUMMARY")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary")
    parsed_args = parser.parse_args(argv)

    repository_root = parsed_args.repo_root.resolve()
    summary = build_verification_summary(repository_root)
    markdown = render_verification_markdown(summary)

    if parsed_args.step_summary is not None:
        with parsed_args.step_summary.open("a", encoding="utf-8") as handle:
            handle.write("\n" + markdown)

    if parsed_args.check:
        is_valid, errors = verify_committed_reports(repository_root)
        if parsed_args.json:
            print(json.dumps({"verdict": "PASS" if is_valid else "FAIL", "errors": errors, "seal_sha256": summary["seal_sha256"]}, ensure_ascii=False, indent=2))
        else:
            print(f"[VERIFICATION REPORT {'PASS' if is_valid else 'FAIL'}] seal={summary['seal_sha256'][:16]} errors={len(errors)}")
            for error_message in errors:
                print(f"  - {error_message}", file=sys.stderr)
        return 0 if is_valid else 1

    if parsed_args.write or not parsed_args.ci_summary:
        reports_dir = repository_root / "docs" / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        (reports_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (reports_dir / "VERIFICATION_REPORT.md").write_text(markdown, encoding="utf-8")

    if parsed_args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"[VERIFICATION REPORT {summary['overall_status']}] seal={summary['seal_sha256'][:16]} raw_files={len(summary['raw_artifacts_sha256'])}")
    return 0 if summary["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
