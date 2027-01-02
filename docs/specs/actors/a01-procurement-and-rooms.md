---
title: 'A01. 호텔 구매 · 객실 · 자재 담당자 액터 핸드북'
description: 'A01(호텔 구매 · 객실 · 자재 담당자)의 JWT RBAC 역할(ops), 진입 워크스페이스(/ops), 담당 유즈케이스 9건, 호출 API 9건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A01. 호텔 구매 · 객실 · 자재 담당자

<!-- [왜] A01(호텔 구매 · 객실 · 자재 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 9건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A01의 역할 메타데이터, 유즈케이스(UC-01, UC-02, UC-03, UC-04, UC-06, UC-15, UC-29, UC-30, UC-31), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A01 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B1`](../slices/b1-parsers-estimation-and-variance.md) · [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A01` · 비즈니스 액터 · 클러스터 `A01~A05` (`ROLE_OPS_PROCUREMENT`) |
| **핵심 책임** | 거래처 견적 정규화, 4종 단가 비교, 손실률·MOQ 가견적, 7종 파일 파싱, 실적 차이 분석 |
| **진입 워크스페이스** | `/ops` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` · 기준 팩 `ETag`/`If-Match` |
| **담당 규모** | 유즈케이스 `9`건 (`UC-01, UC-02, UC-03, UC-04, UC-06, UC-15, UC-29, UC-30, UC-31`) · 직접 연결 API `9`건 |

## 2. A01 담당 유즈케이스 (9건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-01` | 서로 다른 조건의 거래처 견적서(박스 · 부가세 포함 · 외화)를 한 기준으로 통일하기 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |
| `UC-02` | 4가지 가격 결정 기준(최저가 · 절사평균 · 최근 실거래가 · 표준단가표)으로 가견적 비교하기 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |
| `UC-03` | 자재 손실률과 최소 발주 수량(MOQ)을 반영해 3구간(하한·기준·상한) 가견적 뽑기 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |
| `UC-04` | 성수기 객실 점유율에 맞춘 하우스키핑 외주 인력과 운영 경비 산출하기 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |
| `UC-06` | 타월 500장 요청을 '최소 필수 200장(P0)'과 '여유분 300장(P1)'으로 쪼개 배정하기 | [`src/basisbook/domain/budget_optimizer`](../../../src/basisbook/domain/budget_optimizer) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-15` | 변환 오차가 나는 PDF·XML·HTML을 차단하고 정형(CSV/TSV)·반정형 3종(JSON/JSONL/YAML)·비정형 2종(MD/TXT)만 파싱하기 | [`src/basisbook/domain/ingestion`](../../../src/basisbook/domain/ingestion) | [`tests/unit/test_input_format_and_parsers.py`](../../../tests/unit/test_input_format_and_parsers.py) |
| `UC-29` | 가견적서 다중 포맷(Markdown · JSON) 내보내기 및 10회 결정론 해시 재현 검증 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |
| `UC-30` | 거래처 단가 유효기간 만료 임박·경과 추적 및 재견적 경보 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-31` | 가견적 대 실제 발주·집행 실적 차이 분석 (Budget-vs-Actual Variance) | [`src/basisbook/domain/variance_analytics`](../../../src/basisbook/domain/variance_analytics) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |

## 3. A01 호출 API 엔드포인트 (9건)

- `GET /api/v1/ref-packs`
- `POST /api/v1/budget/optimize`
- `POST /api/v1/estimates/compare-files`
- `POST /api/v1/estimates/expiry-audit`
- `POST /api/v1/estimates/from-file`
- `POST /api/v1/estimates/variance`
- `POST /api/v1/facts/compare`
- `POST /api/v1/formats/validate`
- `POST /api/v1/ref-packs`

## 4. A01 연결 수직 슬라이스 및 검증 명령

- [`B1` · B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이](../slices/b1-parsers-estimation-and-variance.md)
- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)
- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)
- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_002_normalizes_vat_package_unit_and_foreign_currency -v
PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_004_computes_exact_decimal_rollup_loss_moq_and_three_band_totals -v
PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_008_renders_markdown_report_matching_exact_totals_and_sources -v
```

## 5. A01 Fail-Closed 금지 경계

- PDF·XML·HTML 원본 파일을 코어 파서에 직접 반입 금지 (`HTTP 415` Fail-Closed 차단).
- 공급처 견적 파일 내 담당자 실명·휴대전화·이메일·계좌번호 반입 금지 (`HTTP 422` 비반사 차단).
- 유효기간 만료 견적 단가나 증빙 누락 항목을 사람 승인 없이 확정 단가로 채택 금지.

- [전체 17대 액터 색인](README.md) · 다음 액터: [`A02` 총지배인 · 전사 예산 결재자](a02-general-manager-and-budget-approver.md)
