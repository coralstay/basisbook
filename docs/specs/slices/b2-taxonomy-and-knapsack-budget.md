---
title: 'B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화'
description: '호텔·사무/IT·액티비티·금융(OPEX 26종)과 실내건축 10대 공종(CAPEX)을 분리하고 증빙 없는 P0 요청을 자동 강등한 뒤 다중 선택 배낭 DP로 전역 최적 예산을 도출한다.'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화

<!-- [왜] 호텔·사무/IT·액티비티·금융(OPEX 26종)과 실내건축 10대 공종(CAPEX)을 분리하고 증빙 없는 P0 요청을 자동 강등한 뒤 다중 선택 배낭 DP로 전역 최적 예산을 도출한다. -->
<!-- [동작] 액터(A01~A05, A06~A08)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->
<!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py tests/unit/test_hotel_budget_and_remodeling.py -v. -->
<!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->

> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)

## 1. 슬라이스 요약 및 경계

- **슬라이스 ID · 관점**: `B2` (`business`)
- **관여 액터**: `A01~A05`, `A06~A08`
- **연관 유즈케이스**: `UC-06`, `UC-07`, `UC-08`, `UC-16`, `UC-17`, `UC-34`, `UC-38`, `UC-39`, `UC-40`
- **API / 진입 경로**: `/api/v1/taxonomy/catalog`, `/api/v1/procurement/classify`, `/api/v1/budget/optimize`
- **핵심 요약**: 호텔·사무/IT·액티비티·금융(OPEX 26종)과 실내건축 10대 공종(CAPEX)을 분리하고 증빙 없는 P0 요청을 자동 강등한 뒤 다중 선택 배낭 DP로 전역 최적 예산을 도출한다.

## 2. 5단계 실행 흐름

1. 구매 요청 수신
2. 36종 사전 OPEX/CAPEX 분리
3. P0 증빙 심사 · 미증빙 P1 강등
4. P0 바닥 예산 선배정
5. 잔여 예산 다중 선택 배낭 DP 최적화

## 3. 핵심 진입 코드 파일

- [`src/basisbook/domain/expenditure_taxonomy/catalog.py`](../../../src/basisbook/domain/expenditure_taxonomy/catalog.py)
- [`src/basisbook/domain/expenditure_taxonomy/classifier.py`](../../../src/basisbook/domain/expenditure_taxonomy/classifier.py)
- [`src/basisbook/domain/budget_optimizer/optimizer.py`](../../../src/basisbook/domain/budget_optimizer/optimizer.py)

## 4. 정형 검증 · 테스트 근거 및 재현 명령

- `Brute-Force MCKP Global Optimum Parity`
- `test_expenditure_taxonomy.py`

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py tests/unit/test_hotel_budget_and_remodeling.py -v
```
