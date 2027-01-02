---
title: 'A04. 컨시어지 · 제휴 상품 기획자 액터 핸드북'
description: 'A04(컨시어지 · 제휴 상품 기획자)의 JWT RBAC 역할(ops), 진입 워크스페이스(/partner), 담당 유즈케이스 3건, 호출 API 3건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A04. 컨시어지 · 제휴 상품 기획자

<!-- [왜] A04(컨시어지 · 제휴 상품 기획자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A04의 역할 메타데이터, 유즈케이스(UC-12, UC-17, UC-37), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A04 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B1`](../slices/b1-parsers-estimation-and-variance.md) · [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A04` · 비즈니스 액터 · 클러스터 `A01~A05` (`ROLE_OPS_PROCUREMENT`) |
| **핵심 책임** | 주변 식당·액티비티 제휴 패키지 원가·마진, 대체 공급자 비교, 비정형 웹 수집 경계 라우팅 |
| **진입 워크스페이스** | `/partner` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |
| **담당 규모** | 유즈케이스 `3`건 (`UC-12, UC-17, UC-37`) · 직접 연결 API `3`건 |

## 2. A04 담당 유즈케이스 (3건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-12` | 고객군별(일반 소비자·투숙·기업·특수) 상품·연계 장소 8대 기능군 번들 원가·마진·K-IFRS 1115 가견적 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-17` | 비정형 웹 가격 출처(주변 상점·액티비티 URL)를 격리 크롤링 경계로 분리 라우팅하기 | [`src/basisbook/domain/expenditure_taxonomy`](../../../src/basisbook/domain/expenditure_taxonomy) | [`tests/unit/test_expenditure_taxonomy.py`](../../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-37` | 주변 상점·액티비티 거리·시즌·날씨 조건별 대체 공급자 비교 및 수수료 정산 | [`src/basisbook/domain/partner_packages`](../../../src/basisbook/domain/partner_packages) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |

## 3. A04 호출 API 엔드포인트 (3건)

- `POST /api/v1/commerce/bundle/estimate`
- `POST /api/v1/partners/supplier-compare`
- `POST /api/v1/procurement/classify`

## 4. A04 연결 수직 슬라이스 및 검증 명령

- [`B1` · B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이](../slices/b1-parsers-estimation-and-variance.md)
- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)
- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)
- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v
PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py -v
PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v
```

## 5. A04 Fail-Closed 금지 경계

- 외부 제휴사 수수료형(`agent_commission`) 판매 금액을 당사 총매출로 오인식 금지 (`K-IFRS 1115`).
- 유료 고객 알선·소개 수수료를 15개 국가 전문자격사 영역으로 확장 금지 (`paid_referral_prohibited`).
- 우천 취약 실외 제휴 상품을 실내 대체 장소나 환불 규칙 없이 확정 판매 금지.

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A03` 식음료(F&B) · 연회 · 세일즈(OTA) 담당자](a03-fnb-banquet-and-ota-sales.md) · 다음 액터: [`A05` 사무 · 경영지원 · IT · FinOps 담당자](a05-office-it-and-finops.md)
