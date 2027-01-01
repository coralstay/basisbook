---
title: 'A05. 사무 · 경영지원 · IT · FinOps 담당자 액터 핸드북'
description: 'A05(사무 · 경영지원 · IT · FinOps 담당자)의 JWT RBAC 역할(ops), 진입 워크스페이스(/ops), 담당 유즈케이스 3건, 호출 API 4건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A05. 사무 · 경영지원 · IT · FinOps 담당자

<!-- [왜] A05(사무 · 경영지원 · IT · FinOps 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A05의 역할 메타데이터, 유즈케이스(UC-38, UC-39, UC-40), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A05 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B1`](../slices/b1-parsers-estimation-and-variance.md) · [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A05` · 비즈니스 액터 · 클러스터 `A01~A05` (`ROLE_OPS_PROCUREMENT`) |
| **핵심 책임** | 클라우드·AI 토큰·SaaS 구독 FinOps, 전산장비·사무용품 OPEX 분류, ISMS-P·도메인·SSL P0 관리 |
| **진입 워크스페이스** | `/ops` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |
| **담당 규모** | 유즈케이스 `3`건 (`UC-38, UC-39, UC-40`) · 직접 연결 API `4`건 |

## 2. A05 담당 유즈케이스 (3건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-38` | 클라우드·AI API 토큰·SaaS/ERP 구독 FinOps 가견적 및 중복·유휴 절감 비교 | [`src/basisbook/domain/it_finops`](../../../src/basisbook/domain/it_finops) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-39` | 전산장비·사무용품·복리후생·법무/세무 자문 OPEX 7종 자동 분류 및 결재선 편성 | [`src/basisbook/domain/expenditure_taxonomy`](../../../src/basisbook/domain/expenditure_taxonomy) | [`tests/unit/test_expenditure_taxonomy.py`](../../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-40` | ISMS-P·도메인·SSL 인증서·법정 필수교육 P0 유지 원가 관리 | [`src/basisbook/domain/it_finops`](../../../src/basisbook/domain/it_finops) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |

## 3. A05 호출 API 엔드포인트 (4건)

- `GET /api/v1/taxonomy/catalog`
- `POST /api/v1/finops/security-baseline`
- `POST /api/v1/finops/subscription-audit`
- `POST /api/v1/procurement/classify`

## 4. A05 연결 수직 슬라이스 및 검증 명령

- [`B1` · B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이](../slices/b1-parsers-estimation-and-variance.md)
- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)
- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)
- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py -v
PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v
```

## 5. A05 Fail-Closed 금지 경계

- 구독 과금 비교·정보보호 점검 입력에 실제 API 키·시크릿·계정 비밀번호 포함 금지 (`gitleaks` 및 비반사 차단).
- 정보보호 필수 법정 항목을 단순 선택 비용(`P1`)으로 하향 분류 금지.
- 클라우드 유휴 비용 가드레일(월 15,000 KRW)을 초과하는 상시 리소스 구성을 승인 없이 적용 금지.

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A04` 컨시어지 · 제휴 상품 기획자](a04-concierge-and-partner-planner.md) · 다음 액터: [`A06` 인사 · 노무 · 현장 인력 관리자](a06-hr-and-labor-manager.md)
