# ---
# title: infra/terraform/variables.tf
# description: 'basisbook Google Cloud Run v2 서버리스(tier0 $10 예산 가드레일) 입력 변수 및 검증 제약 정의'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 기본값을 스케일-투-제로(min=0, max<=3, cpu_idle=true, 월 예산 상한 15,000 KRW/$10)로 고정하고
#   과금 폭주 변수를 선언 단계 validation 블록으로 차단한다.
# [동작] 입력: -var 또는 tfvars -> 처리: 타입·허용값 검증 -> 출력: Terraform 리소스 참조 변수.
# [확인] python3 infra/terraform/check_cost_guardrails.py 및 terraform validate.
# [한계] 상용 트래픽 확장(tier1/tier2)은 별도 tfvars와 예산 승인 후 단계적으로 활성화한다.

variable "project_id" {
  description = "Google Cloud Platform 프로젝트 ID"
  type        = string
  default     = "basisbook-coralstay"
}

variable "region" {
  description = "Google Cloud Platform 배포 리전 (서울)"
  type        = string
  default     = "asia-northeast3"
}

variable "github_repository" {
  description = "Workload Identity Federation을 바인딩할 GitHub 저장소 (owner/repo)"
  type        = string
  default     = "coralstay/basisbook"
}

variable "deploy_mode" {
  description = "배포 모드 (기본값 serverless: Cloud Run v2 스케일-투-제로)"
  type        = string
  default     = "serverless"

  validation {
    condition     = contains(["serverless"], var.deploy_mode)
    error_message = "deploy_mode must be 'serverless' under the Tier 0 cost guardrail."
  }
}

variable "capacity_tier" {
  description = "용량 등급 (tier0 기본: $0~$10 스케일-투-제로, tier1: 상용 표준)"
  type        = string
  default     = "tier0"

  validation {
    condition     = contains(["tier0", "tier1"], var.capacity_tier)
    error_message = "capacity_tier must be 'tier0' or 'tier1'."
  }
}

variable "api_image" {
  description = "초기 Cloud Run v2 부트스트랩 컨테이너 이미지 (이후 배포는 deploy-cloudrun.yml이 불변 @sha256으로 관리)"
  type        = string
  default     = "us-docker.pkg.dev/cloudrun/container/hello"
}

variable "cloud_run_max_instances" {
  description = "Cloud Run v2 최대 인스턴스 상한 (tier0 기본 3대 이하)"
  type        = number
  default     = 3

  validation {
    condition     = var.cloud_run_max_instances >= 1 && var.cloud_run_max_instances <= 10
    error_message = "cloud_run_max_instances must be between 1 and 10."
  }
}

variable "cloud_run_deletion_protection" {
  description = "Cloud Run 서비스 삭제 보호 (상용 전환 시 true 활성화)"
  type        = bool
  default     = false
}

variable "enable_public_docs" {
  description = "OpenAPI(/openapi.json, /docs) 공개 여부"
  type        = bool
  default     = true
}

variable "tfstate_bucket" {
  description = "원격 Terraform 상태 GCS 버킷명 (읽기 전용 drift SA 권한 부여용)"
  type        = string
  default     = ""
}

variable "billing_account_id" {
  description = "Google Cloud 청구 계정 ID (예산 가드 및 드리프트 감사 바인딩)"
  type        = string
  default     = ""
}

variable "budget_currency" {
  description = "월 예산 경보 통화 (USD 또는 KRW)"
  type        = string
  default     = "KRW"
}

variable "monthly_budget_amount" {
  description = "월간 순지출 예산 경보 상한 (기본 15,000 KRW ≈ $10 USD)"
  type        = number
  default     = 15000

  validation {
    condition     = var.monthly_budget_amount > 0 && var.monthly_budget_amount <= 50000
    error_message = "monthly_budget_amount must stay within the budget guardrail (<= 50,000)."
  }
}

variable "alert_email" {
  description = "선택적 Google Cloud Monitoring 이메일 알림 수신처"
  type        = string
  default     = ""
}

variable "alert_webhook_url" {
  description = "선택적 Google Cloud Monitoring HTTPS 웹훅 알림 수신처"
  type        = string
  default     = ""
  sensitive   = true

  validation {
    condition     = var.alert_webhook_url == "" || can(regex("^https://[^\\s/]+", var.alert_webhook_url))
    error_message = "alert_webhook_url must be empty or use strict https:// transport."
  }
}
