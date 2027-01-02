---
title: 'A09. 자금 · 보험 · 리스 · 결제(Treasury) 담당자 액터 핸드북'
description: 'A09(자금 · 보험 · 리스 · 결제(Treasury) 담당자)의 JWT RBAC 역할(ops), 진입 워크스페이스(/ops), 담당 유즈케이스 3건, 호출 API 3건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A09. 자금 · 보험 · 리스 · 결제(Treasury) 담당자

<!-- [왜] A09(자금 · 보험 · 리스 · 결제(Treasury) 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A09의 역할 메타데이터, 유즈케이스(UC-47, UC-48, UC-49), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A09 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B4`](../slices/b4-commerce-pet-wellness-and-venues.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A09` · 비즈니스 액터 · 클러스터 `A09~A10` (`ROLE_FINANCE_TREASURY`) |
| **핵심 책임** | 화재·배상·사이버 보험 비교, 대출·리스·PG/환전 수수료 총비용, 관광진흥개발기금 우대융자 비교 |
| **진입 워크스페이스** | `/ops` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |
| **담당 규모** | 유즈케이스 `3`건 (`UC-47, UC-48, UC-49`) · 직접 연결 API `3`건 |

## 2. A09 담당 유즈케이스 (3건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-47` | 화재·재산종합·영업배상·사이버·D&O·보증보험 조건 및 보험료 비교 | [`src/basisbook/domain/treasury_insurance`](../../../src/basisbook/domain/treasury_insurance) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-48` | 대출 이자·장비/차량 리스(K-IFRS 1116 연계)·PG/카드/환전 수수료 총비용 비교 | [`src/basisbook/domain/treasury_insurance`](../../../src/basisbook/domain/treasury_insurance) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-49` | 관광진흥개발기금 우대융자(1.25%p) 대 시중 브리지·시설 대출 금융비용 비교 | [`src/basisbook/domain/treasury_insurance`](../../../src/basisbook/domain/treasury_insurance) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |

## 3. A09 호출 API 엔드포인트 (3건)

- `POST /api/v1/treasury/financing-and-pg-compare`
- `POST /api/v1/treasury/insurance-compare`
- `POST /api/v1/treasury/tourism-fund-compare`

## 4. A09 연결 수직 슬라이스 및 검증 명령

- [`B4` · B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들](../slices/b4-commerce-pet-wellness-and-venues.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)
- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)
- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v
```

## 5. A09 Fail-Closed 금지 경계

- 개인 신용정보·개인 대출 심사 목적 호출 영구 금지 (법인·사업자 시뮬레이션 전용, 고영향 AI `HTTP 422`).
- 금융상품 비교 출력을 보험설계사·금융투자업자 청약 권유나 확정 대출 승인으로 표시 금지.
- 실제 카드번호·계좌번호·결제 정산 원장 내 고객 개인정보 반입 금지.

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A08` 신축 · 리모델링 · 실내건축 담당자](a08-construction-and-remodeling.md) · 다음 액터: [`A10` 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자](a10-owner-valuation-tax-and-accounting.md)
