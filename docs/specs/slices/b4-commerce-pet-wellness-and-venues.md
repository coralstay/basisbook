---
title: 'B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들'
description: '화장품·의류·음료·주류·케이크·반려동물·웰니스 10군 상품과 연계 장소 8군 × 4속성의 K-IFRS 1115 매출 인식, 동물용 의약품·의료 표방·비전통주 배송·우천 대체 차단을 판정한다.'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들

<!-- [왜] 화장품·의류·음료·주류·케이크·반려동물·웰니스 10군 상품과 연계 장소 8군 × 4속성의 K-IFRS 1115 매출 인식, 동물용 의약품·의료 표방·비전통주 배송·우천 대체 차단을 판정한다. -->
<!-- [동작] 액터(A15~A17, A09~A10)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->
<!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v. -->
<!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->

> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)

## 1. 슬라이스 요약 및 경계

- **슬라이스 ID · 관점**: `B4` (`business`)
- **관여 액터**: `A15~A17`, `A09~A10`
- **연관 유즈케이스**: `UC-12`, `UC-56`, `UC-57`, `UC-58`, `UC-59`, `UC-60`, `UC-61`, `UC-62`, `UC-63`, `UC-64`, `UC-65`
- **API / 진입 경로**: `/api/v1/commerce/catalog`, `/api/v1/commerce/merchandise/estimate`, `/api/v1/commerce/bundle/estimate`, `/api/v1/partners/supplier-compare`
- **핵심 요약**: 화장품·의류·음료·주류·케이크·반려동물·웰니스 10군 상품과 연계 장소 8군 × 4속성의 K-IFRS 1115 매출 인식, 동물용 의약품·의료 표방·비전통주 배송·우천 대체 차단을 판정한다.

## 2. 5단계 실행 흐름

1. 상품 10군·장소 8군 입력
2. 주류·동물약·의료표방 Fail-Closed
3. 실외 기상·우천 대체 검증
4. K-IFRS 1115 본인/대리인 정산
5. 고객 번들·파트너 지급액 산출

## 3. 핵심 진입 코드 파일

- [`src/basisbook/domain/commerce/catalog.py`](../../../src/basisbook/domain/commerce/catalog.py)
- [`src/basisbook/domain/commerce/engine.py`](../../../src/basisbook/domain/commerce/engine.py)
- [`src/basisbook/domain/partner_packages/engine.py`](../../../src/basisbook/domain/partner_packages/engine.py)

## 4. 정형 검증 · 테스트 근거 및 재현 명령

- `Alloy 6 (9/9 UNSAT + 1/1 SAT)`
- `TLA+ TLC (1,600 states)`
- `Z3 (AgentConservation/LandedCost)`
- `4,096 Exhaustive Matrix`

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v
```
