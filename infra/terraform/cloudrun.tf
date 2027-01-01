# ---
# title: infra/terraform/cloudrun.tf
# description: 'basisbook-api Google Cloud Run v2 스케일-투-제로 서버리스 서비스(min=0, cpu_idle=true, ignore_changes 드리프트 방지)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] Python 3.12 FastAPI 서비스를 월 $0~$10 스케일-투-제로 서버리스로 배포하고,
#   카나리·블루그린·태그 롤백 워크플로가 트래픽·이미지를 교체해도 Terraform 드리프트(PLAN_RC=2)가 발생하지 않게 보호한다.
# [동작] google_cloud_run_v2_service.api + 공개 invoker + /health 프로브 + lifecycle.ignore_changes 선언.
# [확인] terraform validate, check_cost_guardrails.py, scripts/check_deploy_status.py.
# [한계] 상용 인증(JWT/IAM)이 필요한 고객 전용 엔드포인트는 2단계에서 테넌트 인증 미들웨어로 분리한다.

locals {
  effective_min_instances = var.capacity_tier == "tier1" ? 1 : 0
  effective_max_instances = var.capacity_tier == "tier1" ? 10 : var.cloud_run_max_instances
  effective_cpu_idle      = var.capacity_tier == "tier1" ? false : true
}

resource "google_cloud_run_v2_service" "api" {
  project             = var.project_id
  name                = "basisbook-api"
  location            = var.region
  ingress             = "INGRESS_TRAFFIC_ALL"
  deletion_protection = var.cloud_run_deletion_protection
  labels              = local.common_labels

  template {
    service_account                  = google_service_account.api_runtime.email
    timeout                          = "60s"
    max_instance_request_concurrency = 32
    session_affinity                 = true

    scaling {
      min_instance_count = local.effective_min_instances
      max_instance_count = local.effective_max_instances
    }

    containers {
      image = var.api_image

      ports {
        container_port = 8080
      }

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
        cpu_idle          = local.effective_cpu_idle
        startup_cpu_boost = true
      }

      env {
        name  = "BASISBOOK_ENVIRONMENT"
        value = "prod"
      }
      env {
        name  = "BASISBOOK_REQUIRE_NOTICE_ACK"
        value = "true"
      }
      env {
        name  = "BASISBOOK_ALLOW_OVERSEAS_LLM"
        value = "false"
      }
      env {
        name  = "BASISBOOK_PUBLIC_DOCS_ENABLED"
        value = tostring(var.enable_public_docs)
      }
      env {
        name  = "GCP_PROJECT_ID"
        value = var.project_id
      }

      startup_probe {
        http_get {
          path = "/health"
        }
        initial_delay_seconds = 2
        period_seconds        = 3
        failure_threshold     = 10
      }

      liveness_probe {
        http_get {
          path = "/health"
        }
        period_seconds    = 30
        failure_threshold = 3
      }
    }
  }

  lifecycle {
    ignore_changes = [
      client,
      client_version,
      template[0].revision,
      template[0].containers[0].image,
      template[0].containers[0].env,
      scaling,
      traffic,
    ]
  }

  depends_on = [google_project_service.required]
}

resource "google_cloud_run_v2_service_iam_member" "api_public_invoker" {
  # checkov:skip=CKV_GCP_102:basisbook-api is the public HTTPS gateway protected by FastAPI token-bucket rate limits and strict CSP/security headers
  project  = google_cloud_run_v2_service.api.project
  location = google_cloud_run_v2_service.api.location
  name     = google_cloud_run_v2_service.api.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
