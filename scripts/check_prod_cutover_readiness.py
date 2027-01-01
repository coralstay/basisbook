#!/usr/bin/env python3
# ---
# title: scripts.check_prod_cutover_readiness
# description: '로컬 유휴 모드에서 상용 클라우드(tier1) 전환 전 필수 6대 조건(삭제 보호·알림 채널·HTTPS 웹훅·공개 문서 차단·예산·체크리스트)을 감사하는 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] basisbook은 기본 로컬 전용(클라우드 유휴 $0)으로 운영하되 향후 상용 클라우드 전환 시
#   삭제 보호 미설정, 알림 채널 누락, 평문 웹훅, 공개 문서 노출 상태를 기계적으로 차단해야 한다.
# [동작] 입력: infra/terraform/variables.tf 및 선택적 --tfvars 파일 ->
#   처리: 6대 상용 전환 조건을 평가해 READY 또는 NOT_READY_LOCAL_DEFAULT 판정 ->
#   출력: JSON 또는 마크다운 점검표(--strict-cutover 시 미충족이면 종료 코드 1).
# [확인] python3 -B scripts/check_prod_cutover_readiness.py --json 및 scripts/test_pipeline_and_reports.py.
# [한계] 로컬 전용 기본 설정에서는 의도적으로 유휴 상태를 보고하며 실제 전환 직전에 --tfvars와 --strict-cutover로 검증한다.

"""Pre-cutover production readiness auditor for basisbook Terraform configuration."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _parse_tfvars(tfvars_text: str) -> dict[str, str]:
    parsed_values: dict[str, str] = {}
    for raw_line in tfvars_text.splitlines():
        cleaned = re.sub(r"#.*$", "", raw_line).strip()
        if not cleaned or "=" not in cleaned:
            continue
        key, value = cleaned.split("=", 1)
        parsed_values[key.strip()] = value.strip().strip('"')
    return parsed_values


def evaluate_cutover_readiness(
    repository_root: Path,
    *,
    tfvars_overrides: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Evaluate 6 production cutover gates against defaults and optional tfvars overrides."""
    overrides = tfvars_overrides or {}
    deletion_protection = overrides.get("cloud_run_deletion_protection", "false").lower() == "true"
    public_docs_disabled = overrides.get("enable_public_docs", "true").lower() == "false"
    alert_email = overrides.get("alert_email", "").strip()
    alert_webhook = overrides.get("alert_webhook_url", "").strip()
    billing_account = overrides.get("billing_account_id", "").strip()
    deployment_doc_exists = (repository_root / "docs" / "specs" / "DEPLOYMENT_STRATEGY.md").is_file()

    checks = [
        {"id": "CUTOVER-01", "name": "Cloud Run deletion_protection enabled", "passed": deletion_protection},
        {"id": "CUTOVER-02", "name": "Public OpenAPI /docs disabled in production", "passed": public_docs_disabled},
        {"id": "CUTOVER-03", "name": "Operator alert email configured", "passed": bool(alert_email and "@" in alert_email)},
        {"id": "CUTOVER-04", "name": "HTTPS alert webhook configured", "passed": alert_webhook.startswith("https://")},
        {"id": "CUTOVER-05", "name": "GCP billing account budget guard bound", "passed": bool(billing_account)},
        {"id": "CUTOVER-06", "name": "Deployment strategy runbook present", "passed": deployment_doc_exists},
    ]
    passed_count = sum(1 for item in checks if item["passed"])
    ready = passed_count == len(checks)
    return {
        "schema_version": 1,
        "repository": "coralstay/basisbook",
        "mode": "production-cutover" if ready else "local-only-idle-cloud",
        "ready_for_prod_cutover": ready,
        "passed_checks": passed_count,
        "total_checks": len(checks),
        "checks": checks,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for checking production cutover readiness."""
    parser = argparse.ArgumentParser(description="Audit basisbook production cutover readiness.")
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--tfvars", type=Path, default=None, help="Optional production tfvars file to evaluate")
    parser.add_argument("--strict-cutover", action="store_true", help="Exit 1 if any cutover gate is not met")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parsed_args = parser.parse_args(argv)

    overrides = _parse_tfvars(parsed_args.tfvars.read_text(encoding="utf-8")) if parsed_args.tfvars and parsed_args.tfvars.is_file() else {}
    report = evaluate_cutover_readiness(parsed_args.repo_root.resolve(), tfvars_overrides=overrides)

    if parsed_args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(
            f"[CUTOVER READINESS {report['mode']}] "
            f"ready={report['ready_for_prod_cutover']} ({report['passed_checks']}/{report['total_checks']})"
        )
    if parsed_args.strict_cutover and not report["ready_for_prod_cutover"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
