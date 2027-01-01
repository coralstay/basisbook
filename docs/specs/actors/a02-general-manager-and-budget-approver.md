---
title: 'A02. 총지배인 · 전사 예산 결재자 액터 핸드북'
description: 'A02(총지배인 · 전사 예산 결재자)의 JWT RBAC 역할(ops), 진입 워크스페이스(/ops), 담당 유즈케이스 9건, 호출 API 6건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A02. 총지배인 · 전사 예산 결재자

<!-- [왜] A02(총지배인 · 전사 예산 결재자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 9건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A02의 역할 메타데이터, 유즈케이스(UC-05, UC-07, UC-08, UC-13, UC-14, UC-16, UC-32, UC-33, UC-34), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A02 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B1`](../slices/b1-parsers-estimation-and-variance.md) · [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A02` · 비즈니스 액터 · 클러스터 `A01~A05` (`ROLE_OPS_PROCUREMENT`) |
| **핵심 책임** | 무증빙 P0 차단, P0 적자 비상 통제, 다중 선택 배낭 최적화, USALI 12판 월간 운영·3트랙 자본화 |
| **진입 워크스페이스** | `/ops` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Scenario-Name` · `X-Basisbook-Notice-Ack` |
| **담당 규모** | 유즈케이스 `9`건 (`UC-05, UC-07, UC-08, UC-13, UC-14, UC-16, UC-32, UC-33, UC-34`) · 직접 연결 API `6`건 |

## 2. A02 담당 유즈케이스 (9건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-05` | 증빙 없이 P0(필수)로 올라온 구매 요청을 자동으로 P1로 강등해 남발 막기 | [`src/basisbook/domain/budget_optimizer`](../../../src/basisbook/domain/budget_optimizer) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-07` | 긴급 보일러 수선 등 필수 P0 합계가 월 예산을 초과하는 적자 비상 상황 처리하기 | [`src/basisbook/domain/budget_optimizer`](../../../src/basisbook/domain/budget_optimizer) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-08` | 남은 예산 안에서 대체 옵션(표준 대 프리미엄)을 조합해 총 가치가 최대인 구매안 찾기 | [`src/basisbook/domain/budget_optimizer`](../../../src/basisbook/domain/budget_optimizer) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-13` | 성급(1~5성)·객실 수·점유율만 넣어 USALI 12판 월간 운영 가견적 뽑기 (2026 노무·4대보험·린넨 PAR) | [`src/basisbook/domain/hotel_operations`](../../../src/basisbook/domain/hotel_operations) | [`tests/unit/test_hotel_operations_engine.py`](../../../tests/unit/test_hotel_operations_engine.py) |
| `UC-14` | 2026 관광호텔업 등급보류 필수 항목·레지오넬라 수온·공정위 내용연수 자동 감사 및 배낭 예산 연계 | [`src/basisbook/domain/hotel_operations`](../../../src/basisbook/domain/hotel_operations) | [`tests/unit/test_hotel_operations_engine.py`](../../../tests/unit/test_hotel_operations_engine.py) |
| `UC-16` | 일상 운영(호텔·사무/IT·주변 액티비티·금융상품 OPEX)과 실내건축 10대 공종(CAPEX) 자동 분리 및 P0/P1 증빙 판정 | [`src/basisbook/domain/expenditure_taxonomy`](../../../src/basisbook/domain/expenditure_taxonomy) | [`tests/unit/test_expenditure_taxonomy.py`](../../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-32` | 근거 누락·유효기간 경과·임계 초과 가견적 사람 승인 대기 및 테넌트 제어 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |
| `UC-33` | OPEX · FF&E Reserve · CAPEX 3트랙 자본화 분리 및 구조화 P0 증빙 검증 | [`src/basisbook/domain/expenditure_taxonomy`](../../../src/basisbook/domain/expenditure_taxonomy) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-34` | USALI 12판 Schedule 10·11·1-1·15·16 완전 반영 및 안정화 연간 NOI 변환 | [`src/basisbook/domain/hotel_operations`](../../../src/basisbook/domain/hotel_operations) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |

## 3. A02 호출 API 엔드포인트 (6건)

- `GET /api/v1/taxonomy/catalog`
- `POST /api/v1/budget/optimize`
- `POST /api/v1/estimates/from-file`
- `POST /api/v1/hotel/operations/estimate`
- `POST /api/v1/hotel/operations/stabilized-noi`
- `POST /api/v1/procurement/classify`

## 4. A02 연결 수직 슬라이스 및 검증 명령

- [`B1` · B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이](../slices/b1-parsers-estimation-and-variance.md)
- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)
- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)
- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_007_flags_human_approval_on_fallback_expired_or_threshold_exceeded -v
PYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_101_demotes_p0_request_without_objective_evidence -v
PYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_103_flags_mandatory_budget_deficit_and_blocks_discretionary -v
```

## 5. A02 Fail-Closed 금지 경계

- 법정 증빙 없는 희망 구매 항목을 `P0` 필수 예산으로 위장 등록 금지 (자동 `P1` 강등).
- 예산 상한 초과 또는 미근거 경고가 포함된 가견적을 사람 검토 기록 없이 실행 승인 금지.
- 타 테넌트 계산 이력(`run_id`) 비교·열람 금지 (`JWT tid` 격리 `HTTP 404` 차단).

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A01` 호텔 구매 · 객실 · 자재 담당자](a01-procurement-and-rooms.md) · 다음 액터: [`A03` 식음료(F&B) · 연회 · 세일즈(OTA) 담당자](a03-fnb-banquet-and-ota-sales.md)
