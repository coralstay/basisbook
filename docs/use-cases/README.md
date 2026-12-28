---
title: 호텔 운영 · 호텔 리모델링 전체 유즈케이스 지도
description: '호텔 내부 조달·인력·경비, USALI 12판 월간 운영 가견적, P0/P1 예산 배낭 최적화, 호텔 리모델링, 등급·안전 감사, PDF 제외 7종 입력 파싱 15개 유즈케이스와 실제 코드 로직 흐름 안내'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2026-12-28'
---

# 전체 지출 분류 · 호텔 운영 · 실내건축 유즈케이스 지도 (`UC-01` ~ `UC-17`)

<!-- [왜] 호텔 운영과 리모델링에서 벌어지는 모든 구매·적산·예산·예외 상황을 쉬운 한국어로 정리하고 각 상황이 실제 코드 어느 함수에서 돌아가는지 1:1로 연결한다. -->
<!-- [동작] docs/use-cases/catalog.json을 단일 정본으로 삼아 4개 영역 15개 유즈케이스의 행위자, 상황, 핵심 함수, 검증 명령을 안내한다. -->
<!-- [확인] make site-check (모든 code_path 및 symbol_name의 파이썬 AST 실존 및 줄 번호 동기화 자동 검증). -->
<!-- [한계] UC-12(고객군별 주변 음식점·액티비티 제휴 패키지)는 2차 구현 예정 경계로 표시되어 있다. -->

> 정본 데이터: [`catalog.json`](catalog.json) · 전체 지출 36종 분류 & 크롤링 경계 Mermaid 다이어그램: [`16-full-expenditure-taxonomy-and-crawl-boundary.md`](16-full-expenditure-taxonomy-and-crawl-boundary.md) · 대화형 로직 흐름 탐색기: [`docs/index.html#use-cases`](../index.html)

| ID | 영역 | 누가 | 어떤 상황인가 (요약) | 상태 | 핵심 구현 파일 |
| :---: | :--- | :--- | :--- | :---: | :--- |
| `UC-01` | 호텔 조달 | 구매 담당자 | 박스·부가세 포함·USD 견적을 원화 낱개 부가세 별도로 통일 | 구현 완료 | [`engine.py`](../../src/basisbook/domain/estimation/engine.py) |
| `UC-02` | 호텔 조달 | 구매 팀장 | 최저가·절사평균·최근 실거래가·표준단가표 4종 기준 비교 | 구현 완료 | [`engine.py`](../../src/basisbook/domain/estimation/engine.py) |
| `UC-03` | 호텔 조달 | 객실·자재팀 | 자재 손실률 + 최소 발주 수량 올림 + 3구간(하한/기준/상한) | 구현 완료 | [`engine.py`](../../src/basisbook/domain/estimation/engine.py) |
| `UC-04` | 호텔 조달 | 객실·인사팀 | 성수기 하우스키핑 외주 인력·경비 가견적 및 출처 부록 출력 | 구현 완료 | [`formatter.py`](../../src/basisbook/domain/estimation/formatter.py) |
| `UC-05` | 예산 최적화 | 총지배인 | 증빙 없는 `P0` 요청을 자동 `P1` 강등해 남발 차단 | 구현 완료 | [`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) |
| `UC-06` | 예산 최적화 | 객실·구매팀 | 타월 500장 요청을 최소 200장(`P0`) + 여유 300장(`P1`) 분리 | 구현 완료 | [`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) |
| `UC-07` | 예산 최적화 | 시설팀·총지배인 | 필수 `P0` 합계가 예산을 넘는 적자 비상 상황 경보 및 `P1` 중단 | 구현 완료 | [`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) |
| `UC-08` | 예산 최적화 | 총지배인 | 잔여 예산에서 대체 옵션(표준 대 프리미엄) 다중 선택 배낭 최적화 | 구현 완료 | [`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) |
| `UC-09` | 호텔 리모델링 | 시설·리모델링 | 2026 공표 노임 + 영업중 할증으로 `m2`당 실내건축 일위대가 산출 | 구현 완료 | [`composite_unit_price.py`](../../src/basisbook/domain/remodeling/composite_unit_price.py) |
| `UC-10` | 호텔 리모델링 | 호텔 대표 | 조달청 2026 제비율 + 휴업 객실 매출 손실 반영 통합 예산 비교 | 구현 완료 | [`composite_unit_price.py`](../../src/basisbook/domain/remodeling/composite_unit_price.py) |
| `UC-11` | 예외 방어 | 감사·가드레일 | 환각 수치·만료 견적·상충 문서·예산 폭주·타 테넌트 승인 차단 | 구현 완료 | [`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py) |
| `UC-12` | 제휴 확장 | 제휴·컨시어지 | 고객군별 주변 음식점·액티비티 제휴 패키지 원가·마진 가견적 | 2차 예정 | [`budget_optimizer/models.py`](../../src/basisbook/domain/budget_optimizer/models.py) |
| `UC-13` | 호텔 운영 표준 | 총지배인·재무 | 성급·객실 수·점유율 기반 `USALI 12판` 월간 운영 가견적(2026 노무/4대보험·린넨 `PAR`) | 구현 완료 | [`hotel_operations/engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) |
| `UC-14` | 등급·안전 감사 | 총지배인·시설 | 2026 관광호텔업 등급보류·질병관리청 레지오넬라·공정위 내용연수 감사 및 배낭 최적화 연계 | 구현 완료 | [`hotel_operations/engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) |
| `UC-15` | 입력 형식 통제 | 견적·게이트 | `PDF`·`XML`·`HTML` 차단 및 `CSV`/`TSV`·반정형 3종(`JSON`/`JSONL`/`YAML`)·비정형 2종(`MD`/`TXT`) 결정론적 파싱 | 구현 완료 | [`input_format_policy.py`](../../src/basisbook/domain/policies/input_format_policy.py) |
| `UC-16` | 전사 지출 분류 | 전사·재무·시설 | 일상 운영 4대 영역(호텔·사무/IT·주변 액티비티·금융상품 OPEX) vs 실내건축 10대 공종(CAPEX) 자동 분리 및 P0/P1 증빙 판정 | 구현 완료 | [`expenditure_taxonomy/classifier.py`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py) |
| `UC-17` | 크롤링 경계 | 컨시어지·수집 | 비정형 웹 가격 출처(주변 상점·액티비티 URL) 탐지 및 격리 외부 크롤러 경계(`JSONL`/`Markdown` 계약) 라우팅 | 구현 완료 | [`16-full-expenditure-taxonomy-and-crawl-boundary.md`](16-full-expenditure-taxonomy-and-crawl-boundary.md) |
