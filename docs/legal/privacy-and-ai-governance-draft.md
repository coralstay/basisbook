---
title: basisbook 개인정보 비수집 · 국외이전 통제 · 인공지능 거버넌스 정책 초안
description: '개인정보 보호법·신용정보법 입구 HTTP 422 비반사 차단, 국외이전 제28조의8 통제, 비식별 5년 해시 원장, 인공지능 기본법 제2조·제31조 거버넌스 초안'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 개인정보 비수집 · 국외이전 통제 · 인공지능 거버넌스 정책 (검토용 초안)

<!-- [왜] 개인정보 보호법·신용정보법·인공지능 기본법 위반을 사후 삭제가 아닌 아키텍처 입구 차단(Privacy by Design)과 비식별 해시 원장으로 예방하고, 향후 계정·결제 확장 시 추가 의무를 명확히 구분한다. -->
<!-- [동작] 개인정보 비수집 원칙, 입구 HTTP 422·비반사 검증, 국외이전 제28조의8 게이트, 비식별 5년 WORM 증적, 인공지능 기본법 제31조·고영향 AI 차단을 기술 근거와 함께 정리한다. -->
<!-- [확인] src/basisbook/api/privacy_guard.py, src/basisbook/api/app.py, src/basisbook/domain/audit_ledger/engine.py, tests/unit/test_privacy_and_compliance.py. -->
<!-- [한계] 본 문서는 비수집·무계정 1단계 운영 기준이며, 향후 회원 가입·결제 대행(PG)·고객 식별 저장을 도입할 경우 법정 개인정보 처리방침을 별도 공시해야 한다. -->

> 상위 허브: [`docs/legal/README.md`](README.md) · 입구 차단 코드: [`privacy_guard.py`](../../src/basisbook/api/privacy_guard.py) · 해시 원장: [`audit_ledger/engine.py`](../../src/basisbook/domain/audit_ledger/engine.py)

## 1. 개인정보 · 민감정보 · 개인신용정보 비수집 원칙 (Privacy by Design)

1. `basisbook` 계산 엔진은 법인·사업장 단위의 **익명 집계 수치**(예: 임금군별 인원 수, 평균 급여, 건물 연면적, 객실 수)만 입력받는다.
2. [`privacy_guard.py`](../../src/basisbook/api/privacy_guard.py)는 모든 `POST`/`PUT`/`PATCH` 원시 요청 바이트를 파싱·로깅·저장 전에 선행 검사하여 아래 항목이 탐지되면 `HTTP 422`로 즉시 거부한다.
   - 고유식별정보(개인정보 보호법 제24조·제24조의2): 주민등록번호(하이픈·13자리 체크섬), 외국인등록번호, 여권번호, 운전면허번호
   - 민감정보(제23조): 야간작업 특수건강진단 결과, 질병 이력, 장애 등급, 개별 근로자 성명·전화번호
   - 개인신용정보(신용정보법): Luhn 체크섬 통과 결제 카드번호, 개인신용점수·등급·연체이력
3. **오류 응답·로그 원문 비반사(Non-Echo)**:
   - 개인정보 차단 응답(`build_privacy_block_response`)과 Pydantic 2 스키마 검증 실패 응답(`non_echo_validation_exception_handler` in [`app.py`](../../src/basisbook/api/app.py))은 위반 범주·필드 위치·오류 유형만 반환하며 사용자가 제출한 원시 입력값(`input`)을 응답이나 로그에 반사하지 않는다.

## 2. 국외이전 통제 (개인정보 보호법 제28조의8)

1. 운영 기본 설정([`cloudrun.tf`](../../infra/terraform/cloudrun.tf))은 `BASISBOOK_ALLOW_OVERSEAS_LLM="false"`로 해외 리전 전송을 기본 차단한다.
2. 국내 리전(`asia-northeast3`, `kr`, `local`)을 최우선 허용하며, 예외적으로 해외 모델 리전 호출을 활성화할 경우에도 `evaluate_overseas_transfer_gate`가 (a) 전체 페이로드 2차 개인정보 재스캔 통과, (b) 책임자 서명 익명 증명 토큰(`PrivacyClearanceToken`), (c) 페이로드 `SHA-256` 해시 일치를 모두 통과해야만 허용한다.

## 3. 비식별 감사 해시 원장 보존 계약 (`UC-54`)

1. 모든 계산 엔드포인트 응답은 [`audit_ledger/engine.py`](../../src/basisbook/domain/audit_ledger/engine.py)에 `request_id`, `domain_key`, `route_path`, `notice_version`, `data_effective_date`, `artifact_sha256_hex`, `recorded_at_utc`, 직전 체인 해시와 연쇄 체인 해시만 기록하며 입력 원문·개인정보를 일절 저장하지 않는다.
2. 클라우드 영속화 단계에서는 Google Cloud Storage Bucket Lock Write-Once-Read-Many (쓰기 1회·읽기 다회, WORM) 보존 기간 `5년`(최소 3년~5년) 계약으로 이관하며, `GET /api/v1/audit/evidence-hashes` 호출 시 제네시스 해시부터 전수 무결성(`is_chain_valid`)을 실시간 재검증한다.

## 4. 인공지능 기본법(제2조 제4호 · 제31조) 거버넌스

1. **고영향 인공지능 영구 배제**: 개인 채용 판정(`INDIVIDUAL_HIRING_DECISION`), 개인 인사평가(`INDIVIDUAL_PERFORMANCE_EVALUATION`), 개인 해고 판정(`INDIVIDUAL_TERMINATION_DECISION`), 개인 대출 심사(`INDIVIDUAL_LOAN_UNDERWRITING`)는 코드와 FastAPI 입구 미들웨어(`_check_high_impact_ai_ingress`)에서 `HTTP 422` Fail-Closed로 영구 차단한다.
2. **결정론 계산 우선 및 AI 표시 의무(제31조)**: 모든 금액·세액·인건비·가치 수치는 대규모 언어 모델 암산이 아닌 고정 결정론 파이썬 `Decimal` 엔진으로 계산한다. 보조 요약에 생성형 인공지능 모델을 연결할 경우 `uses_ai_summary=True` 경로를 통해 인공지능 기본법 제31조 생성물 고지 문구를 응답 봉투(`ai_generation_disclosure`)에 강제 포함한다.

## 5. 향후 회원제 · 결제 연동 시 추가 의무 체크리스트

- [ ] 회원 가입·이메일·결제(PG) 도입 시 개인정보 보호법 제30조 법정 개인정보 처리방침 공개 및 동의 UI 구축
- [ ] 클라우드 인프라(Google Cloud Platform)·결제대행사·알림 채널에 대한 개인정보 처리 위탁 계약 및 국외이전 고지 공표
- [ ] 보유 기간 만료 시 자동 파기 스케줄러 및 정보주체 열람·정정·삭제 요청 접수 절차 수립
