---
title: basisbook 전 이용자 유즈케이스 지도 (UC-01 ~ UC-28)
description: '8대 이용자 페르소나, 6개 업무 영역, 28개 전체 유즈케이스(구현·검증 완료 16건 및 명세 확정 12건)와 실제 파이썬 코드·온보딩 허브 1:1 매핑 지도'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2026-12-28'
---

# `basisbook` 전 이용자 유즈케이스 지도 (`UC-01` ~ `UC-28`)

<!-- [왜] 호텔·부동산·전사 운영에서 basisbook 서비스를 사용하는 8개 페르소나의 28개 유즈케이스 전체를 한눈에 파악하고 실제 코드와 향후 구현 경계를 1:1로 추적한다. -->
<!-- [동작] docs/use-cases/catalog.json(28건)과 00-complete-user-use-case-specification.md를 정본으로 삼아 행위자, 상황, 구현 상태, 핵심 구현·확장 경계 파일을 안내한다. -->
<!-- [확인] make site-check (모든 code_path 및 symbol_name의 파이썬 AST 실존 및 줄 번호 동기화 자동 검증). -->
<!-- [한계] UC-12 및 UC-18~UC-28은 명세 확정·후속 구현 예정 상태이며, 코드 구현 완료 전까지 검증 완료로 표기하지 않는다. -->

> 상세 완전 명세서: [`00-complete-user-use-case-specification.md`](00-complete-user-use-case-specification.md) · 정본 데이터: [`catalog.json`](catalog.json) · 36종 분류 & 크롤링 경계: [`16-full-expenditure-taxonomy-and-crawl-boundary.md`](16-full-expenditure-taxonomy-and-crawl-boundary.md) · 확정 의사결정: [`ADR-0002`](../adr/0002-master-decisions-and-v3-architecture.md) · 대화형 탐색기: [`docs/index.html#use-cases`](../index.html)

| ID | 영역 | 누가 | 어떤 상황인가 (요약) | 상태 | 핵심 구현 · 확장 경계 파일 |
| :---: | :--- | :--- | :--- | :---: | :--- |
| `UC-01` | 호텔 조달 | 구매 담당자 | 박스·부가세 포함·USD 견적을 원화 낱개 부가세 별도로 통일 | 구현 완료 | [`engine.py`](../../src/basisbook/domain/estimation/engine.py) |
| `UC-02` | 호텔 조달 | 구매 팀장 | 최저가·절사평균·최근 실거래가·표준단가표 4종 기준 비교 | 구현 완료 | [`engine.py`](../../src/basisbook/domain/estimation/engine.py) |
| `UC-03` | 호텔 조달 | 객실·자재팀 | 자재 손실률 + 최소 발주 수량 올림 + 3구간(하한/기준/상한) | 구현 완료 | [`engine.py`](../../src/basisbook/domain/estimation/engine.py) |
| `UC-04` | 호텔 조달 | 객실·인사팀 | 성수기 하우스키핑 외주 인력·경비 가견적 및 출처 부록 출력 | 구현 완료 | [`formatter.py`](../../src/basisbook/domain/estimation/formatter.py) |
| `UC-05` | 예산 최적화 | 총지배인 | 증빙 없는 `P0` 요청을 자동 `P1` 강등해 남발 차단 | 구현 완료 | [`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) |
| `UC-06` | 예산 최적화 | 객실·구매팀 | 타월 500장 요청을 최소 200장(`P0`) + 여유 300장(`P1`) 분리 | 구현 완료 | [`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) |
| `UC-07` | 예산 최적화 | 시설팀·총지배인 | 필수 `P0` 합계가 예산을 넘는 적자 비상 경보 및 `P1` 중단 | 구현 완료 | [`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) |
| `UC-08` | 예산 최적화 | 총지배인 | 잔여 예산에서 대체 옵션(표준 대 프리미엄) 다중 선택 배낭 최적화 | 구현 완료 | [`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) |
| `UC-09` | 실내건축·인허가 | 시설·리모델링 | 2026 공표 노임 + 영업중 할증으로 `m2`당 실내건축 일위대가 산출 | 구현 완료 | [`composite_unit_price.py`](../../src/basisbook/domain/remodeling/composite_unit_price.py) |
| `UC-10` | 실내건축·인허가 | 호텔 대표 | 조달청 2026 제비율 + 휴업 객실 기회비용 반영 통합 예산 비교 | 구현 완료 | [`composite_unit_price.py`](../../src/basisbook/domain/remodeling/composite_unit_price.py) |
| `UC-11` | 보안·자격사 | 감사·가드레일 | 환각 수치·만료 견적·상충 문서·예산 폭주·타 테넌트 승인 차단 | 구현 완료 | [`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py) |
| `UC-12` | 보안·자격사 | 제휴·컨시어지 | 고객군별 주변 음식점·액티비티 제휴 패키지 원가·마진 가견적 | 명세 확정 (2차) | [`budget_optimizer/models.py`](../../src/basisbook/domain/budget_optimizer/models.py) |
| `UC-13` | 호텔 조달 | 총지배인·재무 | 성급·객실 수·점유율 기반 `USALI 12판` 월간 운영 가견적 | 구현 완료 | [`hotel_operations/engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) |
| `UC-14` | 보안·자격사 | 총지배인·시설 | 2026 관광호텔업 등급보류·레지오넬라·공정위 내용연수 감사 | 구현 완료 | [`hotel_operations/engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) |
| `UC-15` | 보안·자격사 | 견적·게이트 | `PDF`·`XML`·`HTML` 차단 및 허용 7종 파일 결정론적 파싱 | 구현 완료 | [`input_format_policy.py`](../../src/basisbook/domain/policies/input_format_policy.py) |
| `UC-16` | 예산 최적화 | 전사·재무·시설 | 전사 36종 지출(운영 `OPEX` 26종 대 실내건축 `CAPEX` 10공종) 자동 분리 | 구현 완료 | [`expenditure_taxonomy/classifier.py`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py) |
| `UC-17` | 보안·자격사 | 컨시어지·수집 | 비정형 웹 가격 출처(URL) 탐지 및 격리 외부 크롤러 경계 라우팅 | 구현 완료 | [`expenditure_taxonomy/classifier.py`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py) |
| `UC-18` | 시설·노무 | 시설·안전관리자 | 연면적·층수·설비 기반 6대+ 법정 안전점검 의무 및 `P0` 바닥원가 | 명세 확정 (2차) | [`hotel_operations/engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) |
| `UC-19` | 시설·노무 | 시설·자산운용 | `ISO 55001/15686-5` 설비 대장 및 15~30년 `LCC`(`NPV`/`EUAC`) 비교 | 명세 확정 (2차) | [`hotel_operations/engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) |
| `UC-20` | 실내건축·인허가 | 신축·리모 PM | 신축 10/리모델링 5분기 인허가 절차 및 3단 총사업비(공사+부담금+이자) | 명세 확정 (2차) | [`composite_unit_price.py`](../../src/basisbook/domain/remodeling/composite_unit_price.py) |
| `UC-21` | 실내건축·인허가 | 개발 PM·소유주 | 5대권역 지자체 연도 고시 조례·위반건축·생활숙박·기금융자·상가 실사 | 명세 확정 (2차) | [`korea_public_rates.py`](../../src/basisbook/domain/remodeling/korea_public_rates.py) |
| `UC-22` | 평가·세무·회계 | 소유주·투자심의 | 다중 가치평가 9종(`DCF`·러시모어·최유효이용)·3모드·리파이낸싱 제약 | 명세 확정 (3차) | [`estimation/engine.py`](../../src/basisbook/domain/estimation/engine.py) |
| `UC-23` | 시설·노무 | 인사·노무팀 | 2026~33 연금 인상·상한·통상임금·8단계 규모 임계치·장애인부담금 | 명세 확정 (2차) | [`hotel_operations/engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) |
| `UC-24` | 시설·노무 | 인사·현장관리자 | 4조3교대(`4.75명`)·E-9 외국인·건설일용(`2.97%`/`8,700원`)·불법파견 점검 | 명세 확정 (2차) | [`hotel_operations/engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) |
| `UC-25` | 평가·세무·회계 | 재무·세무팀 | 2026 한국 5대 세목(법인세·대도시 6분기 취득세·보유세·부가세·특례) | 명세 확정 (3차) | [`control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) |
| `UC-26` | 평가·세무·회계 | 재무·결산팀 | `K-IFRS` 8개 기준서 이중 원장·이연법인세·`1118` `MPM`·순환참조 차단 | 명세 확정 (3차) | [`comparison_policy.py`](../../src/basisbook/domain/policies/comparison_policy.py) |
| `UC-27` | 보안·자격사 | 보안·개인정보 | `개인정보 보호법`·`신용정보법` 입구 `HTTP 422` 차단 및 국외이전 게이트 | 명세 확정 (P0) | [`api/security.py`](../../src/basisbook/api/security.py) |
| `UC-28` | 보안·자격사 | 감사·15개 자격사 | `ComplianceGuardedArtifact` 비우회 면책·금지명칭 차단·15업역 핸드오프 | 명세 확정 (P0) | [`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py) |
