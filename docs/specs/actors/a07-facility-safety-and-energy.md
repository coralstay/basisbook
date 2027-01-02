---
title: 'A07. 시설관리(FM) · 안전 · 에너지 관리자 액터 핸드북'
description: 'A07(시설관리(FM) · 안전 · 에너지 관리자)의 JWT RBAC 역할(ops), 진입 워크스페이스(/ops), 담당 유즈케이스 4건, 호출 API 4건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A07. 시설관리(FM) · 안전 · 에너지 관리자

<!-- [왜] A07(시설관리(FM) · 안전 · 에너지 관리자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 4건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A07의 역할 메타데이터, 유즈케이스(UC-18, UC-19, UC-43, UC-44), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A07 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A07` · 비즈니스 액터 · 클러스터 `A06~A08` (`ROLE_FIELD_FACILITY`) |
| **핵심 책임** | 6대+ 법정 안전점검 P0 바닥원가, ISO 55001 15~30년 LCC, 에너지·CMMS 연동, 다년 CAPEX 투자 순위 |
| **진입 워크스페이스** | `/ops` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |
| **담당 규모** | 유즈케이스 `4`건 (`UC-18, UC-19, UC-43, UC-44`) · 직접 연결 API `4`건 |

## 2. A07 담당 유즈케이스 (4건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-18` | 연면적·층수·설비 기반 6대+ 법정 안전점검 의무 자동 판정 및 P0 바닥원가 산출 | [`src/basisbook/domain/facility_mgmt`](../../../src/basisbook/domain/facility_mgmt) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |
| `UC-19` | ISO 41001/55001/15686-5 기반 설비 대장 및 15~30년 생애주기비용(LCC) 수리 대 교체 비교 | [`src/basisbook/domain/facility_mgmt`](../../../src/basisbook/domain/facility_mgmt) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |
| `UC-43` | 에너지·수도·광열(EWW) 계절 변동 추정 및 CMMS/BEMS 7종 집계 파일 읽기 연동 | [`src/basisbook/domain/facility_mgmt`](../../../src/basisbook/domain/facility_mgmt) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |
| `UC-44` | 다년 설비·리모델링 CAPEX 투자 순위(NPV · IRR · Yield on Cost) 산출 | [`src/basisbook/domain/facility_mgmt`](../../../src/basisbook/domain/facility_mgmt) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |

## 3. A07 호출 API 엔드포인트 (4건)

- `POST /api/v1/facility/capex-ranking`
- `POST /api/v1/facility/energy-baseline`
- `POST /api/v1/facility/lcc-compare`
- `POST /api/v1/facility/statutory-audit`

## 4. A07 연결 수직 슬라이스 및 검증 명령

- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)
- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)
- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v
```

## 5. A07 Fail-Closed 금지 경계

- 6대+ 법정 안전점검(소방·승강기·전기·기계설비·레지오넬라 수질·실내공기질)의 `P0` 바닥원가 삭감 금지.
- 생애주기비용(LCC) 시뮬레이션에서 초기 공사비만 반영해 유지·교체·에너지 비용 누락 금지.
- 법정 안전진단 결과서·소방점검표 등 국가 자격사 고유 서류 명칭 사용 금지.

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A06` 인사 · 노무 · 현장 인력 관리자](a06-hr-and-labor-manager.md) · 다음 액터: [`A08` 신축 · 리모델링 · 실내건축 담당자](a08-construction-and-remodeling.md)
