---
title: 운영 분석 · 현장 노무/시설/인허가 · 자금/가치평가/세무/K-IFRS/실사/감사원장 요구사항 명세서
description: '1~3단계 전사 확장 도메인(운영 데이터 팩 게이트 OPS-01~02, 분석 코어, 고용·노무, 시설안전·LCC, 인허가·조례, 자금·보험, 다중 가치평가, 한국 5대 세목·K-IFRS 8종, 인수 실사, 비식별 해시 원장) EARS SRS'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 운영 분석 · 현장 인력/시설/인허가 · 자금/가치평가/세무/실사/감사원장 요구사항 명세서 (`SRS` · `EARS`)

<!-- [왜] 1~3단계에서 구현한 운영 데이터 팩 게이트(OPS-01~02)와 13개 신규 비즈니스 도메인 패키지(variance_analytics, fnb_banquet, channel_revenue, partner_packages, it_finops, labor_hr_kr, facility_mgmt, remodeling_permit, treasury_insurance, valuation, tax_accounting_kr, acquisition_dd, audit_ledger)의 계산 불변식·법령 경계·면책·감사 체인을 모호어 없는 EARS 구문으로 고정한다. -->
<!-- [동작] 상위 목표(G-301~G-305), 환경 가정(ASM-301~ASM-304), 기능 요구사항(FR-301~FR-312), 정량 품질 요구사항(NFR-301~NFR-302)을 단위 테스트·Z3 정형 검증·FastAPI 엔드포인트와 1:1 매핑한다. -->
<!-- [확인] ~/githubs/bin/req-lint check --strict docs/requirements/operations-and-enterprise-srs.md, tests/unit/test_stage1_ops_and_analytics.py, test_stage2_field_domains.py, test_stage3_finance_and_audit.py, scripts/verify_formal_specs.py. -->
<!-- [한계] 본 명세의 모든 세무·노무·건축·가치평가·보험 산출은 참고 시뮬레이션이며, 최종 대외 신고·결산·인허가·계약은 15개 국가 전문자격사 검토를 전제한다. -->

## 1. 시스템 목적 및 상위 목표 (`Goals`)

| Goal ID | 상위 목표 (`Why`) | 성공 판정 기준 (`Falsification / Acceptance`) | 비범위 경계 (`Out-of-Scope`) |
| :---: | :--- | :--- | :--- |
| `G-301` | 비정형 원천 자료의 외곽 사람 서명 사전 정제(`OPS-01`)와 시행일 버전 기준 팩 만료 차단(`OPS-02`)으로 코어 오염과 구버전 단가 사용을 방지한다 | `OPS-01` 봉투 위변조 차단율 `100%` 및 `OPS-02` `effective_from`/`effective_to` 만료 팩 차단율 `100%`를 달성한다 | 원격 공표 기관 자동 스크래핑은 `ADR-0002 D25`에 따라 영구 제외한다 |
| `G-302` | 실적 차이·안정화 NOI·식음연회·채널 Net RevPAR·제휴 우천 비교·IT FinOps 분석을 `Decimal` 결정론으로 통합한다 | 1단계 운영 분석 9종 유즈케이스의 `Decimal` 재현율 `100%` 및 `ComplianceGuardedArtifact` 부착률 `100%`를 달성한다 | 외부 채널 매니저(CMS) 실시간 요금 자동 송출은 외부 어댑터 범위이다 |
| `G-303` | 한국 2026~2033 연금·통상임금 익명 집계, 6대+ 법정 안전 P0 바닥원가·LCC·CAPEX, 신축 10/리모델링 5 인허가·지자체 조례 경계를 Fail-Closed 강제한다 | 미등록 지자체 Fail-Closed 차단, 분할발주 면허 위반 탐지, 8단계 규모 임계치·장애인부담금 정확 일치율 `100%`를 달성한다 | 개별 근로자 인사·급여 명세 처리와 법정 인허가 전자 접수는 범위 밖이다 |
| `G-304` | 보험 6종, 리스(K-IFRS 1116)·관광기금, 다중 가치평가 9종·3모드·리파이낸싱 3중 제약·목표 IRR 입찰가, 한국 5대 세목·6분기 취득세·K-IFRS 8종·인수 실사를 단방향 DAG로 통합한다 | 금지 법정 명칭 `0`건, `Z3` 리파이낸싱·최소납부세제·관광기금 보존식 `6/6` `unsat`, 단위 테스트 실패 `0`건을 달성한다 | 국가 전문자격사 법정 문서 발행 및 보험·금융 상품 모집·중개는 원천 제외한다 |
| `G-305` | 모든 계산 응답의 `ComplianceGuardedArtifact` SHA-256 지문을 개인정보 없는 연쇄 해시 원장(`UC-54`)에 자동 기록하고 실시간 조회·변조 탐지한다 | 모든 계산 엔드포인트 호출 후 `GET /api/v1/audit/evidence-hashes` 적재율 `100%` 및 1바이트 변조 탐지율 `100%`를 달성한다 | 클라우드 GCS Bucket Lock WORM 물리 영속화는 클라우드 배포 어댑터 범위이다 |

---

## 2. 도메인 지식 및 환경 가정 (`D` — `Domain Assumptions`)

| ID | 우선순위 | 환경 가정 진술 (`World / Environment Fact`) | 가정 붕괴 시 감지 · 완화 수단 (`Verify`) |
| :---: | :---: | :--- | :--- |
| `ASM-301` | `P0` | 대한민국 국민연금 사업주 부담률은 2026년 `4.75%`에서 2033년 `6.50%`까지 단계 인상되며, 노무 계산은 개인식별정보 없는 익명 집계 인력군 입력만 허용한다 | `TEST-302` · `privacy_guard HTTP 422` |
| `ASM-302` | `P0` | 미등록 지자체 조례나 만료된 시행일 기준 팩에 대해서는 임의 추정치를 적용할 수 없으며 Fail-Closed로 경보 또는 차단해야 한다 | `TEST-301` · `TEST-302` |
| `ASM-303` | `P0` | `K-IFRS 1113` 공정가치는 거래원가 `0%`, `K-IFRS 1036` 사용가치는 최대 `5년` 세전·성능개선 자본적지출 제외, `K-IFRS 1012` 이연법인세는 미할인 원칙을 따른다 | `TEST-303` |
| `ASM-304` | `P0` | 과밀억제권역 취득세 6분기, 리츠/PFV 2년 추징(일몰 `2027-12-31`), 외국인투자 취득세 일몰(`2025-12-31`), 외국인 호텔 부가세 환급 일몰(`2028-12-31`), 취득세 200만원 초과 `85%` 최소납부세제 경계를 기준일 기준으로 판정한다 | `TEST-303` · `Z3:MinimumTaxGate` |

---

## 3. 기능 요구사항 (`S` — `Functional Requirements`, `EARS` 구문)

| ID | 우선순위 | EARS 유형 | 요구사항 명세 (`RFC 2119` 규범 동사 필수) | 상위 목표 | 검증 식별자 (`Verify`) |
| :---: | :---: | :--- | :--- | :---: | :---: |
| `FR-301` | `P0` | `Event-Driven` | 외곽 비정형 자료가 7종 계약 형식으로 사전 정제(`OPS-01`)될 때, `basisbook`는 64자 `SHA-256` 해시와 사람 검토 서명 메타데이터 봉투를 반드시 생성·검증해야 한다. | `G-301` | `TEST-301` |
| `FR-302` | `P0` | `Unwanted-Behavior` | 만약 기준 팩 조회 기준일이 등록된 `effective_from` 이전이거나 `effective_to` 이후이면(`OPS-02`), `basisbook`는 만료·미시행 팩 사용을 반드시 Fail-Closed로 차단해야 한다. | `G-301` | `TEST-301` |
| `FR-303` | `P0` | `Event-Driven` | 예산 대 실적 차이(`UC-31`), 안정화 NOI(`UC-34`), 식음·연회(`UC-35`), 채널 Net RevPAR(`UC-36`), 제휴 공급사 우천 비교(`UC-37`), IT FinOps(`UC-38`, `UC-40`)가 요청될 때, `basisbook`는 `Decimal` 정밀도 결과와 64자 `SHA-256` 해시 및 `ComplianceGuardedArtifact` 봉투를 반드시 반환해야 한다. | `G-302` | `TEST-301` |
| `FR-304` | `P0` | `Event-Driven` | 익명 임금군과 상시근로자 수가 입력될 때(`UC-23`, `UC-24`, `UC-41`, `UC-42`), `basisbook`는 2026~2033 국민연금 단계 인상, 통상임금 연장수당 영향, 4조3교대 소요 인원, 8단계 임계치·장애인고용부담금 및 불법파견 위험 등급을 반드시 산출해야 한다. | `G-303` | `TEST-302` |
| `FR-305` | `P0` | `Event-Driven` | 건물 제원·설비 조건·월별 에너지·다년 CAPEX 후보가 입력될 때(`UC-18`, `UC-19`, `UC-43`, `UC-44`), `basisbook`는 6대+ 법정 안전점검 P0 바닥원가, ISO 15686-5 LCC 비교, 계절 이상치 탐지 및 NPV/IRR 순위를 반드시 계산해야 한다. | `G-303` | `TEST-302` |
| `FR-306` | `P0` | `Unwanted-Behavior` | 만약 지자체 조례 점검 요청(`UC-21`)에 미등록 지자체 코드가 전달되거나 학교 절대정화구역(`50m` 이내) 조건이 감지되면, `basisbook`는 `UNREGISTERED_MUNICIPALITY_FAIL_CLOSED` 또는 `SCHOOL_ABSOLUTE_ZONE_HOTEL_PROHIBITED` 경보를 반드시 반환해야 한다. | `G-303` | `TEST-302` |
| `FR-307` | `P0` | `Event-Driven` | 보험 6종 견적(`UC-47`), 구매 대 K-IFRS 1116 리스·대출·PG(`UC-48`), 관광진흥개발기금 우대융자(`UC-49`)가 요청될 때, `basisbook`는 연면적 `2,000m²` 이상 특수건물 의무 화재보험 공백, 리스부채 현재가치 및 기금 한도별 이자 절감액을 반드시 산출해야 한다. | `G-304` | `TEST-303` |
| `FR-308` | `P0` | `State-Driven` | 사용자가 `UC-50` 평가 모드(`KIFRS_1113_FAIR_VALUE` 또는 `KIFRS_1036_VALUE_IN_USE`)를 선택한 상태에서 리파이낸싱·입찰가 평가를 산출하는 동안, `basisbook`는 각각 매각비용 `0%` 또는 명시적 현금흐름 최대 `5년` 세전·성능개선 CAPEX 제외 규칙과 LTV·DSCR·Debt Yield 3중 제약 최솟값을 반드시 강제해야 한다. | `G-304` | `TEST-303` |
| `FR-309` | `P0` | `Event-Driven` | 2026 한국 5대 세목(`UC-25`) 또는 대도시 6분기 취득세(`UC-51`)가 요청될 때, `basisbook`는 기준일 기준 일몰 경과 여부, 리츠/PFV 2년 추징 경보, 사치성 중과(`13.40%`), 취득세 200만원 초과 `85%` 최소납부세제 게이트를 반드시 적용해야 한다. | `G-304` | `TEST-303` |
| `FR-310` | `P0` | `Event-Driven` | K-IFRS 8개 기준서 브리지(`UC-26`) 또는 인수 실사 패키지(`UC-52`)가 요청될 때, `basisbook`는 `K-IFRS 1012` 미할인 이연법인세와 `2027 K-IFRS 1118` MPM 영업이익 조정표, 위반건축·설비·노무·세무 통합 총인수원가와 적신호 코드를 반드시 반환해야 한다. | `G-304` | `TEST-303` |
| `FR-311` | `P0` | `Event-Driven` | 모든 계산 엔드포인트가 `ComplianceGuardedArtifact` 응답을 생성할 때(`UC-54`), `basisbook`는 개인정보 없는 산출물 `SHA-256` 지문을 연쇄 해시 원장에 자동 기록하고 `GET /api/v1/audit/evidence-hashes` 조회 시 제네시스부터 무결성을 반드시 재검증해야 한다. | `G-305` | `TEST-303` |
| `FR-312` | `P0` | `Ubiquitous` | `basisbook`의 모든 1~3단계 계산 응답과 웹 워크스페이스(`/ops`, `/partner`, `/audit`)는 항상 금지 법정 명칭 `0`건, 인라인 스크립트 `0`건(`script-src 'self'`), 15개 국가 전문자격사 핸드오프 봉투를 반드시 유지해야 한다. | `G-304` | `TEST-303` |

---

## 4. 정량 품질 요구사항 (`S` — `Quality / Non-Functional Requirements`)

| ID | 우선순위 | 품질 속성 (`ISO 25010`) | 정량 요구사항 명세 (수치 · 단위 필수) | 상위 목표 | 검증 식별자 (`Verify`) |
| :---: | :---: | :--- | :--- | :---: | :---: |
| `NFR-301` | `P0` | 이식성 · 순수성 | `src/basisbook/domain/*`의 22개 순수 도메인 패키지는 항상 외부 서드파티 패키지 `0`개 및 신규 1~3단계 패키지의 형제 도메인 `import 0`건으로 Python 3.14 표준 라이브러리만으로 반드시 동작해야 한다. | `G-304` | `TEST-303` |
| `NFR-302` | `P0` | 완전성 · 정형 일관성 | `docs/use-cases/catalog.json`과 `docs/runbooks/ops-use-cases.json`은 항상 비즈니스 `69/69`건·운영 `8/8`건(`PLANNED 0`건), 라우트 `43/43`개(`100%` 역방향 커버리지), `Alloy 6` `9/9`, `TLA+ TLC` `1,600`상태 위반 `0`건, `Z3 SMT` `6/6` `unsat`을 반드시 유지해야 한다. | `G-305` | `SYNC-301` |
