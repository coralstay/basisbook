---
title: 'A03. 식음료(F&B) · 연회 · 세일즈(OTA) 담당자 액터 핸드북'
description: 'A03(식음료(F&B) · 연회 · 세일즈(OTA) 담당자)의 JWT RBAC 역할(ops), 진입 워크스페이스(/ops), 담당 유즈케이스 2건, 호출 API 2건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A03. 식음료(F&B) · 연회 · 세일즈(OTA) 담당자

<!-- [왜] A03(식음료(F&B) · 연회 · 세일즈(OTA) 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 2건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A03의 역할 메타데이터, 유즈케이스(UC-35, UC-36), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A03 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B1`](../slices/b1-parsers-estimation-and-variance.md) · [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A03` · 비즈니스 액터 · 클러스터 `A01~A05` (`ROLE_OPS_PROCUREMENT`) |
| **핵심 책임** | 식자재·음료 원가율·연회 가견적, OTA 수수료·채널별 순기여 객실수익(Net RevPAR) 비교 |
| **진입 워크스페이스** | `/ops` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |
| **담당 규모** | 유즈케이스 `2`건 (`UC-35, UC-36`) · 직접 연결 API `2`건 |

## 2. A03 담당 유즈케이스 (2건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-35` | 식자재·음료 원가율(F&B Cost %)·연회 행사 가견적 및 면세농산물 의제매입 연계 | [`src/basisbook/domain/fnb_banquet`](../../../src/basisbook/domain/fnb_banquet) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-36` | OTA 수수료·마케팅 채널 원가 및 순기여 객실수익(Net RevPAR) 비교 | [`src/basisbook/domain/channel_revenue`](../../../src/basisbook/domain/channel_revenue) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |

## 3. A03 호출 API 엔드포인트 (2건)

- `POST /api/v1/hotel/channels/net-revpar`
- `POST /api/v1/hotel/fnb/estimate`

## 4. A03 연결 수직 슬라이스 및 검증 명령

- [`B1` · B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이](../slices/b1-parsers-estimation-and-variance.md)
- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)
- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)
- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v
```

## 5. A03 Fail-Closed 금지 경계

- 식자재 손실률(로스율)과 OTA 수수료·할인 정산 비용을 누락한 총액 기준 마진 과대계상 금지.
- 고객 예약자 개인정보(성명·연락처·카드번호)를 연회·채널 실적 입력 본문에 포함 금지 (`HTTP 422`).
- 주류 판매 시 전통주 외 온라인 통신판매 배송 허용으로 오판정 금지.

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A02` 총지배인 · 전사 예산 결재자](a02-general-manager-and-budget-approver.md) · 다음 액터: [`A04` 컨시어지 · 제휴 상품 기획자](a04-concierge-and-partner-planner.md)
