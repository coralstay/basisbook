---
title: basisbook 액터·관점·수직 슬라이스 온보딩 허브
description: 'settlebook/docs/specs/slices/ 구조를 계승한 17대 액터(비즈니스 15·운영 2), 5대 독자 진입 경로, 4대 관점 수직 슬라이스 및 Alloy·TLA+·Z3 정형 불변식 지도'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 액터 · 관점 · 수직 슬라이스 온보딩 허브 (`docs/specs/slices/`)

<!-- [왜] 비즈니스 15대 액터·운영 2대 액터와 상품 10군(반려동물 CM-09·웰니스 CM-10 포함) × 연계 장소 8군 × 4속성 조합 시나리오, 역할 분리 3대 웹 워크스페이스(/shop·/ops·/partner·/audit)를 산문 목록으로만 나열하면 탐색과 유지가 불가능하므로, settlebook의 수직 슬라이스 허브 구조를 따라 독자별 5분 진입 경로·관점별 슬라이스·정형 불변식·기계 검증 명령을 한 장에 집약한다. -->
<!-- [동작] 5대 독자 진입 경로, 17대 액터 권한·경계 지도, 4대 관점 11개 수직 슬라이스, Alloy·TLA+·Z3 정형 불변식 대조표를 제공한다. -->
<!-- [확인] scripts/sync_use_cases.py --check(도메인 22/22 · 라우트 43/43 100% 역방향 커버리지, 비즈니스 69/69 · 운영 8/8 IMPLEMENTED) 및 scripts/verify_formal_specs.py. -->
<!-- [한계] 모든 도메인 코어·로컬 워크스페이스 구현과 정형 검증을 완료했으며, 클라우드 배포(Google Cloud Platform)는 유휴($0) 상태로 유지하고 로컬호스트 검증으로 운영한다. -->

> 상위 명세 허브: [`docs/specs/README.md`](../README.md) · 비즈니스 유즈케이스 정본: [`docs/use-cases/catalog.json`](../../use-cases/catalog.json) · 비즈니스 액터 다이어그램: [`01-actor-use-case-diagrams.md`](../../use-cases/01-actor-use-case-diagrams.md) · 운영 액터 다이어그램: [`ops-actor-use-case-diagrams.md`](../../runbooks/ops-actor-use-case-diagrams.md) · 정형명세 허브: [`formal/README.md`](../../../formal/README.md)

## 1. 역방향 코드 커버리지 · 정형 검증 실측 요약

| 검증 대상 자산 | 실측 총량 | 매핑·통과율 | 기계 검증 명령 |
| :--- | :---: | :---: | :--- |
| 순수 도메인 패키지 (`src/basisbook/domain/*`) | `22`개 | `100%` (`22/22`) | `python3 -B scripts/sync_use_cases.py --check` |
| FastAPI 비즈니스 엔드포인트 · 역할 워크스페이스 (`src/basisbook/api/app.py`) | `43`개 (`API 39` · `UI 4`) | `100%` (`43/43`) | `python3 -B scripts/sync_use_cases.py --check` |
| 비즈니스 액터 · 유즈케이스 (`A01`~`A12`, `A15`~`A17`) | `15`명 · `69`건 (`PLANNED 0`) | `100%` (`69/69`) | `python3 -B scripts/sync_use_cases.py --check` |
| 운영 액터 · 유즈케이스 (`A13`~`A14`) | `2`명 · `8`건 (`PLANNED 0`) | `100%` (`8/8`) | `python3 -B scripts/sync_use_cases.py --check` |
| `Alloy 6` 관계·규제 주장 · 충족성 증인 | 주장 `9`건 · 증인 `1`건 | 반례 `0`건 | `python3 -B scripts/verify_formal_specs.py` |
| `TLA+ TLC` 승인·정산·우천 대체 상태 머신 | 고유 상태 `1,600`건 · 불변식 `6`건 | 위반·데드락 `0`건 | `python3 -B scripts/verify_formal_specs.py` |
| `Z3 SMT` 회계·로스·부가가치세·리파이낸싱·최소납부세제·기금 보존식 | `6`건 | 반례 `0`건 (`6/6 unsat`) | `python3 -B scripts/verify_formal_specs.py` |
| 파이썬 연계 장소 직교 조합 전수 반증 매트릭스 | `4,096`조합 | 위반 `0`건 | `PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v` |

## 2. 독자 역할별 5분 진입 경로 (*Docs for Developers* · `settlebook` 계승)

| 독자 역할 | 목표 | 권장 진입 순서 |
| :--- | :--- | :--- |
| **신규 백엔드·도메인 개발자** | 순수 stdlib 코어 경계, 7종 파서, 가견적·배낭·호텔 운영·전 품목 커머스/장소 엔진·역할 웹 UI까지 5분 내 진입 | [`B1`](#b1-7종-결정론적-파일-파싱--가견적--실적-차이) -> [`B2`](#b2-전사-36종-지출-분류--p0p1-다중-선택-배낭) -> [`B4`](#b4-전-품목-커머스cm-0110--반려동물--웰니스--연계-장소vn-0108--4속성-번들) -> [`R1`](#r1-fastapi-방어-미들웨어--개인정보-차단--면책-봉투) -> [`R2`](#r2-역할-분리-3대-웹-워크스페이스-shop--ops--partner--audit) |
| **상품 기획(MD) · 커머스 · 파트너 담당자** | 화장품·의류·리넨·음료·주류·케이크·반려동물(`CM-09`)·웰니스(`CM-10`)·굿즈·이용권과 8대 연계 장소의 원가·마진·우천 대체·규제 경계 확인 | [`B4`](#b4-전-품목-커머스cm-0110--반려동물--웰니스--연계-장소vn-0108--4속성-번들) -> [`R2`](#r2-역할-분리-3대-웹-워크스페이스-shop--ops--partner--audit) -> [`commerce-and-venue-srs.md`](../../requirements/commerce-and-venue-srs.md) -> [`CommerceAndVenueModel.als`](../../../formal/alloy/CommerceAndVenueModel.als) |
| **재무 · 회계 · 보안 · 전문자격사 리뷰어** | `K-IFRS 1115` 본인 총액 대 대리인 순액, 개인정보 `HTTP 422` 비반사, 15개 법정 업역 면책 봉투, `SHA-256` 역검증 점검 | [`P1`](#p1-개인신용정보-http-422-차단--국외이전-통제--15개-업역-면책) -> [`B4`](#b4-전-품목-커머스cm-0110--반려동물--웰니스--연계-장소vn-0108--4속성-번들) -> [`R2`](#r2-역할-분리-3대-웹-워크스페이스-shop--ops--partner--audit) -> [`formal/README.md`](../../../formal/README.md) |
| **운영 · SRE · 릴리스 담당자** | 무우회 CI, 저작권 4등급 위생, Tier 0 `$10` 비용 가드, 카나리·블루-그린 및 이중 서명 태그 롤백 파악 | [`O1`](#o1-ci-품질보안저작권-4등급코드-유즈케이스-양방향-게이트) -> [`O2`](#o2-tier-0-cloud-run-배포--이중-서명-태그-롤백--고아-자원-감사) -> [`ops-actor-use-case-diagrams.md`](../../runbooks/ops-actor-use-case-diagrams.md) |
| **AI 코딩 에이전트 컨텍스트 라우터** | 문서 전체를 읽지 않고 대상 도메인 슬라이스·정형 불변식·정확한 검증 명령으로 직행 | [`slices/README.md`](README.md) -> 대상 슬라이스 -> `make verify-gates-and-tests` |

## 3. 17대 액터(비즈니스 15 · 운영 2) 경계 지도

| 집단 | 액터 ID | 액터명 | 주요 관여 슬라이스 |
| :--- | :---: | :--- | :--- |
| 집단 1. 일상 운영 · 조달 · 매출 | `A01`~`A05` | 구매·자재, 총지배인·결재자, 식음·연회·OTA, 컨시어지·제휴, 사무·IT·FinOps | `B1`, `B2`, `B3`, `B4` |
| 집단 2. 현장 인력 · 시설 · 건축 | `A06`~`A08` | 인사·노무, 시설관리(FM)·안전, 신축·리모델링·실내건축 | `B2`, `B3`, `B5` |
| 집단 3. 자금 · 투자 · 세무 · 회계 | `A09`~`A10` | 자금·보험·리스·결제, 소유주·자산운용·재무·세무·회계 | `B4`, `B5`, `P1` |
| 집단 4. 보안 · 감사 · 전문자격사 | `A11`~`A12` | 보안·개인정보·내부 감사자, 외부 15개 국가 전문자격사 | `R1`, `P1`, `P2` |
| **집단 5. 전 품목 커머스 · 반려동물 · 웰니스 · 연계 장소 · 일반 소비자** | **`A15`~`A17`** | **일반 소비자(워크인·온라인·반려인·웰니스), 전 품목 MD·소싱 담당자, 연계 장소(`VN-01`~`08`) 파트너 운영자** | **`B4`, `R1`, `R2`, `P1`** |
| 운영 집단 1~2. 데이터 · 플랫폼 SRE | `A13`~`A14` | 기준 데이터 팩·외곽 전처리 운영자, 플랫폼·SRE·릴리스 운영자 | `O1`, `O2`, `P2` |

## 4. 4대 관점 · 11개 수직 슬라이스 지도

### 관점 1. 비즈니스 도메인 슬라이스 (`B1` ~ `B5`)

#### `B1`. 7종 결정론적 파일 파싱 · 가견적 · 실적 차이
- **유즈케이스**: `UC-01`~`UC-05`, `UC-11`, `UC-15`, `UC-31`, `UC-55`
- **핵심 코드**: [`src/basisbook/domain/ingestion/`](../../../src/basisbook/domain/ingestion), [`src/basisbook/domain/estimation/`](../../../src/basisbook/domain/estimation), [`src/basisbook/domain/policies/`](../../../src/basisbook/domain/policies)
- **API**: `POST /api/v1/formats/validate`, `POST /api/v1/estimates/from-file`

#### `B2`. 전사 36종 지출 분류 · P0/P1 다중 선택 배낭 최적화
- **유즈케이스**: `UC-06`~`UC-08`, `UC-16`, `UC-17`, `UC-34`, `UC-38`~`UC-40`
- **핵심 코드**: [`src/basisbook/domain/expenditure_taxonomy/`](../../../src/basisbook/domain/expenditure_taxonomy), [`src/basisbook/domain/budget_optimizer/`](../../../src/basisbook/domain/budget_optimizer)
- **API**: `GET /api/v1/taxonomy/catalog`, `POST /api/v1/procurement/classify`, `POST /api/v1/budget/optimize`

#### `B3`. 호텔 월간 운영(USALI 12판 · 2026 기준) · 실내건축 일위대가
- **유즈케이스**: `UC-09`, `UC-10`, `UC-13`, `UC-14`, `UC-32`, `UC-33`, `UC-35`~`UC-37`
- **핵심 코드**: [`src/basisbook/domain/hotel_operations/`](../../../src/basisbook/domain/hotel_operations), [`src/basisbook/domain/remodeling/`](../../../src/basisbook/domain/remodeling)
- **API**: `POST /api/v1/hotel/operations/estimate`

#### `B4`. 전 품목 커머스(`CM-01`~`10` · 반려동물 · 웰니스) · 연계 장소(`VN-01`~`08` × 4속성) 번들
- **유즈케이스**: `UC-12`, `UC-56`~`UC-65` (화장품·의류·리넨·음료·주류·케이크·굿즈·이용권·반려동물 `CM-09`·웰니스 `CM-10` + 8대 연계 장소 + 일반 소비자 B2C)
- **핵심 코드**: [`src/basisbook/domain/commerce/`](../../../src/basisbook/domain/commerce)
- **API**: `GET /api/v1/commerce/catalog`, `POST /api/v1/commerce/merchandise/estimate`, `POST /api/v1/commerce/bundle/estimate`
- **정형 불변식**: `Alloy:CommerceAndVenueModel` (9대 주장 반례 0건 + 1건 충족성 증인), `TLA+:CommerceApprovalAndSettlement` (`1,600` 상태 위반 0건), `Z3:AgentConservation/LandedCost/VatRoundTrip` (`3/3 unsat`)

#### `B5`. 전사 운영 분석 · 현장 노무/시설/인허가 · 자금/가치평가/세무/K-IFRS/실사/감사원장 (구현 완료)
- **유즈케이스**: `UC-18`~`UC-26`, `UC-30`~`UC-52`, `UC-54` (`69/69` 비즈니스 + `8/8` 운영 전체 `IMPLEMENTED`, `PLANNED 0`)
- **핵심 코드**: [`variance_analytics/`](../../../src/basisbook/domain/variance_analytics), [`fnb_banquet/`](../../../src/basisbook/domain/fnb_banquet), [`channel_revenue/`](../../../src/basisbook/domain/channel_revenue), [`partner_packages/`](../../../src/basisbook/domain/partner_packages), [`it_finops/`](../../../src/basisbook/domain/it_finops), [`labor_hr_kr/`](../../../src/basisbook/domain/labor_hr_kr), [`facility_mgmt/`](../../../src/basisbook/domain/facility_mgmt), [`remodeling_permit/`](../../../src/basisbook/domain/remodeling_permit), [`treasury_insurance/`](../../../src/basisbook/domain/treasury_insurance), [`valuation/`](../../../src/basisbook/domain/valuation), [`tax_accounting_kr/`](../../../src/basisbook/domain/tax_accounting_kr), [`acquisition_dd/`](../../../src/basisbook/domain/acquisition_dd), [`audit_ledger/`](../../../src/basisbook/domain/audit_ledger)
- **API**: `/api/v1/estimates/expiry-audit`, `/estimates/variance`, `/hotel/operations/stabilized-noi`, `/hotel/fnb/estimate`, `/hotel/channels/net-revpar`, `/partners/supplier-compare`, `/finops/*`, `/labor/*`, `/facility/*`, `/permitting/*`, `/remodeling/overhead-and-license-audit`, `/treasury/*`, `/valuation/*`, `/tax/*`, `/accounting/kifrs-bridge`, `/acquisition/due-diligence`, `GET /api/v1/audit/evidence-hashes`
- **요구사항 · 정형 불변식**: [`operations-and-enterprise-srs.md`](../../requirements/operations-and-enterprise-srs.md) (`FR-301`~`312`), `Z3:RefinancingTripleConstraint/MinimumTaxGate/TourismFundCapSplit` (`6/6 unsat`)

### 관점 2. 런타임 · API 방어 경계 · 역할 웹 워크스페이스 슬라이스 (`R1` ~ `R2`)

#### `R1`. FastAPI 방어 미들웨어 · 개인정보 차단 · 면책 봉투
- **핵심 코드**: [`src/basisbook/api/app.py`](../../../src/basisbook/api/app.py), [`src/basisbook/api/security.py`](../../../src/basisbook/api/security.py), [`src/basisbook/api/privacy_guard.py`](../../../src/basisbook/api/privacy_guard.py), [`src/basisbook/domain/compliance/`](../../../src/basisbook/domain/compliance)
- **불변식**: 2 MiB 본문 상한 -> 3등급 속도 제한 -> 상수 시간 `Bearer`/`X-API-Key` 인증 -> `HTTP 422` 개인·신용정보 비반사 차단 -> `HTTP 428` 사전 고지 게이트 -> `ComplianceGuardedArtifact` 비우회 포장

#### `R2`. 역할 분리 3대 웹 워크스페이스 (`/shop` · `/ops` · `/partner` · `/audit`)
- **유즈케이스**: `UC-66` (`A15` `/shop` + `?segment=pet|wellness|goods|dining|outdoor`), `UC-67` (`A16` `/ops`), `UC-68` (`A17` `/partner`), `UC-69` (`A12` `/audit`)
- **핵심 코드**: [`src/basisbook/web/`](../../../src/basisbook/web), [`src/basisbook/api/app.py`](../../../src/basisbook/api/app.py), [`src/basisbook/api/security.py`](../../../src/basisbook/api/security.py)
- **불변식**: 빌드 도구 없는 정적 HTML/CSS/JS 서빙, 무인라인 스크립트 OWASP `Content-Security-Policy` (`script-src 'self'`), 무-`innerHTML` 순수 DOM 조립, 고객 워크스페이스에서 내부 `OPEX`/원가 비노출, 계산 API 인증 분리 유지

### 관점 3. 운영 · CI/CD 슬라이스 (`O1` ~ `O2`)

#### `O1`. CI 품질 · 보안 · 저작권 4등급 · 코드-유즈케이스 양방향 게이트
- **운영 유즈케이스**: `OPS-01`~`OPS-03`, `OPS-08`
- **핵심 코드**: [`scripts/sync_use_cases.py`](../../../scripts/sync_use_cases.py), [`references/sync_references.py`](../../../references/sync_references.py), [`scripts/check_license_policy.py`](../../../scripts/check_license_policy.py), [`scripts/verify_formal_specs.py`](../../../scripts/verify_formal_specs.py)

#### `O2`. Tier 0 Cloud Run 배포 · 이중 서명 태그 롤백 · 고아 자원 감사
- **운영 유즈케이스**: `OPS-04`~`OPS-07`
- **핵심 코드**: [`scripts/app_tag_rollback.py`](../../../scripts/app_tag_rollback.py), [`scripts/terraform_tag_rollback.py`](../../../scripts/terraform_tag_rollback.py), [`scripts/check_deploy_status.py`](../../../scripts/check_deploy_status.py), [`infra/terraform/`](../../../infra/terraform)

### 관점 4. 횡단 정책 슬라이스 (`P1` ~ `P2`)

#### `P1`. 개인·신용정보 `HTTP 422` 차단 · 국외이전 통제 · 15개 업역 면책 (`UC-27`, `UC-28`, `UC-53`)
- **핵심 코드**: [`src/basisbook/api/privacy_guard.py`](../../../src/basisbook/api/privacy_guard.py), [`src/basisbook/domain/compliance/guard.py`](../../../src/basisbook/domain/compliance/guard.py)

#### `P2`. 외부 의존성 `0`개 순수 코어 · `Decimal` 결정론 · Python 3.14 단일 런타임
- **검증**: `tests/unit/test_domain_policies.py`, `.tool-versions` (`3.14.11`), `Dockerfile` (`python:3.14-slim-bookworm`)

## 5. 개별 수직 슬라이스 문서 목록 (`catalog.json` 정본)

| 슬라이스 문서 | 관점 | 커버리지 |
| :--- | :---: | :--- |
| [B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이](b1-parsers-estimation-and-variance.md) | `business` | `6`경로 · `5`파일 · `9`UC |
| [B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](b2-taxonomy-and-knapsack-budget.md) | `business` | `3`경로 · `3`파일 · `9`UC |
| [B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](b3-hotel-operations-and-remodeling.md) | `business` | `3`경로 · `4`파일 · `9`UC |
| [B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들](b4-commerce-pet-wellness-and-venues.md) | `business` | `4`경로 · `3`파일 · `11`UC |
| [B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](b5-enterprise-hr-facility-permit-finance-tax-dd.md) | `business` | `8`경로 · `7`파일 · `7`UC |
| [R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약](r1-fastapi-defense-sqlite-and-openapi.md) | `runtime_data` | `5`경로 · `5`파일 · `4`UC |
| [R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](r2-role-workspaces-and-chrome-e2e.md) | `runtime_data` | `5`경로 · `8`파일 · `4`UC |
| [O1. 무우회 CI · Code-as-SSOT 양방향 잠금 · 보안 · 정형 검증 게이트](o1-ci-ssot-security-and-formal-gates.md) | `operations_cicd` | `0`경로 · `6`파일 · `4`UC |
| [O2. 로컬 전용 런처 · Tier 0 $10 비용 가드 · 이중 서명 태그 롤백](o2-terraform-cost-guard-and-dual-tag-rollback.md) | `operations_cicd` | `0`경로 · `5`파일 · `4`UC |
| [P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](p1-compliance-privacy-and-regulated-professions.md) | `cross_cutting_policies` | `1`경로 · `3`파일 · `3`UC |
| [P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](p2-pure-core-determinism-and-python314.md) | `cross_cutting_policies` | `0`경로 · `4`파일 · `3`UC |
