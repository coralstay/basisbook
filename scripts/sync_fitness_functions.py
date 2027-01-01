#!/usr/bin/env python3
# ---
# title: scripts.sync_fitness_functions
# description: 'docs/specs/fitness-functions/catalog.json 5중 출처 무결성(코드·워크플로·표준·근거·명령) 및 필수 CI 워크플로 역방향 커버리지 검증 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 아키텍처 피트니스 함수 목록이 실제 테스트·게이트 코드나 GitHub Actions 워크플로와 어긋나거나
#   필수 워크플로가 카탈로그에서 누락·무음 무시(|| true)되는 드리프트를 기계적으로 차단한다.
# [동작] 입력: docs/specs/fitness-functions/catalog.json, .github/workflows/*.yml ->
#   처리: 도메인·중복 ID·5중 경로 실존 검증, 필수 워크플로(ci/cost/security) 역방향 커버리지 및 무음 오류 무시 검사 ->
#   출력: PASS/FAIL 텍스트 또는 JSON 보고서 및 종료 코드 0/1.
# [확인] python3 -B scripts/sync_fitness_functions.py --check --strict --json 및 scripts/test_pipeline_and_reports.py.
# [한계] 개별 피트니스 함수가 실제로 실행되는 결과 판정은 각 CI 워크플로와 generate_verification_reports.py가 수행한다.

"""Architectural fitness functions SSOT provenance and workflow reverse-coverage verifier."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CATALOG_PATH = REPOSITORY_ROOT / "docs" / "specs" / "fitness-functions" / "catalog.json"
REQUIRED_COVERED_WORKFLOWS: tuple[str, ...] = (
    ".github/workflows/ci.yml",
    ".github/workflows/cost.yml",
    ".github/workflows/security.yml",
)
REQUIRED_FUNCTION_FIELDS: tuple[str, ...] = (
    "id",
    "domain",
    "name",
    "metric",
    "code_path",
    "workflow",
    "standard_ref",
    "verify_command",
    "evidence_path",
)
SILENT_SWALLOW_PATTERN = re.compile(r"scripts/(?:sync_|check_|verify_|measure_|generate_|run_chaos_suite)[^\n]*\|\|\s*true")


def _validate_repo_relative_file(repository_root: Path, relative_path: str) -> str | None:
    cleaned_path = relative_path.strip()
    if not cleaned_path or cleaned_path.startswith("/") or "\\" in cleaned_path:
        return f"invalid relative path '{relative_path}'"
    resolved_root = repository_root.resolve()
    resolved_target = (resolved_root / cleaned_path).resolve()
    try:
        resolved_target.relative_to(resolved_root)
    except ValueError:
        return f"path escapes repository root '{relative_path}'"
    if not resolved_target.exists():
        return f"missing target '{relative_path}'"
    return None


def _validate_single_function(
    repository_root: Path,
    function_entry: dict[str, Any],
    domain_ids: set[str],
    seen_ids: set[str],
) -> tuple[str, list[dict[str, str]]]:
    findings: list[dict[str, str]] = []
    function_id = str(function_entry.get("id") or "")
    if not function_id:
        findings.append({"code": "MISSING_FUNCTION_ID", "detail": "Fitness function entry missing id"})
    elif function_id in seen_ids:
        findings.append({"code": "DUPLICATE_FUNCTION_ID", "detail": f"Duplicate fitness function id '{function_id}'"})
    seen_ids.add(function_id)

    for required_field in REQUIRED_FUNCTION_FIELDS:
        if not str(function_entry.get(required_field) or "").strip():
            findings.append(
                {"code": "MISSING_FIELD", "detail": f"{function_id}: missing required field '{required_field}'"}
            )

    domain_id = str(function_entry.get("domain") or "")
    if domain_id and domain_id not in domain_ids:
        findings.append({"code": "UNKNOWN_DOMAIN", "detail": f"{function_id}: unknown domain '{domain_id}'"})

    for path_field in ("code_path", "workflow", "standard_ref", "evidence_path"):
        raw_value = str(function_entry.get(path_field) or "")
        if not raw_value:
            continue
        path_error = _validate_repo_relative_file(repository_root, raw_value)
        if path_error:
            findings.append({"code": "BROKEN_PROVENANCE_PATH", "detail": f"{function_id}.{path_field}: {path_error}"})

    return str(function_entry.get("workflow") or ""), findings


def _check_workflow_anti_swallow(repository_root: Path, workflows: set[str]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for workflow_relpath in sorted(workflows):
        workflow_file = repository_root / workflow_relpath
        if not workflow_file.is_file():
            continue
        workflow_text = workflow_file.read_text(encoding="utf-8")
        if SILENT_SWALLOW_PATTERN.search(workflow_text):
            findings.append(
                {
                    "code": "WORKFLOW_SILENT_SWALLOW",
                    "detail": f"{workflow_relpath}: required gate script appears swallowed by '|| true'",
                }
            )
    return findings


def verify_fitness_catalog(repository_root: Path, catalog_path: Path | None = None) -> dict[str, Any]:
    """Validate 5-way provenance, workflow non-swallow rules, and required workflow reverse coverage."""
    target_catalog = catalog_path or (repository_root / "docs" / "specs" / "fitness-functions" / "catalog.json")
    catalog_data = json.loads(target_catalog.read_text(encoding="utf-8"))
    domains = list(catalog_data.get("domains") or [])
    functions = list(catalog_data.get("functions") or [])
    domain_ids = {str(item.get("id") or "") for item in domains if item.get("id")}

    findings: list[dict[str, str]] = []
    if not domain_ids:
        findings.append({"code": "EMPTY_DOMAINS", "detail": "catalog.domains must not be empty"})
    if not functions:
        findings.append({"code": "EMPTY_FUNCTIONS", "detail": "catalog.functions must not be empty"})

    seen_ids: set[str] = set()
    referenced_workflows: set[str] = set()
    for function_entry in functions:
        workflow_path, entry_findings = _validate_single_function(repository_root, function_entry, domain_ids, seen_ids)
        if workflow_path:
            referenced_workflows.add(workflow_path)
        findings.extend(entry_findings)

    for required_workflow in REQUIRED_COVERED_WORKFLOWS:
        if (repository_root / required_workflow).is_file() and required_workflow not in referenced_workflows:
            findings.append(
                {
                    "code": "UNCOVERED_REQUIRED_WORKFLOW",
                    "detail": f"Required workflow '{required_workflow}' is not bound by any fitness function",
                }
            )

    findings.extend(_check_workflow_anti_swallow(repository_root, referenced_workflows))
    return {
        "schema_version": 1,
        "tool": "basisbook-fitness-functions-verifier",
        "verdict": "PASS" if not findings else "FAIL",
        "summary": {
            "domains": len(domain_ids),
            "functions": len(functions),
            "bound_workflows": len(referenced_workflows),
            "findings": len(findings),
        },
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for architectural fitness functions verification."""
    parser = argparse.ArgumentParser(description="Verify basisbook architectural fitness functions SSOT.")
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--check", action="store_true", help="Exit non-zero on any provenance or coverage finding")
    parser.add_argument("--strict", action="store_true", help="Enforce strict reverse coverage and anti-swallow checks")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parsed_args = parser.parse_args(argv)

    report = verify_fitness_catalog(parsed_args.repo_root.resolve())
    if parsed_args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        summary = report["summary"]
        print(
            f"[FITNESS FUNCTIONS {report['verdict']}] "
            f"domains={summary['domains']} functions={summary['functions']} "
            f"workflows={summary['bound_workflows']} findings={summary['findings']}"
        )
        for item in report["findings"]:
            print(f"  - {item['code']}: {item['detail']}", file=sys.stderr)
    return 0 if report["verdict"] == "PASS" or not (parsed_args.check or parsed_args.strict) else 1


if __name__ == "__main__":
    raise SystemExit(main())
