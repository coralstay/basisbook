---
title: 'A12. 외부 협업 15개 국가 전문자격사 액터 핸드북'
description: 'A12(외부 협업 15개 국가 전문자격사)의 JWT RBAC 역할(audit), 진입 워크스페이스(/audit), 담당 유즈케이스 3건, 호출 API 5건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A12. 외부 협업 15개 국가 전문자격사

<!-- [왜] A12(외부 협업 15개 국가 전문자격사)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A12의 역할 메타데이터, 유즈케이스(UC-28, UC-55, UC-69), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A12 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`R1`](../slices/r1-fastapi-defense-sqlite-and-openapi.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A12` · 비즈니스 액터 · 클러스터 `A11~A12` (`ROLE_AUDIT_COMPLIANCE`) |
| **핵심 책임** | ComplianceGuardedArtifact 면책 봉투·15개 업역 핸드오프 수령 및 원본 SHA-256·좌표·수식 역검증 |
| **진입 워크스페이스** | `/audit` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `audit` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(audit)` · `GET /api/v1/compliance/notice` · 해시 원장 및 인쇄(`@media print`) 검토 |
| **담당 규모** | 유즈케이스 `3`건 (`UC-28, UC-55, UC-69`) · 직접 연결 API `5`건 |

## 2. A12 담당 유즈케이스 (3건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-28` | ComplianceGuardedArtifact 비우회 면책 봉투 · 금지명칭 차단 · 15개 국가 전문자격사 핸드오프 | [`src/basisbook/domain/compliance`](../../../src/basisbook/domain/compliance) | [`tests/unit/test_privacy_and_compliance.py`](../../../tests/unit/test_privacy_and_compliance.py) |
| `UC-55` | 핸드오프 패키지의 모든 수치에 대해 원본 SHA-256·행/줄 좌표·수식·기준일 역검증 | [`src/basisbook/domain/policies`](../../../src/basisbook/domain/policies) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |
| `UC-69` | 법규 · 개인정보 HTTP 422 차단 · 15개 국가 전문자격사 면책 봉투 · 정형 증명 감사 포털(/audit) | [`src/basisbook/api`](../../../src/basisbook/api) | [`tests/unit/test_api_security.py`](../../../tests/unit/test_api_security.py) |

## 3. A12 호출 API 엔드포인트 (5건)

- `GET /audit`
- `POST /api/v1/budget/optimize`
- `POST /api/v1/estimates/from-file`
- `POST /api/v1/hotel/operations/estimate`
- `POST /api/v1/procurement/classify`

## 4. A12 연결 수직 슬라이스 및 검증 명령

- [`R1` · R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약](../slices/r1-fastapi-defense-sqlite-and-openapi.md)
- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)
- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_006_records_formula_source_locations_and_deterministic_hash -v
PYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v
PYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v
```

## 5. A12 Fail-Closed 금지 경계

- 15개 국가 전문자격사 법정 고유 업무를 `basisbook` 자동 출력으로 대체 금지 (검토용 참고 산출물 한정).
- 유료 고객 알선·소개 수수료 수취 연계 금지 (`paid_referral_prohibited=true`).
- 기준 데이터 시행일 만료(`EXPIRED_BLOCKED`) 상태에서 사전 승인 없이 검토 종결 금지.

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A11` 보안 · 개인정보 보호 책임자 · 내부 감사자](a11-security-privacy-and-internal-audit.md) · 다음 액터: [`A13` 기준 데이터 팩 · 외곽 전처리 운영자](a13-data-pack-and-prestaging-operator.md)
