#!/usr/bin/env python3
# ---
# title: scripts.check_branch_protection
# description: 'GitHub main 브랜치 보호(규칙셋 bypass_actors=0 · 필수 검사 · 서명 · 직선 이력) 및 production 환경 필수 리뷰어 드리프트 점검 CLI'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] settlebook 브랜치 보호 감시 패턴과 무우회 정책(bypass_actors=[])을 적용해
#   main 브랜치의 서명 커밋·직선 이력·필수 CI 검사·production 환경 사람 승인 게이트가 풀리지 않았는지 감시한다.
# [동작] 입력: --repo coralstay/basisbook --branch main ->
#   처리: gh api로 브랜치 보호/규칙셋 및 production 환경 JSON 조회 후 순수 판정 함수 실행 ->
#   출력: PASS/FAIL 보고서 및 종료 코드 0/1/2.
# [확인] python3 -B -m unittest scripts/test_ops_and_rollback.py -v 및 coralstay/basisbook 라이브 점검.
# [한계] 읽기 전용 감시 CLI이며 규칙 변경은 저장소 관리자 권한으로 별도 적용한다.

"""Read-only GitHub branch protection and production environment drift auditor."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REPO = "coralstay/basisbook"
DEFAULT_BRANCH = "main"
DEFAULT_PROD_ENV = "production"

EXPECTED_REQUIRED_CHECKS: tuple[str, ...] = (
    "Verify domain, onboarding sync, IaC, and docs",
    "Secret Scan & Supply Chain Security",
    "Terraform Cost Policy ($10 Serverless Gate)",
)


def evaluate_branch_protection(
    protection: dict[str, Any],
    *,
    expected_checks: tuple[str, ...] = EXPECTED_REQUIRED_CHECKS,
) -> dict[str, Any]:
    """Evaluate GitHub classic branch protection payload against strict no-bypass standards."""
    failures: list[str] = []
    rsc = protection.get("required_status_checks") or {}
    if not bool(rsc.get("strict")):
        failures.append("required_status_checks.strict is false")

    actual_contexts = set(rsc.get("contexts") or [])
    for check in rsc.get("checks") or []:
        if isinstance(check, dict) and check.get("context"):
            actual_contexts.add(str(check["context"]))

    missing = [name for name in expected_checks if name not in actual_contexts]
    if missing:
        failures.append(f"Missing required status checks ({len(missing)}): {', '.join(missing)}")

    boolean_requirements = (
        ("enforce_admins", True, "enforce_admins.enabled is false (admin bypass allowed)"),
        ("required_signatures", True, "required_signatures.enabled is false"),
        ("required_linear_history", True, "required_linear_history.enabled is false"),
        ("allow_force_pushes", False, "allow_force_pushes.enabled is true"),
        ("allow_deletions", False, "allow_deletions.enabled is true"),
    )
    for field_name, required_value, message in boolean_requirements:
        if bool((protection.get(field_name) or {}).get("enabled")) != required_value:
            failures.append(message)

    return {
        "overall_status": "FAIL" if failures else "PASS",
        "expected_checks_count": len(expected_checks),
        "actual_checks_count": len(actual_contexts),
        "missing_checks": missing,
        "failures": failures,
    }


def _extract_ruleset_checks_and_types(
    active_rulesets: Sequence[dict[str, Any]],
) -> tuple[set[str], set[str], bool, list[str]]:
    rule_types: set[str] = set()
    actual_checks: set[str] = set()
    strict_policy = False
    bypass_failures: list[str] = []
    for ruleset in active_rulesets:
        bypass_actors = ruleset.get("bypass_actors") or []
        if bypass_actors:
            bypass_failures.append(
                f"Ruleset '{ruleset.get('name', 'unnamed')}' allows {len(bypass_actors)} bypass_actors (must be 0)"
            )
        for rule in ruleset.get("rules") or []:
            if not isinstance(rule, dict):
                continue
            rule_type = str(rule.get("type", ""))
            rule_types.add(rule_type)
            if rule_type == "required_status_checks":
                params = rule.get("parameters") or {}
                if bool(params.get("strict_required_status_checks_policy")):
                    strict_policy = True
                for check in params.get("required_status_checks") or []:
                    if isinstance(check, dict) and check.get("context"):
                        actual_checks.add(str(check["context"]))
    return rule_types, actual_checks, strict_policy, bypass_failures


def evaluate_repository_rulesets(
    rulesets: Sequence[dict[str, Any]],
    *,
    expected_checks: tuple[str, ...] = EXPECTED_REQUIRED_CHECKS,
) -> dict[str, Any]:
    """Evaluate GitHub Repository Rulesets against strict zero-bypass main branch standards."""
    active_branch_rulesets = [
        rs for rs in rulesets if isinstance(rs, dict) and rs.get("target") == "branch" and rs.get("enforcement") == "active"
    ]
    if not active_branch_rulesets:
        return {
            "overall_status": "FAIL",
            "mode": "rulesets",
            "expected_checks_count": len(expected_checks),
            "actual_checks_count": 0,
            "missing_checks": list(expected_checks),
            "failures": ["No active branch Repository Rulesets found"],
        }

    rule_types, actual_checks, strict_policy, failures = _extract_ruleset_checks_and_types(active_branch_rulesets)
    if not strict_policy:
        failures.append("ruleset required_status_checks lacks strict_required_status_checks_policy=true")
    missing = [name for name in expected_checks if name not in actual_checks]
    if missing:
        failures.append(f"Missing required status checks in rulesets ({len(missing)}): {', '.join(missing)}")
    for required_rule, message in (
        ("required_signatures", "ruleset lacks required_signatures rule"),
        ("required_linear_history", "ruleset lacks required_linear_history rule"),
        ("non_fast_forward", "ruleset lacks non_fast_forward (block force push) rule"),
        ("deletion", "ruleset lacks deletion protection rule"),
    ):
        if required_rule not in rule_types:
            failures.append(message)

    return {
        "overall_status": "FAIL" if failures else "PASS",
        "mode": "rulesets",
        "expected_checks_count": len(expected_checks),
        "actual_checks_count": len(actual_checks),
        "missing_checks": missing,
        "failures": failures,
    }


def evaluate_production_environment(env_data: dict[str, Any]) -> dict[str, Any]:
    """Evaluate GitHub production environment for required human reviewers and branch restriction."""
    failures: list[str] = []
    rules = env_data.get("protection_rules") or []
    reviewers_rule = next((rule for rule in rules if isinstance(rule, dict) and rule.get("type") == "required_reviewers"), None)
    reviewers: list[str] = []
    if reviewers_rule is None:
        failures.append("production environment lacks required_reviewers rule")
    else:
        for entry in reviewers_rule.get("reviewers") or []:
            reviewer_obj = entry.get("reviewer") if isinstance(entry, dict) else None
            if isinstance(reviewer_obj, dict) and reviewer_obj.get("login"):
                reviewers.append(str(reviewer_obj["login"]))
        if not reviewers:
            failures.append("production environment required_reviewers list is empty")
    if not any(isinstance(rule, dict) and rule.get("type") == "branch_policy" for rule in rules):
        failures.append("production environment lacks branch_policy restricting deployments to main")

    return {
        "overall_status": "FAIL" if failures else "PASS",
        "environment": str(env_data.get("name") or DEFAULT_PROD_ENV),
        "reviewers": reviewers,
        "failures": failures,
    }


def _resolve_gh_binary() -> str:
    workspace_gh = REPOSITORY_ROOT.parent / "bin" / "gh"
    if workspace_gh.is_file() and os.access(workspace_gh, os.X_OK):
        return str(workspace_gh)
    return shutil.which("gh") or "gh"


def _gh_api_any(endpoint: str) -> Any:
    proc = subprocess.run([_resolve_gh_binary(), "api", endpoint], capture_output=True, text=True, check=False, timeout=30)
    if proc.returncode != 0:
        raise RuntimeError(f"gh api {endpoint} failed: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def _gh_api_json(endpoint: str) -> dict[str, Any]:
    parsed = _gh_api_any(endpoint)
    if not isinstance(parsed, dict):
        raise RuntimeError(f"Expected JSON object from {endpoint}")
    return parsed


def _load_branch_governance_report(repo: str, branch: str) -> dict[str, Any]:
    raw_rulesets = _gh_api_any(f"repos/{repo}/rulesets")
    active_branch_summaries = [
        item for item in (raw_rulesets if isinstance(raw_rulesets, list) else [])
        if isinstance(item, dict) and item.get("target") == "branch" and item.get("enforcement") == "active"
    ]
    if active_branch_summaries:
        detailed_rulesets = [_gh_api_json(f"repos/{repo}/rulesets/{item['id']}") for item in active_branch_summaries]
        return evaluate_repository_rulesets(detailed_rulesets)
    return evaluate_branch_protection(_gh_api_json(f"repos/{repo}/branches/{branch}/protection"))


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for live GitHub branch protection / rulesets and production environment checks."""
    parser = argparse.ArgumentParser(description="Check GitHub branch protection/rulesets and production approval gates.")
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--branch", default=DEFAULT_BRANCH)
    parser.add_argument("--prod-env", default=DEFAULT_PROD_ENV)
    parser.add_argument("--json", action="store_true")
    parsed = parser.parse_args(argv)

    try:
        branch_report = _load_branch_governance_report(parsed.repo, parsed.branch)
        env_report = evaluate_production_environment(_gh_api_json(f"repos/{parsed.repo}/environments/{parsed.prod_env}"))
    except RuntimeError as error:
        print(f"[BRANCH PROTECTION ERROR] {error}", file=sys.stderr)
        return 2

    combined_failures = [*branch_report["failures"], *env_report["failures"]]
    combined = {**branch_report, "production_environment": env_report, "failures": combined_failures, "overall_status": "FAIL" if combined_failures else "PASS"}
    if parsed.json:
        print(json.dumps(combined, ensure_ascii=False, indent=2))
    else:
        print(f"[{combined['overall_status']}] {parsed.repo}:{parsed.branch} (failures={len(combined_failures)})")
    return 0 if not combined_failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
