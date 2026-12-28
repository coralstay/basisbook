---
title: 전체 지출 분류 체계(OPEX 4대 영역 · CAPEX 실내건축 10대 공종) · P0/P1 자동 판정 · 크롤링 경계 유즈케이스 지도
description: '일상 운영 구매(호텔 USALI 12판·사무/IT·주변 액티비티·금융상품)와 실내건축·리모델링(10대 공종)을 분리하고 당사자 P0/P1 요청을 자동 분류·판정하며 비정형 웹 크롤링을 격리 분리하는 전체 유즈케이스 다이어그램 정본'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2026-12-28'
---

# 전체 비용 지출 분류 체계 · P0/P1 자동 분류 · 크롤링 경계 유즈케이스

<!-- [왜] 일상 운영 지출(OPEX)과 실내건축·리모델링 공사(CAPEX)를 회계·결재·단가 차원에서 분리하고, 호텔·사무/IT·주변 액티비티·금융상품·실내건축 모든 상황에 대한 유즈케이스 다이어그램과 크롤링 분리 경계를 한눈에 이해하도록 정리한다. -->
<!-- [동작] 4개 Mermaid 유즈케이스·흐름 다이어그램, 36종 표준 분류 요약, P0/P1 판정 규칙, 비정형 크롤러 분리 아키텍처 근거(Why·How·Verify·Limit)를 src/basisbook/domain/expenditure_taxonomy/ 코드와 1:1 매핑한다. -->
<!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py -v 및 POST /api/v1/procurement/classify. -->
<!-- [한계] 비정형 웹 페이지 수집 자체는 외부 격리 크롤러 서비스(crawl-forge 설계 경계)가 수행하며 basisbook는 정제된 7종 파일 계약만 직접 수용한다. -->

---

## 1. 전체 상황 유즈케이스 다이어그램 (행위자 × 5대 도메인 × 17개 유즈케이스)

```mermaid
flowchart LR
    subgraph Actors["요청 행위자 (Actors)"]
        A1["호텔 객실·식음료·시설팀"]
        A2["사무·경영지원·IT·FinOps팀"]
        A3["컨시어지·주변 제휴 기획자"]
        A4["재무·자금·보험 담당자"]
        A5["실내건축·리모델링·신축 PM"]
        A6["총지배인·경영진·감사"]
    end

    subgraph TrackA["트랙 A: 일상 운영 구매·비용 지출 (OPEX · 26종)"]
        UC_HOTEL["호텔 운영 가견적 · USALI 12판<br/>UC-01~04, UC-13, UC-14"]
        UC_OFFICE["사무용품 · 전산장비 · 클라우드/SaaS · 보안<br/>UC-16 (OPEX IT/Office)"]
        UC_NEARBY["주변 식당 · 상점 · 해양/문화 액티비티 · 셔틀<br/>UC-12, UC-16 (Nearby)"]
        UC_FIN["화재/배상/사이버 보험 · 대출 · 리스 · PG/금융상품<br/>UC-16 (Finance/Treasury)"]
    end

    subgraph TrackB["트랙 B: 리모델링·신축·실내건축공사 (CAPEX · 10대 공종)"]
        UC_CONST["철거·목공·방수타일·마감·창호·기계·전기·소방·가구·제비율<br/>UC-09, UC-10, UC-16 (CAPEX)"]
    end

    subgraph CoreEngine["공통 결정론적 판단 코어 (basisbook)"]
        CLASSIFY["Python 자동 분류 · P0/P1 증빙 판정<br/>classify_purchase_request()"]
        CRAWL_GATE["입력 채널 라우팅<br/>7종 파일 직결 vs 외부 크롤러 위임 (UC-15, UC-17)"]
        KNAPSACK["OPEX/CAPEX 분리 다중선택 배낭 최적화<br/>UC-05~08"]
        GUARD["환각 수치·만료 견적·타 테넌트 차단<br/>UC-11"]
    end

    A1 --> UC_HOTEL
    A2 --> UC_OFFICE
    A3 --> UC_NEARBY
    A4 --> UC_FIN
    A5 --> UC_CONST

    UC_HOTEL --> CLASSIFY
    UC_OFFICE --> CLASSIFY
    UC_NEARBY --> CRAWL_GATE --> CLASSIFY
    UC_FIN --> CLASSIFY
    UC_CONST --> CLASSIFY

    CLASSIFY --> KNAPSACK --> GUARD --> A6
```

---

## 2. 트랙 A(일상 운영 OPEX) vs 트랙 B(실내건축 CAPEX) 36종 표준 분류 지도

일상적인 운영 구매와 리모델링·신축 실내건축공사는 **회계 기준(당기비용 대 자본화)·단가 구조(개당/구독/요율 대 일위대가/제비율)·결재선(부서/재무 대 시설위원회/이사회)** 이 근본적으로 다르므로 두 트랙을 예산 통에서부터 분리한다.

```mermaid
flowchart TB
    ROOT["모든 비용 지출 요청 (36종 표준 분류)"]
    ROOT --> TRACK_A["트랙 A: 일상 운영 구매·비용 지출 (OPEX · 26종)"]
    ROOT --> TRACK_B["트랙 B: 리모델링·신축·실내건축공사 (CAPEX · 10대 공종)"]

    TRACK_A --> D1["1. 호텔 일상 운영 (8종)<br/>USALI 12판 · 관광진흥법 · 질병관리청"]
    TRACK_A --> D2["2. 사무·전산·IT 기업 운영 (7종)<br/>K-IFRS 판관비 · ITAM · FinOps · ISMS-P"]
    TRACK_A --> D3["3. 주변 상권·액티비티·제휴 (5종)<br/>거리/반경 · 시즌 · 날씨 · 수수료"]
    TRACK_A --> D4["4. 금융상품·보험·리스·결제 (6종)<br/>K-IFRS 1109/1116 · 보험업법 · 여전법"]

    D1 --> D1_LIST["객실 린넨·어메니티 / 세탁·하우스키핑 / 식자재·음료 / 주방소모품<br/>시설수선·에너지·레지오넬라 / 프런트·야간·보안 / OTA·마케팅 / FF&E 보충"]
    D2 --> D2_LIST["사무용품·복사용지·탕비 / 복리후생·법정교육 / 노트북·모니터·전산장비<br/>클라우드·AI API 토큰 / SaaS·ERP·IDE 구독 / ISMS-P·도메인·SSL / 법무·세무 자문"]
    D3 --> D3_LIST["주변 제휴 식당·카페 바우처 / 해양·산악 야외 액티비티 / 문화·전시·스파<br/>공항 셔틀·렌터카 / 주변 편의점·상점 시장가 비교"]
    D4 --> D4_LIST["화재·재산종합·영업배상 보험 / 사이버·D&O·보증보험 / 대출이자·보증료<br/>장비·차량 리스·렌탈 / PG·카드·환전 수수료 / MMF·CMA·환헤지 운용보수"]

    TRACK_B --> C1["01 가설·보양·철거·폐기물 (KCS 41 10)"]
    TRACK_B --> C2["02 목공·경량철골·석고보드·천장·도어"]
    TRACK_B --> C3["03 방수·미장·포세린 타일·석재"]
    TRACK_B --> C4["04 친환경 도장·방염벽지·바닥 마감"]
    TRACK_B --> C5["05 금속·강화유리·샤워부스·창호·방화문"]
    TRACK_B --> C6["06 기계설비·배관·위생도기·냉난방(HVAC)"]
    TRACK_B --> C7["07 전기·분전반·LED·객실제어(RMS)·CCTV"]
    TRACK_B --> C8["08 소방·스프링클러·방염필증·설계·감리·인허가"]
    TRACK_B --> C9["09 제작가구·붙박이장·로비 카운터·사인물"]
    TRACK_B --> C10["10 간접노무·4대보험·안전관리비·일반관리비·이윤·예비비 (조달청 2026)"]
```

---

## 3. 구매 요청 당사자의 P0/P1 자동 분류·증빙 판정·결재선 흐름도

당사자가 자유 텍스트 요청서와 희망 등급(`P0`/`P1`/`P2`)을 제출하면, 파이썬 결정론적 분류기(`src/basisbook/domain/expenditure_taxonomy/classifier.py`)가 트랙 분리·표준 코드 매핑·객관 증빙 판정·결재선 라우팅을 대규모 언어 모델 추측 없이 수행한다.

```mermaid
sequenceDiagram
    actor Requester as 구매요청 당사자
    participant API as FastAPI (/api/v1/procurement/classify)
    participant Classifier as Python 분류·판정기 (classifier.py)
    participant Optimizer as 배낭 최적화기 (optimizer.py)
    participant Approver as 트랙별 결재선

    Requester->>API: 요청 제목·설명·금액·희망 P0/P1·증빙·장소·출처 URL 제출
    API->>Classifier: RawPurchaseRequest 전달
    Classifier->>Classifier: 1. 36종 사전 매칭 -> OPEX vs CAPEX 분리
    Classifier->>Classifier: 2. 출처 URL/비정형 여부 -> 외부 크롤러 선행 여부 판정
    alt 당사자가 P0 요청 + 법정/안전/판매중단/계약 증빙(8자 이상) 존재
        Classifier-->>Classifier: CONFIRMED_P0 확정
    else 당사자가 P0 요청했으나 사유·증빙 누락
        Classifier-->>Classifier: DOWNGRADED_UNVERIFIED_P0 (자동 P1 강등 + 필수 증빙 체크리스트 반환)
    end
    Classifier->>Classifier: 3. 트랙·도메인·금액별 결재선 지정 (부서/IT FinOps/재무/시설위/이사회)
    Classifier->>Optimizer: OPEX 버킷 / CAPEX 버킷 별도 BudgetRequestItem 변환
    Optimizer-->>Approver: P0 선배정 + P1 최대 가치 조합 + 미증빙 강등 목록 보고서 전달
```

---

## 4. 비정형 웹 크롤링 분리 경계 아키텍처 (왜 `basisbook`에서 따로 떼는가)

```mermaid
flowchart LR
    subgraph ExternalWeb["외부 비정형 웹 생태계 (신뢰 불가 영역)"]
        W1["주변 상점 메뉴판·액티비티 요금 페이지"]
        W2["온라인 몰 사무용품·전산장비 공개 단가"]
        W3["공공 고시·보험/금융 공시 웹페이지"]
    end

    subgraph IsolatedCrawler["독립 수집 서비스 (crawl-forge 경계 · 별도 런타임)"]
        C1["RFC 9309 robots.txt · llms.txt · TDMRep 준수 게이트"]
        C2["27-CIDR SSRF 방어 · Playwright 격리 브라우저"]
        C3["정규화 변환기 -> JSONL / YAML / Markdown + SHA-256 + fetched_at"]
    end

    subgraph DirectFiles["사용자 직접 제출 7종 파일"]
        F1["CSV · TSV · JSON · JSONL · YAML · Markdown · TXT"]
    end

    subgraph BasisbookCore["basisbook 결정론적 계산·의사결정 코어 (아웃바운드 네트워크 0)"]
        FD1["7종 형식 허용 게이트 (PDF/HTML/XML 차단)"]
        FD2["OPEX/CAPEX 36종 자동 분류 · P0/P1 증빙 판정"]
        FD3["Decimal 가견적 · USALI 12판 · 일위대가 · 배낭 최적화"]
    end

    W1 & W2 & W3 --> C1 --> C2 --> C3
    C3 -- "계약 아티팩트 (JSONL/Markdown + 출처 URL·해시)" --> FD1
    F1 --> FD1
    FD1 --> FD2 --> FD3
```

### 분리 아키텍처 의사결정 근거 (`Why · How · Verify · Limit`)

| 항목 | 내용 |
| :--- | :--- |
| **왜 분리하는가 (Why)** | 웹 크롤링은 외부 비신뢰 URL 접속, `Playwright`/Chromium 대용량 메모리(`1~2 GiB`), `SSRF` 방어, 프록시/재시도 큐, `robots.txt`/`llms.txt` 법적 준수 계층이 필요하다. 반면 `basisbook`는 **외부 네트워크 아웃바운드 0, `tier0` 초경량(`min=0`, 월 `$0~$10`), 결정론적 `Decimal` 계산**이 핵심이다. 둘을 한 컨테이너·한 서비스에 합치면 브라우저 취약점·메모리 폭주·과금 급증이 재무·가견적 코어에 직접 전파된다. |
| **어떻게 연결하는가 (How)** | 독립 크롤러(`crawl-forge` 등 별도 서비스)가 비정형 웹을 수집·정제해 **`JSONL`/`YAML`/`Markdown` + `source_url`·`fetched_at`·`sha256` 출처 봉투**로 출력하면, `basisbook`는 기존 7종 파서로 그대로 검증·분류·가견적한다. `basisbook` 분류기(`classifier.py`)는 `http://`/`https://` 또는 `is_unstructured_web_source=True` 요청을 `EXTERNAL_CRAWLER_NORMALIZATION_REQUIRED`로 표시해 앞단 크롤러 경계로 안내한다. |
| **무엇으로 확인하는가 (Verify)** | `tests/unit/test_expenditure_taxonomy.py`에서 URL 출처 요청이 `EXTERNAL_CRAWLER_NORMALIZATION_REQUIRED`로 분리 라우팅됨을 검증하고, `tests/unit/test_domain_policies.py` AST 검사로 `basisbook` 도메인 코어에 `httpx`/`playwright`/`requests` 등 네트워크 import가 `0`건임을 강제한다. |
| **어디까지이고 한계는 무엇인가 (Limit)** | 두 서비스 간 계약 파일 스키마(`JSONL` 필수 필드) 버전을 함께 관리해야 하며, 실시간 동기 HTTP 응답 안에서 즉시 웹 크롤링을 끝내는 용도가 아니라 비동기 수집 -> 정규화 아티팩트 전달 구조로 운영한다. |
