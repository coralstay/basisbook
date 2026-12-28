#!/usr/bin/env python3
# ---
# title: infra.terraform.check_cost_guardrails
# description: 'Infracost 토큰 없이도 과금 폭주 Terraform 변경(유휴 인스턴스·VPC 커넥터·GPU·노드풀·예산 해제)을 차단하는 오프라인 비용 가드레일'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] settlebook 비용 가드레일 패턴을 이식해 PR·로컬 단계에서 Cloud Run 유휴 과금, VPC 커넥터,
#   GPU/GKE 노드풀 추가, 월 15,000 KRW($10) 예산 상한 해제를 Fail-Closed로 즉시 차단한다.
# [동작] 입력: infra/terraform/*.tf ->
#   처리: deploy_mode=serverless, capacity_tier=tier0, max_instances<=3, min=0/cpu_idle=true,
#   금지 리소스 부재, INCLUDE_ALL_CREDITS 및 월 예산 상한 검증 -> 출력: PASS/FAIL 및 종료 코드 0/1.
# [확인] python3 -B infra/terraform/check_cost_guardrails.py 및 tests/unit/test_ops_and_rollback.py.
# [한계] 동적 아웃바운드 트래픽 과금은 google_billing_budget 경보와 check_deploy_status.py 고아 자원 감사로 보완한다.

"""Offline Fail-Closed Terraform static cost guardrail verifier for basisbook."""

from __future__ import annotations

import pathlib
import re
import sys

MAX_CLOUD_RUN_INSTANCES = 3
MAX_DEFAULT_BUDGET_KRW = 15000


def evaluate_terraform_cost_guardrails(terraform_dir: pathlib.Path) -> list[str]:
    """Inspect infra/terraform/*.tf files and return a list of cost guardrail violations."""
    variables_tf = (terraform_dir / "variables.tf").read_text(encoding="utf-8")
    cloudrun_tf = (terraform_dir / "cloudrun.tf").read_text(encoding="utf-8")
    iam_wif_tf = (terraform_dir / "iam_wif.tf").read_text(encoding="utf-8")
    all_tf = "\n".join(path.read_text(encoding="utf-8") for path in sorted(terraform_dir.glob("*.tf")))
    errors: list[str] = []

    deploy_mode_match = re.search(r'variable\s+"deploy_mode"[^}]*default\s*=\s*"([^"]+)"', variables_tf, re.S)
    if not deploy_mode_match or deploy_mode_match.group(1) != "serverless":
        errors.append("deploy_mode default must stay 'serverless' (pay-per-request scale-to-zero)")

    tier_match = re.search(r'variable\s+"capacity_tier"[^}]*default\s*=\s*"([^"]+)"', variables_tf, re.S)
    if not tier_match or tier_match.group(1) != "tier0":
        errors.append("capacity_tier default must stay 'tier0' under the $10 monthly cost cap")

    max_inst_match = re.search(r'variable\s+"cloud_run_max_instances"[^}]*default\s*=\s*(\d+)', variables_tf, re.S)
    if not max_inst_match or int(max_inst_match.group(1)) > MAX_CLOUD_RUN_INSTANCES:
        errors.append(f"cloud_run_max_instances default must be <= {MAX_CLOUD_RUN_INSTANCES}")

    cloudrun_clean = re.sub(r"#.*", "", cloudrun_tf)
    if not re.search(r"min_instance_count\s*=\s*(?:0\b|local\.effective_min_instances\b)", cloudrun_clean):
        errors.append("Cloud Run min_instance_count must bind to 0 or local.effective_min_instances")
    if not re.search(r"cpu_idle\s*=\s*(?:true\b|local\.effective_cpu_idle\b)", cloudrun_clean):
        errors.append("Cloud Run cpu_idle must bind to true or local.effective_cpu_idle")

    for forbidden_pattern, reason in (
        (r'resource\s+"google_vpc_access_connector"', "google_vpc_access_connector forbidden under Tier 0 cap"),
        (r'resource\s+"google_container_node_pool"', "google_container_node_pool forbidden under Tier 0 cap"),
        (r"guest_accelerator", "GPU guest_accelerator forbidden under Tier 0 cap"),
    ):
        if re.search(forbidden_pattern, all_tf):
            errors.append(reason)

    if 'credit_types_treatment = "INCLUDE_ALL_CREDITS"' not in iam_wif_tf:
        errors.append("google_billing_budget must set credit_types_treatment = 'INCLUDE_ALL_CREDITS'")

    budget_match = re.search(r'variable\s+"monthly_budget_amount"[^}]*default\s*=\s*(\d+)', variables_tf, re.S)
    if not budget_match or int(budget_match.group(1)) > MAX_DEFAULT_BUDGET_KRW:
        errors.append(f"monthly_budget_amount default must be <= {MAX_DEFAULT_BUDGET_KRW} KRW")

    return errors


def main() -> int:
    """Run offline Terraform cost guardrail checks."""
    terraform_dir = pathlib.Path(__file__).resolve().parent
    violations = evaluate_terraform_cost_guardrails(terraform_dir)
    if violations:
        for violation in violations:
            print(f"[COST GATE FAIL] {violation}", file=sys.stderr)
        return 1
    print(
        "[COST GATE PASS] basisbook Terraform static guardrails verified "
        "(deploy_mode=serverless, capacity_tier=tier0, min=0/cpu_idle=true/max<=3, "
        "no VPC connector/GPU/node_pool, INCLUDE_ALL_CREDITS <= 15,000 KRW budget)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
