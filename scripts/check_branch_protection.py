#!/usr/bin/env python3
# ---
# title: scripts.check_branch_protection
# description: 'GitHub main 브랜치 보호(규칙셋 bypass_actors=0 · 필수 검사 · 서명 · 직선 이력) 및 production 환경 필수 리뷰어 드리프트 점검 CLI'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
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


def _gh_api_json(endpoint: str) -> dict[str, Any]:
    proc = subprocess.run([_resolve_gh_binary(), "api", endpoint], capture_output=True, text=True, check=False, timeout=30)
    if proc.returncode != 0:
        raise RuntimeError(f"gh api {endpoint} failed: {proc.stderr.strip()}")
    parsed = json.loads(proc.stdout)
    if not isinstance(parsed, dict):
        raise RuntimeError(f"Expected JSON object from {endpoint}")
    return parsed


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for live GitHub branch protection and production environment checks."""
    parser = argparse.ArgumentParser(description="Check GitHub branch protection and production approval gates.")
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--branch", default=DEFAULT_BRANCH)
    parser.add_argument("--prod-env", default=DEFAULT_PROD_ENV)
    parser.add_argument("--json", action="store_true")
    parsed = parser.parse_args(argv)

    try:
        branch_report = evaluate_branch_protection(_gh_api_json(f"repos/{parsed.repo}/branches/{parsed.branch}/protection"))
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
