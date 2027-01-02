---
title: 'A06. 인사 · 노무 · 현장 인력 관리자 액터 핸드북'
description: 'A06(인사 · 노무 · 현장 인력 관리자)의 JWT RBAC 역할(ops), 진입 워크스페이스(/ops), 담당 유즈케이스 4건, 호출 API 4건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A06. 인사 · 노무 · 현장 인력 관리자

<!-- [왜] A06(인사 · 노무 · 현장 인력 관리자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 4건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A06의 역할 메타데이터, 유즈케이스(UC-23, UC-24, UC-41, UC-42), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A06 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A06` · 비즈니스 액터 · 클러스터 `A06~A08` (`ROLE_FIELD_FACILITY`) |
| **핵심 책임** | 2026~33 연금·통상임금 익명 집계, 8단계 규모 임계치·장애인부담금, 4조3교대·E-9·일용직·불법파견 점검 |
| **진입 워크스페이스** | `/ops` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` · 2027 사회보험 기준 팩 연동 |
| **담당 규모** | 유즈케이스 `4`건 (`UC-23, UC-24, UC-41, UC-42`) · 직접 연결 API `4`건 |

## 2. A06 담당 유즈케이스 (4건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-23` | 2026~2033 국민연금 단계 인상·통상임금·8단계 규모 임계치 반영 익명 집계 노무비 시뮬레이션 | [`src/basisbook/domain/labor_hr_kr`](../../../src/basisbook/domain/labor_hr_kr) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |
| `UC-24` | 4조3교대(4.75명)·E-9 외국인근로자·건설일용(월 8일/원천징수 2.97%/퇴직공제)·불법파견 점검 | [`src/basisbook/domain/labor_hr_kr`](../../../src/basisbook/domain/labor_hr_kr) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |
| `UC-41` | 8단계 상시근로자 임계치(5~300인)·장애인고용부담금 5구간·안전보건 선임 의무 판정 | [`src/basisbook/domain/labor_hr_kr`](../../../src/basisbook/domain/labor_hr_kr) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |
| `UC-42` | 외주 하우스키핑·시설 도급의 파견법 위장도급·불법파견 사전 점검 | [`src/basisbook/domain/labor_hr_kr`](../../../src/basisbook/domain/labor_hr_kr) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |

## 3. A06 호출 API 엔드포인트 (4건)

- `POST /api/v1/labor/contractor-compliance`
- `POST /api/v1/labor/headcount-thresholds`
- `POST /api/v1/labor/payroll-projection`
- `POST /api/v1/labor/shift-and-contractor-audit`

## 4. A06 연결 수직 슬라이스 및 검증 명령

- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)
- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)
- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v
```

## 5. A06 Fail-Closed 금지 경계

- 개별 근로자의 채용·승진·징계·해고·인사평가 판정에 API 사용 영구 금지 (AI 기본법 고영향 AI `HTTP 422`).
- 근로자 실명·주민등록번호·급여 계좌번호 반입 금지 (직군·인원수 단위 익명 집계만 허용).
- 산출 결과를 공인노무사 법정 의견서나 근로계약서 대체 문서로 발행 금지 (`ComplianceGuardedArtifact` 면책 필수).

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A05` 사무 · 경영지원 · IT · FinOps 담당자](a05-office-it-and-finops.md) · 다음 액터: [`A07` 시설관리(FM) · 안전 · 에너지 관리자](a07-facility-safety-and-energy.md)
