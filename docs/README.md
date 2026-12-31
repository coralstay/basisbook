---
title: basisbook 전체 문서 색인
description: 'basisbook 아키텍처 결정 기록·반증 기반 코드베이스 해부·기술 스택 추적 허브·정적 온보딩 사이트 단일 색인'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# basisbook 전체 문서 색인 (`docs/`)

<!-- [왜] basisbook의 설계 결정, 코드 해부 학습 장, 기술 스택 정본, 온보딩 쇼케이스 자산을 단일 진입점에서 탐색한다. -->
<!-- [동작] 각 하위 문서로의 상대 링크 표와 역할 분류를 유지한다. -->
<!-- [확인] make site-check (상대 링크 실존·경로 비유출 검증) 및 make lint. -->
<!-- [한계] 라이브 인프라 운영 리포트와 OpenAPI 스펙은 3단계 서버 구현 이후 추가한다. -->

> 저장소 대문: [`README.md`](../README.md) · 정적 온보딩 허브: [`docs/index.html`](index.html) · 해부 지도: [`docs/anatomy/00_full_dependency_blueprint.md`](anatomy/00_full_dependency_blueprint.md)

## 1. 아키텍처 결정 기록 및 요구사항 명세 (`adr/` · `requirements/`)

| 문서 | 다루는 범위 |
| :--- | :--- |
| [ADR-0001: 12계층 아키텍처·Temporal/LangGraph 경계·수치 비교 3단계 분리](adr/0001-architecture-and-control-layers.md) | `Functional Core, Imperative Shell (함수형 코어, 명령형 셸)`, 12계층 기술 스택, `Temporal`과 `LangGraph` 책임 분리, 결정적 수치 계산 분리, Google AI Ultra 크레딧·모델 계층화 |
| [ADR-0002: 마스터 의사결정 정본(D01~D32 · 1안) 및 v3.0 비순환 아키텍처](adr/0002-master-decisions-and-v3-architecture.md) | 3차례 11개 적대적 반증 감사 결과, `D01`~`D32` 확정표(`D26=C` `freeride` 현 상태 유지), 15개 국가 전문자격사 협업 경계, 개인정보·저작권 위생 및 P0->Tier 0->플러그인 PR 로드맵 |
| [비즈니스 액터별 유즈케이스 Mermaid 다이어그램 (`A01`~`A12` · `UC-01`~`55`)](use-cases/01-actor-use-case-diagrams.md) | 4개 비즈니스 집단 · 12대 액터(`A01`~`A12`) · 55개 비즈니스 유즈케이스 총괄 1장 + 액터별 12장 `Mermaid` 자동 생성 정본 |
| [비즈니스 이용자 유즈케이스 완전 명세서 (`UC-01`~`55`)](use-cases/00-complete-user-use-case-specification.md) | 12대 비즈니스 액터별 55개 유즈케이스의 사전조건·입력·정상흐름·예외차단·15개 전문자격사 매핑·코드/API 추적 정본 |
| [가견적 엔진 유저 스토리(US-01~08) 및 EARS 요구사항 명세서](requirements/preliminary-estimation-srs.md) | 재료비·노무비·경비 가격 결정 기준 5축, 8개 유저 스토리, `FR-001~FR-008`, `NFR-001~NFR-003` 검증 추적 표 |
| [호텔 운영 조달 및 호텔 리모델링 예산 최적화 요구사항 명세서](requirements/hotel-ops-and-remodeling-srs.md) | `USALI 12판` 월간 호텔 운영 가견적, 2026 등급·레지오넬라 감사, `P0`/`P1` 배낭 최적화, 2026 노임·제비율 일위대가 (`FR-101~110`, `NFR-101~102`) |
| [비즈니스 액터·유즈케이스 요약 지도 (`UC-01`~`55`)](use-cases/README.md) | 12대 액터 · 55개 비즈니스 유즈케이스(구현 20건 · 명세 확정 35건)와 실제 파이썬 함수·줄 번호 AST 자동 추적 매핑 |
| [전체 지출 분류 체계(OPEX 4대 영역 · CAPEX 10대 공종) · 크롤링 경계 Mermaid 다이어그램](use-cases/16-full-expenditure-taxonomy-and-crawl-boundary.md) | 일상 운영(호텔·사무/IT·주변 액티비티·금융) vs 실내건축 10대 공종 분리, P0/P1 자동 판정, 외부 크롤러 격리 경계 |
| [통합 레퍼런스 · 도서 · 공표 기준 허브 (`references/`)](../references/README.md) | `~/githubs/freeride` 보유 도서·법령·국가건설기준 선별 목록과 2026 공표 노임·제비율 로컬 스냅샷 |

## 2. 반증 기반 코드베이스 해부·학습 장 (`anatomy/`)

| 문서 | 학습 단계 | 다루는 범위 |
| :--- | :---: | :--- |
| [00. 전체 파일 의존성 역추적 해부도](anatomy/00_full_dependency_blueprint.md) | 지도 | 1차 -> 2차 -> 3차 목표 읽기 순서와 단계별 검증 게이트 |
| [01. 순수 도메인 모델·수치 비교 정책·14개 포트 계약](anatomy/01_core_numeric_policies_and_ports.md) | 1차 목표 | 외부 의존성 `0`개 코어, 통화·단위·기간·회계기준 비교 차단, 주장-근거 검증, 1줄 파괴 반증 실험 |
| [02. 7종 파일 파싱·MinIO 원본 저장·PostgreSQL 수치 원장·Docker 샌드박스](anatomy/02_ingestion_ledger_and_sandbox.md) | 2차 목표 | PDF 전면 제외 및 `CSV`/`TSV`·`JSON`/`JSONL`/`YAML`·`Markdown`/`TXT` 파싱, `SHA-256` 원본 아카이빙, `Decimal`·`pint` 격리 계산 |
| [03. LangGraph·Temporal 제어 평면·Redis Streams·5개 채널·회귀 평가](anatomy/03_orchestration_temporal_channels_and_eval.md) | 3차 목표 | 결정론적 워크플로우와 체크포인트 재개, 실시간 이벤트 중계, `OpenTelemetry`/`Langfuse`/`DeepEval` 검증 경계 |

## 3. 기술 스택 정본 (`tech-stack/`)

| 문서 | 다루는 범위 |
| :--- | :--- |
| [기술 스택 · 공식 문서 · 오픈소스 추적 허브](tech-stack/README.md) | `docs/tech-stack/catalog.json` 단일 정본에서 자동 생성된 영역별 기술 스택과 실제 코드 사용처 역추적 |

## 4. 배포 · SRE · SLA/SLO · 보안 · 장애 대응 운영 정본

| 문서 | 다루는 범위 |
| :--- | :--- |
| [서버리스 배포 전략 및 이중 태그 롤백 명세](DEPLOYMENT_STRATEGY.md) | Cloud Run v2 카나리·블루-그린, `app-prod-*`/`infra-prod-*` 이중 태그 롤백, WIF 3계정 최소 권한 |
| [SRE 운영 기준 명세서](SRE_OPERATIONS_STANDARD.md) | 4대 황금 신호, `99.5%` SLO, 다중 창 소진율 경보, 오류 예산 배포 동결 정책 |
| [SLA/SLO 및 용량 한계 명세서](SLA_SLO_CONTRACT.md) | Tier 0(`$0~$10`) vs Tier 1 계약 경계, 리틀의 법칙 용량 한계, 3등급 속도 제한 |
| [OWASP ASVS 보안 감사 보고서](security/owasp-audit-report.md) | 7종 입력 경계, API 방어선, 정적 웹 보안, 비루트 컨테이너, `Trivy`/`Checkov`/`SPDX` 감사 |
| [운영 액터별 유즈케이스 Mermaid 다이어그램 (`A13`~`A14` · `OPS-01`~`08`)](runbooks/ops-actor-use-case-diagrams.md) | 기준 데이터·외곽 전처리(`A13`)와 플랫폼·SRE·릴리스 운영(`A14`)의 8개 운영 유즈케이스 `Mermaid` 다이어그램(비즈니스 영역과 물리 분리) |
| [운영 장애 대응 런북](runbooks/incident-response.md) | `SEV-1`~`SEV-3` 대응, 결정 트리, 5대 장애 시나리오별 즉시 롤백 절차 |
| [CI/CD 및 브랜치 보호 운영 가이드](runbooks/cicd-and-code-review.md) | 확장형 트렁크 기반 개발, 무우회 브랜치 보호, 9종 GitHub Actions 워크플로 매핑 |
