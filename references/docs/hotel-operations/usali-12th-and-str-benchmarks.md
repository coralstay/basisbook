---
title: USALI 12판 · STR 경영지표 및 호텔 운영 벤치마크 기준 요약
description: '보유 도서(USALI·STR 레퍼런스)와 시중 호텔 운영 벤치마크에서 발췌한 계정 분류, 부문 이익률, F&B 원가율, POMEC·유틸리티·FF&E 적립률 정본 스냅샷'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# USALI 12판 · STR 경영지표 및 호텔 운영 벤치마크 기준

<!-- [왜] 호텔 월간 운영 가견적 엔진이 임의의 추정치가 아니라 글로벌 호텔 책임회계 표준(USALI 12th Revised Edition)과 STR 핵심 성과지표 산식에 따라 계정·비율·이탈 경보를 계산하도록 출처 스냅샷을 고정한다. -->
<!-- [동작] USALI 12th Revised Edition 계정 분류 체계와 STR 핵심 성과지표 산식·업계 정상 범위를 basisbook 내부 매핑용 자체 작성 사실 요약표로 수록한다. -->
<!-- [확인] references/sync_references.py --check 및 src/basisbook/domain/hotel_operations/standards_2026.py 단위 테스트 대조. -->
<!-- [한계] 업계 벤치마크 비율은 호텔 입지·건물 연식·위탁계약 조건에 따라 달라지므로, 실제 계약 단가가 입력되면 계약 단가를 우선 적용하고 벤치마크는 편차 경보 기준으로만 사용한다. -->

## 1. 원본 출처 및 저작권 경계

- **저작권 등급**: `Original-Factual-Summary` (`basisbook` 내부 매핑·산식 검증을 위해 자체 작성한 사실 요약본; `USALI`·`STR` 원문 표준 및 상업 도서를 복제·배포하지 않으며 `HFTP`/`AHLA`/`CoStar(STR)`와 무관하다 — 루트 `NOTICE` 제3항 참조)
- **참조 표준명**: American Hotel and Lodging Association / Hospitality Financial and Technology Professionals, *Uniform System of Accounts for the Lodging Industry (USALI) 12th Revised Edition* (2026년 1월 1일 시행), 공식 포털 `https://www.hftp.org/`

## 2. USALI 12판 계정 체계 (`basisbook` 매핑 기준)

| 스케줄 | 계정명 | 포함 주요 비용 항목 |
| :---: | :--- | :--- |
| `Schedule 1` | 객실부문 (`Rooms`) | 프런트·하우스키핑 인건비, 객실 어메니티, 린넨 세탁·교체, 예약·유통 수수료 |
| `Schedule 2` | 식음료부문 (`Food and Beverage`) | 조식·레스토랑·연회 식자재·주류 매출원가, 주방·홀 인건비, 기물·소모품 |
| `Schedule 3` | 기타 영업부문 (`Other Operated`) | 스파, 피트니스, 수영장, 주차·발렛, 고객 세탁 |
| `Schedule 5` | 일반관리비 (`Administrative and General`) | 총지배인실, 재무·회계, 인사, 보안, 카드수수료, 법무·감사 |
| `Schedule 6` | 정보통신시스템비 (`Information and Telecommunications Systems`) | 자산관리시스템(`PMS`), 판매시점관리(`POS`), 와이파이, 객실 엔터테인먼트(12판 이관) |
| `Schedule 7` | 판촉·마케팅비 (`Sales and Marketing`) | 세일즈 인건비, 디지털 광고, 로열티 프로그램 분담금 |
| `Schedule 8` | 시설유지관리비 (`Property Operation and Maintenance`) | 시설팀 인건비, 예방정비(`PM`), 건축·설비 수선, 법정 안전점검 용역 |
| `Schedule 9` | 에너지·수자원·폐기물 (`Energy, Water, and Waste`) | 전기, 가스·연료, 지역냉난방, 상하수도, 폐기물 처리(12판 통합) |
| 자본적 적립 | 가구·집기·설비 대체적립금 (`FF&E Reserve`) | 총매출의 `3% ~ 5%` (표준 기준 `4%`) 에스크로 적립 |

## 3. 핵심 성과지표(STR KPI) 및 운영 벤치마크 범위

| 지표 / 항목 | 산식 또는 기준선 | 업계 정상 범위 | 이탈 시 `basisbook` 경고 |
| :--- | :--- | :---: | :--- |
| 판매가능객실당 객실매출 (`RevPAR`) | `객실매출 / 판매가능객실·박 = 점유율 × ADR` | 성급·시장별 비교 | 기준 단가 산출 참조 |
| 판매객실당 직접원가 (`CPOR`) | `객실부문 직접비용 / 판매객실·박` | 어메니티 기준 `1~3성 1,000~3,000원`, `5성 5,000~15,000원` | 성급 벤치마크 대비 과다/과소 경고 |
| 객실부문 이익률 (`Rooms Profit %`) | `(객실매출 - 객실직접비) / 객실매출 × 100` | 풀서비스 `70~78%`, 셀렉트 `78~85%` | 하한 미만 시 인건비·소모품 점검 경고 |
| 식음료 식재료 원가율 (`Food Cost %`) | `순식자재원가 / 식음매출 × 100` | 일반 `26~34%` (조식 뷔페 `25~35%`) | `35%` 초과 시 식자재 원가 경보 |
| 식음료 프라임 코스트 (`Prime Cost %`) | `(식자재원가 + F&B 인건비) / F&B 매출 × 100` | `65~75%` 이내 | `75%` 초과 시 식음 손익 위험 경보 |
| 시설·에너지 합계 (`POMEC %`) | `(POM + EWW) / 총영업매출 × 100` | `8~12%` (유틸리티 단독 `5~8%`) | `12%` 초과 시 설비·에너지 비효율 경보 |
| 예방정비율 (`PM %`) | `계획 예방정비 작업지시 / 전체 작업지시 × 100` | `75~80%` 이상 | 사후 수리 편중 경고 |
| 수자원 원단위 | `총급수량(L) / 판매객실·박` | 4~5성 `350~600 L/객실·박` | 누수·설비 점검 경고 |
| `FF&E` 대체적립금 | `총영업매출 × 4.0%` (`3~5%` 범위) | `3~5%` | `3%` 미만 적립 시 노후화 위험 경고 |
