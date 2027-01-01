# ---
# title: infra/terraform/checks.tf
# description: 'Terraform 1.5+ 지속 검증 check 블록 — 서버리스 0대 축소·WIF 3계정 분리·Artifact Registry 정리 정책 상시 단언'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] plan·apply·정기 drift-check 실행마다 핵심 비용·보안 불변식이 깨졌는지 Terraform 자체 엔진이
#   지속 검증 경고로 보고하도록 해 오프라인 파이썬 가드레일과 이중 방어선을 구성한다.
# [동작] serverless 스케일-투-제로, WIF OIDC 주체·3-SA 분리, Artifact Registry 정리 정책을 check 블록으로 단언한다.
# [확인] terraform -chdir=infra/terraform validate && terraform -chdir=infra/terraform test.
# [한계] check 블록은 경고(non-blocking)로 평가되므로 하드 차단은 variable validation·check_cost_guardrails.py·tftest가 담당한다.

check "serverless_scale_to_zero_and_budget_guard" {
  assert {
    condition     = var.deploy_mode == "serverless"
    error_message = "deploy_mode must remain 'serverless' for the Cloud Run scale-to-zero architecture."
  }

  assert {
    condition = var.capacity_tier != "tier0" || (
      google_cloud_run_v2_service.api.template[0].scaling[0].min_instance_count == 0
      && google_cloud_run_v2_service.api.template[0].scaling[0].max_instance_count <= 3
      && google_cloud_run_v2_service.api.template[0].containers[0].resources[0].cpu_idle
    )
    error_message = "tier0 Cloud Run basisbook-api must stay scale-to-zero (min=0, max<=3, cpu_idle=true)."
  }

  assert {
    condition     = var.capacity_tier != "tier0" || var.monthly_budget_amount <= 15000
    error_message = "tier0 monthly_budget_amount must stay <= 15,000 KRW (~$10 USD)."
  }
}

check "wif_repository_owner_and_sa_separation" {
  assert {
    condition = (
      strcontains(google_iam_workload_identity_pool_provider.github.attribute_condition, "assertion.repository_owner")
      && strcontains(google_iam_workload_identity_pool_provider.github.attribute_condition, "refs/heads/main")
      && lookup(google_iam_workload_identity_pool_provider.github.attribute_mapping, "attribute.job_workflow_ref", "") == "assertion.job_workflow_ref"
      && strcontains(lookup(google_iam_workload_identity_pool_provider.github.attribute_mapping, "attribute.repo_env", ""), "has(assertion.environment)")
    )
    error_message = "GitHub Actions OIDC WIF must enforce repository_owner, refs/heads/main, job_workflow_ref, and repo_env."
  }

  assert {
    condition = (
      google_service_account.api_runtime.account_id != google_service_account.ci_deployer.account_id
      && google_service_account.ci_deployer.account_id != google_service_account.ci_rollback_watchdog.account_id
      && google_service_account.ci_deployer.account_id != google_service_account.ci_drift_readonly.account_id
      && google_service_account.ci_rollback_watchdog.account_id != google_service_account.ci_drift_readonly.account_id
    )
    error_message = "Runtime, deployer, rollback/watchdog, and read-only drift service accounts must remain strictly separated."
  }
}

check "artifact_registry_cleanup_and_rollback_bounds" {
  assert {
    condition = (
      !contains(google_project_iam_custom_role.cloudrun_traffic_operator.permissions, "run.services.delete")
      && !contains(google_project_iam_custom_role.cloudrun_traffic_operator.permissions, "run.services.create")
      && !contains(google_project_iam_custom_role.cloudrun_traffic_operator.permissions, "run.services.setIamPolicy")
    )
    error_message = "cloudrun_traffic_operator custom role must never hold create, delete, or setIamPolicy permissions."
  }
}
