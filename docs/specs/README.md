---
title: basisbook 코드 연동 명세 · 정형 검증 허브
description: 'settlebook/docs/specs/ 구조를 따라 코드·테스트·정형명세 변경 시 같은 Pull Request에서 함께 갱신하는 구현 명세·수직 슬라이스·정형 증명 단일 색인'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 코드 연동 명세 · 정형 검증 허브 (`docs/specs/`)

<!-- [왜] settlebook의 운영 단계 문서 분리 규약을 따라, 코드·테스트·정형명세와 1:1로 맞물려 함께 갱신해야 하는 핵심 명세와 액터·관점·수직 슬라이스 허브를 한곳에 모은다. -->
<!-- [동작] 배포 전략, EARS 요구사항 4종, 정형명세(Alloy·TLA+·Z3), 수직 슬라이스 온보딩 허브(slices/README.md)로 바로 진입하는 표를 제공한다. -->
<!-- [확인] make verify-gates-and-tests, scripts/verify_formal_specs.py, scripts/sync_use_cases.py --check. -->
<!-- [한계] 개별 아키텍처 의사결정 이력은 docs/adr/에, 코드 해부 교안은 docs/anatomy/에, 장애 런북은 docs/runbooks/에 유지한다. -->

> 상위 문서 색인: [`docs/README.md`](../README.md) · 정형명세 허브: [`formal/README.md`](../../formal/README.md) · 아키텍처 결정 기록: [`docs/adr/0002-master-decisions-and-v3-architecture.md`](../adr/0002-master-decisions-and-v3-architecture.md)

## 1. 코드 연동 명세 · 정형 검증 정본 목록

| 문서 | 관련 결정 기록 | 다루는 범위 | 기계적 검증 게이트 |
| :--- | :--- | :--- | :--- |
| [액터 · 관점 · 수직 슬라이스 온보딩 허브 (`slices/README.md`)](slices/README.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | 15대 비즈니스 액터 + 2대 운영 액터, 5대 독자 5분 진입 경로, 4대 관점 11개 수직 슬라이스(`/shop`·`/ops`·`/partner`·`/audit` 포함) 및 정형 불변식 역추적 | `scripts/sync_use_cases.py --check` (`100%` 도메인 22/22 · 라우트 43/43 역방향 커버리지, `PLANNED 0`) |
| [운영 분석·노무/시설/인허가·자금/가치평가/세무/K-IFRS/실사/감사원장 EARS 요구사항 명세서](../requirements/operations-and-enterprise-srs.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | 운영 데이터 팩 게이트(`OPS-01`~`02`), 1~3단계 13개 도메인 패키지, 비식별 해시 원장(`UC-54`), `FR-301`~`312` · `NFR-301`~`302` | `req-lint --strict`, `test_stage1_ops_and_analytics.py`, `test_stage2_field_domains.py`, `test_stage3_finance_and_audit.py` |
| [전 품목 커머스·반려동물·웰니스·연계 장소·웹 워크스페이스 EARS 요구사항 명세서](../requirements/commerce-and-venue-srs.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | 판매 상품 10군(`CM-01`~`10`, 반려동물·웰니스 포함) · 연계 장소 8군(`VN-01`~`08`) × 4대 직교 속성 · `K-IFRS 1115` · 법규 차단 · 역할 분리 웹 UI (`FR-201`~`212`) | `req-lint --strict`, `test_commerce_and_venue_engine.py` (`4,096`조합), `test_api_security.py` |
| [가견적 엔진 EARS 요구사항 명세서](../requirements/preliminary-estimation-srs.md) | [ADR-0001](../adr/0001-architecture-and-control-layers.md) | 7종 파일 파싱(PDF 제외), 가격 정규화·4종 단가 전략·근거 좌표 (`FR-001`~`008`) | `req-lint --strict`, `test_estimation_engine.py` |
| [호텔 운영·리모델링 예산 최적화 EARS 요구사항 명세서](../requirements/hotel-ops-and-remodeling-srs.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | `USALI 12판`, 2026 최저임금·4대보험·등급/레지오넬라, `P0/P1` 배낭 최적화, 2026 노임·제비율 (`FR-101`~`110`) | `req-lint --strict`, `test_hotel_operations_engine.py`, `test_hotel_budget_and_remodeling.py` |
| [정형명세 허브 — Alloy 6 · TLA+ TLC · Z3 (`formal/`)](../../formal/README.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | 관계·규제 조합 불변식 9건 + 증인 1건(`Alloy 6`), 승인·정산·우천 대체 상태 머신 6건(`TLA+ TLC`), 회계·세무·리파이낸싱 보존식 6건(`Z3`) | `scripts/verify_formal_specs.py --write-evidence` |
| [서버리스 배포 전략 · 이중 서명 Git 태그 롤백](../DEPLOYMENT_STRATEGY.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | Cloud Run v2 카나리·블루-그린, `app-prod-*` / `infra-prod-*` 이중 태그 롤백, WIF 3계정 최소 권한 | `test_ops_and_rollback.py`, `check_cost_guardrails.py` |
