---
title: 'P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단'
description: '감정평가·세무·회계·노무·건축·변호·수의·의료 등 15개 국가 전문자격사 법정 업역 침해를 구조적으로 차단하고 개인·신용정보와 고영향 AI 입력을 원문 비반사 HTTP 422로 거절한다.'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단

<!-- [왜] 감정평가·세무·회계·노무·건축·변호·수의·의료 등 15개 국가 전문자격사 법정 업역 침해를 구조적으로 차단하고 개인·신용정보와 고영향 AI 입력을 원문 비반사 HTTP 422로 거절한다. -->
<!-- [동작] 액터(A11~A12, A15~A17, A09~A10)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->
<!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v. -->
<!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->

> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)

## 1. 슬라이스 요약 및 경계

- **슬라이스 ID · 관점**: `P1` (`cross_cutting_policies`)
- **관여 액터**: `A11~A12`, `A15~A17`, `A09~A10`
- **연관 유즈케이스**: `UC-27`, `UC-28`, `UC-53`
- **API / 진입 경로**: `/api/v1/compliance/notice`
- **핵심 요약**: 감정평가·세무·회계·노무·건축·변호·수의·의료 등 15개 국가 전문자격사 법정 업역 침해를 구조적으로 차단하고 개인·신용정보와 고영향 AI 입력을 원문 비반사 HTTP 422로 거절한다.

## 2. 5단계 실행 흐름

1. 요청 입구 개인·신용정보·고영향 AI 스캔
2. 탐지 시 원문 비반사 HTTP 422 차단
3. X-Basisbook-Notice-Ack HTTP 428 검증
4. 15개 업역 금지명칭·면책 봉투 포장
5. 비식별 SHA-256 감사 해시 체인 기록

## 3. 핵심 진입 코드 파일

- [`src/basisbook/domain/compliance/guard.py`](../../../src/basisbook/domain/compliance/guard.py)
- [`docs/legal/README.md`](../../../docs/legal/README.md)
- [`docs/reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md`](../../../docs/reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md)

## 4. 정형 검증 · 테스트 근거 및 재현 명령

- `test_privacy_and_compliance.py`
- `Alloy:CommerceAndVenueModel`

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v
```
