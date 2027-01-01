---
title: basisbook 컴플라이언스·법규·라이선스 검토 패키지 허브
description: '변호사·개인정보보호책임자·외부감사인 검토용 법령-코드 게이트 추적표, 이용약관/면책 초안, 개인정보/AI 거버넌스 초안, 오픈소스/저작권 준수 증명서 색인'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# `basisbook` 컴플라이언스 · 법규 · 라이선스 검토 허브 (`docs/legal/`)

<!-- [왜] 코드에 분산 구현된 법규 통제 게이트(개인정보 입구 422, 고영향 AI 422, 사전 고지 428, 금지명칭 차단, 15개 국가 전문자격사 핸드오프, SPDX 라이선스, 저작권 4등급)를 실제 서비스 개시 전 변호사·감사인이 한 번에 점검할 수 있도록 단일 검토 패키지로 묶는다. -->
<!-- [동작] 4종 컴플라이언스 초안 문서 목록과 법령 조항 대 코드 게이트·단위 테스트 1:1 추적 매트릭스를 제공한다. -->
<!-- [확인] tests/unit/test_privacy_and_compliance.py, scripts/check_license_policy.py, references/sync_references.py --check, make verify-gates-and-tests. -->
<!-- [한계] 본 디렉터리의 문서는 대외 서비스 개시 전 변호사·세무사·공인회계사·개인정보보호책임자 최종 검토를 위한 기술·정책 초안이며, 정식 법률 자문을 대체하지 않는다. -->

> 상위 문서 색인: [`docs/README.md`](../README.md) · 아키텍처 결정 정본: [`ADR-0002`](../adr/0002-master-decisions-and-v3-architecture.md) · OWASP 보안 감사: [`owasp-audit-report.md`](../security/owasp-audit-report.md)

## 1. 컴플라이언스 검토 문서 구성

| 문서 | 대상 검토자 | 핵심 내용 |
| :--- | :--- | :--- |
| [이용약관 · 비법정 참고 고지 · 15개 전문자격사 경계 초안](terms-and-disclaimer-draft.md) | 변호사 · 경영진 · 15개 전문자격사 | 비법정 참고 시뮬레이션 정의, 약관법 제7조 고의·중과실 유보, 표시광고법 제10조 산술 한정, 금지명칭 차단, 유상 알선 금지, `HTTP 428` 사전 고지 절차 |
| [개인정보 비수집 · 국외이전 통제 · 인공지능 거버넌스 초안](privacy-and-ai-governance-draft.md) | 개인정보보호책임자(CPO) · 보안 감사자 | 입구 `HTTP 422` 비반사 차단, Pydantic 원문 비반사 핸들러, 국외이전 제28조의8 차단, 5년 비식별 해시 원장(`UC-54`), 인공지능 기본법 제2조·제31조 통제 |
| [오픈소스 라이선스 · 외부 자료 저작권 4등급 준수 증명서](open-source-and-copyright-compliance.md) | 지식재산(IP) · 오픈소스 담당자 | 루트 `Apache-2.0` SHA-256 무결성, 런타임 25/25 허용 라이선스, 선택 의존성 `LGPL-3.0`/GCS 정책, 빌드 도구(`mermaid-cli` MIT·`canary-rollout-lab` CI 경계), `references/` 4등급 저작권 위생 |

---

## 2. 대한민국 법령 · 표준 대 코드 게이트 1:1 추적 매트릭스

| 적용 법령 · 규제 | 핵심 의무 · 금지 사항 | 구현 코드 게이트 | 자동 검증 근거 |
| :--- | :--- | :--- | :--- |
| **개인정보 보호법** 제23조·제24조·제24조의2 | 주민등록번호·외국인등록번호·여권·운전면허·건강진단 민감정보 수집 차단 및 원문 미반사 | [`privacy_guard.py`](../../src/basisbook/api/privacy_guard.py), [`app.py`](../../src/basisbook/api/app.py) (입구 미들웨어 + 비반사 `RequestValidationError` 핸들러) | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| **개인정보 보호법** 제28조의8 | 해외 모델·추적 서버로의 무단 국외이전 차단 | `evaluate_overseas_transfer_gate` (`BASISBOOK_ALLOW_OVERSEAS_LLM=false`, [`cloudrun.tf`](../../infra/terraform/cloudrun.tf)) | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| **신용정보의 이용 및 보호에 관한 법률** | 개인신용점수·연체이력·카드번호 입력 및 개인 대출 심사 금지 | [`privacy_guard.py`](../../src/basisbook/api/privacy_guard.py) (`PAYMENT_CARD_NUMBER`, `PERSONAL_CREDIT_KEY`) + 고영향 AI 차단 | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| **인공지능 기본법** 제2조 제4호 · 제31조 | 개인 채용·인사평가·해고·개인 대출 심사 고영향 AI 차단 및 AI 생성물 표시 | `validate_non_high_impact_ai_usage` ([`app.py`](../../src/basisbook/api/app.py) 입구 `HTTP 422`), `ai_generation_disclosure` ([`guard.py`](../../src/basisbook/domain/compliance/guard.py)) | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| **약관의 규제에 관한 법률** 제7조 | 고의·중대한 과실 면책 무효화 방지 (적법한 책임 유보 문구) | `STANDARD_DISCLAIMER_TEXT` ([`guard.py`](../../src/basisbook/domain/compliance/guard.py)) + `HTTP 428` 사전 고지 게이트 (`GET /api/v1/compliance/notice`) | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| **표시·광고의 공정화에 관한 법률** 제10조 | 객관적 산술 검증 범위와 시장가치·세액 비보장 경계 명시 | `ARITHMETIC_SCOPE_TEXT` ([`guard.py`](../../src/basisbook/domain/compliance/guard.py)) | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| **15개 국가 전문자격사 업역법** | 비자격사의 법정 문서 발행·보험모집·금융투자자문·유상 알선 차단 | `FORBIDDEN_STATUTORY_TITLES` Fail-Closed 차단, `STATUTORY_PROFESSION_REGISTRY` (`paid_referral_prohibited=True`) | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py), [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |
| **주세법 · 약사법 · 의료법 · 건강기능식품법** | 비전통주 온라인 배송, 동물용 의약품, 웰니스·스파 의료행위 표방 차단 | [`commerce/`](../../src/basisbook/domain/commerce), `Alloy 6` 9대 주장 (`0` 반례) | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py), [`formal/README.md`](../../formal/README.md) |
| **저작권법** 제7조 · 공공누리(KOGL) · **오픈소스 SPDX** | 유료·민간 DB 원문 비커밋, HTML 스크래핑 금지, 카피레프트 유입 차단 | [`references/sync_references.py`](../../references/sync_references.py), [`check_license_policy.py`](../../scripts/check_license_policy.py), [`NOTICE`](../../NOTICE) | [`test_sync_references.py`](../../references/test_sync_references.py), [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) |
