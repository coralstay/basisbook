---
title: 01. 순수 도메인 모델 · 수치 비교 정책 · 14개 포트 계약
description: '외부 라이브러리 의존성이 0개인 basisbook 순수 도메인 코어의 줄 번호 역추적, 불변식, 1줄 파괴 반증 실험 및 자가 점검 문항 5선'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# 01. 순수 도메인 모델 · 수치 비교 정책 · 14개 포트 계약

<!-- [왜] 에이전트 오케스트레이션이나 데이터베이스 코드를 작성하기 전에, 절대 깨지면 안 되는 수치 정합성과 권한 경계를 외부 의존성 0개인 순수 파이썬으로 먼저 학습·고정한다. -->
<!-- [동작] models.py, comparison_policy.py, claim_verification_policy.py, control_guard_policy.py, control_ports.py의 줄 번호 역추적 표, 1줄 파괴 반증 실험, 자가 점검 문항 5선을 정리한다. -->
<!-- [확인] PYTHONPATH=src python3 -B -m unittest discover -s tests/unit -p "test_*.py" -v 및 make sync-docs-and-evidence. -->
<!-- [한계] 마크다운 보고서에서 DraftNumericClaim을 추출하는 구문 파서는 2단계 어댑터에서 연결한다. -->

> 외부 라이브러리 의존성 `0`개인 순수 코어에서 수치 비교 오류, 환각 숫자 통과, 예산 폭주, 타 테넌트 권한 침해를 밀리초 단위 테스트로 반증한다.

## 1. 파일·줄 번호 역추적 지도

| 모듈 | 핵심 심볼과 줄 위치 | 보호하는 불변식 |
| :--- | :--- | :--- |
| [`models.py`](../../src/basisbook/domain/models.py#L64-L120) | `SourceLocation` · `NumericFactRecord.normalized_base_decimal()` | 이진 부동소수점(`float`) 금지, 모든 수치 사실에 원본 `SHA-256` 해시·페이지·표 좌표 필수 부착 |
| [`comparison_policy.py`](../../src/basisbook/domain/policies/comparison_policy.py#L51-L135) | `evaluate_comparison_compatibility` · `detect_conflicting_facts` | 단위·통화·기간 길이(5일 초과)·회계기준 불일치 차단 및 잠정치 대 확정치 충돌 탐지 |
| [`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py#L140-L175) | `verify_numeric_claims` | 보고서 초안의 모든 숫자가 원장(`fact_id`) 또는 샌드박스 계산(`calculation_id`)과 `Decimal` 정밀도로 일치해야만 `VERIFIED` 판정 |
| [`control_guard_policy.py`](../../src/basisbook/domain/policies/control_guard_policy.py#L36-L96) | `evaluate_budget_circuit_breaker` · `authorize_run_control_action` | 단계·토큰·비용·시간 상한 차단 및 교차 테넌트·무권한 승인 시그널 차단 |
| [`control_ports.py`](../../src/basisbook/domain/ports/control_ports.py#L33-L272) | `PORT_CONTRACTS` (14개 `Protocol`) | 12개 제어·문서 연구 계층이 외부 어댑터에 직접 의존하지 못하도록 포트 경계 고정 |

## 2. 반증 기반 1줄 파괴 실험 (학습 실습)

코드를 눈으로 읽는 대신 아래 1줄 파괴를 가설로 세우고 [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py)로 즉시 반증한다.

- **실험 F1 (통화 혼동 차단 반증)**: [`comparison_policy.py`](../../src/basisbook/domain/policies/comparison_policy.py#L68-L77)의 `currency_mismatch` 분기를 제거한 뒤 `make test-unit-domain`을 실행하면 `test_comparison_blocks_currency_period_and_basis_mismatch`가 실패한다.
- **실험 F2 (환각 숫자 유입 차단 반증)**: [`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py#L87-L94)에서 `referenced_fact_ids` 빈 값 검사를 제거하면 `test_claim_verifier_passes_grounded_facts_and_blocks_hallucinated_numbers`가 실패한다.
- **실험 F3 (교차 테넌트 승인 차단 반증)**: [`control_guard_policy.py`](../../src/basisbook/domain/policies/control_guard_policy.py#L73-L77)의 `actor_tenant_id != ownership_record.tenant_id` 검사를 제거하면 `test_budget_circuit_breaker_and_ownership_authorization`가 실패한다.
- **실험 F4 (도메인 순수성 오염 반증)**: [`models.py`](../../src/basisbook/domain/models.py#L18)에 `import pydantic`을 한 줄 넣으면 `test_domain_core_imports_only_stdlib_and_domain_modules`의 추상 구문 트리 검사가 즉시 차단한다.

## 3. 자가 점검 문항 5선

1. `NumericFactRecord`가 `exact_decimal_value`와 `scale_multiplier`를 별도 필드로 유지하는 이유는 무엇인가? (힌트: 원문 표기 `"1,200,000"`(단위: 백만원)과 `"1.5"`(단위: 조원)를 원문 손실 없이 동일 기준 단위로 비교하기 위함)
2. 두 문서의 기간 길이가 `365`일(연간)과 `90`일(분기)일 때 `evaluate_comparison_compatibility`는 어떤 사유 코드를 반환하는가? (`period_length_mismatch:365d!=90d`)
3. 보고서 초안에 `referenced_calculation_id`가 존재하지만 `claimed_decimal_value`가 샌드박스 `output_metrics`와 `0.01` 어긋나면 어떤 `ClaimVerificationStatus`가 반환되는가? (`VALUE_MISMATCH`)
4. 일반 분석가(`analyst`) 역할의 작업 소유자가 자신의 `run_id`를 **취소**할 때와 **고위험 도구를 승인**할 때 `authorize_run_control_action`의 판정은 어떻게 다른가? (취소는 허용, 승인은 `approver_role_required` 차단)
5. `domain/` 패키지에서 `fastapi`나 `langgraph`를 직접 가져오지 않고 `control_ports.py`의 `Protocol`만 두면 온보딩·테스트 관점에서 어떤 이점이 생기는가? (외부 인프라 없이 `0.01`초 안에 모든 수치·권한 불변식을 반증하고 어댑터를 교체할 수 있음)

- **이전 장**: [00. 전체 파일 의존성 역추적 해부도](00_full_dependency_blueprint.md) · **다음 장**: [02. 문서 파싱 · 불변 저장 · 수치 원장 · 격리 샌드박스](02_ingestion_ledger_and_sandbox.md)
