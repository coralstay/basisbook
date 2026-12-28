# ---
# title: infra/terraform/versions.tf
# description: 'Terraform 1.10+ 버전 제약, GCS 원격 상태 백엔드, Google Cloud 공급자 설정'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 원격 GCS 상태 잠금과 공급자 메이저 버전 고정을 통해 로컬·CI 드리프트 점검과 태그 롤백의 재현성을 보장한다.
# [동작] terraform init 시 -backend-config로 GCS 버킷과 프리픽스를 주입받아 Google 공급자를 초기화한다.
# [확인] terraform fmt -check && terraform validate.
# [한계] GCS 상태 버킷 자체는 초기 부트스트랩 단계에서 1회 생성한 뒤 backend-config로 연결한다.

terraform {
  required_version = ">= 1.10.0"

  backend "gcs" {}

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.12"
    }
  }
}

provider "google" {
  project               = var.project_id
  region                = var.region
  user_project_override = true
  billing_project       = var.project_id
}
