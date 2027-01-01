# ---
# title: infra/terraform/.tflint.hcl
# description: 'basisbook Terraform 오프라인 TFLint 권장 규칙셋 및 변수 타입·문서화·미사용 선언 차단 설정'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 외부 클라우드 자격 증명 없이 오프라인에서 Terraform 선언 오류, 미사용 변수·로컬,
#   폐기 문법, 타입·설명 누락을 모든 CI 실행에서 선제 차단한다.
# [동작] TFLint 내장 terraform recommended 규칙셋과 핵심 정적 규칙을 활성화한다.
# [확인] ~/githubs/bin/tflint --chdir=infra/terraform.
# [한계] GCP 공급자별 실시간 쿼터·권한 오류는 terraform validate 및 drift-check.yml이 보완한다.

plugin "terraform" {
  enabled = true
  preset  = "recommended"
}

rule "terraform_unused_declarations" {
  enabled = true
}

rule "terraform_deprecated_interpolation" {
  enabled = true
}

rule "terraform_typed_variables" {
  enabled = true
}

rule "terraform_documented_variables" {
  enabled = true
}

rule "terraform_documented_outputs" {
  enabled = false
}

rule "terraform_standard_module_structure" {
  enabled = false
}

rule "terraform_required_version" {
  enabled = true
}

rule "terraform_required_providers" {
  enabled = true
}
