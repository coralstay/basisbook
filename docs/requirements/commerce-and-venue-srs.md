---
title: 전 품목 커머스(CM-01~10)·반려동물·웰니스·연계 장소(VN-01~08 × 4속성) 및 역할 분리 웹 워크스페이스 요구사항 명세서
description: '일반 소비자·반려인·웰니스·기업 대상 전 품목 10대 상품군(CM-01~10)과 연계 장소 8대 기능군 × 4대 직교 속성 번들 가견적·K-IFRS 1115·규제 차단·역할 분리 웹 워크스페이스 EARS SRS'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 전 품목 커머스 · 반려동물 · 웰니스 · 연계 장소 및 역할 분리 워크스페이스 요구사항 명세서 (`SRS` · `EARS`)

<!-- [왜] 숙박 내부 소비에 국한하지 않고 일반 소비자·반려인·웰니스·방문객·기업 고객 대상 전 품목 10대 상품군(CM-01~10, 반려동물 CM-09·웰니스 CM-10 포함)과 8대 연계 장소(VN-01~08) × 4대 직교 속성 조합, 역할 분리 3대 웹 워크스페이스(/shop·/ops·/partner·/audit)의 원가·판매가·마진·K-IFRS 1115 수익 인식·법규 차단을 모호어 없는 EARS 요구사항으로 고정한다. -->
<!-- [동작] 상위 목표(G-201~G-205), 환경 가정(ASM-201~ASM-204), 기능 요구사항(FR-201~FR-212), 정량 품질 요구사항(NFR-201~NFR-202)을 Alloy·TLA+·Z3 정형명세 및 단위 테스트와 1:1 매핑한다. -->
<!-- [확인] ~/githubs/bin/req-lint check --strict docs/requirements/commerce-and-venue-srs.md, scripts/verify_formal_specs.py, tests/unit/test_commerce_and_venue_engine.py, tests/unit/test_api_security.py. -->
<!-- [한계] 실시간 결제 대행(PG)·판매시점관리(POS) 재고 동기화·택배 배송 추적은 외부 어댑터 범위이며 도메인 코어와 로컬 웹 워크스페이스는 결정론적 가견적·회계·규제 판정만 수행한다. -->

## 1. 시스템 목적 및 상위 목표 (`Goals`)

| Goal ID | 상위 목표 (`Why`) | 성공 판정 기준 (`Falsification / Acceptance`) | 비범위 경계 (`Out-of-Scope`) |
| :---: | :--- | :--- | :--- |
| `G-201` | 동일 품목의 내부 운영 소비(`OPEX`)와 고객 판매 상품(`RETAIL_MERCHANDISE`)을 트랙에서 물리 분리해 회계 이중 계상을 차단한다 | `CM-01`~`CM-10` 전 품목에서 `OPEX_INTERNAL` 요청의 `is_sellable=False` 및 `OPEX_NOT_CUSTOMER_SELLABLE` 판정 비율이 `100%`이다 | 실시간 창고 입출고 재고 수불 장부 운영은 외부 전사적 자원관리(ERP) 범위이다 |
| `G-202` | 일반 소비자(비투숙·워크인·온라인 포함)·반려인·웰니스·기업 고객에게 10대 상품군(`CM-01`~`10`)과 8대 연계 장소(`VN-01`~`08`)를 결합한 원가·판매가·마진을 `Decimal`로 산출한다 | `CM-01`~`CM-10` 및 `VN-01`~`VN-08` × 4대 직교 속성(`4,096`조합)에서 `Decimal` 산출 오차 `0`원 및 `SHA-256` 재현율 `100%`를 달성한다 | 실시간 결제 승인(PG) 및 외부 예약 채널 자동 발권은 외부 어댑터 범위이다 |
| `G-203` | `K-IFRS 1115` 본인 총액 대 대리인 순액·선수금 부채 구분과 주류 통신판매·동물용 의약품·웰니스 질병치료·의료행위·비거래 비교군·실외 우천 대체 규제를 Fail-Closed 강제한다 | `Alloy 6` 9대 주장 반례 `0`건, `TLA+ TLC` 불변식 위반 `0`건, `Z3` 산술 보존식 `3/3` `unsat`, 파이썬 `4,096`조합 및 반려동물·웰니스 테스트 위반 `0`건을 달성한다 | 개별 세법 감면 신고 및 법적 인허가 확정은 세무사·공인회계사·변호사·행정사·수의사·약사 검토 영역이다 |
| `G-204` | 다중 액터 승인·우천 대체·정산·환불 수명주기에서 개인정보·규제 게이트 우회와 이중 정산·이중 환불을 구조적으로 불가능하게 만든다 | `TLA+ TLC` 고유 상태 `1,600`건 전수 탐색에서 게이트 우회·미승인 정산·이중 정산·데드락이 모두 `0`건이다 | 분산 데이터베이스 물리 복구 및 외부 결제사 취소 망 연동은 외부 어댑터 범위이다 |
| `G-205` | 고객·사내 운영·파트너·감사자 역할 경계를 물리적으로 분리한 웹 워크스페이스(`/shop`·`/ops`·`/partner`·`/audit`)를 제로-인라인 OWASP CSP로 제공한다 | 4개 역할 경로의 `HTTP 200`, 무인라인 `script-src 'self'` CSP, URL 세그먼트 프리셋(`?segment=pet\|wellness\|goods`), 계산 API 인증 분리 검증 통과율이 `100%`이다 | 실제 사용자 로그인 세션·결제창(PG)·클라우드 CDN 운영은 최종 배포 단계 이후 확장한다 |

---

## 2. 도메인 지식 및 환경 가정 (`D` — `Domain Assumptions`)

| ID | 우선순위 | 환경 가정 진술 (`World / Environment Fact`) | 가정 붕괴 시 감지 · 완화 수단 (`Verify`) |
| :---: | :---: | :--- | :--- |
| `ASM-201` | `P0` | 대한민국 주세법 및 주류 면허 등에 관한 법률상 전통주를 제외한 일반 주류는 온라인 통신판매 배송이 제한된다 | `Alloy:NonTraditionalAlcoholCannotShipOnline` · `TEST-202` |
| `ASM-202` | `P0` | `K-IFRS 1115` 기준에 따라 직매입 재판매(본인)는 총액 매출을, 위탁·중개(대리인)는 순액 수수료만을 매출로 인식하며, 미사용 상품권·이용권(`CM-08`)은 선수금 부채로 인식한다 | `Alloy:AgentCommissionNeverRecognizesGrossRevenue` · `Z3:AgentConservation` · `TEST-203` |
| `ASM-203` | `P0` | 비의료 웰니스·스파·에스테틱 장소(`VN-03`)는 의료법상 의료행위·치료 효능을 표방할 수 없으며, 실외 기상 의존 장소는 실내 대체 후보 또는 우천 환불 정책을 반드시 동반해야 한다 | `Alloy:WellnessMedicalClaimAlwaysBlocked` · `Alloy:OutdoorVenueWithoutMitigationAlwaysBlocked` · `TEST-204` |
| `ASM-204` | `P0` | 반려동물 상품(`CM-09`)은 약사법·동물용 의약품등 취급규칙상 동물용 의약품을 일반 커머스로 판매할 수 없으며, 웰니스 상품(`CM-10`)은 건강기능식품법·의료기기법상 질병 예방·치료 효능이나 미허가 의료기기를 표방할 수 없다 | `Alloy:PetMedicalDrugClaimAlwaysBlocked` · `Alloy:WellnessMedicalProductClaimAlwaysBlocked` · `TEST-206` |

---

## 3. 기능 요구사항 (`S` — `Functional Requirements`, `EARS` 구문)

| ID | 우선순위 | EARS 유형 | 요구사항 명세 (`RFC 2119` 규범 동사 필수) | 상위 목표 | 검증 식별자 (`Verify`) |
| :---: | :---: | :--- | :--- | :---: | :---: |
| `FR-201` | `P0` | `Ubiquitous` | `basisbook`는 항상 판매 상품 10대 카테고리(`CM-01`~`CM-10`, 반려동물 `CM-09`·웰니스 `CM-10` 포함)와 연계 장소 8대 기능군(`VN-01`~`VN-08`) 및 4대 직교 속성(`Ownership`, `SettlementAccountingModel`, `SpatialChannel × WeatherExposure`, `TargetAudience`)을 단일 표준 사전으로 반드시 제공해야 한다. | `G-202` | `TEST-201` |
| `FR-202` | `P0` | `Unwanted-Behavior` | 만약 품목 견적 요청의 트랙이 `OPEX_INTERNAL`로 지정되면, `basisbook`는 고객 판매 가능 플래그를 `is_sellable=False`로 설정하고 `OPEX_NOT_CUSTOMER_SELLABLE` 차단 코드와 `NON_REVENUE_BENCHMARK` 회계 기준을 반드시 반환해야 한다. | `G-201` | `TEST-201` |
| `FR-203` | `P0` | `Unwanted-Behavior` | 만약 `CM-05` 주류 품목이 비전통주(`is_traditional_liquor=False`)이면서 `ONLINE_DELIVERY` 채널로 판매 요청되면, `basisbook`는 `ALCOHOL_ONLINE_BLOCKED` 코드를 기록하고 `is_sellable=False`로 반드시 차단해야 한다. | `G-203` | `TEST-202` |
| `FR-204` | `P0` | `Event-Driven` | `RETAIL_MERCHANDISE` 품목의 매입 원가·포장비·로스율·반품률·목표 마진율이 입력될 때, `basisbook`는 `Decimal` 착지원가, 부가가치세 별도/포함 권장 판매가, 파트너 정산 지급액 및 `K-IFRS 1115` 수익 인식 구분(`GROSS_PRINCIPAL` · `NET_COMMISSION` · `DEFERRED_LIABILITY`)을 반드시 산출해야 한다. | `G-202` | `TEST-201` |
| `FR-205` | `P0` | `Unwanted-Behavior` | 만약 연계 장소의 운영 주체가 `BENCHMARK_ONLY`로 지정되면, `basisbook`는 `BENCHMARK_NON_TRANSACTABLE` 코드를 기록하고 `is_sellable=False` 및 인식 매출 `0원`으로 반드시 차단해야 한다. | `G-203` | `TEST-203` |
| `FR-206` | `P0` | `Unwanted-Behavior` | 만약 `VN-03` 웰니스·스파·뷰티 장소가 의료행위 주장(`has_medical_procedure_claim=True`)을 포함하면, `basisbook`는 `MEDICAL_BOUNDARY_BLOCKED` 코드를 기록하고 `is_sellable=False`로 반드시 차단해야 한다. | `G-203` | `TEST-204` |
| `FR-207` | `P0` | `Unwanted-Behavior` | 만약 연계 장소가 실외 기상 의존(`OUTDOOR_WEATHER_DEPENDENT`)이면서 실내 대체 장소(`indoor_fallback_venue_name`)와 우천 환불 정책(`has_weather_refund_policy`)이 모두 비어 있으면, `basisbook`는 `OUTDOOR_FALLBACK_REQUIRED` 코드를 기록하고 `is_sellable=False`로 반드시 차단해야 한다. | `G-203` | `TEST-203` |
| `FR-208` | `P0` | `Event-Driven` | 일반 소비자(`GENERAL_CONSUMER`) 또는 기업·투숙 고객용 상품+연계 장소 번들 견적이 요청될 때, `basisbook`는 전 항목의 규제 차단·할인·인식 매출·선수금 부채·파트너 지급액·총이익·64자 `SHA-256` 해시와 `ComplianceGuardedArtifact` 면책 봉투를 반드시 반환해야 한다. | `G-202` | `TEST-204` |
| `FR-209` | `P0` | `Unwanted-Behavior` | 만약 커머스·번들 요청이 개인정보 게이트 또는 규제 게이트에서 차단되거나 승인이 완료되지 않으면, `basisbook`는 확정·정산·이중 정산·이중 환불 상태로의 전이를 반드시 차단해야 한다. | `G-204` | `TLA-201` |
| `FR-210` | `P0` | `Unwanted-Behavior` | 만약 `CM-09` 반려동물 품목이 동물용 의약품 효능·처방(`has_pet_medical_drug_claim=True`)을 표방하면, `basisbook`는 `PET_MEDICAL_DRUG_BLOCKED` 코드를 기록하고 `is_sellable=False`로 반드시 차단해야 한다. | `G-203` | `TEST-206` |
| `FR-211` | `P0` | `Unwanted-Behavior` | 만약 `CM-10` 웰니스 품목이 질병 예방·치료 효능 또는 미허가 의료기기(`has_wellness_medical_claim=True`)를 표방하면, `basisbook`는 `WELLNESS_MEDICAL_CLAIM_BLOCKED` 코드를 기록하고 `is_sellable=False`로 반드시 차단해야 한다. | `G-203` | `TEST-206` |
| `FR-212` | `P0` | `Event-Driven` | 사용자가 역할별 웹 워크스페이스(`/shop`, `/ops`, `/partner`, `/audit`) 및 고객 세그먼트 프리셋(`?segment=pet\|wellness\|goods\|dining\|outdoor`)에 접속할 때, `basisbook`는 인라인 스크립트 없는 엄격 `Content-Security-Policy` 헤더와 역할 경계가 분리된 인터페이스를 반드시 제공해야 한다. | `G-205` | `TEST-207` |

---

## 4. 정량 품질 요구사항 (`S` — `Quality / Non-Functional Requirements`)

| ID | 우선순위 | 품질 속성 (`ISO 25010`) | 정량 요구사항 명세 (수치 · 단위 필수) | 상위 목표 | 검증 식별자 (`Verify`) |
| :---: | :---: | :--- | :--- | :---: | :---: |
| `NFR-201` | `P0` | 이식성 · 순수성 | `src/basisbook/domain/commerce/` 모듈은 항상 외부 서드파티 패키지 `0개` 및 타 형제 도메인 모듈 `import 0건`으로 파이썬 표준 라이브러리만으로 반드시 동작해야 한다. | `G-202` | `TEST-205` |
| `NFR-202` | `P0` | 정확성 · 정형 일관성 | `basisbook`의 연계 장소 `4,096`개 직교 조합 전수 반증 테스트는 항상 로컬 단일 코어 기준 `2,000ms` 이내에 `0`건 실패로 반드시 완료되어야 하며 `Alloy 6` 9대 주장 및 `TLA+ TLC` 6대 불변식과 `100%` 일치해야 한다. | `G-203` | `TEST-203` |
