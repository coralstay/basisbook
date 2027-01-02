---
title: 'A11. 보안 · 개인정보 보호 책임자 · 내부 감사자 액터 핸드북'
description: 'A11(보안 · 개인정보 보호 책임자 · 내부 감사자)의 JWT RBAC 역할(audit), 진입 워크스페이스(/audit), 담당 유즈케이스 4건, 호출 API 9건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A11. 보안 · 개인정보 보호 책임자 · 내부 감사자

<!-- [왜] A11(보안 · 개인정보 보호 책임자 · 내부 감사자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 4건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A11의 역할 메타데이터, 유즈케이스(UC-11, UC-27, UC-53, UC-54), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A11 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`R1`](../slices/r1-fastapi-defense-sqlite-and-openapi.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A11` · 비즈니스 액터 · 클러스터 `A11~A12` (`ROLE_AUDIT_COMPLIANCE`) |
| **핵심 책임** | 환각·만료·타테넌트 차단, 개인·신용정보 HTTP 422 차단·국외이전 통제, 사전고지 HTTP 428·증적 해시 감사 |
| **진입 워크스페이스** | `/audit` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `audit` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(audit)` · 읽기 전용 커서 조회(`limit<=100`, `cursor`, `Link: rel="next"`) |
| **담당 규모** | 유즈케이스 `4`건 (`UC-11, UC-27, UC-53, UC-54`) · 직접 연결 API `9`건 |

## 2. A11 담당 유즈케이스 (4건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-11` | 환각 수치 · 만료 견적 · 예산 폭주 · 타 테넌트 무단 승인 차단하기 | [`src/basisbook/domain/policies`](../../../src/basisbook/domain/policies) | [`tests/unit/test_domain_policies.py`](../../../tests/unit/test_domain_policies.py) |
| `UC-27` | 개인정보 보호법·신용정보법 입구 HTTP 422 차단, 원문 비반사 및 국외이전(제28조의8) 게이트 | [`src/basisbook/api/privacy_guard.py`](../../../src/basisbook/api/privacy_guard.py) | [`tests/unit/test_privacy_and_compliance.py`](../../../tests/unit/test_privacy_and_compliance.py) |
| `UC-53` | 이용자 사전 고지 확인(HTTP 428) 및 인공지능 기본법 제31조 표시·고영향 AI 차단 통제 | [`src/basisbook/domain/compliance`](../../../src/basisbook/domain/compliance) | [`tests/unit/test_privacy_and_compliance.py`](../../../tests/unit/test_privacy_and_compliance.py) |
| `UC-54` | GCS Bucket Lock(3~5년) 비식별 검토·승인 증적 해시 원장 조회 및 감사 추적 | [`src/basisbook/domain/audit_ledger`](../../../src/basisbook/domain/audit_ledger) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |

## 3. A11 호출 API 엔드포인트 (9건)

- `GET /api/v1/audit/evidence-hashes`
- `GET /api/v1/compliance/notice`
- `GET /api/v1/history/calculations`
- `POST /api/v1/budget/optimize`
- `POST /api/v1/claims/verify`
- `POST /api/v1/estimates/from-file`
- `POST /api/v1/history/compare`
- `POST /api/v1/hotel/operations/estimate`
- `POST /api/v1/procurement/classify`

## 4. A11 연결 수직 슬라이스 및 검증 명령

- [`R1` · R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약](../slices/r1-fastapi-defense-sqlite-and-openapi.md)
- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)
- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v
PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v
make test-unit-domain
```

## 5. A11 Fail-Closed 금지 경계

- 추가 전용 감사 해시 원장(`audit_evidence_entries`)의 수정·삭제 요청 영구 금지 (무결성 체인 불변).
- 타 테넌트(`tid`)의 감사 해시나 계산 이력 교차 조회 금지 (`JWT tid` 격리 `HTTP 404`).
- 감사 로그·오류 응답(`application/problem+json`)에 원시 개인정보·토큰·비밀값 반사 허용 금지.

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A10` 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자](a10-owner-valuation-tax-and-accounting.md) · 다음 액터: [`A12` 외부 협업 15개 국가 전문자격사](a12-statutory-regulated-professionals.md)
