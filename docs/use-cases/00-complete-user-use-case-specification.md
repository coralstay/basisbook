---
title: basisbook 비즈니스 이용자 유즈케이스 완전 명세서 (A01 ~ A12 · UC-01 ~ UC-55)
description: '12대 비즈니스·감사·외부 전문자격사 액터(A01~A12)의 55개 비즈니스 유즈케이스(구현 20건 · 명세 확정 35건)와 코드·API 추적 단일 정본 명세서'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# `basisbook` 비즈니스 이용자 유즈케이스 완전 명세서 (`A01` ~ `A12` · `UC-01` ~ `UC-55`)

<!-- [왜] 호텔·사무/IT·시설·노무·건축/인허가·자금/보험·가치평가/세무/회계·감사/15개 전문자격사 12대 비즈니스 액터의 55개 유즈케이스와 차단 경계를 코드 구현 전 완전 명세해 기능 누락과 법적 경계 이탈을 막는다. -->
<!-- [동작] 12대 비즈니스 액터(A01~A12), 55개 유즈케이스(구현·검증 완료 20건 + 명세 확정 35건)와 코드·API 1:1 추적 표를 유지하며, 액터별 Mermaid 다이어그램(01-actor-use-case-diagrams.md) 및 분리된 운영 유즈케이스(docs/runbooks/ops-actor-use-case-diagrams.md)와 동기화한다. -->
<!-- [확인] docs/use-cases/catalog.json(55건 1:1 일치), make check-use-cases-and-ast, make check-onboarding-site, make check-docsync-ledger. -->
<!-- [한계] 내부 기준 데이터·플랫폼/SRE 운영 유즈케이스(A13~A14 · OPS-01~OPS-08)는 docs/runbooks/ops-use-cases.json과 ops-actor-use-case-diagrams.md로 물리 분리해 관리한다. -->

> 정본 카탈로그: [`catalog.json`](catalog.json) · 액터별 Mermaid 다이어그램(13장): [`01-actor-use-case-diagrams.md`](01-actor-use-case-diagrams.md) · 요약 지도: [`README.md`](README.md) · 분리된 운영 유즈케이스(`A13`~`A14` · `OPS-01`~`08`): [`ops-actor-use-case-diagrams.md`](../runbooks/ops-actor-use-case-diagrams.md) · 확정 의사결정: [`ADR-0002`](../adr/0002-master-decisions-and-v3-architecture.md) · 36종 분류 다이어그램: [`16-full-expenditure-taxonomy-and-crawl-boundary.md`](16-full-expenditure-taxonomy-and-crawl-boundary.md)

---

## 1. 법적 경계 및 이용 전제 (모든 유즈케이스 공통)

1. **참고용 시뮬레이션 원칙**: `basisbook`의 모든 가견적·예산 배분·노무·인허가·가치평가·세무·회계 산출물은 입력된 가정과 공표 기준일 데이터 팩을 바탕으로 계산한 **참고용 시뮬레이션 자료**이며 법적 효력을 갖지 않는다.
2. **15개 국가 전문자격사·법정 등록업종 공동 의사결정 경계**: 최종 거래·신고·결산·고용·설계·인허가·점검·보험·금융 의사결정은 반드시 해당 분야 국가 전문자격사 및 법정 등록업종과 함께 검증·확정한다.
   - 감정평가사 · 공인회계사 · 세무사 · 공인노무사 · 건축사 · 기술사 · 행정사 · 변호사 · 공인중개사 · 보험설계사/대리점/중개사/계리사/손해사정사 · 등록 금융상품/투자자문업자 · 소방시설관리업자/소방시설관리사 · 안전진단전문기관 · 전기안전관리자/기계설비유지관리자/승강기 안전검사기관 · 지정 특수건강진단기관/의사
3. **입력 데이터 및 개인정보 원칙**: `PDF`·바이너리 오피스·`XML`·`HTML`은 앞단에서 차단하고 7종 계약 파일(`CSV`·`TSV`·`JSON`·`JSONL`·`YAML`·`Markdown`·`TXT`)과 **익명·법인 집계 데이터**만 수용한다. 주민등록번호·외국인등록번호·여권번호·야간작업 특수건강진단 결과(민감정보)·개인신용정보는 입구에서 즉시 차단한다(`UC-27`).
4. **고영향 인공지능 및 금지 업무 경계**: 개인 단위 채용·인사평가·해고 판정, 개인 대출 심사(`인공지능 기본법 제2조 제4호 사목`), 법정 감정평가서·세무조정계산서·회계감사보고서·설계도서·법률의견서 작성 대체는 영구 비범위다.

---

## 2. 12대 비즈니스 액터 (`A01` ~ `A12`) · 55개 유즈케이스 확장 개요

- 2027-01-01 `O4` 확정(비즈니스 대 운영 물리 분리)에 따라 기존 `8대 페르소나 · 28건`(`UC-01`~`UC-28`)을 **12대 비즈니스 액터(`A01`~`A12`) · 55건(`UC-01`~`UC-55`)**으로 확장하고, 내부 기준 데이터·플랫폼/SRE 운영 액터(`A13`~`A14` · `OPS-01`~`OPS-08`)는 [`docs/runbooks/ops-actor-use-case-diagrams.md`](../runbooks/ops-actor-use-case-diagrams.md)로 분리했습니다.
- **액터별 전체 `Mermaid` 다이어그램 13장(총괄 1장 + `A01`~`A12` 상세 12장)**은 [`01-actor-use-case-diagrams.md`](01-actor-use-case-diagrams.md)에서 `catalog.json` 정본으로부터 자동 생성됩니다.
- 아래 절은 초기 `UC-01`~`UC-28`의 상세 서술과 `UC-01`~`UC-55` 전체의 자동 동기화 코드·API 추적 표(5절)를 함께 제공합니다. (`UC-29`~`UC-55`의 상황·기대결과·코드 흐름 정본은 [`catalog.json`](catalog.json)과 [`01-actor-use-case-diagrams.md`](01-actor-use-case-diagrams.md)에서 관리합니다.)

```text
[도식 1] basisbook 8대 이용자 페르소나 -> 28개 유즈케이스 지도
====================================================================
[P1] 호텔 구매·객실·자재 담당자
     -> UC-01 견적 단위/부가세/외화 정규화       [구현 완료]
     -> UC-02 4종 가격 기준 시나리오 비교        [구현 완료]
     -> UC-03 손실률·MOQ·3구간 가견적 적산       [구현 완료]
     -> UC-04 성수기 외주 인력·경비·출처 부록    [구현 완료]
     -> UC-06 단일 요청 최소 P0 / 여유 P1 분리   [구현 완료]
     -> UC-15 PDF/XML/HTML 차단 · 7종 파싱       [구현 완료]

[P2] 총지배인(GM) · 전사 구매요청자 · 예산 결재자
     -> UC-05 무증빙 P0 남발 차단 (자동 P1 강등) [구현 완료]
     -> UC-07 P0 예산 적자 경보 및 P1 중단       [구현 완료]
     -> UC-08 잔여 예산 다중 선택 배낭 최적화    [구현 완료]
     -> UC-13 USALI 12판 월간 운영 가견적        [구현 완료]
     -> UC-14 2026 등급보류·레지오넬라·내용연수  [구현 완료]
     -> UC-16 전사 36종(OPEX/CAPEX) 자동 분류    [구현 완료]

[P3] 컨시어지 · 제휴 상품 기획자
     -> UC-12 고객군별 주변 식당·액티비티 패키지 [2차 예정]
     -> UC-17 비정형 웹 URL -> 격리 크롤러 경계  [구현 완료]

[P4] 인사 · 노무 · 현장 인력 관리자
     -> UC-23 2026~33 연금·통상임금·8단계 임계치 [2차 예정]
     -> UC-24 4조3교대·E-9·건설일용·불법파견점검 [2차 예정]

[P5] 시설관리(FM) · 안전·에너지 관리자
     -> UC-18 연면적/층수 기반 6대+ 법정 P0 원가 [2차 예정]
     -> UC-19 ISO 55001 설비대장·15~30년 LCC     [2차 예정]

[P6] 신축 · 리모델링 · 실내건축 PM · 개발 담당자
     -> UC-09 2026 공표 노임 실내건축 일위대가   [구현 완료]
     -> UC-10 조달청 제비율·휴업손실 통합 비교   [구현 완료]
     -> UC-20 신축10/리모5 인허가·3단 총사업비   [2차 예정]
     -> UC-21 지자체 조례·위반건축·기금융자·상가 [2차 예정]

[P7] 소유주 · 자산운용 · 재무 · 회계 · 세무 담당자
     -> UC-22 다중 가치평가(9종)·러시모어·리파이 [3차 예정]
     -> UC-25 2026 한국 5대 세목·6분기 취득세    [3차 예정]
     -> UC-26 K-IFRS 8종 이중원장·1118 MPM 공시  [3차 예정]

[P8] 감사 · 보안/개인정보 책임자 · 15개 국가 전문자격사 협업자
     -> UC-11 환각 수치·만료·예산·타테넌트 차단  [구현 완료]
     -> UC-27 개인정보·신용정보·국외이전 차단    [P0 예정]
     -> UC-28 면책 봉투·금지명칭·15업역 핸드오프 [P0 예정]
====================================================================
현황 요약: 총 28건 = 구현·검증 완료 16건 | P0 우선 2건 | 2차 7건 | 3차 3건
```

---

## 3. 영역별 유즈케이스 상세 명세 (`UC-01` ~ `UC-28`)

### 영역 A. 호텔 조달 · 운영 가견적 (`USALI 12판`) — `UC-01 ~ UC-04, UC-13`

#### `UC-01` 서로 다른 조건의 거래처 견적서(박스·부가세 포함·외화)를 한 기준으로 통일하기 `[구현·검증 완료]`
- **주 행위자**: 호텔 구매 담당자 (`P1`)
- **사전 조건**: 품목별 기본 단위(`EA`, `m2`, `hour` 등), 부가세율, 외화 기준 환율 정책(`PricingPolicy`)이 설정되어 있다.
- **입력(In)**: 7종 허용 파일 또는 API JSON으로 제출된 거래처별 원시 단가 후보(포장 수량, 부가세 포함 여부, 통화 코드, 원본 파일 좌표).
- **정상 흐름**:
  1. 정책 유효성(음수 세율·비정상 환율 여부)을 검사한다.
  2. 박스 수량으로 나누고, 부가세 포함 단가는 `1 + vat_rate`로 나누어 별도 단가로 맞추며, 외화는 명시된 환율을 곱해 원화(`KRW`) 기본 단위로 `Decimal` 정규화한다.
  3. 원본 파일 SHA-256과 행·줄·JSON Pointer 좌표를 모든 정규화 단가에 유지한다.
- **예외 · 차단 흐름**: 환율 미기재 외화 또는 환산표가 없는 이종 단위는 임의 추측 없이 비교 불일치 사유 코드와 함께 제외한다.
- **산출물(Out)**: 정규화 단가 목록 및 제외 사유 보고.
- **협업 전문자격사**: 없음(사내 구매 검토; 대규모 수입 계약은 관세사·변호사 검토).

#### `UC-02` 4가지 가격 결정 기준(최저가·절사평균·최근 실거래가·표준단가표)으로 가견적 비교하기 `[구현·검증 완료]`
- **주 행위자**: 구매 팀장 · 의사결정자 (`P1`)
- **사전 조건**: 동일 품목군에 2개 이상의 정규화 단가 후보가 존재한다.
- **입력(In)**: 품목 요청 목록, 기준안 가격 전략(예: 최저가), 비교안 가격 전략(예: 최근 실거래가 또는 절사평균).
- **정상 흐름**:
  1. 4종 전략(`LOWEST`, `TRIMMED_MEAN`, `LATEST_ACTUAL`, `STANDARD_RATE_TABLE`) 중 지정된 두 정책으로 각각 독립 가견적을 계산한다.
  2. 품목별 단가 차액(원), 소계 차액(원), 총액 증감률(%)을 대조표로 산출한다.
- **예외 · 차단 흐름**: 선택한 전략에 해당하는 근거 단가가 없으면 임의 대체하지 않고 미근거 승인 대기 플래그를 켠다.
- **산출물(Out)**: 2개 기준안 비교표(JSON 및 마크다운).
- **협업 전문자격사**: 없음(사내 결재).

#### `UC-03` 자재 손실률과 최소 발주 수량(MOQ)을 반영해 3구간(하한·기준·상한) 가견적 뽑기 `[구현·검증 완료]`
- **주 행위자**: 객실 · 자재 담당자 (`P1`)
- **사전 조건**: 요청 수량, 시공·파손 손실률(%), 거래처 최소 발주 수량(MOQ), 간접비·이윤·절사 규칙이 입력되어 있다.
- **입력(In)**: 품목 요청 목록 및 후보 단가 집합.
- **정상 흐름**:
  1. 요청 수량에 손실률을 곱해 올림한 뒤 MOQ와 비교해 큰 값을 실제 발주 수량으로 확정한다.
  2. 후보 단가의 최솟값·선택값·최댓값 기준으로 하한/기준/상한 3구간 소계를 `Decimal` 원 단위로 적산한다.
  3. 간접노무비·관리비·이윤·부가가치세·천원 절사를 거쳐 입력 단가 대비 산술 반올림 오차 0원 총액을 확정한다.
- **예외 · 차단 흐름**: 음수 수량·음수 손실률·0 이하 MOQ 입력 시 즉시 `ValueError`로 거부한다.
- **산출물(Out)**: 3구간 가견적 총액표 및 결정론적 입력-결과 해시.
- **협업 전문자격사**: 없음(사내 발주 검토).

#### `UC-04` 성수기 하우스키핑 외주 인력·경비 가견적과 출처 부록 자동 생성 `[구현·검증 완료]`
- **주 행위자**: 객실 · 인사 담당자 (`P1`)
- **사전 조건**: 재료비·노무비·경비 구분과 거래처 출처 문서 메타데이터가 준비되어 있다.
- **입력(In)**: 성수기 객실 정비 인력·운송·세탁 경비 항목 목록 및 7종 파일 출처.
- **정상 흐름**:
  1. 항목 유형(재료·노무·경비)별로 소계를 분리 적산한다.
  2. 본문 모든 금액에 원본 파일명·해시·좌표를 1:1 매핑한 출처 부록 마크다운을 자동 생성한다.
- **예외 · 차단 흐름**: 출처 좌표가 누락된 단가는 승인 대기 경고를 부착한다. (향후 `UC-24`와 연계해 외주 하우스키핑 위장도급·불법파견 체크리스트를 병기한다.)
- **산출물(Out)**: 품목별 가견적표 + 출처 부록 마크다운 보고서.
- **협업 전문자격사**: 공인노무사(외주 도급 계약 적법성 검토).

#### `UC-13` 성급(1~5성)·객실 수·점유율 기반 `USALI 12판` 월간 운영 가견적 뽑기 `[구현·검증 완료 · Schedule 10/11 확장 예정]`
- **주 행위자**: 총지배인 · 재무·객실 팀장 (`P2`)
- **사전 조건**: 호텔 프로필(성급 1~5성, 객실 수, 예상 점유율, 평균객실단가, 세탁 방식, 시급)이 입력된다.
- **입력(In)**: `HotelPropertyProfile` 익명 집계 입력.
- **정상 흐름**:
  1. 2026년 최저시급(`10,320원`) 미만 입력을 검증하고, 사업주 4대보험(국민연금 `4.75%`·건강 `3.595%`·장기요양 `0.4724%`·고용·숙박업 산재 `0.86%`)과 퇴직급여 충당금을 합산한다.
  2. 성급별 하우스키핑 생산성과 3교대 프런트 야간 `50%` 가산, 린넨 목표 `3~5 PAR` 부족분(`P0`)과 마모 교체분(`P1`)을 산출한다.
  3. `USALI 12판` 부서별 손익(`Rooms`, `F&B`, `POM`, `EWW`, `A&G`, `IT`, `S&M`, `FF&E Reserve 4%`)과 `RevPAR`·`CPOR`·`GOP`·`GOPPAR`를 계산한다.
  4. *(2차 보강 예정)* `Schedule 10`(위탁경영수수료)·`Schedule 11`(비운영세금·보험·임차료)·`Schedule 1-1/15/16` 및 일회성 표식(`is_non_recurring`), `AnnualStabilizedNoiAdapter`를 연결해 가치평가(`UC-22`)의 순영업소득(`NOI`) 과대계상을 차단한다.
- **예외 · 차단 흐름**: 법정 최저임금 미만 시급 입력 시 즉시 `ValueError`로 차단한다.
- **산출물(Out)**: `USALI 12판` 월간 운영 가견적 보고서 및 벤치마크 이탈 경고.
- **협업 전문자격사**: 공인회계사(재무제표 결산) · 공인노무사(근로조건·임금 설계).

---

### 영역 B. 전사 36종 지출 분류 · `P0`/`P1` 배낭 예산 최적화 — `UC-05 ~ UC-08, UC-16`

#### `UC-05` 증빙 없는 `P0` 요청을 자동 `P1` 강등해 남발 차단하기 `[구현·검증 완료]`
- **주 행위자**: 총지배인 · 예산 결재자 (`P2`)
- **사전 조건**: 구매 요청에 희망 우선순위(`P0`/`P1`/`P2`), 법정·안전·판매중단·계약 사유 코드, 증빙 요약이 제출된다.
- **입력(In)**: 복수 부서의 구매·리모델링 예산 요청 목록.
- **정상 흐름**: 객관적 `P0` 사유와 유효 증빙(최소 길이 및 향후 구조화 `SHA-256`·만기일·계측값)이 모두 있는 항목만 `CONFIRMED_P0`로 확정한다.
- **예외 · 차단 흐름**: 사유 또는 증빙이 누락된 `P0` 요청은 `DOWNGRADED_UNVERIFIED_P0` 경고와 함께 자동 `P1`으로 강등하고 필수 증빙 체크리스트를 반환한다.
- **산출물(Out)**: 검증된 `P0` 목록, 자동 강등 목록, 보완 증빙 체크리스트.
- **협업 전문자격사**: 해당 없음(사내 내부통제).

#### `UC-06` 단일 요청을 최소 필수 수량(`P0`)과 여유·업그레이드(`P1`)로 분리하기 `[구현·검증 완료]`
- **주 행위자**: 객실 · 구매 담당자 (`P1`)
- **사전 조건**: 하나의 요청 항목에 최소 필수 옵션(`minimum_mandatory_option`)과 추가 수량/상위 등급 옵션(`discretionary_options`)이 정의되어 있다.
- **입력(In)**: 예) 타월 500장 요청(운영 유지 최소 200장 `P0` + 여유 300장 `P1`).
- **정상 흐름**: 최소 200장 비용만 `P0` 예산에 선배정하고, 나머지 300장의 증분 비용과 증분 가치를 `P1` 배낭 후보로 분리 투입한다.
- **예외 · 차단 흐름**: 추가 옵션 금액이 최소 필수 옵션보다 작거나 음수 증분인 모순 입력은 즉시 거부한다.
- **산출물(Out)**: 최소 `P0` 확정분 + 잔여 예산 경쟁 대상 `P1` 증분 후보.
- **협업 전문자격사**: 해당 없음.

#### `UC-07` 검증된 `P0` 합계가 예산을 넘는 적자 비상 상황 경보 및 `P1` 중단하기 `[구현·검증 완료]`
- **주 행위자**: 시설팀 · 총지배인 (`P2`)
- **사전 조건**: 가용 예산 상한(`total_budget_krw`)과 검증된 `P0` 목록이 존재한다.
- **입력(In)**: 가용 예산보다 큰 검증 `P0` 필수 지출 목록.
- **정상 흐름**: 검증된 `P0` 총합에서 가용 예산을 뺀 정확한 적자 금액(`mandatory_deficit_krw`)을 계산한다.
- **예외 · 차단 흐름**: `is_mandatory_budget_deficit=True`, `requires_human_approval=True`를 반환하고 모든 `P1`/`P2` 배낭 선택을 즉시 중단해 예산 초과 집행을 막는다.
- **산출물(Out)**: 적자 경보 보고서 및 증액 결재 요청 요약.
- **협업 전문자격사**: 해당 없음(경영진 예산 승인).

#### `UC-08` 잔여 예산에서 대체 옵션(표준 대 프리미엄) 다중 선택 배낭 최적화 `[구현·검증 완료 · 버킷 상한 보강 예정]`
- **주 행위자**: 총지배인 · 예산 결재자 (`P2`)
- **사전 조건**: `P0` 선배정 후 잔여 예산이 0원 이상이며, `P1`·`P2` 후보와 각 항목별 상호배타 대체 옵션(최대 1개 선택)이 존재한다.
- **입력(In)**: 단기 `OPEX` 잔여 예산, 버킷 단위, 4축 가치 점수(재무 기여·고객군 영향·성수기 임박도·공급 위험도), 불확실성 패널티.
- **정상 흐름**: 다중 선택 배낭 동적 계획법(MCKP DP)으로 잔여 예산을 1원도 넘기지 않으면서 총 가치를 최대화하는 조합과 보류 항목 사유를 산출한다.
- **예외 · 차단 흐름**: *(P0 보강 예정)* `budget / bucket > 50,000` 메모리 고갈(OOM DoS) 입력은 차단하고, 다년 `CAPEX`/`LCC` 투자는 단기 배낭에서 분리해 `NPV`/`IRR`/`Yield on Cost` 순위 모델(`UC-19`)로 라우팅한다.
- **산출물(Out)**: 최적 채택 조합, 보류 목록, 잔여 예산, 결정론적 해시.
- **협업 전문자격사**: 해당 없음.

#### `UC-16` 전사 36종 지출(호텔·사무/IT·주변 액티비티·금융상품 `OPEX` 대 실내건축 10대 공종 `CAPEX`) 자동 분리 `[구현·검증 완료 · 3트랙 자본화 보강 예정]`
- **주 행위자**: 전사 구매요청자 · 재무·시설 결재자 (`P2`)
- **사전 조건**: 36종 표준 지출 사전(`USALI 12판`·`K-IFRS`·`ITAM/FinOps`·`보험업법`·`KCS`/조달청)이 적재되어 있다.
- **입력(In)**: 혼합 구매·공사·구독·보험 요청 배치(`RawPurchaseRequest` 목록).
- **정상 흐름**:
  1. 각 요청을 트랙 A 일상 운영(`OPEX` 26종: 호텔 8·사무/IT 7·주변 액티비티 5·금융/보험 6)과 트랙 B 실내건축·리모델링(`CAPEX` 10대 공종)으로 분리한다.
  2. *(2차 보강 예정)* 계약 의무 `FF&E Reserve`를 별도 제3트랙으로 분리하고, 단순 부분문자열 오분류를 방지한다.
  3. 트랙별 결재선(부서·IT FinOps·재무·시설위원회·이사회)을 지정하고 트랙별 배낭 입력으로 변환한다.
- **예외 · 차단 흐름**: 분류 불가 항목은 보수적 수동 검토 큐로 보내고, 미증빙 `P0`는 자동 `P1` 강등한다.
- **산출물(Out)**: 트랙별 분리 집계표, 강등 건수, 결재선 지정 보고서.
- **협업 전문자격사**: 공인회계사·세무사(자본적지출 대 수익적지출 회계·세무 경계), 보험·금융 등록 전문가(보험·금융상품 비교 경계).

---

### 영역 C. 시설관리(`FM`) · 생애주기비용(`LCC`) · 고용·노무(`Labor/HR`) — `UC-18, UC-19, UC-23, UC-24`

#### `UC-18` 연면적·층수·준공연도·설비 기반 6대+ 법정 안전점검 의무 판정 및 `P0` 바닥원가 산출 `[명세 확정 · 2차 구현 예정]`
- **주 행위자**: 시설관리(FM) · 안전·에너지 관리자 (`P5`)
- **사전 조건**: 건물 제원(연면적, 층수, 준공연도, 수전용량, 냉각탑 수, 승강기 대수, 가스·보일러·스프링클러 유무)과 법정 안전 기준 팩이 입력되어 있다.
- **입력(In)**: 건물·설비 제원 JSON/YAML/CSV(익명·물리 자산 데이터).
- **정상 흐름**:
  1. `시설물안전법`(연면적 5,000m2 이상 안전점검·정밀안전진단), `소방시설법`(자체점검·방염·스프링클러), `전기안전관리법`(수전용량별 선임/대행), `기계설비법`(유지관리자·성능점검), `승강기 안전관리법`(정기검사), `감염병예방법`(냉각탑 레지오넬라), `도시가스사업법` 의무 여부를 자동 판정한다.
  2. 연간 필수 점검·선임·유지보수 `P0` 바닥원가와 법정 점검 주기 캘린더를 산출한다.
- **예외 · 차단 흐름**: 연면적·설비 핵심 제원이 누락되면 임의 면제로 판정하지 않고 `INSUFFICIENT_BUILDING_DATA` 보류 경고를 반환한다.
- **산출물(Out)**: 법정 의무 매트릭스, 연간 `P0` 시설 바닥원가표, 배낭 최적화용 `P0` 항목 목록.
- **협업 전문자격사**: 소방시설관리업자·소방시설관리사, 안전진단전문기관, 전기안전관리자·기계설비유지관리자·승강기 안전검사기관, 기술사.

#### `UC-19` `ISO 41001/55001/15686-5` 기반 설비 대장 및 15~30년 생애주기비용(`LCC`) 수리 대 교체 시뮬레이션 `[명세 확정 · 2차 구현 예정]`
- **주 행위자**: 시설관리(FM) 관리자 · 자산운용 담당자 (`P5`, `P7`)
- **사전 조건**: 주요 설비(냉동기·보일러·승강기·변압기·배관 등) 대장, 잔존 수명, 연간 정비비·에너지비·교체 투자비·할인율이 입력되어 있다.
- **입력(In)**: 설비 대장 CSV/YAML/JSON 및 할인율·물가상승률 가정.
- **정상 흐름**:
  1. `ISO 15686-5` 생애주기비용 산식으로 `현행 유지(수리)` 대 `선제 교체(고효율 설비)` 대 `단계 리트로핏` 시나리오의 순현재가치(`NPV`)와 연간등가비용(`EUAC`)을 계산한다.
  2. 단기 `OPEX` 배낭(`UC-08`)과 분리된 다년 `CAPEX` 투자 순위(`NPV`/`IRR`/`Yield on Cost`)를 제시한다.
  3. 읽기 전용 포트로 기존 `CMMS`/`BEMS`에서 내보낸 7종 집계 파일을 수용한다.
- **예외 · 차단 흐름**: 할인율 0% 이하 또는 내용연수 0년 이하 입력 시 즉시 차단한다.
- **산출물(Out)**: 15~30년 `LCC` 현금흐름표, `NPV`/`EUAC` 비교표, 연도별 `FF&E`/`CAPEX` 적립 권고안.
- **협업 전문자격사**: 기술사(설비 수명·에너지 진단), 공인회계사(구성요소 감가상각 반영).

#### `UC-23` 2026~2033 국민연금 인상·통상임금·8단계 규모 임계치 반영 익명 집계 노무비 시뮬레이션 `[명세 확정 · 2차 구현 예정]`
- **주 행위자**: 인사 · 노무 · 현장 인력 관리자 (`P4`)
- **사전 조건**: 개인식별정보가 제거된 직군·교대·급여 구간별 **익명 집계 인력 계획**과 기준 연도(`2026~2033`)가 입력되어 있다.
- **입력(In)**: 익명 직군별 인원수, 기본급, 정기상여금(재직·일수 조건부 포함), 연장/야간/휴일 시간, 총 상시근로자 수. (개인 성명·주민번호·건강정보 컬럼 존재 시 `UC-27`에서 즉시 차단.)
- **정상 흐름**:
  1. `2024.12.19` 대법원 전원합의체 통상임금 판결(고정성 폐기)에 따라 재직·일수 조건부 정기상여금을 통상임금 4계층에 반영해 연장·야간·연차수당을 재계산한다.
  2. `국민연금법` 부칙에 따른 2026~2033년 사업주 부담률 자동 인상(`4.75% -> 6.50%`, 연 `+0.25%p`)과 기준소득월액 상한(`2026 상반기 637만 / 하반기 659만 원`)을 적용한다.
  3. **8단계 상시근로자 임계치(`5 / 10 / 30 / 50 / 100 / 150 / 200 / 300`명)**를 판정해 5인 미만 가산수당 미적용, 5인 이상 중대재해처벌법·연차·관공서 공휴일 15일, 10인 취업규칙, 30인 노사협의회, 50인 숙박업 안전보건관리책임자·안전관리자·장애인 의무고용(`3.1%`), 100인 산업안전보건위원회·장애인고용부담금 5구간(`1,295,000 ~ 2,156,880원`), 150인 고용보험료율 경계, 200인 숙박업 우선지원대상기업 경계, 300인 전담 선임을 자동 계산·경고한다.
- **예외 · 차단 흐름**: 개인 단위 성명·주민등록번호·건강정보 컬럼이나 최저시급(`10,320원`) 미만 입력 시 즉시 `HTTP 422` 차단한다.
- **산출물(Out)**: 연도별(2026~2033) 총노무비 시뮬레이션표, 8단계 규모 임계치 경보 및 장애인부담금 추정표.
- **협업 전문자격사**: 공인노무사(임금체계·취업규칙·통상임금 확정), 세무사(원천징수 신고).

#### `UC-24` 4조3교대·E-9 외국인근로자·건설일용·외주 위장도급/불법파견 리스크 점검 `[명세 확정 · 2차 구현 예정]`
- **주 행위자**: 인사 · 노무 · 현장 인력 관리자 (`P4`)
- **사전 조건**: 24시간 포스트 수, 교대 방식, 외국인근로자(E-9) 배치 계획, 단기/건설 일용직 투입 일수, 외주 도급 구조가 익명 집계 형태로 입력되어 있다.
- **입력(In)**: 교대 편성표(익명), E-9 허용 권역·직종(청소·주방보조·음식서비스), 일용직 일당·월 투입일수, 민간 공사 예정금액.
- **정상 흐름**:
  1. 24시간 상시 포스트당 법정 예비인력(`4.75명`), 야간 8시간 교대 시 법정 휴게 1시간(`근로기준법 제54조`), 야간작업 특수건강진단 비용 예산(`산업안전보건법 제130조`, 개인 진단결과 미수집)을 반영한다.
  2. E-9 직접 고용 인력을 상시근로자 수에 합산하고 출국만기·귀국비용보험 등 법정 부대비용을 가산한다.
  3. 건설·연회 일용직의 월 8일 이상 4대보험 강제 전환, `일용근로소득 원천징수`(1일 `15만 원` 공제, 지방 포함 `2.97%`, 합산 지급 시 소액부징수 판정), 민간 `50억 원 이상`(공공 `1억 원 이상`) 건설근로자 퇴직공제(`2026-04-01` `8,700원/일`)를 분기 계산한다.
  4. 하우스키핑·시설 외주 시 지휘·명령 혼재 여부를 체크리스트로 진단해 `파견법` 위장도급·불법파견 위험 경고를 출력한다.
- **예외 · 차단 흐름**: 개인별 건강진단 결과나 외국인등록번호가 포함되면 `UC-27`에서 즉시 차단한다.
- **산출물(Out)**: 교대 인원·인건비 산출표, 일용직 세무/4대보험 분기표, 외주 적법성 사전 점검표.
- **협업 전문자격사**: 공인노무사(도급·파견 적법성, E-9 고용허가), 지정 특수건강진단기관·의사(야간작업 건강진단 판정), 변호사(파견법 분쟁 예방).

---

### 영역 D. 실내건축 `CAPEX` · 신축·리모델링 인허가 · 지자체 조례 — `UC-09, UC-10, UC-20, UC-21`

#### `UC-09` 2026 공표 노임 + 영업중 할증으로 `m2`당 실내건축 일위대가 산출 `[구현·검증 완료 · 6직종/면허예외 보강 예정]`
- **주 행위자**: 시설 · 실내건축 PM (`P6`)
- **사전 조건**: 대한건설협회 공표 시중노임단가(공표일 명시)와 공종별 자재·노무 품·경비 레시피가 준비되어 있다.
- **입력(In)**: 실내건축 공종 레시피(자재·노무 품·장비 경비·영업중 할증률·공사 예정금액).
- **정상 흐름**:
  1. 공표 노임단가(현재 5직종 + 향후 누락 6직종: 전기·배관·덕트·유리·소방·목공 추가)와 할증률을 적용해 `m2`당 일위대가(`UnitPriceCandidate`)를 산출한다.
  2. *(2차 보강 예정)* `건설산업기본법 시행령 제8조` 경미한 공사 면허 예외(종합 `5,000만 원`·전문 `1,500만 원` 미만, 단 가스·철강·삭도·승강기·궤도·난방 6대 안전공종 제외, 분할발주 합산 및 무등록 하도급 차단) 경보를 병기한다.
- **예외 · 차단 흐름**: 미검증 자체 품셈은 `requires_human_approval=True`를 강제하며, 모든 공사 가견적에 `AACE Class 4~5` 정밀도 한계를 고정 표기한다.
- **산출물(Out)**: 공종별 일위대가표 및 면허 예외 검토 경고.
- **협업 전문자격사**: 건축사 · 기술사(실시설계 및 물량 확정).

#### `UC-10` 조달청 제비율 + 휴업 객실 기회비용 반영 리모델링 통합 예산 비교 `[구현·검증 완료 · 2025 산안비/산재 보정 예정]`
- **주 행위자**: 호텔 대표 · 리모델링 PM (`P6`)
- **사전 조건**: 공종별 직접공사비와 공사 기간, 폐쇄 객실 수, 객실 공헌이익 정보가 입력되어 있다.
- **입력(In)**: 부분 리프레시 대 전면 리모델링 2개 이상의 시나리오 입력.
- **정상 흐름**:
  1. 조달청 제비율(간접노무비·사회보험료·산업안전보건관리비·일반관리비·재료비 제외 이윤·부가가치세)을 분리 적산한다.
  2. *(P0/2차 보정 예정)* 2024년 구 산안비(`2.93%`)를 2025년 개정 건축공사 기준(`2,000만 원 미만` 미계상 / `5억 미만 3.11%` / `5~50억 2.28% + 4,325,000원` / `50억+ 2.37%`)으로 교체하고, 건설 산재(`3.56%`)·고용·민간 `50억+` 퇴직공제·31일 미만 임계치·소규모 일반관리비 상한(`8%/6.5%`)을 반영한다.
  3. 휴업 객실 손실을 단순 총매출이 아닌 변동비 차감 **공헌이익 기준**으로 합산해 시나리오별 통합 예산을 비교한다.
- **예외 · 차단 흐름**: 음수 공사비 또는 비정상 요율 입력 시 차단한다.
- **산출물(Out)**: 직접·간접 공사비 + 휴업 기회비용 통합 비교표.
- **협업 전문자격사**: 건축사 · 기술사 · 공인회계사.

#### `UC-20` 신축 10단계 · 리모델링 5분기 인허가 절차 및 3단 총사업비 산출 `[명세 확정 · 2차 구현 예정]`
- **주 행위자**: 신축 · 리모델링 · 개발 PM (`P6`)
- **사전 조건**: 사업 유형(신축 / 증축 / 대수선 / 용도변경 / 단순 실내 리모델링), 연면적, 용도지역, 자금 조달 구조(브리지 대출 금리·기간)가 입력되어 있다.
- **입력(In)**: 개발·리모델링 프로젝트 프로필 YAML/JSON.
- **정상 흐름**:
  1. 사업 유형에 따라 신축 10단계(입지·건축심의·영향평가·건축허가·착공·사용승인·관광숙박업 등록·등급심사 등) 또는 리모델링 5분기(단순 인테리어 / 대수선 / 증축 / 상위군 용도변경 내진·소방 소급 / 해체허가·감리) 인허가 체크리스트와 예상 소요일정을 생성한다.
  2. **3단 총사업비 가견적**을 분리 산출한다: `① 직·간접 공사비` + `② 인허가 설계·감리·영향평가 용역비 및 법정 부담금` + `③ 착공 전 인허가 6~18개월 브리지 대출 이자 및 공헌이익 휴업손실`.
- **예외 · 차단 흐름**: 상위군 용도변경(예: 오피스 -> 호텔) 시 내진·소방 소급 보강 비용 누락을 자동 경고한다.
- **산출물(Out)**: 단계별 인허가 로드맵, 3단 총사업비 산출표, 필수 용역·부담금 목록.
- **협업 전문자격사**: 건축사(인허가·설계·감리), 기술사(구조·소방·교통·지하안전), 행정사(관광숙박업 등록 등 인허가 절차).

#### `UC-21` 지자체 연도 고시 조례 팩 적용 + 위반건축·생활숙박시설·기금융자·상가 임대차 실사 `[명세 확정 · 2차 구현 예정]`
- **주 행위자**: 개발 PM · 소유주 · 인수 실사 담당자 (`P6`, `P7`)
- **사전 조건**: 대상 부지의 시·군·구 코드, 연도별 지자체 조례 데이터 팩(5대 핵심 권역: 서울·부산·제주·강원·경기 우선), 학교 거리, 기존 건물 적법성 여부가 입력되어 있다.
- **입력(In)**: 부지·건물 위치 및 조례 변수 JSON/YAML, 상가 임대 조건(보증금·월차임), 자금조달 옵션.
- **정상 흐름**:
  1. 지자체 연도 고시 단가 팩으로 `하수도원인자부담금`(1일 오수 `10m3` 이상 증가 시, 관광호텔 `0.01 m3/m2·일` 원단위), `부설주차장`(서울·부산 `134m2` / 제주 동 `150m2` + 기계식 `50%` 상한 / 전국 `200m2`), `과밀부담금`(서울 복합건물 한정, 2026 표준건축비 `2,392,000원/m2`), `교육환경보호구역`(출입문 `50m` 절대금지 / 경계 `200m` 위원회 심의), `ZEB 5등급`(1,000m2 이상 신축·증축 인허가 한정), `미술작품`(10,000m2+)을 계산·판정한다.
  2. 기존 건물 인수·전환 시 `건축법 제80조` 위반건축물 이행강제금(영리·50m2+ 최대 100% 가중, 연 2회)과 생활숙박시설 2025-09-30 사전 신청 여부·2027년 말 유예 종료 실사 경고를 산출한다.
  3. 호텔 내 임차 상가(F&B·스파·리테일)에 `상가건물 임대차보호법` 지역별 환산보증금(`9억/6.9억/5.4억/3.7억`)을 적용해 5% 증액 상한 적용 여부와 강행 규정(10년 갱신권·권리금)을 구분한다.
  4. `관광진흥개발기금` 2026 시설자금 우대융자(`1.25%p` 우대, 신축 최대 `150~300억`·개보수 `80억`) 적용 시 금융비용 절감 시나리오를 비교한다.
- **예외 · 차단 흐름**: 미등록 시·군 코드는 서울 등 타 지역 단가로 절대 대체하지 않고 `Fail-Closed` 미검증 밴드로 차단한다. 학교 출입문 `50m` 이내는 즉시 불가 경보를 반환한다.
- **산출물(Out)**: 지자체 조례 부담금·주차·입지 판정표, 실사 리스크 보고서, 기금융자 비교표.
- **협업 전문자격사**: 건축사 · 기술사 · 행정사 · 변호사(상가 임대차·위반건축물) · 공인중개사(부동산 거래 실사).

---

### 영역 E. 다중 자산 가치평가 · 한국 5대 세목 · `K-IFRS` 회계 브리지 — `UC-22, UC-25, UC-26`

#### `UC-22` 다중 가치평가 시뮬레이션(`Tier 1` 5종 + `Tier 2` 4종)·러시모어 분리·리파이낸싱 검증 `[명세 확정 · 3차 구현 예정]`
- **주 행위자**: 소유주 · 자산운용 · 투자심의 담당자 (`P7`)
- **사전 조건**: 안정화 연간 `NOI`(`UC-13` `AnnualStabilizedNoiAdapter` 출력), 시장 비교사례, 할인율·환원이율, 부채 조건이 입력되어 있다.
- **입력(In)**: 10개년 운영 가정, 비교 거래사례(7종 파일), 평가 목적 모드(시장가치 / `K-IFRS 1113` / `K-IFRS 1036`), 대출 조건.
- **정상 흐름**:
  1. `Tier 1` 필수 5종(10년 `DCF` · 직접환원법 · 거래사례비교법 · 러시모어 가치분리[계속기업 대 순수 부동산] · 최유효이용 바닥가)을 상시 산출하고, 목적에 따라 `Tier 2` 4종(원가법·개발법·공시지가기준법·`EV/EBITDA(R)`)을 병렬 산출한다(`Tier 3` `GRM`/`GIM`·엘우드·잔여법은 호텔 코어 제외).
  2. 평가 목적 3모드(시장가치 10년·매도비용 포함 / `K-IFRS 1113` 매도비용 0% / `K-IFRS 1036` 5년·세전·성능향상 CAPEX 차단)를 엄격히 분리한다.
  3. 리파이낸싱 3중 제약(`LTV` · `DSCR` · `Debt Yield`)으로 최대 조달 가능 대출 한도를 계산한다.
- **예외 · 차단 흐름**: 출력 문구에 `감정평가서`·`감정평가액` 등 금지 명칭이 포함되면 `UC-28` 게이트에서 즉시 차단한다. 보유세는 외생 공시가격으로만 단방향 주입해 순환참조를 막는다.
- **산출물(Out)**: 다중 가치평가 참고 시뮬레이션 밴드, 민감도 표(할인율 × 출구환원이율), 리파이낸싱 한도표.
- **협업 전문자격사**: 감정평가사(법정 감정평가), 공인회계사(공정가치·손상 감사), 등록 금융상품/투자자문업자(자금조달·투자 자문).

#### `UC-25` 2026 한국 5대 세목 시뮬레이션 (법인세·6분기 취득세·보유세·부가세·특례) `[명세 확정 · 3차 구현 예정]`
- **주 행위자**: 소유주 · 재무 · 세무 담당자 (`P7`)
- **사전 조건**: 법인 유형(일반 / 소규모 부동산임대 / 리츠·부동산펀드·PFV), 취득 유형·지역, 공시가격, 매출·매입 구조가 입력되어 있다.
- **입력(In)**: 법인·거래·보유·매출 집계 입력(개인신용·주민번호 미포함).
- **정상 흐름**:
  1. **법인세(2026 시행)**: `10/20/22/25%`(지방소득세 포함 `11.0/22.0/24.2/27.5%`), 성실신고 소규모 임대법인 `22.0%` 시작(단 리츠·PFV 제외 분기).
  2. **취득세(대도시 6분기 및 특례)**: 과밀억제권역 5년 미만 법인 호텔의 **유상승계 `9.4%` / 신축·증축 `5.08%` / 본점 신증축 `9.08%` / 비본점 개수 `2.2%` / 본점 개수 `6.6%` / 단순 인테리어 `0%`** 분기; 외국인투자 감면(`제78조의3`) 2025-12-31 일몰 반영, 관광단지 3단계(`10/25/40%`+조례·농특세 20%), 리츠/PFV(`제180조의2`) `2027-12-31` 일몰 + **2년 내 지위 상실 추징** 경고; 비의무 숙박시설 스프링클러 자진 설치(`제47조의6` + 최소납부 85%·농특세 20% 게이트); 비수도권 관광숙박업 창업 감면(`조특법 제6조`·`지특법 제58조의3`); 사치성 재산 중과(`13.4%`/재산 `4.0%`) 경고.
  3. **보유세**: 재산세 공정시장가액비율 `70%` + 도시지역분 `0.14%` + 지방교육세 `20%` + 지역자원시설세, 기준면적 배율 초과 종합합산 전환, 별도합산토지 종부세 `80억` 공제·`100%`·농특세 `20%`.
  4. **부가가치세**: 외국인 관광객 숙박 환급(`조특법 제107조의2` `2028-12-31` 연장 + 객실가 인상률 `10%` 상한 체크 + 조기 종료 입법 추적 플래그), 구 건물 철거 토지 불공제, 겸영 면세비율 10년 재계산, 식음료 면세농산물 의제매입세액공제(`6/106`, 한도 `50%`).
- **예외 · 차단 흐름**: 세율 팩 기준일 만료 시 만료 경고와 사람 승인을 강제한다. 세무조정계산서·확정 환급액 명칭은 `UC-28`에서 차단한다.
- **산출물(Out)**: 5대 세목별 참고 추정표, 세후 현금흐름 요약, 세무사 검토용 가정 명세.
- **협업 전문자격사**: 세무사(세무조정·신고·감면 적격 확정) · 공인회계사.

#### `UC-26` `K-IFRS` 8개 기준서 이중 원장 요약 브리지 및 `K-IFRS 1118` 공시 차이조정 `[명세 확정 · 3차 구현 예정]`
- **주 행위자**: 재무 · 회계 결산 담당자 (`P7`)
- **사전 조건**: 세전 운영·공사·평가 결과와 세무 시뮬레이션(`UC-25`) 출력이 단방향 비순환 그래프(DAG)로 전달된다.
- **입력(In)**: 자산 분류(자가운영·위탁 대 통임대), 구성요소별 내용연수, 리스 계약 집계, 이연법인세 기초 차이.
- **정상 흐름**:
  1. `K-IFRS 1016`(유형자산·구성요소 감가상각) 대 `K-IFRS 1040`(투자부동산) 분류를 분기한다.
  2. 회계상 장부가액과 세무상 기준액의 일시적 차이에 대해 `K-IFRS 1012` 비할인 이연법인세부채/자산을 요약 산출한다.
  3. 임차 자산의 `K-IFRS 1116` 사용권자산·리스부채 차이, `K-IFRS 1036` 현금창출단위 손상 징후, `2027-01-01` 시행 `K-IFRS 1118`의 5대 범주·종전 영업이익 병기·경영진 정의 성과측정치(`MPM`, 예: Adjusted EBITDA) 차이조정표 초안을 생성한다.
  4. 목표 세후 `IRR`에 맞는 입찰가 역산은 코어 외부 1차원 수치 탐색기(`Brent`)로만 수행해 순환참조를 원천 차단한다.
- **예외 · 차단 흐름**: `회계감사보고서`·`적정의견` 표현과 공식 전표 자동 기장 요청은 차단한다.
- **산출물(Out)**: 회계-세무 이중 원장 요약표, `K-IFRS 1118` `MPM` 차이조정 초안.
- **협업 전문자격사**: 공인회계사(회계처리 확정·외부감사, 외부감사인 독립성 자가점검 경고 포함) · 세무사.

---

### 영역 F. 입력 통제 · 개인정보/신용정보 차단 · 제휴/크롤링 · 15개 자격사 협업 — `UC-11, UC-12, UC-14, UC-15, UC-17, UC-27, UC-28`

#### `UC-11` 환각 수치·만료 견적·상충 문서·예산 폭주·타 테넌트 무단 승인 차단 `[구현·검증 완료]`
- **주 행위자**: 감사 담당자 · 시스템 가드레일 (`P8`)
- **사전 조건**: 원장 수치(`numeric_facts`), 결정적 계산 기록(`calculation_records`), 테넌트 권한 정책이 활성화되어 있다.
- **입력(In)**: 보고서 초안 주장, 상충 문서 쌍, 실행 제어(승인/취소) 요청.
- **정상 흐름**: 원장·계산 기록과 1:1 일치하는 수치와 정당한 테넌트 승인자의 제어 요청만 통과시킨다.
- **예외 · 차단 흐름**: 1자리라도 어긋난 수치(`VALUE_MISMATCH`), 미근거 숫자(`UNVERIFIED_MISSING_SOURCE`), 잠정/확정 상충, 토큰/비용 상한 초과, 타 테넌트 승인 요청을 즉시 `BLOCK`한다.
- **산출물(Out)**: 검증 통과 보고서 또는 차단 사유·위반 좌표 목록.
- **협업 전문자격사**: 사내 감사 · 외부감사인 참고 자료.

#### `UC-12` 고객군별(가족·커플·비즈니스·단체) 주변 음식점·액티비티 제휴 패키지 원가·마진 가견적 `[명세 확정 · 2차 구현 예정]`
- **주 행위자**: 컨시어지 · 제휴 상품 기획자 (`P3`)
- **사전 조건**: 내부 조달과 분리된 `GUEST_PARTNER_PACKAGE` 경계와 정제된 제휴 단가 파일(7종)이 존재한다.
- **입력(In)**: 고객군 세그먼트, 제휴 식당·액티비티·셔틀 단가 및 수수료율, 목표 판매가.
- **정상 흐름**: 공통 `Decimal` 가견적 코어로 패키지 원가, 제휴 수수료, 예상 마진율 및 손익분기 수량을 시뮬레이션한다.
- **예외 · 차단 흐름**: 비정형 웹 URL이 그대로 들어오면 `UC-17` 격리 크롤러 경계로 라우팅한다.
- **산출물(Out)**: 고객군별 제휴 패키지 원가·마진 비교표.
- **협업 전문자격사**: 변호사(제휴·위탁 계약서 검토), 세무사(수수료·부가세 처리).

#### `UC-14` 2026 관광호텔업 등급보류 필수 항목·레지오넬라 수온·공정위 내용연수 자동 감사 `[구현·검증 완료]`
- **주 행위자**: 총지배인 · 시설·안전 관리자 (`P2`, `P5`)
- **사전 조건**: 호텔 등급 목표(1~5성), 설비 운영 상태(PMS·외국어 인력·식음업장·연회·CCTV·온수/냉수 수온)가 입력되어 있다.
- **입력(In)**: `HotelPropertyProfile` 및 위생·시설 점검 측정값.
- **정상 흐름**: 한국관광공사 2026 등급평가지표, 질병관리청 2026 레지오넬라 수온 기준(`온수탱크 >=60C`, `말단 >=50C`, `냉수 <=20C`), 공정거래위원회 내용연수 기준을 대조해 `ComplianceGapAlert`와 배낭 최적화 `P0` 요청 목록을 생성한다.
- **예외 · 차단 흐름**: 결격 항목 발견 시 `RATING_HOLD_RISK` 또는 `STATUTORY_RISK` 경보를 즉시 반환한다.
- **산출물(Out)**: 등급·위생 감사 경보 목록, 가전 연차 교체 적립액, 배낭 연계 입력.
- **협업 전문자격사**: 한국관광공사 등급심사 공식 절차 및 관할 보건·위생 기관 확인.

#### `UC-15` `PDF`·`XML`·`HTML` 차단 및 허용 7종 파일 결정론적 파싱 `[구현·검증 완료]`
- **주 행위자**: 견적 담당자 · 자동 파싱 게이트 (`P1`)
- **사전 조건**: 허용 확장자 레지스트리(`CSV`, `TSV`, `JSON`, `JSONL`, `YAML`, `Markdown`, `TXT`)가 활성화되어 있다.
- **입력(In)**: 업로드 파일명 및 원본 바이트.
- **정상 흐름**: 허용 7종 파일의 바이트 `SHA-256`을 봉인하고 행·줄·JSON Pointer 좌표와 함께 `Decimal` 단가 후보로 파싱한다.
- **예외 · 차단 흐름**: `PDF`, `XLSX`, `DOCX`, `HWP`, `XML`, `HTML` 등은 `UnsupportedDocumentFormatError`로 즉시 거부한다.
- **산출물(Out)**: 출처 좌표가 부착된 단가 후보 목록 또는 형식 차단 사유.
- **협업 전문자격사**: 해당 없음.

#### `UC-17` 비정형 웹 가격 출처(주변 상점·액티비티 URL) 격리 크롤링 경계 라우팅 `[구현·검증 완료]`
- **주 행위자**: 컨시어지 · 조달 기획자 (`P3`)
- **사전 조건**: `basisbook` 도메인 코어는 아웃바운드 네트워크 0 원칙을 유지한다.
- **입력(In)**: `http://`/`https://` URL 또는 비정형 웹 출처 플래그가 포함된 가격 조사 요청.
- **정상 흐름**: 코어가 직접 크롤링하지 않고 `EXTERNAL_CRAWLER_NORMALIZATION_REQUIRED`로 분류해 외부 격리 수집 서비스(`crawl-forge` 설계 경계 또는 공공 `Open API` 팩)로 안내한다.
- **예외 · 차단 흐름**: 외부 수집기가 생성한 `JSONL`/`YAML`/`Markdown` + `source_url`·`fetched_at`·`sha256` 봉투가 없는 비정형 웹 본문은 코어 진입을 차단한다.
- **산출물(Out)**: 격리 크롤러 라우팅 지시 및 계약 아티팩트 요구 명세.
- **협업 전문자격사**: 해당 없음(외부 수집 시 `robots.txt`·저작권 준수는 수집 계층 책임).

#### `UC-27` 개인정보·민감정보·개인신용정보 입구 `HTTP 422` 차단 및 국외이전(`제28조의8`) 게이트 `[명세 확정 · P0 최우선 구현 예정]`
- **주 행위자**: 보안·개인정보 보호 책임자 · 전 API 이용자 (`P8`)
- **사전 조건**: 순수 표준 라이브러리 기반 `api/privacy_guard.py`가 파싱·로깅·저장 이전 단계에 배치되어 있고, `BASISBOOK_ALLOW_OVERSEAS_LLM=false`가 기본값으로 고정되어 있다.
- **입력(In)**: 모든 `POST` API 요청 본문(`raw_text`, 자유 텍스트, 급여·금융 집계 JSON) 및 향후 LLM/추적 외부 호출 페이로드.
- **정상 흐름**: 개인식별·민감·신용정보 패턴이 0건인 익명·법인 집계 입력만 파서와 계산 엔진으로 통과시키고, 국내 리전(`Vertex AI asia-northeast3`) 우선 정책을 적용한다.
- **예외 · 차단 흐름**:
  1. 주민등록번호(13자리+체크섬, `개인정보 보호법 제24조의2`), 외국인등록번호(`5~8`), 한국 여권번호, 운전면허번호, 카드번호, 야간작업 특수건강진단 결과(`제23조` 민감정보), 개인신용등급·연체이력(`신용정보법`)이 1건이라도 탐지되면 즉시 `HTTP 422 (prohibited_personal_or_sensitive_data)`로 거부하며 메모리·로그·원장 어디에도 저장하지 않는다.
  2. 파싱 오류 예외 응답 및 구조화 로그에서 원문 값(`raw_value`) 반사를 전면 금지하고 오류 코드와 컬럼 좌표만 반환한다.
  3. 해외 추론/관측/메신저 전송 시 익명 증명 토큰(`PrivacyClearanceToken`)과 2차 재스캔이 없으면 `Fail-Closed` 차단한다.
- **산출물(Out)**: 통과된 익명 집계 입력 또는 원문 비반사 `HTTP 422` 차단 응답.
- **협업 전문자격사**: 개인정보 보호 책임자(CPO) · 변호사(향후 유료 위탁 계약·국외이전 적법성 검토).

#### `UC-28` `ComplianceGuardedArtifact` 비우회 출력 봉투 및 15개 국가 전문자격사 핸드오프 패키지 `[명세 확정 · P0 최우선 구현 예정]`
- **주 행위자**: 감사 담당자 · 경영진 · 15개 국가 전문자격사 협업자 (`P8`)
- **사전 조건**: 모든 계산·분류·가치평가·세무·노무·인허가 응답은 `ComplianceGuardedArtifact` 최종 직렬화 게이트를 거쳐야 한다.
- **입력(In)**: 이용자의 사전 고지 확인(`notice_version`, `notice_acknowledged: true`) 및 각 도메인 엔진의 계산 결과.
- **정상 흐름**:
  1. 모든 응답 JSON·마크다운 보고서·웹 화면에 `statutory_legal_effect: false`, `submittable_as_statutory_filing: false`, `qualified_human_signoff_required: true`, `data_effective_date`, `ai_generation_disclosure`(`인공지능 기본법 제31조`), 고의·중과실 유보 표준 면책 문구(`약관법 제7조`), 산술 한정 문구(`표시광고법 제10조`)를 비우회 주입한다.
  2. 도메인에 해당하는 **15개 법정 전문자격사·등록업종** 목록과 전문가 검토용 입력·가정·근거 좌표 체크리스트(핸드오프 패키지)를 자동 부착한다.
  3. `Tier 0`에서는 사전 고지 확인과 검토 증적의 비식별 해시 로그만 `Cloud Logging Sink -> GCS Bucket Lock(3~5년)`에 불변 기록한다.
- **예외 · 차단 흐름**: 사전 고지 미확인 요청은 `HTTP 428`로 차단한다. 출력 본문에 금지 명칭(`감정평가서`, `감정평가액`, `세무조정계산서`, `회계감사보고서`, `적정의견`, `노무관리진단서`, `건축설계도서`, `법률의견서`, `투자권유`, `확정 환급액`)이 1건이라도 포함되면 직렬화 직전 `Fail-Closed` 차단한다.
- **산출물(Out)**: `ComplianceGuardedArtifact` 봉투가 결합된 최종 보고서 및 15개 업역별 전문가 핸드오프 패키지.
- **협업 전문자격사**: 해당 도메인 국가 전문자격사·법정 등록업종 전원(15개 업역 매핑).

---

## 4. 구현 단계별 추적 요약 (`1안` 로드맵 정합)

| 구현 단계 | 포함 유즈케이스 | 건수 | 검증 기준 |
| :--- | :--- | :---: | :--- |
| **1단계 (구현·검증 완료)** | `UC-01 ~ UC-11`, `UC-13 ~ UC-17` | `16`건 | 단위 테스트 `54/54` · 반증 실험 `13/13` · `make verify-gates-and-tests` 통과 |
| **P0 차단 해제 (즉시 후속 PR)** | `UC-27`, `UC-28` + `UC-08`(버킷 상한)·`UC-10`(산안비 2025 보정) + `D03`/`D31`/`D32` | `2`건 신규 + `2`건 보강 | PII `HTTP 422` 차단 · 금지명칭 차단 · 인증/프로브 정합 · `Tier 0` GCP 실배포 및 이중 태그 롤백 실증 |
| **2단계 (운영·노무·FM·인허가 PR)** | `UC-12`, `UC-18`, `UC-19`, `UC-20`, `UC-21`, `UC-23`, `UC-24` | `7`건 | 2026~33 노무·8단계 임계치·6대+ 법정안전·5대권역 지자체 조례 팩 골든 테스트 |
| **3단계 (가치평가·세무·회계 PR)** | `UC-22`, `UC-25`, `UC-26` | `3`건 | 다중 가치평가 9종·러시모어·6분기 취득세·5대세목·`K-IFRS` 8종 이중원장 골든 테스트 |

---

## 5. 코드-유즈케이스 양방향 추적성 및 자동 동기화 정본 (`scripts/sync_use_cases.py`)

코드가 바뀌었을 때 유즈케이스 명세가 뒤처지는 드리프트를 차단하기 위해 `scripts/sync_use_cases.py`가 아래 4중 게이트를 `pre-push` 및 GitHub Actions `CI`에서 강제한다.

1. **정방향 AST 검증 (`Use Case -> Code`)**: 모든 `UC-01~28`의 `primary_module`, `target_module`, `logic_flow[].code_path`, `symbol_name`, `test_path` 실존 및 구현 상태 모순 검사(`PLANNED`인데 `target_module`이 이미 실존하면 실패).
2. **역방향 100% 커버리지 (`Code -> Use Case`)**: `src/basisbook/domain/*`의 모든 도메인 패키지와 `src/basisbook/api/app.py`의 모든 비즈니스 FastAPI 라우트가 최소 1개 `IMPLEMENTED` 유즈케이스에 연결되어야 통과.
3. **정규화 AST 지문 잠금 (`docs/use-cases/code-sync.lock.json`)**: 주석·줄 번호를 제거한 파이썬 AST 구조와 함수 시그니처의 `SHA-256`을 기록해, 로직·매개변수가 1줄이라도 바뀌면 영향받는 `UC-xx` 목록을 출력하고 `make sync-use-cases-and-diagrams` 전까지 CI 차단.
4. **삼각 문서 자동 동기화**: `catalog.json`과 실제 코드 AST에서 본 절과 `docs/use-cases/README.md`, `GitHub Pages`(`docs/data.json`)를 자동 생성해 수동 불일치 원천 차단.

<!-- use-case-sync:start id="spec.code-map" -->
> 자동 동기화 정본: [`catalog.json`](catalog.json) · 액터 다이어그램: [`01-actor-use-case-diagrams.md`](01-actor-use-case-diagrams.md) · AST 지문 잠금: [`code-sync.lock.json`](code-sync.lock.json) · 비즈니스 총 `69`건(구현 `69` · 명세 확정 `0`) · 추적 심볼 `87`개 · 추적 API `44`개 · 도메인 모듈 역방향 커버리지 `22/22 (100%)`

### 5.1 도메인 모듈 · API 역방향 추적 표 (Code -> Use Case)

| 구현 모듈 / API 경로 | 연결된 유즈케이스 (`UC`) | 지문 검증 방식 |
| :--- | :--- | :--- |
| `src/basisbook/domain/acquisition_dd` | `UC-52` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/audit_ledger` | `UC-54` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/budget_optimizer` | `UC-05`, `UC-06`, `UC-07`, `UC-08` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/channel_revenue` | `UC-36` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/commerce` | `UC-12`, `UC-56`, `UC-57`, `UC-58`, `UC-59`, `UC-60`, `UC-61`, `UC-62`, `UC-63`, `UC-64`, `UC-65` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/compliance` | `UC-28`, `UC-53` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/estimation` | `UC-01`, `UC-02`, `UC-03`, `UC-04`, `UC-29`, `UC-30`, `UC-32` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/expenditure_taxonomy` | `UC-16`, `UC-17`, `UC-33`, `UC-39` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/facility_mgmt` | `UC-18`, `UC-19`, `UC-43`, `UC-44` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/fnb_banquet` | `UC-35` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/hotel_operations` | `UC-13`, `UC-14`, `UC-34` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/ingestion` | `UC-15` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/it_finops` | `UC-38`, `UC-40` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/labor_hr_kr` | `UC-23`, `UC-24`, `UC-41`, `UC-42` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/partner_packages` | `UC-37` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/policies` | `UC-11`, `UC-55` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/remodeling` | `UC-09`, `UC-10` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/remodeling_permit` | `UC-20`, `UC-21`, `UC-45`, `UC-46` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/tax_accounting_kr` | `UC-25`, `UC-26`, `UC-51` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/treasury_insurance` | `UC-47`, `UC-48`, `UC-49` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/valuation` | `UC-22`, `UC-50` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `src/basisbook/domain/variance_analytics` | `UC-31` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |
| `GET /api/v1/audit/evidence-hashes` (`app.py::get_audit_evidence_hashes`) | `UC-54` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `GET /api/v1/commerce/catalog` (`app.py::get_commerce_catalog`) | `UC-56` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `GET /api/v1/compliance/notice` (`app.py::get_compliance_notice`) | `UC-53` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `GET /api/v1/taxonomy/catalog` (`app.py::get_taxonomy_catalog`) | `UC-16`, `UC-39` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `GET /audit` (`app.py::get_compliance_audit_workspace`) | `UC-69` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `GET /ops` (`app.py::get_internal_ops_workspace`) | `UC-67` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `GET /partner` (`app.py::get_linked_venue_partner_workspace`) | `UC-68` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `GET /shop` (`app.py::get_customer_shop_workspace`) | `UC-66` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/accounting/kifrs-bridge` (`app.py::post_accounting_kifrs_bridge`) | `UC-26` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/acquisition/due-diligence` (`app.py::post_acquisition_due_diligence`) | `UC-52` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/budget/optimize` (`app.py::post_budget_optimize`) | `UC-05`, `UC-06`, `UC-07`, `UC-08`, `UC-27`, `UC-28`, `UC-32`, `UC-53` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/commerce/bundle/estimate` (`app.py::post_commerce_bundle_estimate`) | `UC-12`, `UC-57`, `UC-60`, `UC-61`, `UC-62`, `UC-64` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/commerce/merchandise/estimate` (`app.py::post_commerce_merchandise_estimate`) | `UC-58`, `UC-59`, `UC-63`, `UC-65` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/estimates/expiry-audit` (`app.py::post_estimates_expiry_audit`) | `UC-30` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/estimates/from-file` (`app.py::post_estimate_from_file`) | `UC-01`, `UC-02`, `UC-03`, `UC-04`, `UC-15`, `UC-27`, `UC-28`, `UC-29`, `UC-32`, `UC-53`, `UC-55` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/estimates/variance` (`app.py::post_estimates_variance`) | `UC-31` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/facility/capex-ranking` (`app.py::post_facility_capex_ranking`) | `UC-44` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/facility/energy-baseline` (`app.py::post_facility_energy_baseline`) | `UC-43` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/facility/lcc-compare` (`app.py::post_facility_lcc_compare`) | `UC-19` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/facility/statutory-audit` (`app.py::post_facility_statutory_audit`) | `UC-18` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/finops/security-baseline` (`app.py::post_finops_security_baseline`) | `UC-40` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/finops/subscription-audit` (`app.py::post_finops_subscription_audit`) | `UC-38` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/formats/validate` (`app.py::post_validate_format`) | `UC-15` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/hotel/channels/net-revpar` (`app.py::post_hotel_channels_net_revpar`) | `UC-36` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/hotel/fnb/estimate` (`app.py::post_hotel_fnb_estimate`) | `UC-35` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/hotel/operations/estimate` (`app.py::post_hotel_operations_estimate`) | `UC-13`, `UC-14`, `UC-27`, `UC-28`, `UC-53` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/hotel/operations/stabilized-noi` (`app.py::post_hotel_stabilized_noi`) | `UC-34` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/labor/contractor-compliance` (`app.py::post_labor_contractor_compliance`) | `UC-42` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/labor/headcount-thresholds` (`app.py::post_labor_headcount_thresholds`) | `UC-41` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/labor/payroll-projection` (`app.py::post_labor_payroll_projection`) | `UC-23` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/labor/shift-and-contractor-audit` (`app.py::post_labor_shift_audit`) | `UC-24` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/partners/supplier-compare` (`app.py::post_partners_supplier_compare`) | `UC-37` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/permitting/regional-ordinance` (`app.py::post_permitting_regional_ordinance`) | `UC-21` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/permitting/remodeling-branch` (`app.py::post_permitting_remodeling_branch`) | `UC-46` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/permitting/total-project-cost` (`app.py::post_permitting_total_project_cost`) | `UC-20` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/procurement/classify` (`app.py::post_classify_procurement`) | `UC-16`, `UC-17`, `UC-27`, `UC-28`, `UC-33`, `UC-39`, `UC-53` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/remodeling/overhead-and-license-audit` (`app.py::post_remodeling_overhead_and_license_audit`) | `UC-45` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/tax/acquisition-tax-branches` (`app.py::post_tax_acquisition_tax_branches`) | `UC-51` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/tax/korea-five-taxes` (`app.py::post_tax_korea_five_taxes`) | `UC-25` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/treasury/financing-and-pg-compare` (`app.py::post_treasury_financing_and_pg_compare`) | `UC-48` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/treasury/insurance-compare` (`app.py::post_treasury_insurance_compare`) | `UC-47` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/treasury/tourism-fund-compare` (`app.py::post_treasury_tourism_fund_compare`) | `UC-49` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/valuation/refinancing-and-bid` (`app.py::post_valuation_refinancing_and_bid`) | `UC-50` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |
| `POST /api/v1/valuation/simulate` (`app.py::post_valuation_simulate`) | `UC-22` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |

### 5.2 전 비즈니스 유즈케이스별 담당 모듈 · 핵심 코드 · API · 테스트 매핑 (`UC-01` ~ `UC-69`)

| ID | 액터 | 영역 | 상태 | 담당 · 목표 모듈 | 핵심 코드 · 심볼 (AST 추적) | API 경로 | 검증 테스트 |
| :---: | :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| `UC-01` | `A01` 호텔 구매 담당자 | 호텔 조달 · 인력 · 경비 가견적 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`engine.py::validate_pricing_policy`](../../src/basisbook/domain/estimation/engine.py)<br>[`engine.py::normalize_unit_price_candidate`](../../src/basisbook/domain/estimation/engine.py)<br>[`comparison_policy.py::evaluate_comparison_compatibility`](../../src/basisbook/domain/policies/comparison_policy.py) | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-02` | `A01` 구매 팀장 · 의사결정자 | 호텔 조달 · 인력 · 경비 가견적 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`engine.py::_select_unit_price`](../../src/basisbook/domain/estimation/engine.py)<br>[`engine.py::compute_preliminary_estimate`](../../src/basisbook/domain/estimation/engine.py)<br>[`engine.py::compare_estimates`](../../src/basisbook/domain/estimation/engine.py) | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-03` | `A01` 객실 · 자재 담당자 | 호텔 조달 · 인력 · 경비 가견적 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`engine.py::_compute_effective_quantity`](../../src/basisbook/domain/estimation/engine.py)<br>[`engine.py::_estimate_single_line`](../../src/basisbook/domain/estimation/engine.py)<br>[`engine.py::_compute_rollup_amounts`](../../src/basisbook/domain/estimation/engine.py) | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-04` | `A01` 객실팀 · 인사 담당자 | 호텔 조달 · 인력 · 경비 가견적 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`run_estimate_demo.py::build_sample_requests`](../../scripts/run_estimate_demo.py)<br>[`engine.py::compute_preliminary_estimate`](../../src/basisbook/domain/estimation/engine.py)<br>[`formatter.py::render_estimate_markdown`](../../src/basisbook/domain/estimation/formatter.py) | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-05` | `A02` 총지배인 · 재무 승인자 | P0/P1 분리 · 예산 배낭 최적화 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | [`optimizer.py::_partition_requests`](../../src/basisbook/domain/budget_optimizer/optimizer.py)<br>[`optimizer.py::_collect_plan_approval_reasons`](../../src/basisbook/domain/budget_optimizer/optimizer.py) | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-06` | `A01` 객실팀 · 구매 담당자 | P0/P1 분리 · 예산 배낭 최적화 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | [`optimizer.py::_partition_requests`](../../src/basisbook/domain/budget_optimizer/optimizer.py)<br>[`optimizer.py::optimize_budget_allocation`](../../src/basisbook/domain/budget_optimizer/optimizer.py) | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-07` | `A02` 시설팀 · 총지배인 | P0/P1 분리 · 예산 배낭 최적화 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | [`optimizer.py::optimize_budget_allocation`](../../src/basisbook/domain/budget_optimizer/optimizer.py)<br>[`optimizer.py::_collect_plan_approval_reasons`](../../src/basisbook/domain/budget_optimizer/optimizer.py) | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-08` | `A02` 총지배인 · 운영 총괄 | P0/P1 분리 · 예산 배낭 최적화 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | [`optimizer.py::compute_option_value_score`](../../src/basisbook/domain/budget_optimizer/optimizer.py)<br>[`optimizer.py::_solve_multiple_choice_knapsack`](../../src/basisbook/domain/budget_optimizer/optimizer.py)<br>[`optimizer.py::render_budget_plan_markdown`](../../src/basisbook/domain/budget_optimizer/optimizer.py) | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-09` | `A08` 시설 · 리모델링 담당자 | 호텔 리모델링 (건축 · 실내건축) | 구현·검증 완료 | `src/basisbook/domain/remodeling` | [`composite_unit_price.py::compute_composite_unit_price`](../../src/basisbook/domain/remodeling/composite_unit_price.py)<br>[`composite_unit_price.py::compute_composite_unit_price`](../../src/basisbook/domain/remodeling/composite_unit_price.py) | `POST /api/v1/remodeling/estimate` *(예정)* | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-10` | `A08` 호텔 대표 · 시설 총괄 | 호텔 리모델링 (건축 · 실내건축) | 구현·검증 완료 | `src/basisbook/domain/remodeling` | [`composite_unit_price.py::compute_remodeling_estimate`](../../src/basisbook/domain/remodeling/composite_unit_price.py)<br>[`composite_unit_price.py::remodeling_summary_to_procurement_option`](../../src/basisbook/domain/remodeling/composite_unit_price.py)<br>[`run_hotel_budget_demo.py::main`](../../scripts/run_hotel_budget_demo.py) | `POST /api/v1/remodeling/estimate` *(예정)* | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-11` | `A11` 감사 담당자 · 시스템 가드레일 | 예외 방어 · 근거 검증 · 제휴 확장 | 구현·검증 완료 | `src/basisbook/domain/policies` | [`claim_verification_policy.py::verify_numeric_claims`](../../src/basisbook/domain/policies/claim_verification_policy.py)<br>[`comparison_policy.py::detect_conflicting_facts`](../../src/basisbook/domain/policies/comparison_policy.py)<br>[`control_guard_policy.py::authorize_run_control_action`](../../src/basisbook/domain/policies/control_guard_policy.py) | 도메인/CLI 전용 | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |
| `UC-12` | `A04` 제휴 · 컨시어지 상품 기획자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py)<br>[`engine.py::render_commerce_bundle_markdown`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-13` | `A02` 총지배인 · 재무·객실 팀장 | 호텔 운영 조달 · 인력 · 경비 가견적 | 구현·검증 완료 | `src/basisbook/domain/hotel_operations` | [`engine.py::calculate_employer_payroll_breakdown`](../../src/basisbook/domain/hotel_operations/engine.py)<br>[`engine.py::determine_target_linen_par`](../../src/basisbook/domain/hotel_operations/engine.py)<br>[`engine.py::estimate_hotel_monthly_operations`](../../src/basisbook/domain/hotel_operations/engine.py) | `POST /api/v1/hotel/operations/estimate` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `UC-14` | `A02` 총지배인 · 시설·안전 관리자 | 예외 방어 · 근거 검증 · 제휴 확장 | 구현·검증 완료 | `src/basisbook/domain/hotel_operations` | [`engine.py::audit_star_rating_and_statutory_compliance`](../../src/basisbook/domain/hotel_operations/engine.py)<br>[`engine.py::calculate_ffe_annual_depreciation_krw`](../../src/basisbook/domain/hotel_operations/engine.py)<br>[`engine.py::build_budget_requests_from_hotel_estimate`](../../src/basisbook/domain/hotel_operations/engine.py) | `POST /api/v1/hotel/operations/estimate` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `UC-15` | `A01` 견적 담당자 · 자동 파싱 게이트 | 예외 방어 · 근거 검증 · 제휴 확장 | 구현·검증 완료 | `src/basisbook/domain/ingestion` | [`input_format_policy.py::validate_supported_document_format`](../../src/basisbook/domain/policies/input_format_policy.py)<br>[`deterministic_parsers.py::parse_unit_price_candidates_from_bytes`](../../src/basisbook/domain/ingestion/deterministic_parsers.py)<br>[`deterministic_parsers.py::parse_markdown_or_text_lines`](../../src/basisbook/domain/ingestion/deterministic_parsers.py) | `POST /api/v1/formats/validate`<br>`POST /api/v1/estimates/from-file` | [`test_input_format_and_parsers.py`](../../tests/unit/test_input_format_and_parsers.py) |
| `UC-16` | `A02` 전사 구매요청 당사자 · 재무·시설 결재자 | P0/P1 분리 · 예산 배낭 최적화 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | [`classifier.py::classify_purchase_request`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py)<br>[`classifier.py::classify_and_split_requests`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py)<br>[`classifier.py::classified_request_to_budget_item`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py) | `GET /api/v1/taxonomy/catalog`<br>`POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-17` | `A04` 컨시어지·조달 기획자 · 수집 경계 게이트 | 예외 방어 · 근거 검증 · 제휴 확장 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | [`classifier.py::_resolve_intake_route`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py)<br>[`deterministic_parsers.py::parse_unit_price_candidates_from_bytes`](../../src/basisbook/domain/ingestion/deterministic_parsers.py) | `POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-18` | `A07` 시설관리(FM) · 안전·에너지 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | [`statutory_and_energy.py::audit_statutory_facility_obligations`](../../src/basisbook/domain/facility_mgmt/statutory_and_energy.py) | `POST /api/v1/facility/statutory-audit` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-19` | `A07` 시설관리(FM) · 자산운용 담당자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | [`lcc_and_capex.py::compare_equipment_lifecycle_cost`](../../src/basisbook/domain/facility_mgmt/lcc_and_capex.py) | `POST /api/v1/facility/lcc-compare` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-20` | `A08` 신축 · 리모델링 · 개발 PM | 실내건축 · 인허가 · 조례 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | [`permitting.py::estimate_permitting_and_total_project_cost`](../../src/basisbook/domain/remodeling_permit/permitting.py) | `POST /api/v1/permitting/total-project-cost` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-21` | `A08` 개발 PM · 소유주 · 인수 실사 담당자 | 실내건축 · 인허가 · 조례 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | [`ordinance_and_audit.py::evaluate_regional_ordinance_and_site_risks`](../../src/basisbook/domain/remodeling_permit/ordinance_and_audit.py) | `POST /api/v1/permitting/regional-ordinance` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-22` | `A10` 소유주 · 자산운용 · 투자심의 담당자 | 가치평가 · 세무 · 회계 | 구현·검증 완료 | `src/basisbook/domain/valuation` | [`engine.py::simulate_multi_method_valuation`](../../src/basisbook/domain/valuation/engine.py) | `POST /api/v1/valuation/simulate` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-23` | `A06` 인사 · 노무 · 현장 인력 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | [`payroll.py::project_korea_payroll_2026_to_2033`](../../src/basisbook/domain/labor_hr_kr/payroll.py) | `POST /api/v1/labor/payroll-projection` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-24` | `A06` 인사 · 노무 · 현장 인력 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | [`payroll.py::audit_shift_e9_and_daily_workers`](../../src/basisbook/domain/labor_hr_kr/payroll.py) | `POST /api/v1/labor/shift-and-contractor-audit` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-25` | `A10` 소유주 · 재무 · 세무 담당자 | 가치평가 · 세무 · 회계 | 구현·검증 완료 | `src/basisbook/domain/tax_accounting_kr` | [`taxes.py::simulate_korea_five_taxes`](../../src/basisbook/domain/tax_accounting_kr/taxes.py) | `POST /api/v1/tax/korea-five-taxes` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-26` | `A10` 재무 · 회계 결산 담당자 | 가치평가 · 세무 · 회계 | 구현·검증 완료 | `src/basisbook/domain/tax_accounting_kr` | [`kifrs_bridge.py::build_kifrs_eight_standards_bridge`](../../src/basisbook/domain/tax_accounting_kr/kifrs_bridge.py) | `POST /api/v1/accounting/kifrs-bridge` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-27` | `A11` 보안 · 개인정보 보호 책임자 · 전 API 이용자 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/api/privacy_guard.py` | [`privacy_guard.py::scan_raw_bytes_for_prohibited_data`](../../src/basisbook/api/privacy_guard.py)<br>[`privacy_guard.py::build_privacy_block_response`](../../src/basisbook/api/privacy_guard.py)<br>[`privacy_guard.py::evaluate_overseas_transfer_gate`](../../src/basisbook/api/privacy_guard.py) | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| `UC-28` | `A12` 감사 담당자 · 경영진 · 15개 국가 전문자격사 협업자 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/domain/compliance` | [`guard.py::detect_forbidden_statutory_titles`](../../src/basisbook/domain/compliance/guard.py)<br>[`guard.py::resolve_handoff_professions`](../../src/basisbook/domain/compliance/guard.py)<br>[`guard.py::wrap_compliance_guarded_artifact`](../../src/basisbook/domain/compliance/guard.py) | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| `UC-29` | `A01` 호텔 구매 · 객실 · 자재 담당자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`engine.py::compute_preliminary_estimate`](../../src/basisbook/domain/estimation/engine.py)<br>[`formatter.py::render_estimate_markdown`](../../src/basisbook/domain/estimation/formatter.py) | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-30` | `A01` 호텔 구매 · 객실 · 자재 담당자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`expiry.py::audit_candidate_quote_expiry`](../../src/basisbook/domain/estimation/expiry.py) | `POST /api/v1/estimates/expiry-audit` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-31` | `A01` 호텔 구매 · 객실 · 자재 담당자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/variance_analytics` | [`engine.py::analyze_budget_vs_actual_variance`](../../src/basisbook/domain/variance_analytics/engine.py) | `POST /api/v1/estimates/variance` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-32` | `A02` 총지배인 · 전사 예산 결재자 | 전사 36종 · P0/P1 배낭 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`engine.py::compute_preliminary_estimate`](../../src/basisbook/domain/estimation/engine.py)<br>[`control_guard_policy.py::authorize_run_control_action`](../../src/basisbook/domain/policies/control_guard_policy.py) | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/budget/optimize` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-33` | `A02` 총지배인 · 전사 예산 결재자 | 전사 36종 · P0/P1 배낭 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | [`three_track.py::classify_three_track_and_structured_p0`](../../src/basisbook/domain/expenditure_taxonomy/three_track.py) | `POST /api/v1/procurement/classify` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-34` | `A02` 총지배인 · 전사 예산 결재자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/hotel_operations` | [`stabilized_noi.py::compute_annual_stabilized_noi`](../../src/basisbook/domain/hotel_operations/stabilized_noi.py) | `POST /api/v1/hotel/operations/stabilized-noi` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-35` | `A03` 식음료(F&B) · 연회 · 세일즈(OTA) 담당자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/fnb_banquet` | [`engine.py::evaluate_fnb_and_banquet_estimate`](../../src/basisbook/domain/fnb_banquet/engine.py) | `POST /api/v1/hotel/fnb/estimate` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-36` | `A03` 식음료(F&B) · 연회 · 세일즈(OTA) 담당자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/channel_revenue` | [`engine.py::compare_distribution_channels`](../../src/basisbook/domain/channel_revenue/engine.py) | `POST /api/v1/hotel/channels/net-revpar` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-37` | `A04` 컨시어지 · 제휴 상품 기획자 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/domain/partner_packages` | [`engine.py::compare_partner_suppliers`](../../src/basisbook/domain/partner_packages/engine.py) | `POST /api/v1/partners/supplier-compare` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-38` | `A05` 사무 · 경영지원 · IT · FinOps 담당자 | 전사 36종 · P0/P1 배낭 | 구현·검증 완료 | `src/basisbook/domain/it_finops` | [`engine.py::audit_it_subscriptions`](../../src/basisbook/domain/it_finops/engine.py) | `POST /api/v1/finops/subscription-audit` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-39` | `A05` 사무 · 경영지원 · IT · FinOps 담당자 | 전사 36종 · P0/P1 배낭 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | [`catalog.py::list_taxonomy_by_domain`](../../src/basisbook/domain/expenditure_taxonomy/catalog.py)<br>[`classifier.py::classify_purchase_request`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py)<br>[`formatter.py::render_classification_report_markdown`](../../src/basisbook/domain/expenditure_taxonomy/formatter.py) | `GET /api/v1/taxonomy/catalog`<br>`POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-40` | `A05` 사무 · 경영지원 · IT · FinOps 담당자 | 전사 36종 · P0/P1 배낭 | 구현·검증 완료 | `src/basisbook/domain/it_finops` | [`engine.py::evaluate_security_and_training_baseline`](../../src/basisbook/domain/it_finops/engine.py) | `POST /api/v1/finops/security-baseline` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |
| `UC-41` | `A06` 인사 · 노무 · 현장 인력 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | [`workforce_audit.py::evaluate_headcount_thresholds_and_levy`](../../src/basisbook/domain/labor_hr_kr/workforce_audit.py) | `POST /api/v1/labor/headcount-thresholds` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-42` | `A06` 인사 · 노무 · 현장 인력 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | [`workforce_audit.py::audit_outsourcing_dispatch_risk`](../../src/basisbook/domain/labor_hr_kr/workforce_audit.py) | `POST /api/v1/labor/contractor-compliance` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-43` | `A07` 시설관리(FM) · 안전 · 에너지 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | [`statutory_and_energy.py::forecast_seasonal_energy_baseline`](../../src/basisbook/domain/facility_mgmt/statutory_and_energy.py) | `POST /api/v1/facility/energy-baseline` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-44` | `A07` 시설관리(FM) · 안전 · 에너지 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | [`lcc_and_capex.py::rank_multiyear_capex_projects`](../../src/basisbook/domain/facility_mgmt/lcc_and_capex.py) | `POST /api/v1/facility/capex-ranking` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-45` | `A08` 신축 · 리모델링 · 실내건축 담당자 | 실내건축 · 인허가 · 조례 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | [`ordinance_and_audit.py::audit_construction_overhead_and_license`](../../src/basisbook/domain/remodeling_permit/ordinance_and_audit.py) | `POST /api/v1/remodeling/overhead-and-license-audit` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-46` | `A08` 신축 · 리모델링 · 실내건축 담당자 | 실내건축 · 인허가 · 조례 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | [`permitting.py::classify_remodeling_permit_branch`](../../src/basisbook/domain/remodeling_permit/permitting.py) | `POST /api/v1/permitting/remodeling-branch` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |
| `UC-47` | `A09` 자금 · 보험 · 리스 · 결제(Treasury) 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/treasury_insurance` | [`engine.py::compare_insurance_programs`](../../src/basisbook/domain/treasury_insurance/engine.py) | `POST /api/v1/treasury/insurance-compare` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-48` | `A09` 자금 · 보험 · 리스 · 결제(Treasury) 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/treasury_insurance` | [`engine.py::compare_financing_lease_and_pg`](../../src/basisbook/domain/treasury_insurance/engine.py) | `POST /api/v1/treasury/financing-and-pg-compare` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-49` | `A09` 자금 · 보험 · 리스 · 결제(Treasury) 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/treasury_insurance` | [`engine.py::compare_tourism_fund_vs_market_loan`](../../src/basisbook/domain/treasury_insurance/engine.py) | `POST /api/v1/treasury/tourism-fund-compare` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-50` | `A10` 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/valuation` | [`engine.py::evaluate_refinancing_and_target_irr_bid`](../../src/basisbook/domain/valuation/engine.py) | `POST /api/v1/valuation/refinancing-and-bid` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-51` | `A10` 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/tax_accounting_kr` | [`taxes.py::evaluate_acquisition_tax_six_branches`](../../src/basisbook/domain/tax_accounting_kr/taxes.py) | `POST /api/v1/tax/acquisition-tax-branches` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-52` | `A10` 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/acquisition_dd` | [`engine.py::evaluate_acquisition_due_diligence`](../../src/basisbook/domain/acquisition_dd/engine.py) | `POST /api/v1/acquisition/due-diligence` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-53` | `A11` 보안 · 개인정보 보호 책임자 · 내부 감사자 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/domain/compliance` | [`guard.py::verify_notice_acknowledgment`](../../src/basisbook/domain/compliance/guard.py)<br>[`guard.py::validate_non_high_impact_ai_usage`](../../src/basisbook/domain/compliance/guard.py) | `GET /api/v1/compliance/notice`<br>`POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| `UC-54` | `A11` 보안 · 개인정보 보호 책임자 · 내부 감사자 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/domain/audit_ledger` | [`engine.py::query_audit_evidence_hashes`](../../src/basisbook/domain/audit_ledger/engine.py)<br>[`engine.py::verify_audit_hash_chain`](../../src/basisbook/domain/audit_ledger/engine.py) | `GET /api/v1/audit/evidence-hashes` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-55` | `A12` 외부 협업 15개 국가 전문자격사 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/domain/policies` | [`engine.py::compute_preliminary_estimate`](../../src/basisbook/domain/estimation/engine.py)<br>[`claim_verification_policy.py::verify_numeric_claims`](../../src/basisbook/domain/policies/claim_verification_policy.py)<br>[`formatter.py::render_estimate_markdown`](../../src/basisbook/domain/estimation/formatter.py) | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-56` | `A15` 일반 소비자 · 워크인·온라인 구매 고객 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`catalog.py::get_commerce_category_definition`](../../src/basisbook/domain/commerce/catalog.py)<br>[`catalog.py::get_venue_category_definition`](../../src/basisbook/domain/commerce/catalog.py) | `GET /api/v1/commerce/catalog` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-57` | `A15` 일반 소비자 · 워크인·온라인 구매 고객 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-58` | `A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_merchandise_quote`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-59` | `A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_merchandise_quote`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-60` | `A17` 연계 장소(VN-01~08) 파트너 · 입점 운영자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-61` | `A17` 연계 장소(VN-01~08) 파트너 · 입점 운영자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-62` | `A15` 일반 소비자 · 워크인·온라인 구매 고객 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-63` | `A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_merchandise_quote`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-64` | `A15` 일반 소비자 · 워크인·온라인 구매 고객 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-65` | `A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_merchandise_quote`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-66` | `A15` 일반 소비자 · 워크인·온라인 구매 고객 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/api` | [`app.py::_register_workspace_routes`](../../src/basisbook/api/app.py)<br>[`security.py::is_workspace_or_static_path`](../../src/basisbook/api/security.py) | `GET /shop` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |
| `UC-67` | `A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/api` | [`app.py::_serve_workspace_html`](../../src/basisbook/api/app.py) | `GET /ops` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |
| `UC-68` | `A17` 연계 장소(VN-01~08) 파트너 · 입점 운영자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/api` | [`app.py::_serve_workspace_html`](../../src/basisbook/api/app.py) | `GET /partner` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |
| `UC-69` | `A12` 외부 협업 15개 국가 전문자격사 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/api` | [`app.py::_serve_workspace_html`](../../src/basisbook/api/app.py) | `GET /audit` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |
<!-- use-case-sync:end -->
