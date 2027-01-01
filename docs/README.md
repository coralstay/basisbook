---
title: basisbook 전체 문서 색인
description: 'settlebook 4분할 문서 체계를 계승한 basisbook 코드 연동 명세·수직 슬라이스·정형검증(Alloy/TLA+/Z3)·ADR·해부·기계실측·운영표준·외부원문 단일 색인'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# basisbook 전체 문서 색인 (`docs/`)

<!-- [왜] settlebook의 운영 단계 문서 4분할 규약을 따라 ① 코드·테스트와 동반 갱신되는 명세·정형검증·ADR·해부·런북·기술스택, ② 기계 실측·원시 증거, ③ 프로젝트 계약·운영 표준, ④ 외부 1차 원문(references/)을 명확히 분리한다. -->
<!-- [동작] 4개 영역별 상대 링크 표와 역할 분류를 단일 진입점으로 유지한다. -->
<!-- [확인] make check-onboarding-site (상대 링크 실존·경로 비유출 검증), make lint-headers-code-srs, scripts/verify_formal_specs.py. -->
<!-- [한계] 실제 클라우드 배포 운영 리포트는 최종 배포 단계 이후 추가한다. -->

> 저장소 대문: [`README.md`](../README.md) · 수직 슬라이스 5분 진입 허브: [`docs/specs/slices/README.md`](specs/slices/README.md) · 정형명세 허브: [`formal/README.md`](../formal/README.md) · 정적 온보딩 웹 허브: [`docs/index.html`](index.html)

---

## 1. 코드 변경 시 동반 갱신 문서 (Living · Code-Coupled Docs)

### 1-1. 구현 명세 · 수직 슬라이스 · 정형 검증 (`specs/` · `requirements/` · `use-cases/` · `formal/`)

| 문서 | 다루는 범위 |
| :--- | :--- |
| [코드 연동 명세 · 정형 검증 허브 (`specs/README.md`)](specs/README.md) | EARS 요구사항 4종, 수직 슬라이스 허브, Alloy·TLA+·Z3 정형검증, 배포 전략 통합 진입점 |
| [액터 · 관점 · 수직 슬라이스 온보딩 허브 (`specs/slices/README.md`)](specs/slices/README.md) | 17대 액터(비즈니스 15 · 운영 2), 5대 독자 5분 진입 경로, 4대 관점 11개 수직 슬라이스(`/shop`·`/ops`·`/partner`·`/audit` 포함), 22개 도메인·43개 라우트 역방향 커버리지 100% 지도 |
| [정형명세 허브 — Alloy 6 · TLA+ TLC · Z3 (`formal/README.md`)](../formal/README.md) | 상품 10군(반려동물·웰니스 포함) × 장소 8군 × 4속성 관계 불변식 9건(`Alloy`), 승인·정산·우천 대체 상태 머신(`TLA+`), 회계·리파이낸싱·세무·기금 보존식 6건(`Z3`) |
| [운영 분석·노무/시설/인허가·자금/가치평가/세무/K-IFRS/실사/감사원장 EARS 요구사항 명세서](requirements/operations-and-enterprise-srs.md) | 운영 게이트(`OPS-01`~`02`), 1~3단계 13개 도메인 패키지, 비식별 해시 원장(`UC-54`), `FR-301`~`312` · `NFR-301`~`302` |
| [전 품목 커머스·반려동물·웰니스·연계 장소·역할 웹 UI EARS 요구사항 명세서](requirements/commerce-and-venue-srs.md) | `CM-01`~`10`, `VN-01`~`08` × 4속성, `K-IFRS 1115`, 주류·동물용 의약품·웰니스 질병치료·우천 대체 Fail-Closed 규칙, 역할 분리 워크스페이스 (`FR-201`~`212`, `NFR-201`~`202`) |
| [가견적 엔진 유저 스토리(US-01~08) 및 EARS 요구사항 명세서](requirements/preliminary-estimation-srs.md) | 재료비·노무비·경비 가격 결정 기준 5축, 8개 유저 스토리, `FR-001`~`008`, `NFR-001`~`003` |
| [호텔 운영 조달 및 호텔 리모델링 예산 최적화 EARS 요구사항 명세서](requirements/hotel-ops-and-remodeling-srs.md) | `USALI 12판`, 2026 등급·레지오넬라 감사, `P0`/`P1` 배낭 최적화, 2026 노임·제비율 (`FR-101`~`110`, `NFR-101`~`102`) |
| [비즈니스 액터별 유즈케이스 Mermaid 다이어그램 (`A01`~`A12`, `A15`~`A17` · `UC-01`~`69`)](use-cases/01-actor-use-case-diagrams.md) | 5개 비즈니스 집단 · 15대 액터 · 69개 비즈니스 유즈케이스 총괄 1장 + 액터별 15장 `Mermaid` 자동 생성 정본 |
| [비즈니스 이용자 유즈케이스 완전 명세서 (`UC-01`~`69`)](use-cases/00-complete-user-use-case-specification.md) | 15대 비즈니스 액터별 69개 유즈케이스의 사전조건·입력·정상흐름·예외차단·15개 전문자격사 매핑·코드/API 추적 정본 |
| [비즈니스 액터·유즈케이스 요약 지도 (`UC-01`~`69`)](use-cases/README.md) | 15대 액터 · 69개 비즈니스 유즈케이스와 실제 파이썬 함수·줄 번호 AST 자동 추적 매핑 |
| [전체 지출 분류 체계(OPEX 4대 영역 · CAPEX 10대 공종) · 크롤링 경계 다이어그램](use-cases/16-full-expenditure-taxonomy-and-crawl-boundary.md) | 일상 운영 vs 실내건축 10대 공종 분리, P0/P1 자동 판정, 외부 크롤러 격리 경계 |

### 1-2. 아키텍처 결정 기록 (`adr/`)

| 문서 | 다루는 범위 |
| :--- | :--- |
| [ADR-0001: 12계층 아키텍처·Temporal/LangGraph 경계·수치 비교 3단계 분리](adr/0001-architecture-and-control-layers.md) | 함수형 코어·명령형 셸, 12계층 기술 스택, 결정적 수치 계산 분리 (`ADR-0002`로 일부 대체) |
| [ADR-0002: 마스터 의사결정 정본(D01~D32 · O1~O4) 및 v3.0 비순환 아키텍처](adr/0002-master-decisions-and-v3-architecture.md) | 11개 적대적 반증 감사 결과, `D01`~`D32`·`O1`~`O4` 확정표, 15개 국가 전문자격사 경계, 개인정보·저작권 4등급 위생 |

### 1-3. 해부 교안 · 기술 스택 · 운영 런북 · 보안 감사

| 문서 | 다루는 범위 |
| :--- | :--- |
| [반증 기반 코드베이스 해부·학습 장 (`anatomy/00_full_dependency_blueprint.md`)](anatomy/00_full_dependency_blueprint.md) | 1차(순수 코어·14포트) -> 2차(7종 파서·저장) -> 3차(제어 평면·평가) 의존성 역추적 해부 지도 |
| [기술 스택 · 공식 문서 · 오픈소스 추적 허브 (`tech-stack/README.md`)](tech-stack/README.md) | Python 3.14(`3.14.11`) 포함 18종 기술 스택 정본([`catalog.json`](tech-stack/catalog.json))과 코드 1:1 역추적 |
| [운영 액터별 유즈케이스 Mermaid 다이어그램 (`A13`~`A14` · `OPS-01`~`08`)](runbooks/ops-actor-use-case-diagrams.md) | 기준 데이터·외곽 전처리(`A13`)와 플랫폼·SRE·릴리스 운영(`A14`)의 8개 운영 유즈케이스 `Mermaid` 정본 |
| [운영 장애 대응 런북 (`runbooks/incident-response.md`)](runbooks/incident-response.md) | `SEV-1`~`SEV-3` 대응, 결정 트리, 5대 장애 시나리오별 즉시 롤백 절차 |
| [CI/CD 및 브랜치 보호 운영 가이드 (`runbooks/cicd-and-code-review.md`)](runbooks/cicd-and-code-review.md) | 확장형 트렁크 기반 개발, 무우회 브랜치 보호, GitHub Actions 워크플로 매핑 |
| [OWASP ASVS 보안 감사 보고서 (`security/owasp-audit-report.md`)](security/owasp-audit-report.md) | 7종 입력 경계, API 방어선, 정적 웹 보안, 비루트 Python 3.14 컨테이너, `Trivy`/`Checkov`/`SPDX` 감사 |

---

## 2. 기계 실측 · 검증 원시 기록 (`docsync/` · `reports/raw/`)

| 문서 | 다루는 범위 |
| :--- | :--- |
| [표준 기계 실측 검증 리포트 (`docsync/VERIFICATION.md`)](docsync/VERIFICATION.md) | 원시 산출물 재파싱 기반 단일 사실 원장([`facts.v1.json`](docsync/facts.v1.json)) · 증거 매니페스트([`evidence.v1.json`](docsync/evidence.v1.json)) |
| [정형검증 기계 실측 증거 (`reports/raw/formal-verification.json`)](reports/raw/formal-verification.json) | `Alloy 6` · `TLA+ TLC` · `Z3 SMT` 자동 실행 결과 원시 JSON |

---

## 3. 프로젝트 계약 · 운영 표준 · 컴플라이언스 검토 패키지

| 문서 | 다루는 범위 |
| :--- | :--- |
| [컴플라이언스 · 법규 · 라이선스 검토 허브 (`legal/README.md`)](legal/README.md) | 대한민국 법령-코드 게이트 1:1 추적표, 이용약관·15개 전문자격사 경계 초안, 개인정보·인공지능 기본법 거버넌스 초안, 오픈소스·저작권 4등급 준수 증명서 |
| [서버리스 배포 전략 및 이중 태그 롤백 명세](DEPLOYMENT_STRATEGY.md) | Cloud Run v2 카나리·블루-그린, `app-prod-*`/`infra-prod-*` 이중 태그 롤백, WIF 3계정 최소 권한 |
| [SRE 운영 기준 명세서](SRE_OPERATIONS_STANDARD.md) | 4대 황금 신호, `99.5%` SLO, 다중 창 소진율 경보, 오류 예산 배포 동결 정책 |
| [SLA/SLO 및 용량 한계 명세서](SLA_SLO_CONTRACT.md) | Tier 0(`$0~$10`) vs Tier 1 계약 경계, 리틀의 법칙 용량 한계, 3등급 속도 제한 |

---

## 4. 외부 1차 원문 허브 (`references/`)

| 문서 | 다루는 범위 |
| :--- | :--- |
| [통합 레퍼런스 · 도서 · 공표 기준 허브 (`references/README.md`)](../references/README.md) | 보유 도서·법령·국가건설기준 색인, 2026 공표 노임·제비율 요약 및 저작권 4등급 위생 게이트 |
