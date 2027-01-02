---
title: basisbook 프로젝트 개요
description: '근거 추적형 문서 연구 및 결정적 수치 비교 에이전트 봇(basisbook) 아키텍처·온보딩 동기화·실행 안내'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-02'
---

# basisbook (진행중)

<!-- [왜] 근거 추적형 문서 연구·수치 비교 에이전트 봇의 목적, 12계층 아키텍처, docsync 표준 실측 요약, 온보딩 동기화 명령을 저장소 대문에 집약한다. -->
<!-- [동작] 5단 요약 카드, docsync 자동 동기화 슬롯, 핵심 구조·저장소 구조·빠른 시작·문서 지도·적용 경계 5절을 유지한다. -->
<!-- [확인] make sync-docs-and-evidence && make verify-gates-and-tests (docsync check --strict, source-header lint --strict, ruff, check-onboarding-site, 단위 테스트). -->
<!-- [한계] 현재 단계는 0단계(온보딩·실측 동기화 장치 및 순수 도메인 코어·포트 기준선)이며 외부 어댑터 구현은 1~4단계에서 순차 추가한다. -->

[![검증 체계](docs/badges/verification.svg)](docs/docsync/VERIFICATION.md)
[![단위 테스트](docs/badges/tests.svg)](docs/docsync/VERIFICATION.md)
[![커버리지](docs/badges/coverage.svg)](docs/docsync/VERIFICATION.md)

<!-- docsync:start id="verification.summary" -->
> **표준 문서일치 요약 (`docsync v2`)**: 종합 판정 **`PASS`** · `단위 테스트 119/119` (`3 스위트`) · `커버리지 줄 91.48% / 분기 73.42%` · `ruff 위반 0건` · `gitleaks 유출 0건` · `source-header 종료 코드 0` — [표준 실측 리포트](docs/docsync/VERIFICATION.md)
<!-- docsync:end id="verification.summary" -->

- **진행 상황 (로컬 전용 운영 기준 완성)**: 구현·검증 완료 — 15대 비즈니스 액터 69개 유즈케이스(`UC-01`~`69`, `PLANNED 0`건) 및 2대 운영 액터 8개 유즈케이스(`OPS-01`~`08`, `PLANNED 0`건) 전량 구현, 로컬 `SQLite 3` 영속 데이터베이스(WAL 모드·버전 마이그레이션·비식별 SHA-256 해시 체인 원장·계산 이력·2027 기준 팩), 로컬 전용 `127.0.0.1` 워크스페이스(`/hub`·`/shop`·`/ops`·`/partner`·`/audit`), 개인정보·고영향 AI HTTP 422 비반사 차단 및 HTTP 428 사전 고지 게이트, 3계층 정형명세(`Alloy 6` 9/9 + `TLA+ TLC` 1,600상태 + `Z3` 6/6 `unsat`), 정적 Mermaid SVG 25장, GitHub Pages 자동 동기화. Google Cloud Platform 배포는 유휴(`$0`) 상태로 두고 로컬(`127.0.0.1:8000`)에서만 실행.
- **법적 지위**: 본 프로그램의 모든 산출물은 입력 가정과 공표 기준일 데이터 팩에 기반한 참고용 시뮬레이션이며, 감정평가서·세무조정계산서·회계감사보고서·노무진단서·건축설계도서·법률의견서·금융상품 자문이 아닙니다. 최종 의사결정과 대외 제출은 반드시 해당 분야 국가 전문자격사 및 법정 등록업종(15개 업역: 감정평가사·공인회계사·세무사·공인노무사·건축사·기술사·행정사·변호사·공인중개사·보험/금융자문·소방시설관리·안전진단전문기관·전기/기계/승강기 법정관리자·특수건강진단기관 등)과 함께 검토·확정합니다.
- **소개**: `PDF` 변환 오차를 원천 배제하고 정형 2종(`CSV`·`TSV`)·반정형 3종(`JSON`·`JSONL`·`YAML`)·비정형 2종(`Markdown`·`TXT`) 파일에서 수치를 결정론적으로 추출해, 대규모 언어 모델 암산 대신 `Decimal`·`pint`·`pandas` 코드로 비교·가견적·예산 최적화를 수행하고 모든 수치를 원본 좌표에 강제 연결하는 파이썬 엔진이다.
- **실측 · 특징**: 외부 의존성 `0`개 순수 도메인 코어(`14`개 `Protocol` 포트 계약 · 호텔 운영 `USALI 12판` · `P0`/`P1` 배낭 최적화 · 리모델링 일위대가 · 전사 36종 분류 · 7종 파일 파서)와 `scripts/capture_evidence.py` · `docsync` · `scripts/build_site.py` 동기화 파이프라인을 갖추고, 매 푸시마다 GitHub Pages 온보딩 페이지가 코드 정본과 자동 동기화된다.
- **웹 · API**: [GitHub Pages 정적 온보딩·학습 허브](https://coralstay.github.io/basisbook/) · 로컬 미리보기 [`docs/index.html`](docs/index.html) (`make serve-onboarding-site`) · 로컬 전용 `FastAPI` + `SQLite 3` 워크스페이스(`make serve-local-app` -> `http://127.0.0.1:8000/hub`, `/shop`, `/ops`, `/partner`, `/audit`, `/docs`)
- **설계 · 운영 문서**: [다음 세션 인계 메모 (`NEXT_SESSION_HANDOFF`)](docs/reference/NEXT_SESSION_HANDOFF.md) · [17개 액터별 핸드북](docs/specs/actors/README.md) · [API 정책 정본 (`ADR-0003`)](docs/adr/0003-api-design-and-vpc-jwt-policy.md) · [비즈니스 액터별 Mermaid 다이어그램 (`A01`~`A12`, `A15`~`A17` · `UC-01`~`69`)](docs/use-cases/01-actor-use-case-diagrams.md) · [운영 액터별 Mermaid 다이어그램 (`A13`~`A14` · `OPS-01`~`08`)](docs/runbooks/ops-actor-use-case-diagrams.md) · [비즈니스 유즈케이스 명세서](docs/use-cases/00-complete-user-use-case-specification.md) · [마스터 의사결정 정본 (`ADR-0002`)](docs/adr/0002-master-decisions-and-v3-architecture.md) · [컴플라이언스·법규 검토 허브](docs/legal/README.md) · [정형명세 허브](formal/README.md) · [OWASP ASVS 감사](docs/security/owasp-audit-report.md) · [전체 문서 색인](docs/README.md)
- **주간 실측 · 근거**: [표준 실측 리포트 (`docsync v2`)](docs/docsync/VERIFICATION.md) · [통합 레퍼런스·도서 허브 (`references/`)](references/README.md) · [반증 실험 원시 로그 (`experiments.json`)](docs/reports/raw/experiments.json)

---

## 1. 핵심 구조

```mermaid
flowchart LR
    Channels["계층 1: 5개 채널 · Redis Streams"] --> Guardrails["계층 2: 가드레일 · 소유권 인가"]
    Guardrails --> Temporal["계층 10: Temporal 제어 평면"]
    Temporal --> LangGraph["계층 4: LangGraph 상태 그래프"]
    LangGraph --> Gemini["계층 3: LiteLLM · Gemini 계층화"]
    LangGraph --> Ingestion["계층 6~7: PDF 제외 7종 파일 파싱 · SQLite 3 로컬 원장 · 선택 GCS 불변 저장"]
    LangGraph --> Sandbox["계층 8: Docker · gVisor 결정적 계산 샌드박스"]
    Sandbox --> Verifier["계층 9: 주장-근거 강제 검증기"]
    Verifier --> Channels
```

## 2. 저장소 구조

| 경로 | 역할 |
| :--- | :--- |
| `src/basisbook/domain/` | 외부 의존성 `0`개 순수 도메인 모델·수치 비교/주장 검증/예산·소유권 정책·14개 `Protocol` 포트 |
| `tests/unit/` | 순수 정책 경계값·환각 차단·교차 테넌트 차단·외부 `import` `0`건 추상 구문 트리 테스트 |
| `infra/terraform/` | Google Cloud Run v2 서버리스(`tier0` `min=0`) · 3-SA 키리스 OIDC WIF · 15,000원 예산 · Cloud Monitoring · 정적 비용 가드레일 |
| `deploy/` · `scripts/` | 카나리·블루그린(`deploy/rollout.json`), 이중 태그 롤백(`app-prod-*` · `infra-prod-*`), SPDX 라이선스·브랜치 보호·고아 과금 자원 감사, 온보딩 동기화 엔진 |
| `docs/` | 정적 무의존 온보딩 웹 허브(`index.html` · `app.js` · `data.json`), 유즈케이스(`use-cases/`), 해부 장(`anatomy/`), 배포·SRE·SLO·보안·장애 대응 런북, `docsync` 원장 |
| `references/` | 보유 도서·법령·국가건설기준 선별 목록, 2026 공표 단가·제비율 스냅샷, 공식 문서 동기화 매니페스트 |
| `.github/workflows/` | CI · 보안/SBOM/라이선스 · 비용 정책 · GitHub Pages · Cloud Run 배포 · 카나리 워치독 · 드리프트 감사 · 이중 태그 롤백(9개 워크플로) |

## 3. 빠른 시작

| 목적 | 명령 |
| :--- | :--- |
| 커밋·푸시 전 훅 연결 | `make install-git-hooks` |
| 코드 -> 실측 캡처 -> `docsync` -> 온보딩 페이지 일괄 동기화 | `make sync-docs-and-evidence` |
| 전체 린트·정본·보안·단위 테스트 검증 | `make verify-gates-and-tests` |
| 로컬 전용 FastAPI + SQLite 3 워크스페이스 실행 | `make serve-local-app` (`http://127.0.0.1:8000/hub`) |
| 로컬 SQLite 3 데이터베이스 · 2027 기준 팩 상태 점검 | `make check-local-db` |
| 로컬 브라우저에서 온보딩·학습 페이지 열기 | `make serve-onboarding-site` (`http://127.0.0.1:8787`) |

## 4. 문서 지도

| 문서 | 다루는 범위 |
| :--- | :--- |
| [START HERE (업무별 플레이북)](START_HERE.md) · [상세 운영·비용 가이드](docs/GUIDE.md) | 6대 업무 유형별 체크리스트, 완료 게이트(DoD), 로컬 SQLite·Tier 0 비용 구조, 마일스톤 `M1~M5` |
| [ADR-0002](docs/adr/0002-master-decisions-and-v3-architecture.md) · [ADR-0001](docs/adr/0001-architecture-and-control-layers.md) | 마스터 의사결정(`D01~D32`), 12계층 아키텍처, 15개 전문업역 경계, 결정적 수치 계산 분리 |
| [로컬 SQLite 3 영속 저장 전략](docs/specs/LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md) · [OpenAPI 3.1 계약](contracts/openapi/basisbook-v1.openapi.json) | `SQLite 3` WAL `v1->v2` · 해시 체인 · 백업/복원 및 FastAPI 55경로 하위 호환성 Diff 계약 |
| [서버리스 배포 전략](docs/specs/DEPLOYMENT_STRATEGY.md) · [CI/CD 가이드](docs/runbooks/cicd-and-code-review.md) · [장애 대응 런북](docs/runbooks/incident-response.md) | 이중 서명 태그 롤백(`app-prod`/`infra-prod`), 무우회 CI, 6대 장애 복구 및 [사후 회고 절차](docs/postmortems/PROCEDURE.md) |
| [OWASP · STRIDE 보안 감사](docs/security/owasp-audit-report.md) · [피트니스 함수](docs/specs/fitness-functions/README.md) · [수직 슬라이스 11종](docs/specs/slices/README.md) | 입구 5단계 방어선, 15종 아키텍처 피트니스 함수, 5대 독자 진입 경로 및 11개 개별 슬라이스 |
| [코드베이스 해부 6장](docs/anatomy/00_full_dependency_blueprint.md) · [기술 스택 4축 허브](docs/tech-stack/README.md) | 순수 코어·파서·SQLite/웹·적대적 반증 20선·복원 24문항 및 `Why/Where/How/Limit` 기술 추적 |
| [표준 실측 리포트](docs/docsync/VERIFICATION.md) · [주간 운영 리포트](docs/ops-reports/OPS_REPORT.md) · [주간 코드 리뷰](docs/reviews/LATEST.md) | 원시 산출물 `SHA-256` 재파싱 원장, 로컬/유휴 클라우드 운영 스냅샷, 주간 리뷰 포인터 |

## 5. 적용 경계 및 라이선스

- **구현 완료 (로컬 전용 운영 완성)**: 순수 도메인 22개 패키지·69개 비즈니스 유즈케이스·8개 운영 유즈케이스 전량 구현, 7종 결정론적 파일 파서, 로컬 `SQLite 3` 영속 데이터베이스(`audit_evidence_entries`·`calculation_runs`·`reference_packs`), `FastAPI` 보안 서버 및 역할별 워크스페이스(`/hub`·`/shop`·`/ops`·`/partner`·`/audit`), `Alloy 6`·`TLA+ TLC`·`Z3` 정형 검증, `docsync` 원장 및 GitHub Pages 자동 배포 파이프라인.
- **선택 확장 (로컬 전용 모드에서는 미사용)**: 외부 원격 `PostgreSQL`/`Google Cloud Storage`/`Redis Streams`/`Temporal` 어댑터, 메신저 봇 3종 및 Google Cloud Run 원격 배포(유휴 `$0`).
- **의도적 제외**: `PDF`·바이너리 오피스 변환, `XML`·`HTML` 웹 스크래핑, 실시간 양방향 음성·영상 스트리밍.
- **라이선스**: `MIT`
