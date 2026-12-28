# ---
# title: infra/terraform/outputs.tf
# description: 'GitHub Actions 시크릿 등록 및 라이브 프로브 검증용 Terraform 출력값 정의'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] terraform apply 완료 직후 Cloud Run 서비스 URL, WIF 공급자 리소스명, 3개 최소 권한 SA 이메일,
#   Artifact Registry 경로를 오타 없이 GitHub Secrets에 연결하기 위해 명시적 출력을 제공한다.
# [동작] 각 리소스 속성을 출력값으로 노출한다.
# [확인] terraform output -json.
# [한계] 민감 시크릿은 생성하지 않으므로 모든 출력값은 비민감 리소스 식별자다.

output "api_service_url" {
  description = "공개 Cloud Run v2 basisbook-api HTTPS URL"
  value       = google_cloud_run_v2_service.api.uri
}

output "artifact_registry_url" {
  description = "Artifact Registry Docker 저장소 경로"
  value       = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.docker.repository_id}"
}

output "workload_identity_provider" {
  description = "GitHub Actions Secret GCP_WORKLOAD_IDENTITY_PROVIDER 값"
  value       = google_iam_workload_identity_pool_provider.github.name
}

output "ci_deployer_service_account" {
  description = "GitHub Actions Secret GCP_DEPLOYER_SERVICE_ACCOUNT 값"
  value       = google_service_account.ci_deployer.email
}

output "ci_rollback_service_account" {
  description = "GitHub Actions Secret GCP_ROLLBACK_SERVICE_ACCOUNT 값"
  value       = google_service_account.ci_rollback_watchdog.email
}

output "ci_drift_service_account" {
  description = "GitHub Actions Secret GCP_DRIFT_SERVICE_ACCOUNT 값"
  value       = google_service_account.ci_drift_readonly.email
}
