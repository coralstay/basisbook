# ---
# title: infra/terraform/iam_wif.tf
# description: 'settlebook 3계정 최소 권한 GitHub Actions OIDC Workload Identity Federation 및 $10 월 예산 가드'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 장기 JSON 서비스 계정 키를 전면 배제하고, 배포(deployer)·비상 롤백/워치독(rollback)·읽기 전용 드리프트 감사(drift-ro)
#   3개 계정의 권한과 GitHub OIDC 주체 조건을 물리적으로 분리해 최소 권한 원칙을 강제한다.
# [동작] 런타임 SA 1개 + CI/CD WIF SA 3개 + 커스텀 Cloud Run 트래픽 역할 + GitHub OIDC 풀/공급자 +
#   INCLUDE_ALL_CREDITS 예산 경보(50%/80%/100%)를 선언한다.
# [확인] terraform validate, trivy config, check_cost_guardrails.py.
# [한계] GitHub Actions에는 Terraform 쓰기 권한을 부여하지 않으며, 인프라 apply·롤백 적용은 로컬 운영자 인증으로만 수행한다.

data "google_project" "current" {
  project_id = var.project_id
}

# Zero-secret runtime service account for basisbook-api on Cloud Run v2
resource "google_service_account" "api_runtime" {
  project      = var.project_id
  account_id   = "basisbook-api-runtime"
  display_name = "basisbook API Cloud Run Runtime Service Account"
  depends_on   = [google_project_service.required]
}

resource "google_project_iam_member" "api_runtime_roles" {
  for_each = toset([
    "roles/logging.logWriter",
    "roles/monitoring.metricWriter",
  ])
  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.api_runtime.email}"
}

# 1) ci_deployer: bound ONLY to GitHub Environments 'production' and 'development' on refs/heads/main
resource "google_service_account" "ci_deployer" {
  project      = var.project_id
  account_id   = "basisbook-ci-deployer"
  display_name = "basisbook GitHub Actions Image Builder and Deployer"
  depends_on   = [google_project_service.required]
}

resource "google_project_iam_member" "ci_deployer_roles" {
  for_each = toset([
    "roles/artifactregistry.writer",
    "roles/run.admin",
    "roles/monitoring.viewer",
  ])
  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.ci_deployer.email}"
}

resource "google_service_account_iam_member" "ci_deployer_act_as_runtime" {
  service_account_id = google_service_account.api_runtime.name
  role               = "roles/iam.serviceAccountUser"
  member             = "serviceAccount:${google_service_account.ci_deployer.email}"
}

# 2) ci_rollback_watchdog: custom minimal traffic-only role (zero create/delete/setIamPolicy rights)
resource "google_project_iam_custom_role" "cloudrun_traffic_operator" {
  project     = var.project_id
  role_id     = "basisbookCloudRunTrafficOperator"
  title       = "basisbook Cloud Run Traffic Operator"
  description = "Least-privilege role for canary-watchdog and emergency tag/revision rollback without create/delete/IAM mutation."
  permissions = [
    "resourcemanager.projects.get",
    "run.operations.get",
    "run.operations.list",
    "run.revisions.get",
    "run.revisions.list",
    "run.routes.get",
    "run.routes.list",
    "run.services.get",
    "run.services.list",
    "run.services.update",
  ]
  depends_on = [google_project_service.required]
}

resource "google_service_account" "ci_rollback_watchdog" {
  project      = var.project_id
  account_id   = "basisbook-ci-rollback"
  display_name = "basisbook GitHub Actions Rollback and Canary Watchdog"
  depends_on   = [google_project_service.required]
}

resource "google_project_iam_member" "ci_rollback_traffic_operator" {
  project = var.project_id
  role    = google_project_iam_custom_role.cloudrun_traffic_operator.name
  member  = "serviceAccount:${google_service_account.ci_rollback_watchdog.email}"
}

resource "google_project_iam_member" "ci_rollback_monitoring_viewer" {
  project = var.project_id
  role    = "roles/monitoring.viewer"
  member  = "serviceAccount:${google_service_account.ci_rollback_watchdog.email}"
}

resource "google_artifact_registry_repository_iam_member" "ci_rollback_artifact_reader" {
  project    = var.project_id
  location   = google_artifact_registry_repository.docker.location
  repository = google_artifact_registry_repository.docker.name
  role       = "roles/artifactregistry.reader"
  member     = "serviceAccount:${google_service_account.ci_rollback_watchdog.email}"
}

resource "google_service_account_iam_member" "ci_rollback_act_as_runtime" {
  service_account_id = google_service_account.api_runtime.name
  role               = "roles/iam.serviceAccountUser"
  member             = "serviceAccount:${google_service_account.ci_rollback_watchdog.email}"
}

# 3) ci_drift_readonly: strictly read-only auditor (drift-check, rollout status, terraform-ref-rollback plan)
resource "google_service_account" "ci_drift_readonly" {
  project      = var.project_id
  account_id   = "basisbook-ci-drift-ro"
  display_name = "basisbook GitHub Actions Read-Only Drift and Status Auditor"
  depends_on   = [google_project_service.required]
}

resource "google_project_iam_member" "ci_drift_readonly_roles" {
  for_each = toset([
    "roles/artifactregistry.reader",
    "roles/run.viewer",
    "roles/monitoring.viewer",
    "roles/logging.viewer",
    "roles/iam.securityReviewer",
    "roles/iam.workloadIdentityPoolViewer",
    "roles/compute.viewer",
    "roles/container.viewer",
    "roles/vpcaccess.viewer",
    "roles/cloudsql.viewer",
    "roles/serviceusage.serviceUsageConsumer",
  ])
  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.ci_drift_readonly.email}"
}

resource "google_storage_bucket_iam_member" "ci_tfstate_reader" {
  count  = var.tfstate_bucket != "" ? 1 : 0
  bucket = var.tfstate_bucket
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.ci_drift_readonly.email}"
}

resource "google_billing_account_iam_member" "ci_billing_viewer" {
  count              = var.billing_account_id != "" ? 1 : 0
  billing_account_id = var.billing_account_id
  role               = "roles/billing.viewer"
  member             = "serviceAccount:${google_service_account.ci_drift_readonly.email}"
}

# Keyless GitHub Actions OIDC Workload Identity Pool & Provider
resource "google_iam_workload_identity_pool" "github" {
  project                   = var.project_id
  workload_identity_pool_id = "basisbook-github-pool"
  display_name              = "basisbook GitHub Actions Pool"
  depends_on                = [google_project_service.required]
}

resource "google_iam_workload_identity_pool_provider" "github" {
  # checkov:skip=CKV_GCP_125:attribute_condition restricts owner, exact repo, and refs/heads/main
  project                            = var.project_id
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github-oidc"
  display_name                       = "GitHub Actions OIDC Provider"

  attribute_mapping = {
    "google.subject"             = "assertion.sub"
    "attribute.repository_owner" = "assertion.repository_owner"
    "attribute.repository"       = "assertion.repository"
    "attribute.ref"              = "assertion.ref"
    "attribute.job_workflow_ref" = "assertion.job_workflow_ref"
    "attribute.repo_env"         = "assertion.repository + ':' + (has(assertion.environment) ? assertion.environment : '_none_')"
  }

  attribute_condition = "assertion.repository_owner == '${split("/", var.github_repository)[0]}' && assertion.repository == '${var.github_repository}' && assertion.ref == 'refs/heads/main'"

  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com"
  }
}

resource "google_service_account_iam_member" "github_wif_deployer_bindings" {
  for_each           = toset(["production", "development"])
  service_account_id = google_service_account.ci_deployer.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repo_env/${var.github_repository}:${each.value}"
}

resource "google_service_account_iam_member" "github_wif_rollback_env_binding" {
  service_account_id = google_service_account.ci_rollback_watchdog.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repo_env/${var.github_repository}:production-rollback"
}

resource "google_service_account_iam_member" "github_wif_watchdog_workflow_binding" {
  service_account_id = google_service_account.ci_rollback_watchdog.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.job_workflow_ref/${var.github_repository}/.github/workflows/canary-watchdog.yml@refs/heads/main"
}

resource "google_service_account_iam_member" "github_wif_drift_workflow_bindings" {
  for_each = toset([
    "drift-check.yml",
    "rollout-control.yml",
    "terraform-ref-rollback.yml",
  ])
  service_account_id = google_service_account.ci_drift_readonly.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.job_workflow_ref/${var.github_repository}/.github/workflows/${each.value}@refs/heads/main"
}

# Monthly Budget Guardrail (INCLUDE_ALL_CREDITS, 50% / 80% / 100%)
resource "google_billing_budget" "monthly_guard" {
  count           = var.billing_account_id != "" ? 1 : 0
  billing_account = var.billing_account_id
  display_name    = "basisbook Monthly Budget Guard"

  budget_filter {
    projects               = ["projects/${data.google_project.current.number}"]
    credit_types_treatment = "INCLUDE_ALL_CREDITS"
  }

  amount {
    specified_amount {
      currency_code = var.budget_currency
      units         = tostring(var.monthly_budget_amount)
    }
  }

  threshold_rules {
    threshold_percent = 0.5
  }
  threshold_rules {
    threshold_percent = 0.8
  }
  threshold_rules {
    threshold_percent = 1.0
  }

  dynamic "all_updates_rule" {
    for_each = length(local.alert_notification_channels) > 0 ? [1] : []
    content {
      monitoring_notification_channels = local.alert_notification_channels
      disable_default_iam_recipients   = false
    }
  }
}
