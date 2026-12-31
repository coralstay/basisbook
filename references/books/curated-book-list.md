---
title: 보유 도서 · 법령 · 국가건설기준 선별 목록
description: '~/githubs/freeride 보유 자료 중 호텔 운영 조달·호텔 리모델링(건축·실내건축)·한국 법령·파이썬 에이전트 구현에 직결되는 도서와 기준 매핑'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# 보유 도서 · 법령 · 국가건설기준 선별 목록 (`~/githubs/freeride`)

<!-- [왜] 프로젝트 설계와 가견적 규칙에 실제로 근거로 삼을 보유 도서·호텔 기준·국가건설기준(KCS)·법령을 한 표에 모아 추후 2단계 문서 파싱 정본으로 연결한다. -->
<!-- [동작] 5개 도메인 영역별로 보유 자료명, 적용 단계, basisbook 활용 지점, ~/githubs/freeride 기준 상대 경로를 유지한다. -->
<!-- [확인] python3 -B references/sync_references.py --check 및 make check-onboarding-site (로컬 사용자 홈 절대 경로 미유출 검증). -->
<!-- [한계] 원본 PDF 파일 자체는 본 저장소에 복사하지 않고 ~/githubs/freeride 경로 참조만 보관한다. -->

> 모든 경로는 `~/githubs/freeride/` 기준 상대 표기를 사용해 공개 저장소 및 GitHub Pages에서 로컬 계정 경로가 유출되지 않게 유지한다.

## 1. 호텔 운영 · 시설관리 · 호텔회계 · 위생·등급 기준 (`business/`)

| 우선순위 | 도서 · 기준명 | 활용 영역 | `basisbook` 적용 포인트 | 보유 경로 |
| :---: | :--- | :--- | :--- | :--- |
| 1순위 | **글로벌 호텔회계 USALI 및 STR 경영지표 레퍼런스** | 경계 A · 원가 분류 | 객실·식음·시설 부서별 원가 분류, `Cost Per Occupied Room (점유 객실당 변동비)` 기준 | `~/githubs/freeride/business/contents/글로벌-호텔회계-USALI-및-STR-경영지표-레퍼런스` |
| 1순위 | **호텔 시설 관리론** · **최신 호텔 경영 관리론** | 경계 A · 운영 조달 | 예방 보전 주기, 객실·설비 교체 기준, 인력 투입 공수 산정 기준 | `~/githubs/freeride/business/contents/호텔-시설-관리론` |
| 1순위 | **한국관광공사 관광호텔업 1~5성급 등급평가지표 (2026 개정)** | 경계 A · `P1` 가치 점수 | 등급 유지·상향에 직결되는 객실 비품·시설 개선 항목의 고객 경험 가중치 근거 | `~/githubs/freeride/business/contents/한국관광공사-관광호텔업-1-5성급-등급평가지표-2026개정` |
| 1순위 | **질병관리청 대형숙박시설 레지오넬라증 관리지침 (2026)** | 경계 A · `P0` 안전 증빙 | 급수·냉각탑 소독·수질 점검을 `P0` 안전 필수로 판정하는 공식 근거 | `~/githubs/freeride/business/contents/질병관리청-대형숙박시설-레지오넬라증-관리지침-2026` |
| 1순위 | **식품의약품안전처 식품접객업소 식품안전관리 매뉴얼** | 경계 A/C · 식음 위생 | 호텔 조식·제휴 식당 위생 필수 구매 및 점검 기준 | `~/githubs/freeride/business/contents/식품의약품안전처-식품접객업소-식품안전관리-매뉴얼` |
| 2순위 | **재경관리사 원가관리** · **공정거래위원회 품목별 보증기간·내용연수** | 경계 A · 원가/교체 | 직접비·간접비 배부 원리, 가전·비품 내용연수 기반 교체 우선순위 산출 | `~/githubs/freeride/business/contents/재경관리사-원가관리` |

## 2. 호텔 리모델링 · 실내건축 · 국가건설기준(KCS) · 가치공학 (`architecture/`)

| 우선순위 | 도서 · 기준명 | 활용 영역 | `basisbook` 적용 포인트 | 보유 경로 |
| :---: | :--- | :--- | :--- | :--- |
| 1순위 | **실내 건축기사** · **건축기사 4주완성** | 경계 B · 실내건축 적산 | 마감 공종별 적산 절차, 수량 산출 규칙, 실내건축 재료·시공 기준 | `~/githubs/freeride/architecture/contents/실내-건축기사` |
| 1순위 | **공정 · 생산성 · 사업비 관리 · 경제성 분석** | 경계 B · 사업비 관리 | 공종별 사업비 적산, 공기 지연·휴업 객실 기회비용 경제성 비교 | `~/githubs/freeride/architecture/contents/공정-생산성-사업비-관리-경제성-분석` |
| 1순위 | **설계정보 관리 · 가치공학 (LCC)** | 경계 B · 대안 비교 | 초기 시공비 대 생애주기비용(`LCC`) 비교, 리모델링 표준/프리미엄 등급 대안 평가 | `~/githubs/freeride/architecture/contents/설계정보-관리-가치공학-LCC` |
| 1순위 | **소방청 2026 화재안전기준집 (NFPC · NFTC)** | 경계 A/B · `P0` 법정 필수 | 숙박시설 소방·방염·비상유도등 법정 필수 공사 `P0` 자동 판정 근거 | `~/githubs/freeride/architecture/contents/소방청-2026-화재안전기준집-성능기준-NFPC-및-기술기준-NFTC` |
| 1순위 | **국가건설기준 KCS 41 (방수·도장·타일·수장·천장·창호·해체)** | 경계 B · 공종 시방 | 객실·욕실 리모델링 7대 핵심 공종(`41-40/47/48/51/52/55/85`) 시공 규격 근거 | `~/githubs/freeride/architecture/contents/국가건설기준-KCS-41-51-00-수장공사` |
| 2순위 | **계약 · 클레임 · 리스크 관리** · **품질 · 안전 · 환경 관리** | 경계 B · 승인 게이트 | 설계 변경·물가 변동 클레임 예방 및 리모델링 안전관리비 계상 근거 | `~/githubs/freeride/architecture/contents/계약-클레임-리스크-관리` |

## 3. 대한민국 관계 법령 (`law/`)

| 우선순위 | 법령명 | 활용 영역 | `basisbook` 적용 포인트 | 보유 경로 |
| :---: | :--- | :--- | :--- | :--- |
| 1순위 | **건축법 · 건설산업기본법 · 건축물관리법** | 리모델링 법규 | 대수선·용도변경·실내건축 공사 범위 및 안전 점검 기준 | `~/githubs/freeride/law/contents/건축법` |
| 1순위 | **소방기본법 · 방염성능기준 · 공중위생관리법 · 전기안전관리법** | `P0` 안전 필수 | 객실 커튼·카펫 방염, 위생 점검, 전기 안전 필수 시정 항목 근거 | `~/githubs/freeride/law/contents/방염성능기준` |
| 1순위 | **부가가치세법 · 산업안전보건법 · 폐기물관리법** | 원가·세금·폐기물 | 부가가치세 포함/별도 정규화, 산업안전보건관리비, 철거 폐기물 처리 의무 | `~/githubs/freeride/law/contents/부가가치세법` |
| 1순위 | **근로기준법 · 최저임금법 · 4대 사회보험법 (건강·연금·장기요양·산재·고용)** | 노무·제비율 | 2026 조달청 제비율 사회보험료율 및 외주 인력 법정 기준 근거 | `~/githubs/freeride/law/contents/국민건강보험법` |

## 4. 파이썬 · 인공지능 에이전트 · 정보검색 · 최적화 알고리즘 (`handcrafted-python/`)

| 우선순위 | 도서명 | 활용 영역 | `basisbook` 적용 포인트 | 보유 경로 |
| :---: | :--- | :--- | :--- | :--- |
| 1순위 | **LLM을 활용한 실전 AI 애플리케이션 개발** | 계층 3~4 | 에이전트 오케스트레이션, 프롬프트 구조화, 평가 파이프라인 설계 | `~/githubs/freeride/handcrafted-python/contents/LLM을-활용한-실전-AI-애플리케이션-개발` |
| 1순위 | **CPython 앤 AI 툴콜링 핸드크래프티드** | 계층 5 | 파이썬 도구 호출 계약, 스키마 검증, 실행 격리 원리 | `~/githubs/freeride/handcrafted-python/contents/CPython-앤-AI-툴콜링-핸드크래프티드` |
| 1순위 | **An Introduction to Information Retrieval** | 계층 7 | `PostgreSQL` 전문 검색 + `pgvector` 하이브리드 검색 증강 생성 설계 | `~/githubs/freeride/handcrafted-python/contents/An-Introduction-to-Information-Retrieval` |
| 1순위 | **쓰면서 익히는 알고리즘과 자료구조** | 예산 최적화 | 다중 선택 배낭 동적 계획법(`Multiple-Choice Knapsack`) 정확성 및 복잡도 검증 | `~/githubs/freeride/handcrafted-python/contents/쓰면서-익히는-알고리즘과-자료구조` |
| 1순위 | **Fluent Python (`flunt-python`)** | 파이썬 코어 | `Protocol`, 불변 `dataclass(slots=True)`, `Decimal` 정밀 연산 관용구 | `~/githubs/freeride/handcrafted-python/contents/flunt-python` |
| 2순위 | **추천 시스템 입문** · **A/B 테스트** | 2차 제휴 패키지 | 고객군별 주변 음식점·액티비티 제휴 추천 및 전환율 실험 설계 | `~/githubs/freeride/handcrafted-python/contents/추천-시스템-입문` |

## 5. 데이터베이스 · 분산 아키텍처 · 보안 · 관찰 가능성 (`databases/`, `software-architecture/`, `cloud-devops/`)

| 우선순위 | 도서명 | 활용 영역 | `basisbook` 적용 포인트 | 보유 경로 |
| :---: | :--- | :--- | :--- | :--- |
| 1순위 | **데이터 중심 애플리케이션 설계** | 계층 7·10 | 불변 원장, 멱등성, `Temporal` 내구성 실행, 이벤트 스트림 설계 | `~/githubs/freeride/software-architecture/contents/데이터-중심-어플리케이션-설계` |
| 1순위 | **SQL 안티패턴** · **친절한 SQL 튜닝** | 계층 7 | `Decimal`/`NUMERIC` 금액 저장, 테넌트 인덱스, `pgvector` 조회 최적화 | `~/githubs/freeride/databases/contents/SQL-안티패턴` |
| 1순위 | **Building Secure and Reliable Systems** | 계층 2·8 | 최소 권한, 테넌트 격리, 격리 실행 샌드박스 방어 심층화 | `~/githubs/freeride/cloud-devops/contents/Building-Secuire-And-Reliable-System` |
| 1순위 | **실전 관찰 가능성 엔지니어링** | 계층 11 | `OpenTelemetry` 분산 추적 및 `run_id` 감사 로그 설계 | `~/githubs/freeride/cloud-devops/contents/데브옵스-엔지니어를-위한-실전-관찰-가능성-엔지니어링` |
