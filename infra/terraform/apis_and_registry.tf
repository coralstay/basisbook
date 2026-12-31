# ---
# title: infra/terraform/apis_and_registry.tf
# description: '필수 GCP 서비스 API 활성화 및 Artifact Registry Docker 저장소(최근 10개 보존 정리 정책 포함)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] Cloud Run v2, Artifact Registry, WIF OIDC, Monitoring, Billing Budget에 필요한 API만 최소 활성화하고
#   컨테이너 이미지 저장 비용 누수를 막기 위해 최근 10개 버전 보존 정리 정책을 적용한다.
# [동작] google_project_service 활성화 -> Artifact Registry Docker 저장소 및 정리 정책 생성.
# [확인] terraform validate 및 check_cost_guardrails.py.
# [한계] disable_on_destroy = false로 설정해 롤백·재적용 시 프로젝트 API 비활성화 사고를 방지한다.

locals {
  common_labels = {
    app        = "basisbook"
    managed_by = "terraform"
    tier       = var.capacity_tier
  }

  required_apis = toset([
    "artifactregistry.googleapis.com",
    "billingbudgets.googleapis.com",
    "cloudresourcemanager.googleapis.com",
    "iam.googleapis.com",
    "iamcredentials.googleapis.com",
    "logging.googleapis.com",
    "monitoring.googleapis.com",
    "run.googleapis.com",
    "serviceusage.googleapis.com",
  ])
}

resource "google_project_service" "required" {
  for_each           = local.required_apis
  project            = var.project_id
  service            = each.value
  disable_on_destroy = false
}

resource "google_artifact_registry_repository" "docker" {
  project       = var.project_id
  location      = var.region
  repository_id = "basisbook"
  description   = "basisbook immutable container image repository (SHA-256 digest deployments)"
  format        = "DOCKER"
  labels        = local.common_labels

  cleanup_policies {
    id     = "keep-recent-10-versions"
    action = "KEEP"
    most_recent_versions {
      keep_count = 10
    }
  }

  cleanup_policies {
    id     = "delete-aged-beyond-keep-10"
    action = "DELETE"
    condition {
      tag_state  = "ANY"
      older_than = "604800s"
    }
  }

  depends_on = [google_project_service.required]
}
