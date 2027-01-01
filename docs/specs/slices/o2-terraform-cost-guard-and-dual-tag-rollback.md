---
title: 'O2. 로컬 전용 런처 · Tier 0 $10 비용 가드 · 이중 서명 태그 롤백'
description: '기본 실행은 로컬 127.0.0.1:8000($0) 및 옵트인 macOS LaunchAgent로 유지하고, 클라우드 Terraform 구성은 월 $10 가드레일·tflint·terraform test·app-prod/infra-prod 이중 서명 태그 롤백으로 상시 무결성을 검증한다.'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# O2. 로컬 전용 런처 · Tier 0 $10 비용 가드 · 이중 서명 태그 롤백

<!-- [왜] 기본 실행은 로컬 127.0.0.1:8000($0) 및 옵트인 macOS LaunchAgent로 유지하고, 클라우드 Terraform 구성은 월 $10 가드레일·tflint·terraform test·app-prod/infra-prod 이중 서명 태그 롤백으로 상시 무결성을 검증한다. -->
<!-- [동작] 액터(A13~A14)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->
<!-- [확인] make check-terraform-cost && make check-terraform-format && python3 -B -m unittest scripts/test_ops_and_rollback.py -v. -->
<!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->

> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)

## 1. 슬라이스 요약 및 경계

- **슬라이스 ID · 관점**: `O2` (`operations_cicd`)
- **관여 액터**: `A13~A14`
- **연관 유즈케이스**: `OPS-04`, `OPS-05`, `OPS-06`, `OPS-07`
- **API / 진입 경로**: 백엔드·운영 CLI 및 워크플로 전용 (HTTP 라우트 없음)
- **핵심 요약**: 기본 실행은 로컬 127.0.0.1:8000($0) 및 옵트인 macOS LaunchAgent로 유지하고, 클라우드 Terraform 구성은 월 $10 가드레일·tflint·terraform test·app-prod/infra-prod 이중 서명 태그 롤백으로 상시 무결성을 검증한다.

## 2. 5단계 실행 흐름

1. 로컬 127.0.0.1:8000 기본 실행(클라우드 $0 유휴)
2. Terraform fmt · validate · test · tflint
3. 오프라인 $10 서버리스 비용 가드
4. app-prod-* / infra-prod-* 이중 태그 분리
5. 보호 자원 삭제 차단 · 10~20초 롤백

## 3. 핵심 진입 코드 파일

- [`infra/terraform/check_cost_guardrails.py`](../../../infra/terraform/check_cost_guardrails.py)
- [`scripts/app_tag_rollback.py`](../../../scripts/app_tag_rollback.py)
- [`scripts/terraform_tag_rollback.py`](../../../scripts/terraform_tag_rollback.py)
- [`scripts/check_terraform_plan_safety.py`](../../../scripts/check_terraform_plan_safety.py)
- [`scripts/manage_local_launchagent.py`](../../../scripts/manage_local_launchagent.py)

## 4. 정형 검증 · 테스트 근거 및 재현 명령

- `check_cost_guardrails.py`
- `test_ops_and_rollback.py`
- `test_manage_local_launchagent.py`

```bash
make check-terraform-cost && make check-terraform-format && python3 -B -m unittest scripts/test_ops_and_rollback.py -v
```
