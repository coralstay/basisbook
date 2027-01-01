---
title: basisbook 적용 도구 및 명령줄 인터페이스(CLI) 인벤토리
description: 'basisbook 저장소에 실제로 적용된 인프라·보안·비용·품질·정형검증·문서 동기화·E2E 도구, 실행 위치(CI·Makefile·Git 훅), 로컬 명령 및 의도적 미적용 도구 사유 총정리'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 적용 도구 및 명령줄 인터페이스(CLI) 인벤토리 (`basisbook`)

<!-- [왜] 저장소에 실제로 연결되어 동작하는 품질·보안·정형검증·인프라·문서 동기화 도구의 실행 위치와 로컬 재현 명령이 흩어지면 유지보수 비용이 커지므로 단일 인벤토리 정본을 유지한다. -->
<!-- [동작] 애플리케이션/정형검증 도구, 보안/공급망/문서 동기화 도구, 인프라/비용/롤백 도구, 로컬 재검증 명령, 의도적 미적용 도구 사유 5절로 정리한다. -->
<!-- [확인] ~/githubs/bin/docsync check . --strict, ~/githubs/bin/source-header lint --strict ., Makefile 타깃 실행으로 정합성을 검증한다. -->
<!-- [한계] 개별 런타임 의존성의 공식 문서와 코드 사용처는 docs/tech-stack/README.md를 단일 정본으로 참조한다. -->

> 상위 색인: [`docs/runbooks/README.md`](README.md) · 기술 스택 추적 허브: [`docs/tech-stack/README.md`](../tech-stack/README.md)

## 1. 애플리케이션 품질 · 정형 검증 · 브라우저 E2E 도구

| 도구 | 역할 | 자동 실행 위치 | 로컬 실행 명령 |
| :--- | :--- | :--- | :--- |
| `Python 3.14` + `unittest` | 순수 도메인(`tests/unit/`), FastAPI ASGI 3.0 통합(`tests/integration/`), 스크립트·레퍼런스 테스트 | `ci.yml`, `Makefile` | `make test-unit-all && make test-integration-api` |
| `pyright` (`>=1.1.390`) | `src/`, `tests/`, `scripts/` 표준 모드 정적 타입 검사 (`0` 오류 강제) | `ci.yml`, `Makefile` | `make lint-typecheck-pyright` |
| `ruff` (`CC <= 10`) | 정적 린트·가져오기 정렬·McCabe 순환 복잡도 `<= 10` 검사 | `ci.yml`, `Makefile`, `capture_evidence.py` | `make lint-headers-code-srs` |
| `coverage.py` (`>=7.6`) | `src/basisbook` 줄·분기 커버리지 측정 (`>= 80%`) 및 `docs/reports/raw/coverage.json` 생성 | `ci.yml`, `Makefile` | `make measure-test-coverage` |
| `Headless Chrome` (CDP) | 순수 표준 라이브러리 WebSocket 기반 5대 워크스페이스(`/hub`~`/audit`) 브라우저 종단간 검증 | `ci.yml`, `Makefile` | `make test-e2e-browser` |
| `Alloy 6` · `TLA+ TLC` · `Z3 SMT` | 관계·규제 조합 9/9 (`Alloy`), 승인·정산 1,600상태 (`TLA+`), 산술 보존식 6/6 (`Z3`) | `scripts/verify_formal_specs.py`, `ci.yml` | `make verify-formal-specs` |
| `update_openapi_contract.py` + `check_openapi_compat.py` | FastAPI OpenAPI 3.1 55경로 스냅샷 갱신 및 요청 반공변·응답 공변 파괴 변경 Diff 차단 | `ci.yml`, `Makefile` | `make update-openapi-contract && make check-openapi-compat` |
| `check_web_bundle_budget.py` | 로컬 워크스페이스 및 GitHub Pages 자산 gzip 크기 예산 및 외부 CDN 금지 게이트 | `ci.yml`, `Makefile` | `make check-web-bundle-budget` |

## 2. 보안 · 공급망 · 문서 동기화 · 린트 도구

| 도구 | 역할 | 자동 실행 위치 | 로컬 실행 명령 |
| :--- | :--- | :--- | :--- |
| `gitleaks` | 커밋 이력·작업 트리 비밀 유출 탐지 (`.gitleaks.toml`) | `security.yml`, `.githooks/pre-push`, `Makefile` | `make scan-secrets-gitleaks` |
| `CodeQL` | Python · JavaScript · GitHub Actions `security-extended` 정적 오염 분석 | `codeql.yml` | GitHub Code Scanning 자동 실행 |
| `Trivy` + `Checkov` | IaC·Dockerfile·컨테이너 CVE(`HIGH/CRITICAL`), `CycloneDX SBOM`, Actions 하드 게이트 | `ci.yml`, `security.yml`, `deploy-cloudrun.yml` | `trivy config .` · `checkov -d .` |
| `check_license_policy.py` | 정규 `MIT` 루트 `LICENSE` SHA-256 검증 및 `license-policy.json` `SPDX` 강한 카피레프트 차단 | `ci.yml`, `security.yml`, `Makefile` | `make check-spdx-licenses` |
| `source-header` | YAML 머리말 및 `[왜][동작][확인][한계]` 4절 엄격 검증 | `ci.yml`, `.githooks/pre-commit`, `.agents/hooks.json` | `~/githubs/bin/source-header lint --strict .` |
| `req-lint` | EARS 요구사항 명세서 4종(66건) 구문·추적성 엄격 검증 | `ci.yml`, `Makefile` | `make lint-headers-code-srs` |
| `actionlint` | `.github/workflows/*.yml` 문법·표현식·내장 셸(`shellcheck`) 린터 | `ci.yml`, `Makefile` | `~/githubs/bin/actionlint` |
| `docsync` | 원시 XML/JSON 재파싱 단일 사실 원장(`facts.v1.json`)·배지(`verification`/`tests`/`coverage`)·슬롯 동기화 | `ci.yml`, `Makefile` | `make check-docsync-ledger` |
| `sync_use_cases.py` + `render_mermaid_diagrams.py` | 69+8 유즈케이스 양방향 AST 지문 잠금 및 CSP-안전 정적 Mermaid SVG 25장 렌더링·검증 | `ci.yml`, `Makefile` | `make check-use-cases-and-ast && make check-mermaid-diagrams` |
| `build_site.py` + `site_data.py` | GitHub Pages 쇼케이스 결정론적 빌드 및 OWASP ASVS 정적 웹·링크·해부 무결성 감사 | `ci.yml`, `pages.yml`, `Makefile` | `make build-onboarding-site && make check-onboarding-site` |
| `sync_fitness_functions.py` · `code_doc_impact_guard.py` · `doc_dedup_guard.py` | 피트니스 함수 5중 계보, 코드-문서 동반 변경, 폐기 용어·중복 블록 차단 | `ci.yml` | `make verify-gates-and-tests` |

## 3. 인프라 (`Terraform`) · 비용 · 롤백 · 로컬 운영 도구

| 도구 | 역할 | 자동 실행 위치 | 로컬 실행 명령 |
| :--- | :--- | :--- | :--- |
| `terraform` (`1.16.0`) + `tflint` | 포맷·유효성·오프라인 `terraform test` 모의 프로바이더 단위 테스트·정적 린트 | `ci.yml`, `drift-check.yml`, `Makefile` | `make check-terraform-format` |
| `check_cost_guardrails.py` + `infracost.yml` | Tier 0 월 실부담 `$10` (`15,000 KRW`) 오프라인 비용 가드 및 Infracost 설정 | `ci.yml`, `cost.yml`, `Makefile` | `make check-terraform-cost` |
| `app_tag_rollback.py` + `terraform_tag_rollback.py` + `check_terraform_plan_safety.py` | 서명 이중 태그(`app-prod-*`/`infra-prod-*`) 롤백 및 보호 자원 삭제 차단 게이트 | `rollout-control.yml`, `terraform-ref-rollback.yml` | `python3 -B scripts/test_ops_and_rollback.py` |
| `manage_local_launchagent.py` | 로컬 `127.0.0.1:8000` 전용 옵트인 macOS LaunchAgent 생성·설치·제거 | 로컬 수동 선택 | `python3 -B scripts/manage_local_launchagent.py print` |

## 4. 의도적으로 미적용한 도구 및 사유

| 도구 | 미적용 사유 |
| :--- | :--- |
| `Helm` · `kubeconform` · `Argo CD` | `basisbook`은 로컬 SQLite + 서버리스 Cloud Run v2 전용이며 Kubernetes 클러스터를 사용하지 않음 |
| `conftest` (`OPA Rego`) | `terraform test` + `check_cost_guardrails.py` + `check_terraform_plan_safety.py` + `Trivy config`로 정책 검증을 단일화함 |
| `SonarQube` 서버 | 공개 Python/JS 저장소에서 `ruff` + `pyright` + `coverage` + `CodeQL`로 별도 서버 비용 없이 동등 품질 게이트를 달성함 |
