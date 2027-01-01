---
title: 'B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가'
description: 'USALI 12판 기준 월간 호텔 운영 가견적, 동적 SQLite 4대보험 요율 주입, 야간 50% 가산, 린넨 3~5 PAR, 등급보류·레지오넬라 감사 및 리모델링 일위대가를 산출한다.'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가

<!-- [왜] USALI 12판 기준 월간 호텔 운영 가견적, 동적 SQLite 4대보험 요율 주입, 야간 50% 가산, 린넨 3~5 PAR, 등급보류·레지오넬라 감사 및 리모델링 일위대가를 산출한다. -->
<!-- [동작] 액터(A01~A05, A06~A08)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->
<!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_hotel_operations_engine.py -v. -->
<!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->

> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)

## 1. 슬라이스 요약 및 경계

- **슬라이스 ID · 관점**: `B3` (`business`)
- **관여 액터**: `A01~A05`, `A06~A08`
- **연관 유즈케이스**: `UC-09`, `UC-10`, `UC-13`, `UC-14`, `UC-32`, `UC-33`, `UC-35`, `UC-36`, `UC-37`
- **API / 진입 경로**: `/api/v1/hotel/operations/estimate`, `/api/v1/hotel/operations/stabilized-noi`, `/api/v1/remodeling/overhead-and-license-audit`
- **핵심 요약**: USALI 12판 기준 월간 호텔 운영 가견적, 동적 SQLite 4대보험 요율 주입, 야간 50% 가산, 린넨 3~5 PAR, 등급보류·레지오넬라 감사 및 리모델링 일위대가를 산출한다.

## 2. 5단계 실행 흐름

1. 활성 SQLite 기준 팩 조회
2. 최저임금·4대보험·야간 50% 산출
3. USALI 12판 부서별 손익 집계
4. 등급보류·레지오넬라 P0 경보
5. 리모델링 일위대가·휴업 기회비용 산출

## 3. 핵심 진입 코드 파일

- [`src/basisbook/domain/hotel_operations/engine.py`](../../../src/basisbook/domain/hotel_operations/engine.py)
- [`src/basisbook/domain/hotel_operations/standards_2026.py`](../../../src/basisbook/domain/hotel_operations/standards_2026.py)
- [`src/basisbook/domain/remodeling/composite_unit_price.py`](../../../src/basisbook/domain/remodeling/composite_unit_price.py)
- [`src/basisbook/domain/remodeling/korea_public_rates.py`](../../../src/basisbook/domain/remodeling/korea_public_rates.py)

## 4. 정형 검증 · 테스트 근거 및 재현 명령

- `test_hotel_operations_engine.py`
- `test_hotel_budget_and_remodeling.py`

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_hotel_operations_engine.py -v
```
