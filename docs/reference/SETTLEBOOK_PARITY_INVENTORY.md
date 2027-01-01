---
title: settlebook 대비 basisbook 기능 · 문서 · 자동화 · GitHub Pages 이식 총람
description: 'A·B안 구현 및 settlebook 저장소의 문서 체계·자동화/거버넌스 게이트·정적 GitHub Pages 쇼케이스 전수 이식 항목과 의도적 제외·차별화 경계 단일 마크다운 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# `settlebook` 대비 `basisbook` 전수 이식 총람 (`SETTLEBOOK_PARITY_INVENTORY.md`)

<!-- [왜] A·B안 구현과 settlebook의 문서화·자동화·GitHub Pages 수준을 basisbook에 빠짐없이 이식한 내역과 기술 스택 차이로 인해 적응·제외한 경계를 마크다운 1장에 투명하게 기록해 API·정책 의사결정의 기준표로 삼는다. -->
<!-- [동작] PR #25~#28·#30 5단계에 걸쳐 이식된 런타임·저장소·계약·문서·자동화·GitHub Pages 전 요소, basisbook 고유 자산, 그리고 의도적 제외·대체 항목을 1:1 경로와 검증 명령으로 대조한다. -->
<!-- [확인] python3 -B scripts/code_doc_impact_guard.py --check-refs, make verify-gates-and-tests, make check-onboarding-site. -->
<!-- [한계] 본 문서는 정적 이식 기준표이며, 향후 API·정책 확정 시 관련 코드와 docs/specs/·contracts/openapi/ 정본을 함께 갱신한다. -->

> 상위 색인: [`docs/reference/README.md`](README.md) · 전체 문서 색인: [`docs/README.md`](../README.md) · 업무 플레이북: [`START_HERE.md`](../../START_HERE.md) · 저작권·라이선스 경계: [`LICENSE`](../../LICENSE) (`MIT`, 동일 단일 저작권자 `coralstay` 오리지널 자산 이식)

## 1. 5단계 Pull Request 이식 요약표

| 단계 | Pull Request · 병합 커밋 | 핵심 범위 | 주요 정량 결과 |
| :--- | :--- | :--- | :--- |
| **1단계 (A안)** | PR `#25` (`5161af8`) | 동적 `SQLite` 기준 팩 주입, `v1->v2` 마이그레이션, 시나리오 A/B 비교, 백업/복원, 다중 파일 비교·주장 검증 API, 구조화 UI 행 빌더·인쇄 | `SQLite v2`, `compare-files`/`facts/compare`/`claims/verify` API, CI 3/3 통과 |
| **2단계 (B안)** | PR `#26` (`d1a2f07`) | `pyright` 0오류, `coverage` `>=80%` + 배지, 실 `Headless Chrome` CDP E2E(5개 워크스페이스), `OpenAPI 3.1` 계약·호환성 Diff, 웹 번들 gzip 예산, 옵트인 로컬 `LaunchAgent` | `pyright` 0오류(튜플 쉼표 누락 33건 실버그 수정), 커버리지 `88.91%`, `OpenAPI` `55`경로, Chrome E2E `0`콘솔 오류 |
| **3단계 (문서)** | PR `#27` (`9d2821c`) | `START_HERE.md`, `docs/GUIDE.md`, Copilot/Agent 지침, `docs/specs/` 5대 전략·피트니스·카오스·11개 슬라이스, `docs/reference/` 6종, 사후 회고, 해부 4~6장, 기술 스택 4축, `docsync` 13역할 활성화 | `76`파일 반영, `docsync` 13/13 문서 역할 활성, 기술 스택 18/18 4축(`Why/How/Limit`) 구비 |
| **4단계 (자동화)** | PR `#28` (`c02138f`) | 강화 `pre-push`, `PreToolUse` 가드, `.gitleaks.toml`, `.actrc`, Terraform `checks.tf`·목 테스트 10종·`tflint`·`Infracost`, 피트니스·SSOT·중복·봉인 리포트·카오스·주간 다이제스트·운영 스크립트, `CodeQL SAST`, 주간·합성 워크플로 7종 | 워크플로 `16`개(`actionlint`+`shellcheck` 0건, `Checkov` 501/501), `terraform test` 10/10, `Z3` CI 6/6 `unsat`, `CodeQL` 고위험 URL 검열 버그 실탐지·수정 |
| **5단계 (Pages)** | PR `#30` | `settlebook` GitHub Pages 12대 기능 전수 이식(C4 인터랙티브 지도·정형 보증 배너·페르소나·액터·11슬라이스·`#architecture`/`#limits`/`#standards`·OpenAPI 탐색기·4축 기술 스택·강화 모달·반응형 CSS·OWASP ASVS 5종 추가 감사) + 본 총람 문서 | `build_site --strict` 0건, `docs/` 번들 예산 통과, CI 실 `Headless Chrome` 3/3(`docs/index.html` 포함) 콘솔 오류 0건 |

---

## 2. 영역별 전수 이식 상세 체크리스트

### 2-1. A안 · B안 로컬 실행·품질·계약 강화 (PR `#25`, `#26`)

| 분류 | 이식·구현 요소 | `basisbook` 정본 경로 | 검증 기준 |
| :--- | :--- | :--- | :--- |
| **로컬 DB · 백업** | `SQLite 3` WAL 스키마 `v1 -> v2` 무손실 마이그레이션, `0700/0600` 권한, 해시 체인 검증 `db backup` / `db restore` | [`src/basisbook/storage/sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py), [`src/basisbook/cli.py`](../../src/basisbook/cli.py) | `tests/unit/test_local_sqlite_storage.py` |
| **동적 기준 팩 · 비교** | `reference_packs` 테이블 동적 요율·조례 주입, 시나리오 A vs B Diff, `compare-files`·`facts/compare`·`claims/verify` API | [`src/basisbook/api/app.py`](../../src/basisbook/api/app.py) | `make test-integration-api` |
| **로컬 UI · 인쇄** | 구조화 입력 행 빌더, 다중 파일 업로드, `@media print` 전문가 검토용 인쇄, 로컬 SVG 파비콘 | [`src/basisbook/web/workspace.js`](../../src/basisbook/web/workspace.js), [`src/basisbook/web/styles.css`](../../src/basisbook/web/styles.css), [`src/basisbook/web/favicon.svg`](../../src/basisbook/web/favicon.svg) | `make test-e2e-browser` |
| **정적 타입 · 커버리지** | `pyright` 표준 모드 0오류 게이트, `coverage.py` 줄·분기 측정(`>= 80%`) 및 `docs/badges/coverage.svg` 자동 배지 | [`scripts/measure_coverage.py`](../../scripts/measure_coverage.py), [`pyproject.toml`](../../pyproject.toml) | `make lint-typecheck-pyright`, `make measure-test-coverage` |
| **브라우저 E2E** | 실제 `Headless Chrome` 표준 라이브러리 RFC 6455 CDP 종단간 테스트(`/hub`·`/shop`·`/ops`·`/partner`·`/audit` 0 콘솔/HTTP 오류) | [`tests/e2e/test_workspaces_browser_e2e.py`](../../tests/e2e/test_workspaces_browser_e2e.py) | `make test-e2e-browser` |
| **OpenAPI 3.1 계약** | `55`개 경로 결정론적 스냅샷 + 공변/반공변 하위 호환성 Diff 게이트 + 예외 허용 목록 | [`contracts/openapi/basisbook-v1.openapi.json`](../../contracts/openapi/basisbook-v1.openapi.json), [`scripts/update_openapi_contract.py`](../../scripts/update_openapi_contract.py), [`scripts/check_openapi_compat.py`](../../scripts/check_openapi_compat.py) | `make check-openapi-compat` |
| **번들 예산 · 런처** | 워크스페이스(`<= 70 KiB`) 및 GitHub Pages gzip 예산 + 외부 CDN 금지 게이트, 루프백 전용 옵트인 macOS `LaunchAgent` | [`scripts/check_web_bundle_budget.py`](../../scripts/check_web_bundle_budget.py), [`scripts/manage_local_launchagent.py`](../../scripts/manage_local_launchagent.py) | `make check-web-bundle-budget` |

### 2-2. `settlebook` 문서 아키텍처 전수 이식 (PR `#27`)

| `settlebook` 원천 분류 | `basisbook` 이식 경로 | 핵심 내용 |
| :--- | :--- | :--- |
| **루트 업무 플레이북** | [`START_HERE.md`](../../START_HERE.md) | 6대 작업 유형별 체크리스트, 커밋·PR·검증 완료 정의(DoD) |
| **상세 운영·비용 가이드** | [`docs/GUIDE.md`](../GUIDE.md) | 로컬 실행·아키텍처·비용·`docsync` 인라인 슬롯 (`README.md` 220줄 상한 유지) |
| **AI 리뷰어 지침 4종** | [`.github/copilot-instructions.md`](../../.github/copilot-instructions.md), `.github/instructions/*.instructions.md` | 도메인·보안·한국어 풀 네임 리뷰 기준 및 영역별 `applyTo` 규칙 3종 |
| **아키텍처 피트니스 정본** | [`docs/specs/fitness-functions/README.md`](../specs/fitness-functions/README.md), [`docs/specs/fitness-functions/catalog.json`](../specs/fitness-functions/catalog.json) | 6대 영역 15종 피트니스 함수 5중 출처(코드·워크플로·표준·명령·증거) 매트릭스 |
| **수직 슬라이스 11종** | [`docs/specs/slices/README.md`](../specs/slices/README.md), [`docs/specs/slices/catalog.json`](../specs/slices/catalog.json), `docs/specs/slices/{b1..p2}.md` | 5대 독자 페르소나, 6대 액터군, 4대 관점 11개 개별 수직 슬라이스 리빙 명세 |
| **엔지니어링 전략 5종 + 카오스 정본** | [`docs/specs/DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md), [`LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md`](../specs/LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md), [`CONCURRENCY_AND_DETERMINISM_STRATEGY.md`](../specs/CONCURRENCY_AND_DETERMINISM_STRATEGY.md), [`OVERLOAD_AND_RESILIENCE_STRATEGY.md`](../specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md), [`DR_AND_CHAOS_ENGINEERING_STRATEGY.md`](../specs/DR_AND_CHAOS_ENGINEERING_STRATEGY.md), [`docs/specs/chaos/experiments.json`](../specs/chaos/experiments.json) | 루트 방치 문서 재배치 완료 + Chaos Toolkit 오픈 API 4대 영역 12종 실험 정본 |
| **프로젝트 표준 6종 (`docs/reference/`)** | [`README.md`](README.md), [`SLA_SLO_CONTRACT.md`](SLA_SLO_CONTRACT.md), [`SRE_OPERATIONS_STANDARD.md`](SRE_OPERATIONS_STANDARD.md), [`SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md`](SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md), [`SYSTEM_STRATEGIES_ROADMAP.md`](SYSTEM_STRATEGIES_ROADMAP.md), [`CHAOS_ENGINEERING_CONCEPTS_CASES_AND_TOOLS.md`](CHAOS_ENGINEERING_CONCEPTS_CASES_AND_TOOLS.md) | `ISO/IEC 20000-1`·Google SRE·DORA Four Keys·15대 전략 로드맵·카오스 생태계 가이드 |
| **사후 회고 · 리뷰 · 리포트 · 레거시** | [`docs/postmortems/PROCEDURE.md`](../postmortems/PROCEDURE.md), [`docs/reports/VERIFICATION_REPORT.md`](../reports/VERIFICATION_REPORT.md), [`docs/ops-reports/OPS_REPORT.md`](../ops-reports/OPS_REPORT.md), [`docs/reviews/LATEST.md`](../reviews/LATEST.md), [`docs/.legacy/README.md`](../.legacy/README.md) | 비난 없는 6단계 사후 회고 절차, SHA-256 봉인 검증·운영 리포트, 주간 리뷰 아카이브 |
| **하위 색인 · 보안 · 해부 확장 · 기술 스택 4축** | [`docs/adr/README.md`](../adr/README.md), [`docs/runbooks/applied-tools-and-cli-inventory.md`](../runbooks/applied-tools-and-cli-inventory.md), [`docs/security/owasp-audit-report.md`](../security/owasp-audit-report.md), `docs/anatomy/04~06_*.md`, [`docs/tech-stack/catalog.json`](../tech-stack/catalog.json), [`.docsync.json`](../../.docsync.json) | OWASP Top 10 + API Top 10 + STRIDE, 해부 6장(적대적 반증 20선·복원 24문항), 18종 기술 4축(`Why/How/Limit`), `docsync` 13역할 전원 활성 |

### 2-3. `settlebook` 자동화 · 거버넌스 · CI/CD 파이프라인 전수 이식 (PR `#28`)

| 분류 | 이식 요소 | `basisbook` 정본 경로 | 핵심 동작 |
| :--- | :--- | :--- | :--- |
| **훅 · 비밀 · 로컬 CI** | 강화 `pre-push`, Antigravity `PreToolUse` 가드, `.gitleaks.toml`, `.actrc` | [`.githooks/pre-push`](../../.githooks/pre-push), [`.agents/hooks.json`](../../.agents/hooks.json), [`scripts/guard_source_header_edit.py`](../../scripts/guard_source_header_edit.py), [`.gitleaks.toml`](../../.gitleaks.toml), [`.actrc`](../../.actrc) | SSH 전용 전송, `main` 직접 푸시 차단, 금지 경로(`*.bak`/`*.pem`/`*.pdf`/`.env*`) 반출 차단, 헤더 삭제·`--no-verify`·규칙셋 변조 사전 거부 |
| **Terraform 오프라인 검증 · Infracost** | TFLint 권장 규칙셋, Terraform 1.5+ 지속 `check`, 목 단위 테스트 10종, Infracost 설정 | [`infra/terraform/.tflint.hcl`](../../infra/terraform/.tflint.hcl), [`infra/terraform/checks.tf`](../../infra/terraform/checks.tf), [`infra/terraform/tests/gcp_stack.tftest.hcl`](../../infra/terraform/tests/gcp_stack.tftest.hcl), [`infracost.yml`](../../infracost.yml), [`infracost-usage.yml`](../../infracost-usage.yml) | 자격 증명 없이 스케일-투-제로·WIF 3-SA·예산·HTTPS 웹훅 정상 5종 + 음성 5종 검증 |
| **SSOT · 피트니스 · 중복 가드** | 피트니스 5중 출처·역방향 커버리지, Code-as-SSOT 경로/PR 동반 갱신, 문서 중복·폐기 경로 차단 | [`scripts/sync_fitness_functions.py`](../../scripts/sync_fitness_functions.py), [`scripts/code_doc_impact_guard.py`](../../scripts/code_doc_impact_guard.py), [`scripts/doc_dedup_guard.py`](../../scripts/doc_dedup_guard.py) | 리빙 문서 깨진 링크 0건, 코드 변경 시 연동 문서 미갱신 차단(`Doc-Impact: none (...)` 탈출구 지원) |
| **봉인 리포트 · 카오스 · 다이제스트** | SHA-256 봉인 검증·운영·카오스·적대적 근거 리포트, 주간 통합 다이제스트·TLS SMTP 전송, Verified PR 커밋 | [`scripts/generate_verification_reports.py`](../../scripts/generate_verification_reports.py), [`scripts/generate_ops_report.py`](../../scripts/generate_ops_report.py), [`scripts/run_chaos_suite.py`](../../scripts/run_chaos_suite.py), [`scripts/run_llm_adversarial_chaos.py`](../../scripts/run_llm_adversarial_chaos.py), [`scripts/build_weekly_digest_report.py`](../../scripts/build_weekly_digest_report.py), [`scripts/send_weekly_report_email.py`](../../scripts/send_weekly_report_email.py), [`scripts/create_verified_pr_commit.py`](../../scripts/create_verified_pr_commit.py) | 원시 산출물 변조 탐지, `GROUNDED`/`UNGROUNDED_CLAIM` 기계 판정, SMTP 미설정 시 안전 건너뜀 |
| **운영 · 용량 · 단가 · 합성 프로브** | 상용 전환 6대 조건 감사, 용량 등급 히스테리시스, 서울 리전 단가 시뮬레이터, SSRF 차단 합성 프로브, 기술 스택 외부 링크 실측 | [`scripts/check_prod_cutover_readiness.py`](../../scripts/check_prod_cutover_readiness.py), [`scripts/evaluate_capacity_tier.py`](../../scripts/evaluate_capacity_tier.py), [`scripts/live_pricing.py`](../../scripts/live_pricing.py), [`scripts/run_synthetic_traffic.py`](../../scripts/run_synthetic_traffic.py), [`scripts/weekly_copilot_review.py`](../../scripts/weekly_copilot_review.py), [`scripts/generate_tech_stack_docs.py`](../../scripts/generate_tech_stack_docs.py) | `Decimal` 서울 리전 비용 추정, SSRF 허용 목록, 호스트명 정확 일치 검증 |
| **워크플로 16종 · 메타 계약 테스트** | `CodeQL SAST`(Python·JS·Actions), 주간·합성 워크플로 7종, 확장 `ci.yml`/`security.yml`(`pip-audit`)/`cost.yml`/`dependabot.yml`/`Makefile`, 파이프라인 메타 테스트 | [`.github/workflows/codeql.yml`](../../.github/workflows/codeql.yml), [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml), [`.github/workflows/security.yml`](../../.github/workflows/security.yml), [`.github/workflows/cost.yml`](../../.github/workflows/cost.yml), [`scripts/test_pipeline_and_reports.py`](../../scripts/test_pipeline_and_reports.py), [`Makefile`](../../Makefile) | 전 워크플로 `ubuntu-24.04`·40자 SHA 고정·최소 권한·`timeout`·`concurrency`·`actionlint`+`shellcheck`·`Checkov` 통과, CI `Z3` 6/6 `unsat` 실행 |

### 2-4. `settlebook` GitHub Pages 정적 쇼케이스 12대 요소 전수 이식 (PR `#30`)

| 번호 | 이식 요소 | 구현 위치 (`docs/` · `scripts/`) |
| :---: | :--- | :--- |
| **1** | **인터랙티브 C4 System Context SVG 지도** (6대 액터군 -> 4계층 런타임 코어 -> 4대 관점, 클릭·키보드 필터 및 베지어 연결선 강조) | `docs/index.html` (`#onboarding-system-map`), `docs/app.js`, `scripts/site_data.py` |
| **2** | **정형 검증 · 역방향 커버리지 보증 배너** (`Alloy 6` · `TLA+ TLC` · `Z3 SMT` · `69+8` AST 잠금 · 커버리지 실측치 + 복사 가능 명령) | `docs/index.html` (`#formal-verification-banner`), `docs/app.js`, `scripts/site_data.py` |
| **3** | **5대 독자 5분 진입 경로(페르소나) · 6대 액터 매트릭스 · 11개 수직 슬라이스 탐색기** (인라인 흐름 SVG, 검색, `aria-live`, 접이식 코드/정형 점프 목록, 웹 바로 읽기 모달) | `docs/index.html` (`#reader-personas-grid`, `#actor-matrix-grid`, `#onboarding-slices-grid`), `docs/app.js` |
| **4** | **전용 아키텍처 섹션 (`#architecture`)** — 6단계 종단간 흐름, 4대 설계 원칙 카드, 인라인 벡터 아키텍처 SVG 다이어그램 | `docs/index.html` (`#architecture`), `docs/styles.css` |
| **5** | **전용 한계 · 트레이드오프 · 전환 기준 섹션 (`#limits`)** — 로컬 전용 vs Tier 0 vs Tier 1 대조표 + 3종 경계·트레이드오프·전환 카드 | `docs/index.html` (`#limits`), `docs/styles.css` |
| **6** | **전용 검증 근거 · OWASP ASVS · 4중 무결성 게이트 섹션 (`#standards`)** | `docs/index.html` (`#standards`), `docs/styles.css` |
| **7** | **인터랙티브 OpenAPI 3.1 계약 탐색기 (`#api-contracts`)** — `55`경로 HTTP 메서드 필터 필, 검색, 인증 경계 열, 15건 페이지네이션 | `docs/index.html` (`#api-contracts`), `docs/app.js`, `scripts/site_data.py` |
| **8** | **기술 스택 4축(`Why/Where/How/Limit`) 탐색기** — 영역 요약 배너, 펼치기 상세(`details`), 다중 파일 `used_in` 링크, 영역 추적 문서 링크 | `docs/index.html` (`#tech-stack`), `docs/app.js`, `scripts/site_data.py` |
| **9** | **히어로 UX 보강** — CTA 버튼 행, 3단계 검증 파이프라인 명령 스트립, KPI 강조 카드, 동적 푸터 메타(`#footer-meta`), `defer` 스크립트 | `docs/index.html`, `docs/app.js`, `docs/styles.css` |
| **10** | **해부 장 단계별 그룹화 · `##` 목차 미리보기 · 빠른 열기 버튼** (핵심 01~03장 vs 런타임·적대적·복원 04~06장) | `docs/index.html` (`#anatomy`), `docs/app.js`, `scripts/site_data.py` |
| **11** | **강화 마크다운 모달 리더 & 반응형/접근성 CSS** — 배경 클릭 닫기, 모달 내 인접 문서 이동, 중첩/번호 목록·`####`·`---`·기울임·클립보드 폴백, `@media (1120/1040/760px)`·`prefers-reduced-motion`·`.sr-only` | `docs/app.js`, `docs/styles.css` |
| **12** | **강화 OWASP ASVS & 콘텐츠 감사 게이트** — `rel="noopener noreferrer"` 강제, `<form>`/`meta refresh` 차단, `srcset`/비-`<a>` `href` 감사, `<template>`/`<noscript>`/`<svg>` 비활성 깊이 추적, `html.escape` 폴백, 줄 범위·인라인 코드 파일·`docs/` 루트 분류 감사, `--allow-snapshot-drift` | [`scripts/site_data.py`](../../scripts/site_data.py), [`scripts/build_site.py`](../../scripts/build_site.py), [`scripts/test_showcase_site.py`](../../scripts/test_showcase_site.py) |

---

## 3. 보존된 `basisbook` 고유 강점 및 의도적 제외·대체 경계

### 3-1. `settlebook`을 상회해 그대로 유지한 `basisbook` 고유 자산

1. **전용 GitHub Pages 배포 워크플로**: [`.github/workflows/pages.yml`](../../.github/workflows/pages.yml) (`configure-pages` -> `upload-pages-artifact` -> `deploy-pages`).
2. **CSP 호환 사전 렌더링 Mermaid 정적 SVG 25장 + 모달 확대**: [`scripts/render_mermaid_diagrams.py`](../../scripts/render_mermaid_diagrams.py), `docs/diagrams/mmd-*.svg`.
3. **비즈니스 `69`건 + 운영 `8`건 양방향 코드-유즈케이스 AST 지문 잠금**: [`scripts/sync_use_cases.py`](../../scripts/sync_use_cases.py) (Python 3.9.6 및 3.14 버전 무관 정규화 해싱).
4. **3계층 정형명세 (`Alloy 6` + `TLA+ TLC` + `Z3 SMT`) + 4,096 전수 조합 검증**: [`scripts/verify_formal_specs.py`](../../scripts/verify_formal_specs.py), [`formal/README.md`](../../formal/README.md).
5. **15개 국가 전문자격사 법규 면책 · 비반사 PII/고영향 AI HTTP 422 차단 · 저작권 4등급 감사 · EARS 요구사항 `req-lint`**: [`src/basisbook/domain/compliance/guard.py`](../../src/basisbook/domain/compliance/guard.py), [`references/sync_references.py`](../../references/sync_references.py).
6. **MIT 라이선스 SHA-256 원문 보호 및 로컬 전용 `SQLite 3` 무비용 기본 런타임**: [`LICENSE`](../../LICENSE), [`NOTICE`](../../NOTICE), `http://127.0.0.1:8000/hub`.

### 3-2. 언어·인프라 차이로 의도적 제외 또는 대체한 `settlebook` 항목

| `settlebook` 고유 항목 | 제외 / 대체 사유 | `basisbook` 대응 수단 |
| :--- | :--- | :--- |
| Java 25 · Gradle · ArchUnit · PITest · JaCoCo · jOOQ · Flyway · Testcontainers | 언어·스택 차이 (Python 3.14 순수 표준 라이브러리 코어) | AST 순수 경계 테스트, `ruff (CC<=10)`, `pyright`, `coverage.py (>=80%)`, `SQLite v1->v2` 마이그레이션 테스트 |
| PostgreSQL 18 · Cloud SQL 복원 훈련 · P6Spy SQL 텔레메트리 · Valkey 8 6계층 캐싱 | 로컬 단일 파일 `SQLite 3` 기본 운영 및 클라우드 `$0` 유휴 원칙 | `basisbook db backup`/`restore` 무결성 검증, 4대 영역 카오스 스위트 (`CHAOS-DB-01~03`) |
| Next.js 16 · Playwright · `npm audit` · GKE/Helm/Argo CD · OpenFeature A/B 가드레일 | 무빌드 순수 HTML/CSS/JS 5대 워크스페이스 및 서버리스 Cloud Run 단일 구조 | 실 `Headless Chrome` CDP E2E, `check_web_bundle_budget.py`, `pip-audit`, `deploy-cloudrun.yml` + 이중 태그 롤백 |
| SonarQube (`sonar.yml`) · `references/docs/` 209건 외부 스냅샷 | 외부 유료/호스팅 계정 불필요 및 MIT 저작권 4등급 준수 경계 | `CodeQL SAST` + `ruff` + `pyright` + `coverage`, `references/sync_references.py` 공공누리·법령 스냅샷 15건 |
