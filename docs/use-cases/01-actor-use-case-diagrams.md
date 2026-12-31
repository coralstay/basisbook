---
title: basisbook 비즈니스 액터별 유즈케이스 Mermaid 다이어그램 (UC-01 ~ UC-69)
description: '12대 비즈니스·감사·외부 전문자격사 액터(A01~A12)의 69개 비즈니스 유즈케이스를 catalog.json에서 자동 생성한 Mermaid 다이어그램 정본'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# `basisbook` 비즈니스 액터별 유즈케이스 다이어그램 (`A01` ~ `A12` · `UC-01` ~ `UC-69`)

<!-- [왜] 12대 비즈니스 액터(구매·총지배인·F&B/OTA·컨시어지·사무/IT·노무·시설·건축/인허가·자금/보험·자산/세무/회계·보안/감사·15개 전문자격사)가 사용하는 55개 유즈케이스를 한눈에 파악하고 코드와 동기화한다. -->
<!-- [동작] scripts/sync_use_cases.py가 docs/use-cases/catalog.json에서 총괄 Mermaid 1장과 액터별 상세 Mermaid 12장(총 13장)을 결정론적으로 자동 생성한다. -->
<!-- [확인] make check-use-cases-and-ast (catalog.json과 본 문서 간 불일치 0건 검증). -->
<!-- [한계] 내부 기준 데이터·플랫폼/SRE 운영 유즈케이스(A13~A14 · OPS-01~OPS-08)는 의도적으로 분리해 docs/runbooks/ops-actor-use-case-diagrams.md에서 별도 관리한다. -->

> 비즈니스 정본: [`catalog.json`](catalog.json) · 요약 지도: [`README.md`](README.md) · 상세 명세서: [`00-complete-user-use-case-specification.md`](00-complete-user-use-case-specification.md) · 분리된 운영 다이어그램(`A13`~`A14`): [`ops-actor-use-case-diagrams.md`](../runbooks/ops-actor-use-case-diagrams.md)
> 현황 요약: 비즈니스 액터 **`15`명** · 총 유즈케이스 **`69`건** (구현·검증 완료 `38`건 · 명세 확정 예정 `31`건) · 색상 범례: 초록(`구현 완료`) · 빨강(`P0 최우선 예정`) · 노랑(`2차/3차 예정`)

---

## 1. 비즈니스 전체 액터 총괄 지도 (`4개 집단 · 12대 액터 · 55개 유즈케이스`)

```mermaid
flowchart LR
    ROOT["basisbook 비즈니스 영역 (15대 액터 · 69건)"]
    subgraph GRP_daily_operations["집단 1. 일상 운영 · 조달 · 매출"]
        ACT_A01["A01 호텔 구매 · 객실 · 자재 담당자<br/>총 9건"]
        SUM_A01["UC-01 ~ UC-31 (9건)<br/>구현 7 · 예정 2"]
        ACT_A01 --> SUM_A01
        ACT_A02["A02 총지배인 · 전사 예산 결재자<br/>총 9건"]
        SUM_A02["UC-05 ~ UC-34 (9건)<br/>구현 7 · 예정 2"]
        ACT_A02 --> SUM_A02
        ACT_A03["A03 식음료(F&B) · 연회 · 세일즈(OTA) 담당자<br/>총 2건"]
        SUM_A03["UC-35, UC-36<br/>구현 0 · 예정 2"]
        ACT_A03 --> SUM_A03
        ACT_A04["A04 컨시어지 · 제휴 상품 기획자<br/>총 3건"]
        SUM_A04["UC-12, UC-17, UC-37<br/>구현 2 · 예정 1"]
        ACT_A04 --> SUM_A04
        ACT_A05["A05 사무 · 경영지원 · IT · FinOps 담당자<br/>총 3건"]
        SUM_A05["UC-38, UC-39, UC-40<br/>구현 1 · 예정 2"]
        ACT_A05 --> SUM_A05
    end
    ROOT --> GRP_daily_operations
    subgraph GRP_field_labor_facility_construction["집단 2. 현장 인력 · 시설 · 건축/인허가"]
        ACT_A06["A06 인사 · 노무 · 현장 인력 관리자<br/>총 4건"]
        SUM_A06["UC-23, UC-24, UC-41, UC-42<br/>구현 0 · 예정 4"]
        ACT_A06 --> SUM_A06
        ACT_A07["A07 시설관리(FM) · 안전 · 에너지 관리자<br/>총 4건"]
        SUM_A07["UC-18, UC-19, UC-43, UC-44<br/>구현 0 · 예정 4"]
        ACT_A07 --> SUM_A07
        ACT_A08["A08 신축 · 리모델링 · 실내건축 담당자<br/>총 6건"]
        SUM_A08["UC-09 ~ UC-46 (6건)<br/>구현 2 · 예정 4"]
        ACT_A08 --> SUM_A08
    end
    ROOT --> GRP_field_labor_facility_construction
    subgraph GRP_treasury_valuation_tax_accounting["집단 3. 자금 · 투자 · 세무 · 회계"]
        ACT_A09["A09 자금 · 보험 · 리스 · 결제(Treasury) 담당자<br/>총 3건"]
        SUM_A09["UC-47, UC-48, UC-49<br/>구현 0 · 예정 3"]
        ACT_A09 --> SUM_A09
        ACT_A10["A10 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자<br/>총 6건"]
        SUM_A10["UC-22 ~ UC-52 (6건)<br/>구현 0 · 예정 6"]
        ACT_A10 --> SUM_A10
    end
    ROOT --> GRP_treasury_valuation_tax_accounting
    subgraph GRP_governance_privacy_professionals["집단 4. 보안 · 감사 · 외부 전문자격사"]
        ACT_A11["A11 보안 · 개인정보 보호 책임자 · 내부 감사자<br/>총 4건"]
        SUM_A11["UC-11, UC-27, UC-53, UC-54<br/>구현 3 · 예정 1"]
        ACT_A11 --> SUM_A11
        ACT_A12["A12 외부 협업 15개 국가 전문자격사<br/>총 3건"]
        SUM_A12["UC-28, UC-55, UC-69<br/>구현 3 · 예정 0"]
        ACT_A12 --> SUM_A12
    end
    ROOT --> GRP_governance_privacy_professionals
    subgraph GRP_commerce_and_linked_venues["집단 5. 전 품목 커머스 · 반려동물 · 웰니스 · 연계 장소 · 일반 소비자"]
        ACT_A15["A15 일반 소비자 · 워크인·온라인 구매 고객<br/>총 5건"]
        SUM_A15["UC-56 ~ UC-66 (5건)<br/>구현 5 · 예정 0"]
        ACT_A15 --> SUM_A15
        ACT_A16["A16 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자<br/>총 5건"]
        SUM_A16["UC-58 ~ UC-67 (5건)<br/>구현 5 · 예정 0"]
        ACT_A16 --> SUM_A16
        ACT_A17["A17 연계 장소(VN-01~08) 파트너 · 입점 운영자<br/>총 3건"]
        SUM_A17["UC-60, UC-61, UC-68<br/>구현 3 · 예정 0"]
        ACT_A17 --> SUM_A17
    end
    ROOT --> GRP_commerce_and_linked_venues
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ROOT moduleNode;
    class ACT_A01,ACT_A02,ACT_A03,ACT_A04,ACT_A05,ACT_A06,ACT_A07,ACT_A08,ACT_A09,ACT_A10,ACT_A11,ACT_A12,ACT_A15,ACT_A16,ACT_A17 actorNode;
    class SUM_A12,SUM_A15,SUM_A16,SUM_A17 implemented;
    class SUM_A01,SUM_A02,SUM_A03,SUM_A04,SUM_A05,SUM_A06,SUM_A07,SUM_A08,SUM_A09,SUM_A10,SUM_A11 planned;
```

---

## 2. 액터별 상세 유즈케이스 다이어그램 (`A01` ~ `A12`)

### A01. 호텔 구매 · 객실 · 자재 담당자 (`9`건 · 구현 `7` / 예정 `2`)

- **소속 집단**: 집단 1. 일상 운영 · 조달 · 매출
- **역할 요약**: 거래처 견적 정규화, 4종 단가 비교, 손실률·MOQ 가견적, 7종 파일 파싱, 실적 차이 분석

```mermaid
flowchart LR
    ACT_A01["A01: 호텔 구매 · 객실 · 자재 담당자"]
    ITEM_UC_01["UC-01: 서로 다른 조건의 거래처 견적서(박스 · 부가세 포함 · 외화)를 한 기준으로 통일하기<br/>[구현 완료]"]
    MOD_A01_1["모듈<br/>domain/estimation"]
    EP_A01_1["POST /api/v1/estimates/from-file"]
    ITEM_UC_02["UC-02: 4가지 가격 결정 기준(최저가 · 절사평균 · 최근 실거래가 · 표준단가표)으로 가견…<br/>[구현 완료]"]
    ITEM_UC_03["UC-03: 자재 손실률과 최소 발주 수량(MOQ)을 반영해 3구간(하한·기준·상한) 가견적 뽑기<br/>[구현 완료]"]
    ITEM_UC_04["UC-04: 성수기 객실 점유율에 맞춘 하우스키핑 외주 인력과 운영 경비 산출하기<br/>[구현 완료]"]
    ITEM_UC_06["UC-06: 타월 500장 요청을 '최소 필수 200장(P0)'과 '여유분 300장(P1)'으로…<br/>[구현 완료]"]
    MOD_A01_2["모듈<br/>domain/budget_optimizer"]
    EP_A01_2["POST /api/v1/budget/optimize"]
    ITEM_UC_15["UC-15: 변환 오차가 나는 PDF·XML·HTML을 차단하고 정형(CSV/TSV)·반정형 3종…<br/>[구현 완료]"]
    MOD_A01_3["모듈<br/>domain/ingestion"]
    EP_A01_3["POST /api/v1/formats/validate"]
    ITEM_UC_29["UC-29: 가견적서 다중 포맷(Markdown · JSON) 내보내기 및 10회 결정론 해시 재…<br/>[구현 완료]"]
    ITEM_UC_30["UC-30: 거래처 단가 유효기간 만료 임박·경과 추적 및 재견적 경보<br/>[2차 예정]"]
    MOD_A01_4["목표 모듈<br/>domain/estimation"]
    EP_A01_4["POST /api/v1/estimates/expiry-audit (예정)"]
    ITEM_UC_31["UC-31: 가견적 대 실제 발주·집행 실적 차이 분석 (Budget-vs-Actual Varia…<br/>[2차 예정]"]
    MOD_A01_5["목표 모듈<br/>domain/variance_analytics"]
    EP_A01_5["POST /api/v1/estimates/variance (예정)"]
    ACT_A01 --> ITEM_UC_01
    ITEM_UC_01 --> MOD_A01_1
    MOD_A01_1 --> EP_A01_1
    ACT_A01 --> ITEM_UC_02
    ITEM_UC_02 --> MOD_A01_1
    ACT_A01 --> ITEM_UC_03
    ITEM_UC_03 --> MOD_A01_1
    ACT_A01 --> ITEM_UC_04
    ITEM_UC_04 --> MOD_A01_1
    ACT_A01 --> ITEM_UC_06
    ITEM_UC_06 --> MOD_A01_2
    MOD_A01_2 --> EP_A01_2
    ACT_A01 --> ITEM_UC_15
    ITEM_UC_15 --> MOD_A01_3
    MOD_A01_3 --> EP_A01_3
    MOD_A01_3 --> EP_A01_1
    ACT_A01 --> ITEM_UC_29
    ITEM_UC_29 --> MOD_A01_1
    ACT_A01 --> ITEM_UC_30
    ITEM_UC_30 --> MOD_A01_4
    MOD_A01_4 --> EP_A01_4
    ACT_A01 --> ITEM_UC_31
    ITEM_UC_31 --> MOD_A01_5
    MOD_A01_5 --> EP_A01_5
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A01 actorNode;
    class ITEM_UC_01,ITEM_UC_02,ITEM_UC_03,ITEM_UC_04,ITEM_UC_06,ITEM_UC_15,ITEM_UC_29 implemented;
    class ITEM_UC_30,ITEM_UC_31 planned;
    class MOD_A01_1,MOD_A01_2,MOD_A01_3,MOD_A01_4,MOD_A01_5 moduleNode;
    class EP_A01_1,EP_A01_2,EP_A01_3,EP_A01_4,EP_A01_5 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-01` | 서로 다른 조건의 거래처 견적서(박스 · 부가세 포함 · 외화)를 한 기준으로 통일하기 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-02` | 4가지 가격 결정 기준(최저가 · 절사평균 · 최근 실거래가 · 표준단가표)으로 가견적 비교하기 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-03` | 자재 손실률과 최소 발주 수량(MOQ)을 반영해 3구간(하한·기준·상한) 가견적 뽑기 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-04` | 성수기 객실 점유율에 맞춘 하우스키핑 외주 인력과 운영 경비 산출하기 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-06` | 타월 500장 요청을 '최소 필수 200장(P0)'과 '여유분 300장(P1)'으로 쪼개 배정하기 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-15` | 변환 오차가 나는 PDF·XML·HTML을 차단하고 정형(CSV/TSV)·반정형 3종(JSON/JSONL/YAML)·비정형 2종(MD/TXT)만 파싱하기 | 구현·검증 완료 | `src/basisbook/domain/ingestion` | `POST /api/v1/formats/validate`<br>`POST /api/v1/estimates/from-file` | [`test_input_format_and_parsers.py`](../../tests/unit/test_input_format_and_parsers.py) |
| `UC-29` | 가견적서 다중 포맷(Markdown · JSON) 내보내기 및 10회 결정론 해시 재현 검증 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-30` | 거래처 단가 유효기간 만료 임박·경과 추적 및 재견적 경보 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/estimation`<br>(기점: `src/basisbook/domain/estimation`) | `POST /api/v1/estimates/expiry-audit (예정)` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-31` | 가견적 대 실제 발주·집행 실적 차이 분석 (Budget-vs-Actual Variance) | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/variance_analytics`<br>(기점: `src/basisbook/domain/estimation`) | `POST /api/v1/estimates/variance (예정)` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |

### A02. 총지배인 · 전사 예산 결재자 (`9`건 · 구현 `7` / 예정 `2`)

- **소속 집단**: 집단 1. 일상 운영 · 조달 · 매출
- **역할 요약**: 무증빙 P0 차단, P0 적자 비상 통제, 다중 선택 배낭 최적화, USALI 12판 월간 운영·3트랙 자본화

```mermaid
flowchart LR
    ACT_A02["A02: 총지배인 · 전사 예산 결재자"]
    ITEM_UC_05["UC-05: 증빙 없이 P0(필수)로 올라온 구매 요청을 자동으로 P1로 강등해 남발 막기<br/>[구현 완료]"]
    MOD_A02_1["모듈<br/>domain/budget_optimizer"]
    EP_A02_1["POST /api/v1/budget/optimize"]
    ITEM_UC_07["UC-07: 긴급 보일러 수선 등 필수 P0 합계가 월 예산을 초과하는 적자 비상 상황 처리하기<br/>[구현 완료]"]
    ITEM_UC_08["UC-08: 남은 예산 안에서 대체 옵션(표준 대 프리미엄)을 조합해 총 가치가 최대인 구매안 찾기<br/>[구현 완료]"]
    ITEM_UC_13["UC-13: 성급(1~5성)·객실 수·점유율만 넣어 USALI 12판 월간 운영 가견적 뽑기 (2…<br/>[구현 완료]"]
    MOD_A02_2["모듈<br/>domain/hotel_operations"]
    EP_A02_2["POST /api/v1/hotel/operations/estimate"]
    ITEM_UC_14["UC-14: 2026 관광호텔업 등급보류 필수 항목·레지오넬라 수온·공정위 내용연수 자동 감사 및…<br/>[구현 완료]"]
    ITEM_UC_16["UC-16: 일상 운영(호텔·사무/IT·주변 액티비티·금융상품 OPEX)과 실내건축 10대 공종(…<br/>[구현 완료]"]
    MOD_A02_3["모듈<br/>domain/expenditure_taxonomy"]
    EP_A02_3["GET /api/v1/taxonomy/catalog"]
    EP_A02_4["POST /api/v1/procurement/classify"]
    ITEM_UC_32["UC-32: 근거 누락·유효기간 경과·임계 초과 가견적 사람 승인 대기 및 테넌트 제어<br/>[구현 완료]"]
    MOD_A02_4["모듈<br/>domain/estimation"]
    EP_A02_5["POST /api/v1/estimates/from-file"]
    ITEM_UC_33["UC-33: OPEX · FF&E Reserve · CAPEX 3트랙 자본화 분리 및 구조화 P0…<br/>[2차 예정]"]
    MOD_A02_5["목표 모듈<br/>domain/expenditure_taxonomy"]
    EP_A02_6["POST /api/v1/procurement/classify (예정)"]
    ITEM_UC_34["UC-34: USALI 12판 Schedule 10·11·1-1·15·16 완전 반영 및 안정화…<br/>[2차 예정]"]
    MOD_A02_6["목표 모듈<br/>domain/hotel_operations"]
    EP_A02_7["POST /api/v1/hotel/operations/stabilized-noi…"]
    ACT_A02 --> ITEM_UC_05
    ITEM_UC_05 --> MOD_A02_1
    MOD_A02_1 --> EP_A02_1
    ACT_A02 --> ITEM_UC_07
    ITEM_UC_07 --> MOD_A02_1
    ACT_A02 --> ITEM_UC_08
    ITEM_UC_08 --> MOD_A02_1
    ACT_A02 --> ITEM_UC_13
    ITEM_UC_13 --> MOD_A02_2
    MOD_A02_2 --> EP_A02_2
    ACT_A02 --> ITEM_UC_14
    ITEM_UC_14 --> MOD_A02_2
    ACT_A02 --> ITEM_UC_16
    ITEM_UC_16 --> MOD_A02_3
    MOD_A02_3 --> EP_A02_3
    MOD_A02_3 --> EP_A02_4
    ACT_A02 --> ITEM_UC_32
    ITEM_UC_32 --> MOD_A02_4
    MOD_A02_4 --> EP_A02_5
    MOD_A02_4 --> EP_A02_1
    ACT_A02 --> ITEM_UC_33
    ITEM_UC_33 --> MOD_A02_5
    MOD_A02_5 --> EP_A02_6
    ACT_A02 --> ITEM_UC_34
    ITEM_UC_34 --> MOD_A02_6
    MOD_A02_6 --> EP_A02_7
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A02 actorNode;
    class ITEM_UC_05,ITEM_UC_07,ITEM_UC_08,ITEM_UC_13,ITEM_UC_14,ITEM_UC_16,ITEM_UC_32 implemented;
    class ITEM_UC_33,ITEM_UC_34 planned;
    class MOD_A02_1,MOD_A02_2,MOD_A02_3,MOD_A02_4,MOD_A02_5,MOD_A02_6 moduleNode;
    class EP_A02_1,EP_A02_2,EP_A02_3,EP_A02_4,EP_A02_5,EP_A02_6,EP_A02_7 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-05` | 증빙 없이 P0(필수)로 올라온 구매 요청을 자동으로 P1로 강등해 남발 막기 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-07` | 긴급 보일러 수선 등 필수 P0 합계가 월 예산을 초과하는 적자 비상 상황 처리하기 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-08` | 남은 예산 안에서 대체 옵션(표준 대 프리미엄)을 조합해 총 가치가 최대인 구매안 찾기 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-13` | 성급(1~5성)·객실 수·점유율만 넣어 USALI 12판 월간 운영 가견적 뽑기 (2026 노무·4대보험·린넨 PAR) | 구현·검증 완료 | `src/basisbook/domain/hotel_operations` | `POST /api/v1/hotel/operations/estimate` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `UC-14` | 2026 관광호텔업 등급보류 필수 항목·레지오넬라 수온·공정위 내용연수 자동 감사 및 배낭 예산 연계 | 구현·검증 완료 | `src/basisbook/domain/hotel_operations` | `POST /api/v1/hotel/operations/estimate` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `UC-16` | 일상 운영(호텔·사무/IT·주변 액티비티·금융상품 OPEX)과 실내건축 10대 공종(CAPEX) 자동 분리 및 P0/P1 증빙 판정 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | `GET /api/v1/taxonomy/catalog`<br>`POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-32` | 근거 누락·유효기간 경과·임계 초과 가견적 사람 승인 대기 및 테넌트 제어 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/budget/optimize` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-33` | OPEX · FF&E Reserve · CAPEX 3트랙 자본화 분리 및 구조화 P0 증빙 검증 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/expenditure_taxonomy`<br>(기점: `src/basisbook/domain/expenditure_taxonomy`) | `POST /api/v1/procurement/classify (예정)` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-34` | USALI 12판 Schedule 10·11·1-1·15·16 완전 반영 및 안정화 연간 NOI 변환 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/hotel_operations`<br>(기점: `src/basisbook/domain/hotel_operations`) | `POST /api/v1/hotel/operations/stabilized-noi (예정)` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |

### A03. 식음료(F&B) · 연회 · 세일즈(OTA) 담당자 (`2`건 · 구현 `0` / 예정 `2`)

- **소속 집단**: 집단 1. 일상 운영 · 조달 · 매출
- **역할 요약**: 식자재·음료 원가율·연회 가견적, OTA 수수료·채널별 순기여 객실수익(Net RevPAR) 비교

```mermaid
flowchart LR
    ACT_A03["A03: 식음료(F&B) · 연회 · 세일즈(OTA) 담당자"]
    ITEM_UC_35["UC-35: 식자재·음료 원가율(F&B Cost %)·연회 행사 가견적 및 면세농산물 의제매입 연계<br/>[2차 예정]"]
    MOD_A03_1["목표 모듈<br/>domain/fnb_banquet"]
    EP_A03_1["POST /api/v1/hotel/fnb/estimate (예정)"]
    ITEM_UC_36["UC-36: OTA 수수료·마케팅 채널 원가 및 순기여 객실수익(Net RevPAR) 비교<br/>[2차 예정]"]
    MOD_A03_2["목표 모듈<br/>domain/channel_revenue"]
    EP_A03_2["POST /api/v1/hotel/channels/net-revpar (예정)"]
    ACT_A03 --> ITEM_UC_35
    ITEM_UC_35 --> MOD_A03_1
    MOD_A03_1 --> EP_A03_1
    ACT_A03 --> ITEM_UC_36
    ITEM_UC_36 --> MOD_A03_2
    MOD_A03_2 --> EP_A03_2
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A03 actorNode;
    class ITEM_UC_35,ITEM_UC_36 planned;
    class MOD_A03_1,MOD_A03_2 moduleNode;
    class EP_A03_1,EP_A03_2 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-35` | 식자재·음료 원가율(F&B Cost %)·연회 행사 가견적 및 면세농산물 의제매입 연계 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/fnb_banquet`<br>(기점: `src/basisbook/domain/hotel_operations`) | `POST /api/v1/hotel/fnb/estimate (예정)` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `UC-36` | OTA 수수료·마케팅 채널 원가 및 순기여 객실수익(Net RevPAR) 비교 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/channel_revenue`<br>(기점: `src/basisbook/domain/hotel_operations`) | `POST /api/v1/hotel/channels/net-revpar (예정)` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |

### A04. 컨시어지 · 제휴 상품 기획자 (`3`건 · 구현 `2` / 예정 `1`)

- **소속 집단**: 집단 1. 일상 운영 · 조달 · 매출
- **역할 요약**: 주변 식당·액티비티 제휴 패키지 원가·마진, 대체 공급자 비교, 비정형 웹 수집 경계 라우팅

```mermaid
flowchart LR
    ACT_A04["A04: 컨시어지 · 제휴 상품 기획자"]
    ITEM_UC_12["UC-12: 고객군별(일반 소비자·투숙·기업·특수) 상품·연계 장소 8대 기능군 번들 원가·마진·…<br/>[구현 완료]"]
    MOD_A04_1["모듈<br/>domain/commerce"]
    EP_A04_1["POST /api/v1/commerce/bundle/estimate"]
    ITEM_UC_17["UC-17: 비정형 웹 가격 출처(주변 상점·액티비티 URL)를 격리 크롤링 경계로 분리 라우팅하기<br/>[구현 완료]"]
    MOD_A04_2["모듈<br/>domain/expenditure_taxonomy"]
    EP_A04_2["POST /api/v1/procurement/classify"]
    ITEM_UC_37["UC-37: 주변 상점·액티비티 거리·시즌·날씨 조건별 대체 공급자 비교 및 수수료 정산<br/>[2차 예정]"]
    MOD_A04_3["목표 모듈<br/>domain/partner_packages"]
    EP_A04_3["POST /api/v1/partners/supplier-compare (예정)"]
    ACT_A04 --> ITEM_UC_12
    ITEM_UC_12 --> MOD_A04_1
    MOD_A04_1 --> EP_A04_1
    ACT_A04 --> ITEM_UC_17
    ITEM_UC_17 --> MOD_A04_2
    MOD_A04_2 --> EP_A04_2
    ACT_A04 --> ITEM_UC_37
    ITEM_UC_37 --> MOD_A04_3
    MOD_A04_3 --> EP_A04_3
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A04 actorNode;
    class ITEM_UC_12,ITEM_UC_17 implemented;
    class ITEM_UC_37 planned;
    class MOD_A04_1,MOD_A04_2,MOD_A04_3 moduleNode;
    class EP_A04_1,EP_A04_2,EP_A04_3 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-12` | 고객군별(일반 소비자·투숙·기업·특수) 상품·연계 장소 8대 기능군 번들 원가·마진·K-IFRS 1115 가견적 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-17` | 비정형 웹 가격 출처(주변 상점·액티비티 URL)를 격리 크롤링 경계로 분리 라우팅하기 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | `POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-37` | 주변 상점·액티비티 거리·시즌·날씨 조건별 대체 공급자 비교 및 수수료 정산 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/partner_packages`<br>(기점: `src/basisbook/domain/expenditure_taxonomy`) | `POST /api/v1/partners/supplier-compare (예정)` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |

### A05. 사무 · 경영지원 · IT · FinOps 담당자 (`3`건 · 구현 `1` / 예정 `2`)

- **소속 집단**: 집단 1. 일상 운영 · 조달 · 매출
- **역할 요약**: 클라우드·AI 토큰·SaaS 구독 FinOps, 전산장비·사무용품 OPEX 분류, ISMS-P·도메인·SSL P0 관리

```mermaid
flowchart LR
    ACT_A05["A05: 사무 · 경영지원 · IT · FinOps 담당자"]
    ITEM_UC_38["UC-38: 클라우드·AI API 토큰·SaaS/ERP 구독 FinOps 가견적 및 중복·유휴 절…<br/>[2차 예정]"]
    MOD_A05_1["목표 모듈<br/>domain/it_finops"]
    EP_A05_1["POST /api/v1/finops/subscription-audit (예정)"]
    ITEM_UC_39["UC-39: 전산장비·사무용품·복리후생·법무/세무 자문 OPEX 7종 자동 분류 및 결재선 편성<br/>[구현 완료]"]
    MOD_A05_2["모듈<br/>domain/expenditure_taxonomy"]
    EP_A05_2["GET /api/v1/taxonomy/catalog"]
    EP_A05_3["POST /api/v1/procurement/classify"]
    ITEM_UC_40["UC-40: ISMS-P·도메인·SSL 인증서·법정 필수교육 P0 유지 원가 관리<br/>[2차 예정]"]
    EP_A05_4["POST /api/v1/finops/security-baseline (예정)"]
    ACT_A05 --> ITEM_UC_38
    ITEM_UC_38 --> MOD_A05_1
    MOD_A05_1 --> EP_A05_1
    ACT_A05 --> ITEM_UC_39
    ITEM_UC_39 --> MOD_A05_2
    MOD_A05_2 --> EP_A05_2
    MOD_A05_2 --> EP_A05_3
    ACT_A05 --> ITEM_UC_40
    ITEM_UC_40 --> MOD_A05_1
    MOD_A05_1 --> EP_A05_4
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A05 actorNode;
    class ITEM_UC_39 implemented;
    class ITEM_UC_38,ITEM_UC_40 planned;
    class MOD_A05_1,MOD_A05_2 moduleNode;
    class EP_A05_1,EP_A05_2,EP_A05_3,EP_A05_4 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-38` | 클라우드·AI API 토큰·SaaS/ERP 구독 FinOps 가견적 및 중복·유휴 절감 비교 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/it_finops`<br>(기점: `src/basisbook/domain/expenditure_taxonomy`) | `POST /api/v1/finops/subscription-audit (예정)` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-39` | 전산장비·사무용품·복리후생·법무/세무 자문 OPEX 7종 자동 분류 및 결재선 편성 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | `GET /api/v1/taxonomy/catalog`<br>`POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-40` | ISMS-P·도메인·SSL 인증서·법정 필수교육 P0 유지 원가 관리 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/it_finops`<br>(기점: `src/basisbook/domain/expenditure_taxonomy`) | `POST /api/v1/finops/security-baseline (예정)` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |

### A06. 인사 · 노무 · 현장 인력 관리자 (`4`건 · 구현 `0` / 예정 `4`)

- **소속 집단**: 집단 2. 현장 인력 · 시설 · 건축/인허가
- **역할 요약**: 2026~33 연금·통상임금 익명 집계, 8단계 규모 임계치·장애인부담금, 4조3교대·E-9·일용직·불법파견 점검

```mermaid
flowchart LR
    ACT_A06["A06: 인사 · 노무 · 현장 인력 관리자"]
    ITEM_UC_23["UC-23: 2026~2033 국민연금 단계 인상·통상임금·8단계 규모 임계치 반영 익명 집계 노…<br/>[2차 예정]"]
    MOD_A06_1["목표 모듈<br/>domain/labor_hr_kr"]
    EP_A06_1["POST /api/v1/labor/payroll-projection (예정)"]
    ITEM_UC_24["UC-24: 4조3교대(4.75명)·E-9 외국인근로자·건설일용(월 8일/원천징수 2.97%/퇴직…<br/>[2차 예정]"]
    EP_A06_2["POST /api/v1/labor/shift-and-contractor-audit…"]
    ITEM_UC_41["UC-41: 8단계 상시근로자 임계치(5~300인)·장애인고용부담금 5구간·안전보건 선임 의무 판정<br/>[2차 예정]"]
    EP_A06_3["POST /api/v1/labor/headcount-thresholds (예정)"]
    ITEM_UC_42["UC-42: 외주 하우스키핑·시설 도급의 파견법 위장도급·불법파견 사전 점검<br/>[2차 예정]"]
    EP_A06_4["POST /api/v1/labor/contractor-compliance (예정)"]
    ACT_A06 --> ITEM_UC_23
    ITEM_UC_23 --> MOD_A06_1
    MOD_A06_1 --> EP_A06_1
    ACT_A06 --> ITEM_UC_24
    ITEM_UC_24 --> MOD_A06_1
    MOD_A06_1 --> EP_A06_2
    ACT_A06 --> ITEM_UC_41
    ITEM_UC_41 --> MOD_A06_1
    MOD_A06_1 --> EP_A06_3
    ACT_A06 --> ITEM_UC_42
    ITEM_UC_42 --> MOD_A06_1
    MOD_A06_1 --> EP_A06_4
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A06 actorNode;
    class ITEM_UC_23,ITEM_UC_24,ITEM_UC_41,ITEM_UC_42 planned;
    class MOD_A06_1 moduleNode;
    class EP_A06_1,EP_A06_2,EP_A06_3,EP_A06_4 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-23` | 2026~2033 국민연금 단계 인상·통상임금·8단계 규모 임계치 반영 익명 집계 노무비 시뮬레이션 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/labor_hr_kr`<br>(기점: `src/basisbook/domain/hotel_operations`) | `POST /api/v1/labor/payroll-projection (예정)` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `UC-24` | 4조3교대(4.75명)·E-9 외국인근로자·건설일용(월 8일/원천징수 2.97%/퇴직공제)·불법파견 점검 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/labor_hr_kr`<br>(기점: `src/basisbook/domain/hotel_operations`) | `POST /api/v1/labor/shift-and-contractor-audit (예정)` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `UC-41` | 8단계 상시근로자 임계치(5~300인)·장애인고용부담금 5구간·안전보건 선임 의무 판정 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/labor_hr_kr`<br>(기점: `src/basisbook/domain/hotel_operations`) | `POST /api/v1/labor/headcount-thresholds (예정)` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `UC-42` | 외주 하우스키핑·시설 도급의 파견법 위장도급·불법파견 사전 점검 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/labor_hr_kr`<br>(기점: `src/basisbook/domain/hotel_operations`) | `POST /api/v1/labor/contractor-compliance (예정)` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |

### A07. 시설관리(FM) · 안전 · 에너지 관리자 (`4`건 · 구현 `0` / 예정 `4`)

- **소속 집단**: 집단 2. 현장 인력 · 시설 · 건축/인허가
- **역할 요약**: 6대+ 법정 안전점검 P0 바닥원가, ISO 55001 15~30년 LCC, 에너지·CMMS 연동, 다년 CAPEX 투자 순위

```mermaid
flowchart LR
    ACT_A07["A07: 시설관리(FM) · 안전 · 에너지 관리자"]
    ITEM_UC_18["UC-18: 연면적·층수·설비 기반 6대+ 법정 안전점검 의무 자동 판정 및 P0 바닥원가 산출<br/>[2차 예정]"]
    MOD_A07_1["목표 모듈<br/>domain/facility_mgmt"]
    EP_A07_1["POST /api/v1/facility/statutory-audit (예정)"]
    ITEM_UC_19["UC-19: ISO 41001/55001/15686-5 기반 설비 대장 및 15~30년 생애주기비…<br/>[2차 예정]"]
    EP_A07_2["POST /api/v1/facility/lcc-compare (예정)"]
    ITEM_UC_43["UC-43: 에너지·수도·광열(EWW) 계절 변동 추정 및 CMMS/BEMS 7종 집계 파일 읽기…<br/>[2차 예정]"]
    EP_A07_3["POST /api/v1/facility/energy-baseline (예정)"]
    ITEM_UC_44["UC-44: 다년 설비·리모델링 CAPEX 투자 순위(NPV · IRR · Yield on Cos…<br/>[2차 예정]"]
    EP_A07_4["POST /api/v1/facility/capex-ranking (예정)"]
    ACT_A07 --> ITEM_UC_18
    ITEM_UC_18 --> MOD_A07_1
    MOD_A07_1 --> EP_A07_1
    ACT_A07 --> ITEM_UC_19
    ITEM_UC_19 --> MOD_A07_1
    MOD_A07_1 --> EP_A07_2
    ACT_A07 --> ITEM_UC_43
    ITEM_UC_43 --> MOD_A07_1
    MOD_A07_1 --> EP_A07_3
    ACT_A07 --> ITEM_UC_44
    ITEM_UC_44 --> MOD_A07_1
    MOD_A07_1 --> EP_A07_4
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A07 actorNode;
    class ITEM_UC_18,ITEM_UC_19,ITEM_UC_43,ITEM_UC_44 planned;
    class MOD_A07_1 moduleNode;
    class EP_A07_1,EP_A07_2,EP_A07_3,EP_A07_4 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-18` | 연면적·층수·설비 기반 6대+ 법정 안전점검 의무 자동 판정 및 P0 바닥원가 산출 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/facility_mgmt`<br>(기점: `src/basisbook/domain/hotel_operations`) | `POST /api/v1/facility/statutory-audit (예정)` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `UC-19` | ISO 41001/55001/15686-5 기반 설비 대장 및 15~30년 생애주기비용(LCC) 수리 대 교체 비교 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/facility_mgmt`<br>(기점: `src/basisbook/domain/hotel_operations`) | `POST /api/v1/facility/lcc-compare (예정)` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `UC-43` | 에너지·수도·광열(EWW) 계절 변동 추정 및 CMMS/BEMS 7종 집계 파일 읽기 연동 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/facility_mgmt`<br>(기점: `src/basisbook/domain/hotel_operations`) | `POST /api/v1/facility/energy-baseline (예정)` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `UC-44` | 다년 설비·리모델링 CAPEX 투자 순위(NPV · IRR · Yield on Cost) 산출 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/facility_mgmt`<br>(기점: `src/basisbook/domain/budget_optimizer`) | `POST /api/v1/facility/capex-ranking (예정)` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |

### A08. 신축 · 리모델링 · 실내건축 담당자 (`6`건 · 구현 `2` / 예정 `4`)

- **소속 집단**: 집단 2. 현장 인력 · 시설 · 건축/인허가
- **역할 요약**: 공표 노임 일위대가, 조달청 2025/2026 제비율·면허 예외, 신축10/리모5 인허가·3단 총사업비·지자체 조례

```mermaid
flowchart LR
    ACT_A08["A08: 신축 · 리모델링 · 실내건축 담당자"]
    ITEM_UC_09["UC-09: 객실·욕실 실내건축 공종의 m2당 일위대가 산출하기 (2026 공표 노임 + 영업중…<br/>[구현 완료]"]
    MOD_A08_1["모듈<br/>domain/remodeling"]
    EP_A08_1["POST /api/v1/remodeling/estimate (예정)"]
    ITEM_UC_10["UC-10: 조달청 2026 제비율 · 휴업 객실 매출 손실까지 합쳐 리모델링과 운영 구매를 함께…<br/>[구현 완료]"]
    ITEM_UC_20["UC-20: 신축 10단계 · 리모델링 5분기 인허가 절차 및 3단 총사업비(공사·부담금·공기이자…<br/>[2차 예정]"]
    MOD_A08_2["목표 모듈<br/>domain/remodeling_permit"]
    EP_A08_2["POST /api/v1/permitting/total-project-cost (예…"]
    ITEM_UC_21["UC-21: 지자체 연도 고시 조례 팩 적용 + 위반건축·생활숙박시설·관광진흥개발기금·상가 환산보…<br/>[2차 예정]"]
    EP_A08_3["POST /api/v1/permitting/regional-ordinance (예…"]
    ITEM_UC_45["UC-45: 경미한 공사 면허 예외(5,000만/1,500만·6대 안전공종)·2025 산안비·건설…<br/>[2차 예정]"]
    EP_A08_4["POST /api/v1/remodeling/overhead-and-license-…"]
    ITEM_UC_46["UC-46: 리모델링 5분기(단순/대수선/증축/상위군 용도변경 내진·소방 소급/해체허가) 판정<br/>[2차 예정]"]
    EP_A08_5["POST /api/v1/permitting/remodeling-branch (예정)"]
    ACT_A08 --> ITEM_UC_09
    ITEM_UC_09 --> MOD_A08_1
    MOD_A08_1 --> EP_A08_1
    ACT_A08 --> ITEM_UC_10
    ITEM_UC_10 --> MOD_A08_1
    ACT_A08 --> ITEM_UC_20
    ITEM_UC_20 --> MOD_A08_2
    MOD_A08_2 --> EP_A08_2
    ACT_A08 --> ITEM_UC_21
    ITEM_UC_21 --> MOD_A08_2
    MOD_A08_2 --> EP_A08_3
    ACT_A08 --> ITEM_UC_45
    ITEM_UC_45 --> MOD_A08_2
    MOD_A08_2 --> EP_A08_4
    ACT_A08 --> ITEM_UC_46
    ITEM_UC_46 --> MOD_A08_2
    MOD_A08_2 --> EP_A08_5
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A08 actorNode;
    class ITEM_UC_09,ITEM_UC_10 implemented;
    class ITEM_UC_20,ITEM_UC_21,ITEM_UC_45,ITEM_UC_46 planned;
    class MOD_A08_1,MOD_A08_2 moduleNode;
    class EP_A08_1,EP_A08_2,EP_A08_3,EP_A08_4,EP_A08_5 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-09` | 객실·욕실 실내건축 공종의 m2당 일위대가 산출하기 (2026 공표 노임 + 영업중 할증) | 구현·검증 완료 | `src/basisbook/domain/remodeling` | `POST /api/v1/remodeling/estimate (예정)` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-10` | 조달청 2026 제비율 · 휴업 객실 매출 손실까지 합쳐 리모델링과 운영 구매를 함께 비교하기 | 구현·검증 완료 | `src/basisbook/domain/remodeling` | `POST /api/v1/remodeling/estimate (예정)` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-20` | 신축 10단계 · 리모델링 5분기 인허가 절차 및 3단 총사업비(공사·부담금·공기이자) 산출 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/remodeling_permit`<br>(기점: `src/basisbook/domain/remodeling`) | `POST /api/v1/permitting/total-project-cost (예정)` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-21` | 지자체 연도 고시 조례 팩 적용 + 위반건축·생활숙박시설·관광진흥개발기금·상가 환산보증금 실사 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/remodeling_permit`<br>(기점: `src/basisbook/domain/remodeling`) | `POST /api/v1/permitting/regional-ordinance (예정)` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-45` | 경미한 공사 면허 예외(5,000만/1,500만·6대 안전공종)·2025 산안비·건설 산재 제비율 감사 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/remodeling_permit`<br>(기점: `src/basisbook/domain/remodeling`) | `POST /api/v1/remodeling/overhead-and-license-audit (예정)` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| `UC-46` | 리모델링 5분기(단순/대수선/증축/상위군 용도변경 내진·소방 소급/해체허가) 판정 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/remodeling_permit`<br>(기점: `src/basisbook/domain/remodeling`) | `POST /api/v1/permitting/remodeling-branch (예정)` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |

### A09. 자금 · 보험 · 리스 · 결제(Treasury) 담당자 (`3`건 · 구현 `0` / 예정 `3`)

- **소속 집단**: 집단 3. 자금 · 투자 · 세무 · 회계
- **역할 요약**: 화재·배상·사이버 보험 비교, 대출·리스·PG/환전 수수료 총비용, 관광진흥개발기금 우대융자 비교

```mermaid
flowchart LR
    ACT_A09["A09: 자금 · 보험 · 리스 · 결제(Treasury) 담당자"]
    ITEM_UC_47["UC-47: 화재·재산종합·영업배상·사이버·D&O·보증보험 조건 및 보험료 비교<br/>[2차 예정]"]
    MOD_A09_1["목표 모듈<br/>domain/treasury_insurance"]
    EP_A09_1["POST /api/v1/treasury/insurance-compare (예정)"]
    ITEM_UC_48["UC-48: 대출 이자·장비/차량 리스(K-IFRS 1116 연계)·PG/카드/환전 수수료 총비용…<br/>[2차 예정]"]
    EP_A09_2["POST /api/v1/treasury/financing-and-pg-compar…"]
    ITEM_UC_49["UC-49: 관광진흥개발기금 우대융자(1.25%p) 대 시중 브리지·시설 대출 금융비용 비교<br/>[2차 예정]"]
    EP_A09_3["POST /api/v1/treasury/tourism-fund-compare (예…"]
    ACT_A09 --> ITEM_UC_47
    ITEM_UC_47 --> MOD_A09_1
    MOD_A09_1 --> EP_A09_1
    ACT_A09 --> ITEM_UC_48
    ITEM_UC_48 --> MOD_A09_1
    MOD_A09_1 --> EP_A09_2
    ACT_A09 --> ITEM_UC_49
    ITEM_UC_49 --> MOD_A09_1
    MOD_A09_1 --> EP_A09_3
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A09 actorNode;
    class ITEM_UC_47,ITEM_UC_48,ITEM_UC_49 planned;
    class MOD_A09_1 moduleNode;
    class EP_A09_1,EP_A09_2,EP_A09_3 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-47` | 화재·재산종합·영업배상·사이버·D&O·보증보험 조건 및 보험료 비교 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/treasury_insurance`<br>(기점: `src/basisbook/domain/expenditure_taxonomy`) | `POST /api/v1/treasury/insurance-compare (예정)` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-48` | 대출 이자·장비/차량 리스(K-IFRS 1116 연계)·PG/카드/환전 수수료 총비용 비교 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/treasury_insurance`<br>(기점: `src/basisbook/domain/expenditure_taxonomy`) | `POST /api/v1/treasury/financing-and-pg-compare (예정)` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |
| `UC-49` | 관광진흥개발기금 우대융자(1.25%p) 대 시중 브리지·시설 대출 금융비용 비교 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/treasury_insurance`<br>(기점: `src/basisbook/domain/estimation`) | `POST /api/v1/treasury/tourism-fund-compare (예정)` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |

### A10. 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자 (`6`건 · 구현 `0` / 예정 `6`)

- **소속 집단**: 집단 3. 자금 · 투자 · 세무 · 회계
- **역할 요약**: 다중 가치평가 9종·리파이낸싱·입찰가 역산, 한국 5대 세목·취득세 6분기, K-IFRS 8종 브리지·인수 실사

```mermaid
flowchart LR
    ACT_A10["A10: 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자"]
    ITEM_UC_22["UC-22: 다중 가치평가 시뮬레이션(Tier 1 5종 + Tier 2 4종) · 러시모어 가치분…<br/>[3차 예정]"]
    MOD_A10_1["목표 모듈<br/>domain/valuation"]
    EP_A10_1["POST /api/v1/valuation/simulate (예정)"]
    ITEM_UC_25["UC-25: 2026 한국 5대 세목 시뮬레이션 (법인세·대도시 6분기 취득세·보유세·부가세·특례)<br/>[3차 예정]"]
    MOD_A10_2["목표 모듈<br/>domain/tax_accounting_kr"]
    EP_A10_2["POST /api/v1/tax/korea-five-taxes (예정)"]
    ITEM_UC_26["UC-26: K-IFRS 8개 기준서 이중 원장 요약 브리지 및 2027 K-IFRS 1118 M…<br/>[3차 예정]"]
    EP_A10_3["POST /api/v1/accounting/kifrs-bridge (예정)"]
    ITEM_UC_50["UC-50: 평가 목적 3모드(시장가치/K-IFRS 1113/1036)·리파이낸싱 3중 제약·목표…<br/>[3차 예정]"]
    EP_A10_4["POST /api/v1/valuation/refinancing-and-bid (예…"]
    ITEM_UC_51["UC-51: 대도시 6분기 취득세·리츠/PFV 2년 추징·스프링클러·창업감면·사치성 중과 특례 분기<br/>[3차 예정]"]
    EP_A10_5["POST /api/v1/tax/acquisition-tax-branches (예정)"]
    ITEM_UC_52["UC-52: 기존 호텔 인수·전환 종합 실사(Due Diligence: 건축·설비·노무·세무·가치…<br/>[3차 예정]"]
    MOD_A10_3["목표 모듈<br/>domain/acquisition_dd"]
    EP_A10_6["POST /api/v1/acquisition/due-diligence (예정)"]
    ACT_A10 --> ITEM_UC_22
    ITEM_UC_22 --> MOD_A10_1
    MOD_A10_1 --> EP_A10_1
    ACT_A10 --> ITEM_UC_25
    ITEM_UC_25 --> MOD_A10_2
    MOD_A10_2 --> EP_A10_2
    ACT_A10 --> ITEM_UC_26
    ITEM_UC_26 --> MOD_A10_2
    MOD_A10_2 --> EP_A10_3
    ACT_A10 --> ITEM_UC_50
    ITEM_UC_50 --> MOD_A10_1
    MOD_A10_1 --> EP_A10_4
    ACT_A10 --> ITEM_UC_51
    ITEM_UC_51 --> MOD_A10_2
    MOD_A10_2 --> EP_A10_5
    ACT_A10 --> ITEM_UC_52
    ITEM_UC_52 --> MOD_A10_3
    MOD_A10_3 --> EP_A10_6
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A10 actorNode;
    class ITEM_UC_22,ITEM_UC_25,ITEM_UC_26,ITEM_UC_50,ITEM_UC_51,ITEM_UC_52 planned;
    class MOD_A10_1,MOD_A10_2,MOD_A10_3 moduleNode;
    class EP_A10_1,EP_A10_2,EP_A10_3,EP_A10_4,EP_A10_5,EP_A10_6 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-22` | 다중 가치평가 시뮬레이션(Tier 1 5종 + Tier 2 4종) · 러시모어 가치분리 · 리파이낸싱 3중 제약 | 명세 확정 (3차 구현 예정) | 목표: `src/basisbook/domain/valuation`<br>(기점: `src/basisbook/domain/estimation`) | `POST /api/v1/valuation/simulate (예정)` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-25` | 2026 한국 5대 세목 시뮬레이션 (법인세·대도시 6분기 취득세·보유세·부가세·특례) | 명세 확정 (3차 구현 예정) | 목표: `src/basisbook/domain/tax_accounting_kr`<br>(기점: `src/basisbook/domain/ports`) | `POST /api/v1/tax/korea-five-taxes (예정)` | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |
| `UC-26` | K-IFRS 8개 기준서 이중 원장 요약 브리지 및 2027 K-IFRS 1118 MPM 차이조정표 | 명세 확정 (3차 구현 예정) | 목표: `src/basisbook/domain/tax_accounting_kr`<br>(기점: `src/basisbook/domain/policies`) | `POST /api/v1/accounting/kifrs-bridge (예정)` | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |
| `UC-50` | 평가 목적 3모드(시장가치/K-IFRS 1113/1036)·리파이낸싱 3중 제약·목표 IRR 입찰가 역산 | 명세 확정 (3차 구현 예정) | 목표: `src/basisbook/domain/valuation`<br>(기점: `src/basisbook/domain/estimation`) | `POST /api/v1/valuation/refinancing-and-bid (예정)` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-51` | 대도시 6분기 취득세·리츠/PFV 2년 추징·스프링클러·창업감면·사치성 중과 특례 분기 | 명세 확정 (3차 구현 예정) | 목표: `src/basisbook/domain/tax_accounting_kr`<br>(기점: `src/basisbook/domain/ports`) | `POST /api/v1/tax/acquisition-tax-branches (예정)` | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |
| `UC-52` | 기존 호텔 인수·전환 종합 실사(Due Diligence: 건축·설비·노무·세무·가치평가 통합) | 명세 확정 (3차 구현 예정) | 목표: `src/basisbook/domain/acquisition_dd`<br>(기점: `src/basisbook/domain/hotel_operations`) | `POST /api/v1/acquisition/due-diligence (예정)` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |

### A11. 보안 · 개인정보 보호 책임자 · 내부 감사자 (`4`건 · 구현 `3` / 예정 `1`)

- **소속 집단**: 집단 4. 보안 · 감사 · 외부 전문자격사
- **역할 요약**: 환각·만료·타테넌트 차단, 개인·신용정보 HTTP 422 차단·국외이전 통제, 사전고지 HTTP 428·증적 해시 감사

```mermaid
flowchart LR
    ACT_A11["A11: 보안 · 개인정보 보호 책임자 · 내부 감사자"]
    ITEM_UC_11["UC-11: 환각 수치 · 만료 견적 · 예산 폭주 · 타 테넌트 무단 승인 차단하기<br/>[구현 완료]"]
    MOD_A11_1["모듈<br/>domain/policies"]
    EP_A11_1["도메인 · CLI 전용"]
    ITEM_UC_27["UC-27: 개인정보 보호법·신용정보법 입구 HTTP 422 차단, 원문 비반사 및 국외이전(제2…<br/>[구현 완료]"]
    MOD_A11_2["모듈<br/>api/privacy_guard.py"]
    EP_A11_2["POST /api/v1/estimates/from-file"]
    EP_A11_3["POST /api/v1/hotel/operations/estimate"]
    EP_A11_4["POST /api/v1/budget/optimize"]
    EP_A11_5["POST /api/v1/procurement/classify"]
    ITEM_UC_53["UC-53: 이용자 사전 고지 확인(HTTP 428) 및 인공지능 기본법 제31조 표시·고영향 A…<br/>[구현 완료]"]
    MOD_A11_3["모듈<br/>domain/compliance"]
    ITEM_UC_54["UC-54: GCS Bucket Lock(3~5년) 비식별 검토·승인 증적 해시 원장 조회 및 감…<br/>[2차 예정]"]
    MOD_A11_4["목표 모듈<br/>domain/audit_ledger"]
    EP_A11_6["GET /api/v1/audit/evidence-hashes (예정)"]
    ACT_A11 --> ITEM_UC_11
    ITEM_UC_11 --> MOD_A11_1
    MOD_A11_1 --> EP_A11_1
    ACT_A11 --> ITEM_UC_27
    ITEM_UC_27 --> MOD_A11_2
    MOD_A11_2 --> EP_A11_2
    MOD_A11_2 --> EP_A11_3
    MOD_A11_2 --> EP_A11_4
    MOD_A11_2 --> EP_A11_5
    ACT_A11 --> ITEM_UC_53
    ITEM_UC_53 --> MOD_A11_3
    MOD_A11_3 --> EP_A11_2
    MOD_A11_3 --> EP_A11_3
    MOD_A11_3 --> EP_A11_4
    MOD_A11_3 --> EP_A11_5
    ACT_A11 --> ITEM_UC_54
    ITEM_UC_54 --> MOD_A11_4
    MOD_A11_4 --> EP_A11_6
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A11 actorNode;
    class ITEM_UC_11,ITEM_UC_27,ITEM_UC_53 implemented;
    class ITEM_UC_54 planned;
    class MOD_A11_1,MOD_A11_2,MOD_A11_3,MOD_A11_4 moduleNode;
    class EP_A11_1,EP_A11_2,EP_A11_3,EP_A11_4,EP_A11_5,EP_A11_6 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-11` | 환각 수치 · 만료 견적 · 예산 폭주 · 타 테넌트 무단 승인 차단하기 | 구현·검증 완료 | `src/basisbook/domain/policies` | `도메인 · CLI 전용` | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |
| `UC-27` | 개인정보 보호법·신용정보법 입구 HTTP 422 차단, 원문 비반사 및 국외이전(제28조의8) 게이트 | 구현·검증 완료 | `src/basisbook/api/privacy_guard.py` | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| `UC-53` | 이용자 사전 고지 확인(HTTP 428) 및 인공지능 기본법 제31조 표시·고영향 AI 차단 통제 | 구현·검증 완료 | `src/basisbook/domain/compliance` | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| `UC-54` | GCS Bucket Lock(3~5년) 비식별 검토·승인 증적 해시 원장 조회 및 감사 추적 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/domain/audit_ledger`<br>(기점: `src/basisbook/domain/ports`) | `GET /api/v1/audit/evidence-hashes (예정)` | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |

### A12. 외부 협업 15개 국가 전문자격사 (`3`건 · 구현 `3` / 예정 `0`)

- **소속 집단**: 집단 4. 보안 · 감사 · 외부 전문자격사
- **역할 요약**: ComplianceGuardedArtifact 면책 봉투·15개 업역 핸드오프 수령 및 원본 SHA-256·좌표·수식 역검증

```mermaid
flowchart LR
    ACT_A12["A12: 외부 협업 15개 국가 전문자격사"]
    ITEM_UC_28["UC-28: ComplianceGuardedArtifact 비우회 면책 봉투 · 금지명칭 차단 ·…<br/>[구현 완료]"]
    MOD_A12_1["모듈<br/>domain/compliance"]
    EP_A12_1["POST /api/v1/estimates/from-file"]
    EP_A12_2["POST /api/v1/hotel/operations/estimate"]
    EP_A12_3["POST /api/v1/budget/optimize"]
    EP_A12_4["POST /api/v1/procurement/classify"]
    ITEM_UC_55["UC-55: 핸드오프 패키지의 모든 수치에 대해 원본 SHA-256·행/줄 좌표·수식·기준일 역검증<br/>[구현 완료]"]
    MOD_A12_2["모듈<br/>domain/policies"]
    ITEM_UC_69["UC-69: 법규 · 개인정보 HTTP 422 차단 · 15개 국가 전문자격사 면책 봉투 · 정형…<br/>[구현 완료]"]
    MOD_A12_3["모듈<br/>api"]
    EP_A12_5["GET /audit"]
    ACT_A12 --> ITEM_UC_28
    ITEM_UC_28 --> MOD_A12_1
    MOD_A12_1 --> EP_A12_1
    MOD_A12_1 --> EP_A12_2
    MOD_A12_1 --> EP_A12_3
    MOD_A12_1 --> EP_A12_4
    ACT_A12 --> ITEM_UC_55
    ITEM_UC_55 --> MOD_A12_2
    MOD_A12_2 --> EP_A12_1
    ACT_A12 --> ITEM_UC_69
    ITEM_UC_69 --> MOD_A12_3
    MOD_A12_3 --> EP_A12_5
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A12 actorNode;
    class ITEM_UC_28,ITEM_UC_55,ITEM_UC_69 implemented;
    class MOD_A12_1,MOD_A12_2,MOD_A12_3 moduleNode;
    class EP_A12_1,EP_A12_2,EP_A12_3,EP_A12_4,EP_A12_5 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-28` | ComplianceGuardedArtifact 비우회 면책 봉투 · 금지명칭 차단 · 15개 국가 전문자격사 핸드오프 | 구현·검증 완료 | `src/basisbook/domain/compliance` | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| `UC-55` | 핸드오프 패키지의 모든 수치에 대해 원본 SHA-256·행/줄 좌표·수식·기준일 역검증 | 구현·검증 완료 | `src/basisbook/domain/policies` | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |
| `UC-69` | 법규 · 개인정보 HTTP 422 차단 · 15개 국가 전문자격사 면책 봉투 · 정형 증명 감사 포털(/audit) | 구현·검증 완료 | `src/basisbook/api` | `GET /audit` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |

### A15. 일반 소비자 · 워크인·온라인 구매 고객 (`5`건 · 구현 `5` / 예정 `0`)

- **소속 집단**: 집단 5. 전 품목 커머스 · 반려동물 · 웰니스 · 연계 장소 · 일반 소비자
- **역할 요약**: 숙박 여부와 무관하게 화장품·의류·리넨·음료·주류·케이크·반려동물(CM-09)·웰니스(CM-10)·굿즈·이용권 및 연계 장소 번들 견적·구매(/shop)

```mermaid
flowchart LR
    ACT_A15["A15: 일반 소비자 · 워크인·온라인 구매 고객"]
    ITEM_UC_56["UC-56: 전 품목 상품 10대 카테고리(CM-01~10 · 반려동물 · 웰니스 포함) 및 연계…<br/>[구현 완료]"]
    MOD_A15_1["모듈<br/>domain/commerce"]
    EP_A15_1["GET /api/v1/commerce/catalog"]
    ITEM_UC_57["UC-57: 일반 소비자(워크인·온라인) 대상 화장품·의류·리넨·음료·케이크·굿즈 + 연계 장소…<br/>[구현 완료]"]
    EP_A15_2["POST /api/v1/commerce/bundle/estimate"]
    ITEM_UC_62["UC-62: 반려동물 동반 고객 대상 펫 푸드·케어·용품(CM-09) + 펫 친화 연계 장소(VN…<br/>[구현 완료]"]
    ITEM_UC_64["UC-64: 웰니스 고객 대상 건강기능식품·아로마·리커버리(CM-10) + 비의료 웰니스 스파(V…<br/>[구현 완료]"]
    ITEM_UC_66["UC-66: 고객 스토어 · 번들 웹 워크스페이스(/shop) 및 세그먼트 URL 프리셋(?seg…<br/>[구현 완료]"]
    MOD_A15_2["모듈<br/>api"]
    EP_A15_3["GET /shop"]
    ACT_A15 --> ITEM_UC_56
    ITEM_UC_56 --> MOD_A15_1
    MOD_A15_1 --> EP_A15_1
    ACT_A15 --> ITEM_UC_57
    ITEM_UC_57 --> MOD_A15_1
    MOD_A15_1 --> EP_A15_2
    ACT_A15 --> ITEM_UC_62
    ITEM_UC_62 --> MOD_A15_1
    ACT_A15 --> ITEM_UC_64
    ITEM_UC_64 --> MOD_A15_1
    ACT_A15 --> ITEM_UC_66
    ITEM_UC_66 --> MOD_A15_2
    MOD_A15_2 --> EP_A15_3
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A15 actorNode;
    class ITEM_UC_56,ITEM_UC_57,ITEM_UC_62,ITEM_UC_64,ITEM_UC_66 implemented;
    class MOD_A15_1,MOD_A15_2 moduleNode;
    class EP_A15_1,EP_A15_2,EP_A15_3 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-56` | 전 품목 상품 10대 카테고리(CM-01~10 · 반려동물 · 웰니스 포함) 및 연계 장소 8대 기능군(VN-01~08) × 4속성 표준 사전 조회 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `GET /api/v1/commerce/catalog` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-57` | 일반 소비자(워크인·온라인) 대상 화장품·의류·리넨·음료·케이크·굿즈 + 연계 장소 결합 번들 견적 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-62` | 반려동물 동반 고객 대상 펫 푸드·케어·용품(CM-09) + 펫 친화 연계 장소(VN-08/02) 우천 대체 번들 견적 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-64` | 웰니스 고객 대상 건강기능식품·아로마·리커버리(CM-10) + 비의료 웰니스 스파(VN-03) 번들 견적 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-66` | 고객 스토어 · 번들 웹 워크스페이스(/shop) 및 세그먼트 URL 프리셋(?segment=pet|wellness|goods|dining|outdoor) | 구현·검증 완료 | `src/basisbook/api` | `GET /shop` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |

### A16. 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 (`5`건 · 구현 `5` / 예정 `0`)

- **소속 집단**: 집단 5. 전 품목 커머스 · 반려동물 · 웰니스 · 연계 장소 · 일반 소비자
- **역할 요약**: OPEX 내부소비 대 고객판매 재고 분리, 10대 상품군 착지원가·권장 판매가·마진·주류/화장품/식품/동물용의약품/웰니스 규제 검증(/ops)

```mermaid
flowchart LR
    ACT_A16["A16: 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자"]
    ITEM_UC_58["UC-58: 동일 품목(샴푸·리넨·음료·케이크)의 내부 운영 소비(OPEX) 대 고객 판매(RET…<br/>[구현 완료]"]
    MOD_A16_1["모듈<br/>domain/commerce"]
    EP_A16_1["POST /api/v1/commerce/merchandise/estimate"]
    ITEM_UC_59["UC-59: 주류(CM-05) 온라인 통신판매 금지(전통주 예외)·화장품 책임판매·제과 소비기한…<br/>[구현 완료]"]
    ITEM_UC_63["UC-63: 반려동물 상품(CM-09) 사료관리법 등록 확인 및 동물용 의약품 표방(PET_MED…<br/>[구현 완료]"]
    ITEM_UC_65["UC-65: 웰니스 상품(CM-10) 건강기능식품법 표시 확인 및 질병 치료·미허가 의료기기 표방…<br/>[구현 완료]"]
    ITEM_UC_67["UC-67: 사내 운영 · 재무 · MD 통합 웹 워크스페이스(/ops: CM-01~10 원가·3…<br/>[구현 완료]"]
    MOD_A16_2["모듈<br/>api"]
    EP_A16_2["GET /ops"]
    ACT_A16 --> ITEM_UC_58
    ITEM_UC_58 --> MOD_A16_1
    MOD_A16_1 --> EP_A16_1
    ACT_A16 --> ITEM_UC_59
    ITEM_UC_59 --> MOD_A16_1
    ACT_A16 --> ITEM_UC_63
    ITEM_UC_63 --> MOD_A16_1
    ACT_A16 --> ITEM_UC_65
    ITEM_UC_65 --> MOD_A16_1
    ACT_A16 --> ITEM_UC_67
    ITEM_UC_67 --> MOD_A16_2
    MOD_A16_2 --> EP_A16_2
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A16 actorNode;
    class ITEM_UC_58,ITEM_UC_59,ITEM_UC_63,ITEM_UC_65,ITEM_UC_67 implemented;
    class MOD_A16_1,MOD_A16_2 moduleNode;
    class EP_A16_1,EP_A16_2 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-58` | 동일 품목(샴푸·리넨·음료·케이크)의 내부 운영 소비(OPEX) 대 고객 판매(RETAIL_MERCHANDISE) 트랙 분리 및 착지원가·마진 계산 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-59` | 주류(CM-05) 온라인 통신판매 금지(전통주 예외)·화장품 책임판매·제과 소비기한 및 이용권(CM-08) 선수금 부채 자동 판정 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-63` | 반려동물 상품(CM-09) 사료관리법 등록 확인 및 동물용 의약품 표방(PET_MEDICAL_DRUG_BLOCKED) Fail-Closed 차단 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-65` | 웰니스 상품(CM-10) 건강기능식품법 표시 확인 및 질병 치료·미허가 의료기기 표방(WELLNESS_MEDICAL_CLAIM_BLOCKED) 차단 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-67` | 사내 운영 · 재무 · MD 통합 웹 워크스페이스(/ops: CM-01~10 원가·36종 분류·7종 파일 가견적·USALI 12판) | 구현·검증 완료 | `src/basisbook/api` | `GET /ops` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |

### A17. 연계 장소(VN-01~08) 파트너 · 입점 운영자 (`3`건 · 구현 `3` / 예정 `0`)

- **소속 집단**: 집단 5. 전 품목 커머스 · 반려동물 · 웰니스 · 연계 장소 · 일반 소비자
- **역할 요약**: 8대 장소 기능군 × 4대 직교 속성(운영주체·K-IFRS 1115 정산·기상/우천 대체·고객군) 등록 및 번들 정산 검증(/partner)

```mermaid
flowchart LR
    ACT_A17["A17: 연계 장소(VN-01~08) 파트너 · 입점 운영자"]
    ITEM_UC_60["UC-60: 연계 장소 4대 직교 속성(운영주체·K-IFRS 1115 정산·실외 우천 대체·고객군…<br/>[구현 완료]"]
    MOD_A17_1["모듈<br/>domain/commerce"]
    EP_A17_1["POST /api/v1/commerce/bundle/estimate"]
    ITEM_UC_61["UC-61: 실외 기상 의존 장소(VN-02/07) 우천 실내 대체·환불 정책 강제 및 웰니스(V…<br/>[구현 완료]"]
    ITEM_UC_68["UC-68: 연계 장소 파트너 정산 · 4대 직교 속성 · 우천 대체 시뮬레이션 포털(/partn…<br/>[구현 완료]"]
    MOD_A17_2["모듈<br/>api"]
    EP_A17_2["GET /partner"]
    ACT_A17 --> ITEM_UC_60
    ITEM_UC_60 --> MOD_A17_1
    MOD_A17_1 --> EP_A17_1
    ACT_A17 --> ITEM_UC_61
    ITEM_UC_61 --> MOD_A17_1
    ACT_A17 --> ITEM_UC_68
    ITEM_UC_68 --> MOD_A17_2
    MOD_A17_2 --> EP_A17_2
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A17 actorNode;
    class ITEM_UC_60,ITEM_UC_61,ITEM_UC_68 implemented;
    class MOD_A17_1,MOD_A17_2 moduleNode;
    class EP_A17_1,EP_A17_2 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `UC-60` | 연계 장소 4대 직교 속성(운영주체·K-IFRS 1115 정산·실외 우천 대체·고객군) 4,096조합 불변식 검증 및 정산 산출 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-61` | 실외 기상 의존 장소(VN-02/07) 우천 실내 대체·환불 정책 강제 및 웰니스(VN-03) 의료행위 경계 차단 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-68` | 연계 장소 파트너 정산 · 4대 직교 속성 · 우천 대체 시뮬레이션 포털(/partner) | 구현·검증 완료 | `src/basisbook/api` | `GET /partner` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |
