---
title: 'A08. 신축 · 리모델링 · 실내건축 담당자 액터 핸드북'
description: 'A08(신축 · 리모델링 · 실내건축 담당자)의 JWT RBAC 역할(ops), 진입 워크스페이스(/ops), 담당 유즈케이스 6건, 호출 API 4건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A08. 신축 · 리모델링 · 실내건축 담당자

<!-- [왜] A08(신축 · 리모델링 · 실내건축 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 6건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A08의 역할 메타데이터, 유즈케이스(UC-09, UC-10, UC-20, UC-21, UC-45, UC-46), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A08 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A08` · 비즈니스 액터 · 클러스터 `A06~A08` (`ROLE_FIELD_FACILITY`) |
| **핵심 책임** | 공표 노임 일위대가, 조달청 2025/2026 제비율·면허 예외, 신축10/리모5 인허가·3단 총사업비·지자체 조례 |
| **진입 워크스페이스** | `/ops` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` · 지자체 조례 기준 팩 연동 |
| **담당 규모** | 유즈케이스 `6`건 (`UC-09, UC-10, UC-20, UC-21, UC-45, UC-46`) · 직접 연결 API `4`건 |

## 2. A08 담당 유즈케이스 (6건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-09` | 객실·욕실 실내건축 공종의 m2당 일위대가 산출하기 (2026 공표 노임 + 영업중 할증) | [`src/basisbook/domain/remodeling`](../../../src/basisbook/domain/remodeling) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-10` | 조달청 2026 제비율 · 휴업 객실 매출 손실까지 합쳐 리모델링과 운영 구매를 함께 비교하기 | [`src/basisbook/domain/remodeling`](../../../src/basisbook/domain/remodeling) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-20` | 신축 10단계 · 리모델링 5분기 인허가 절차 및 3단 총사업비(공사·부담금·공기이자) 산출 | [`src/basisbook/domain/remodeling_permit`](../../../src/basisbook/domain/remodeling_permit) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |
| `UC-21` | 지자체 연도 고시 조례 팩 적용 + 위반건축·생활숙박시설·관광진흥개발기금·상가 환산보증금 실사 | [`src/basisbook/domain/remodeling_permit`](../../../src/basisbook/domain/remodeling_permit) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |
| `UC-45` | 경미한 공사 면허 예외(5,000만/1,500만·6대 안전공종)·2025 산안비·건설 산재 제비율 감사 | [`src/basisbook/domain/remodeling_permit`](../../../src/basisbook/domain/remodeling_permit) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |
| `UC-46` | 리모델링 5분기(단순/대수선/증축/상위군 용도변경 내진·소방 소급/해체허가) 판정 | [`src/basisbook/domain/remodeling_permit`](../../../src/basisbook/domain/remodeling_permit) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |

## 3. A08 호출 API 엔드포인트 (4건)

- `POST /api/v1/permitting/regional-ordinance`
- `POST /api/v1/permitting/remodeling-branch`
- `POST /api/v1/permitting/total-project-cost`
- `POST /api/v1/remodeling/overhead-and-license-audit`

## 4. A08 연결 수직 슬라이스 및 검증 명령

- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)
- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)
- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_105_and_106_remodeling_composite_rate_and_2026_pps_overhead -v
PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v
make demo-hotel-budget-knapsack
```

## 5. A08 Fail-Closed 금지 경계

- 건축사 설계도서·구조안전확인서·감정평가서 등 법정 금지 명칭을 출력 제목에 삽입 금지 (`HTTP 422`).
- 지자체 조례 미검증 지역의 하수도원인자부담금·부설주차장 산정치를 전문가 확인 없이 확정 사업비로 사용 금지.
- 경미한 공사 면허 예외 기준(5,000만/1,500만·6대 안전공종)을 초과하는 공사를 무면허 시공 대상으로 분류 금지.

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A07` 시설관리(FM) · 안전 · 에너지 관리자](a07-facility-safety-and-energy.md) · 다음 액터: [`A09` 자금 · 보험 · 리스 · 결제(Treasury) 담당자](a09-treasury-insurance-and-payments.md)
