# ---
# title: infra/terraform/tests/gcp_stack
# description: 'basisbook Google Cloud Platform Terraform 오프라인 목(mock) 단위 테스트 10종 — 스케일-투-제로·WIF 3계정 분리·예산·알림·음성 경계 검증'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 클라우드 자격 증명이나 실제 과금 없이 tier0 스케일-투-제로, tier1 확장, WIF 3계정 최소 권한 분리,
#   INCLUDE_ALL_CREDITS 예산 경보, 알림 채널 바인딩, 잘못된 변수 입력 차단을 CI마다 자동 검증한다.
# [동작] Terraform mock_provider "google" {}와 override_data로 정상 5종 + expect_failures 음성 5종의 plan 결과를 단언한다.
# [확인] terraform -chdir=infra/terraform test 및 .github/workflows/ci.yml 통과로 검증한다.
# [한계] 실제 GCP 프로젝트 권한·할당량·라이브 HTTPS 응답은 drift-check.yml과 scripts/check_deploy_status.py가 보완한다.

mock_provider "google" {}

override_data {
  target = data.google_project.current
  values = {
    number = "102938475601"
  }
}

override_resource {
  target          = google_service_account.api_runtime
  override_during = plan
  values = {
    email = "basisbook-api-runtime@basisbook-test.iam.gserviceaccount.com"
    name  = "projects/basisbook-test/serviceAccounts/basisbook-api-runtime@basisbook-test.iam.gserviceaccount.com"
  }
}

override_resource {
  target          = google_service_account.ci_deployer
  override_during = plan
  values = {
    email = "basisbook-ci-deployer@basisbook-test.iam.gserviceaccount.com"
    name  = "projects/basisbook-test/serviceAccounts/basisbook-ci-deployer@basisbook-test.iam.gserviceaccount.com"
  }
}

override_resource {
  target          = google_service_account.ci_rollback_watchdog
  override_during = plan
  values = {
    email = "basisbook-ci-rollback@basisbook-test.iam.gserviceaccount.com"
    name  = "projects/basisbook-test/serviceAccounts/basisbook-ci-rollback@basisbook-test.iam.gserviceaccount.com"
  }
}

override_resource {
  target          = google_service_account.ci_drift_readonly
  override_during = plan
  values = {
    email = "basisbook-ci-drift-ro@basisbook-test.iam.gserviceaccount.com"
    name  = "projects/basisbook-test/serviceAccounts/basisbook-ci-drift-ro@basisbook-test.iam.gserviceaccount.com"
  }
}

variables {
  project_id = "basisbook-test"
  region     = "asia-northeast3"
}

run "serverless_tier0_defaults_and_wif_separation" {
  command = plan

  assert {
    condition = (
      google_cloud_run_v2_service.api.name == "basisbook-api"
      && google_cloud_run_v2_service.api.ingress == "INGRESS_TRAFFIC_ALL"
      && google_cloud_run_v2_service.api.template[0].scaling[0].min_instance_count == 0
      && google_cloud_run_v2_service.api.template[0].scaling[0].max_instance_count == 3
      && google_cloud_run_v2_service.api.template[0].containers[0].resources[0].cpu_idle
      && google_cloud_run_v2_service.api.template[0].containers[0].resources[0].startup_cpu_boost
      && !google_cloud_run_v2_service.api.deletion_protection
    )
    error_message = "tier0 기본 Cloud Run은 min=0, max=3, cpu_idle=true, startup_cpu_boost=true, deletion_protection=false여야 합니다."
  }

  assert {
    condition = (
      one([for env_item in google_cloud_run_v2_service.api.template[0].containers[0].env : env_item.value if env_item.name == "BASISBOOK_REQUIRE_NOTICE_ACK"]) == "true"
      && one([for env_item in google_cloud_run_v2_service.api.template[0].containers[0].env : env_item.value if env_item.name == "BASISBOOK_ALLOW_OVERSEAS_LLM"]) == "false"
      && one([for env_item in google_cloud_run_v2_service.api.template[0].containers[0].env : env_item.value if env_item.name == "BASISBOOK_PUBLIC_DOCS_ENABLED"]) == "true"
    )
    error_message = "Cloud Run 기본 법규 환경변수(REQUIRE_NOTICE_ACK=true, ALLOW_OVERSEAS_LLM=false)가 유지되어야 합니다."
  }

  assert {
    condition = (
      google_service_account.api_runtime.account_id != google_service_account.ci_deployer.account_id
      && google_service_account.ci_deployer.account_id != google_service_account.ci_rollback_watchdog.account_id
      && google_service_account.ci_deployer.account_id != google_service_account.ci_drift_readonly.account_id
      && google_service_account.ci_rollback_watchdog.account_id != google_service_account.ci_drift_readonly.account_id
      && !contains(google_project_iam_custom_role.cloudrun_traffic_operator.permissions, "run.services.delete")
      && !contains(google_project_iam_custom_role.cloudrun_traffic_operator.permissions, "run.services.create")
      && !contains(google_project_iam_custom_role.cloudrun_traffic_operator.permissions, "run.services.setIamPolicy")
      && contains(keys(google_service_account_iam_member.github_wif_drift_workflow_bindings), "drift-check.yml")
      && contains(keys(google_service_account_iam_member.github_wif_drift_workflow_bindings), "terraform-ref-rollback.yml")
      && length(google_billing_budget.monthly_guard) == 0
      && length(google_storage_bucket_iam_member.ci_tfstate_reader) == 0
    )
    error_message = "런타임·배포·롤백·드리프트 4개 서비스 계정이 분리되고 롤백 역할은 생성/삭제/IAM 변조 권한이 없어야 합니다."
  }
}

run "tier1_capacity_scaling_profile" {
  command = plan

  variables {
    capacity_tier                 = "tier1"
    cloud_run_deletion_protection = true
    enable_public_docs            = false
  }

  assert {
    condition = (
      google_cloud_run_v2_service.api.template[0].scaling[0].min_instance_count == 1
      && google_cloud_run_v2_service.api.template[0].scaling[0].max_instance_count == 10
      && !google_cloud_run_v2_service.api.template[0].containers[0].resources[0].cpu_idle
      && google_cloud_run_v2_service.api.deletion_protection
      && one([for env_item in google_cloud_run_v2_service.api.template[0].containers[0].env : env_item.value if env_item.name == "BASISBOOK_PUBLIC_DOCS_ENABLED"]) == "false"
    )
    error_message = "tier1 전환 시 min=1, max=10, cpu_idle=false, 삭제 보호 및 공개 문서 비활성이 반영되어야 합니다."
  }
}

run "billing_budget_and_drift_tfstate_iam" {
  command = plan

  variables {
    billing_account_id    = "011993-8376E4-60BCF2"
    budget_currency       = "KRW"
    monthly_budget_amount = 15000
    tfstate_bucket        = "basisbook-test-tfstate"
  }

  assert {
    condition = (
      length(google_billing_budget.monthly_guard) == 1
      && google_billing_budget.monthly_guard[0].budget_filter[0].credit_types_treatment == "INCLUDE_ALL_CREDITS"
      && google_billing_budget.monthly_guard[0].amount[0].specified_amount[0].currency_code == "KRW"
      && google_billing_budget.monthly_guard[0].amount[0].specified_amount[0].units == "15000"
      && length(google_billing_account_iam_member.ci_billing_viewer) == 1
      && google_billing_account_iam_member.ci_billing_viewer[0].role == "roles/billing.viewer"
      && length(google_storage_bucket_iam_member.ci_tfstate_reader) == 1
      && google_storage_bucket_iam_member.ci_tfstate_reader[0].role == "roles/storage.objectViewer"
    )
    error_message = "결제 계정·상태 버킷 지정 시 INCLUDE_ALL_CREDITS 예산 경보와 ci_drift_readonly 읽기 전용 권한이 생성되어야 합니다."
  }
}

run "monitoring_notification_channels_and_budget_routing" {
  command = plan

  variables {
    billing_account_id    = "011993-8376E4-60BCF2"
    monthly_budget_amount = 15000
    alert_email           = "ops@example.com"
    alert_webhook_url     = "https://hooks.example.com/services/basisbook"
  }

  assert {
    condition = (
      length(google_monitoring_notification_channel.email) == 1
      && google_monitoring_notification_channel.email[0].type == "email"
      && length(google_monitoring_notification_channel.webhook) == 1
      && google_monitoring_notification_channel.webhook[0].type == "webhook_tokenauth"
      && length(google_monitoring_alert_policy.cloudrun_5xx_spike.notification_channels) == 2
      && length(google_monitoring_alert_policy.cloudrun_high_latency.notification_channels) == 2
      && length(google_monitoring_alert_policy.api_severe_errors.notification_channels) == 2
      && length(google_billing_budget.monthly_guard[0].all_updates_rule) == 1
    )
    error_message = "이메일·HTTPS 웹훅 지정 시 알림 채널 2종이 모든 경보 정책과 예산 규칙에 연결되어야 합니다."
  }
}

run "artifact_registry_cleanup_policy_and_dashboard" {
  command = plan

  assert {
    condition = (
      length([for policy in google_artifact_registry_repository.docker.cleanup_policies : policy if policy.action == "KEEP"]) == 1
      && length([for policy in google_artifact_registry_repository.docker.cleanup_policies : policy if policy.action == "DELETE"]) == 1
      && google_monitoring_dashboard.basisbook_ops.project == "basisbook-test"
    )
    error_message = "Artifact Registry KEEP/DELETE 정리 정책과 4대 황금 신호 대시보드가 선언되어야 합니다."
  }
}

run "reject_unknown_deploy_mode" {
  command = plan

  variables {
    deploy_mode = "gke"
  }

  expect_failures = [
    var.deploy_mode,
  ]
}

run "reject_unknown_capacity_tier" {
  command = plan

  variables {
    capacity_tier = "tier99"
  }

  expect_failures = [
    var.capacity_tier,
  ]
}

run "reject_excessive_cloud_run_max_instances" {
  command = plan

  variables {
    cloud_run_max_instances = 25
  }

  expect_failures = [
    var.cloud_run_max_instances,
  ]
}

run "reject_excessive_monthly_budget" {
  command = plan

  variables {
    monthly_budget_amount = 100000
  }

  expect_failures = [
    var.monthly_budget_amount,
  ]
}

run "reject_plaintext_alert_webhook_url" {
  command = plan

  variables {
    alert_webhook_url = "http://insecure.example.com/hook"
  }

  expect_failures = [
    var.alert_webhook_url,
  ]
}
