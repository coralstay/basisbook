---
title: basisbook 지속적 통합·배포 파이프라인 및 브랜치 보호 운영 가이드
description: '확장형 트렁크 기반 개발, 무우회 규칙셋(bypass_actors=[]), CI·Security·CodeQL·Cost·Pages·Rollout·Drift·Weekly 전체 워크플로 및 로컬 검증 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# `basisbook` 지속적 통합 · 배포 파이프라인 및 코드 리뷰 운영 가이드

<!-- [왜] 무우회 CI, 정적 보안(CodeQL·Trivy·Checkov·Gitleaks), 비용 가드, 주간 자동화, 점진적 배포, 이중 태그 롤백 및 AI 코드 리뷰 기준을 단일 운영 정본으로 고정한다. -->
<!-- [동작] 브랜치 전략·무우회 규칙셋, 전체 GitHub Actions 워크플로 매트릭스, AI 코드 리뷰 기준(.github/copilot-instructions.md), 로컬 재현 명령을 명세한다. -->
<!-- [확인] ~/githubs/bin/actionlint, scripts/check_branch_protection.py, scripts/test_pipeline_and_reports.py. -->
<!-- [한계] Google Cloud Platform 실배포 워크플로는 사용자가 명시적으로 실행할 때까지 유휴 상태를 유지하며 기본 실행은 로컬 127.0.0.1:8000이다. -->

> 상위 색인: [`docs/runbooks/README.md`](README.md) · 배포 전략: [`docs/specs/DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md) · 도구 인벤토리: [`applied-tools-and-cli-inventory.md`](applied-tools-and-cli-inventory.md) · Copilot 지침: [`.github/copilot-instructions.md`](../../.github/copilot-instructions.md)

## 1. 브랜치 전략 및 무우회 보호 정책 (`coralstay-main-standard`)

- **영구 브랜치**: `main` 단 1개 (`Squash and merge`, 선형 이력, SSH 서명 커밋 `-S` 필수, 강제 푸시·삭제 차단).
- **무우회 원칙 (`bypass_actors: []`, `enforcement: "active"`)**: 필수 상태 검사 3종(`CI/Verify domain, onboarding sync, IaC, and docs`, `Cost Policy/Terraform Cost Guardrails`, `Security & Supply Chain/...`)을 통과하지 않은 병합, `--admin` 우회, `main` 직접 푸시를 전면 금지한다.
- **GitHub Environments 3단 분리**:
  - `development`: `dev` 0% 프리뷰 배포 (`main` 전용)
  - `production`: `coralstay` 사람 승인 필수 (`prod` 카나리·블루-그린 배포·승격·전환)
  - `production-rollback`: 무대기 비상 복구 (`rollback`, `rollback-tag`, `abort-green`, 최소 권한 `basisbook-ci-rollback`)

## 2. 전체 GitHub Actions 워크플로 행렬

| 워크플로 | 트리거 | 핵심 검증 · 자동 동작 |
| :--- | :--- | :--- |
| [`ci.yml`](../../.github/workflows/ci.yml) | PR, `main` 푸시, `workflow_call` | `source-header`, `ruff`, `pyright`, `actionlint`, `req-lint`, 단위·통합·커버리지(`>=80%`)·Headless Chrome E2E, OpenAPI 3.1 호환, 웹 번들 예산, 기술 스택·유즈케이스·Mermaid·레퍼런스·피트니스·중복·문서영향, 정형검증, `docsync`, `build_site`, `terraform fmt/validate/test` + `tflint`, `$10` 비용 가드, `Trivy` |
| [`security.yml`](../../.github/workflows/security.yml) | PR, `main` 푸시, 일간 | 전체 이력 `Gitleaks`, `Checkov` 하드 게이트, `pip-audit` Python 의존성 취약점, 컨테이너 빌드 + 실 HTTP 스모크, `Trivy CVE` + `SARIF` + `CycloneDX SBOM` + `SPDX` 라이선스 |
| [`codeql.yml`](../../.github/workflows/codeql.yml) | PR, `main` 푸시, 주간 | Python · JavaScript · GitHub Actions `security-extended` 정적 오염 분석 |
| [`cost.yml`](../../.github/workflows/cost.yml) | PR, `main` 푸시 | 오프라인 Terraform `$10` 서버리스 비용 가드 + 롤백·운영 테스트 + 선택적 Infracost |
| [`pages.yml`](../../.github/workflows/pages.yml) | `main` 푸시, 수동 | 정적 온보딩 허브 검증 및 GitHub Pages 자동 배포 |
| [`deploy-cloudrun.yml`](../../.github/workflows/deploy-cloudrun.yml) | 수동 (`workflow_dispatch`) | `ci.yml` 재호출 -> `Trivy`/`SBOM`/`SPDX` -> `@sha256` -> `SLSA v1.0` -> `dev`/`canary`/`blue-green` |
| [`rollout-control.yml`](../../.github/workflows/rollout-control.yml) | 수동 (`workflow_dispatch`) | 10~20초 무빌드 `status`, `advance`, `promote`, `cutover-green`, `abort-green`, `rollback`, `rollback-tag` |
| [`canary-watchdog.yml`](../../.github/workflows/canary-watchdog.yml) | 30분, 수동 | 활성 카나리 감시·자동 롤백 + 분리 잡 인시던트 이슈 |
| [`drift-check.yml`](../../.github/workflows/drift-check.yml) | 일간, 수동 | 읽기 전용 Terraform 드리프트 + 고아 과금 자원 감사 + 인시던트 이슈 |
| [`terraform-ref-rollback.yml`](../../.github/workflows/terraform-ref-rollback.yml) | 수동 | `infra-prod-*` 읽기 전용 롤백 플랜 및 보호 자원 파괴 차단 |
| [`weekly-report.yml`](../../.github/workflows/weekly-report.yml) · [`weekly-ops-report.yml`](../../.github/workflows/weekly-ops-report.yml) · [`weekly-tech-stack-link-check.yml`](../../.github/workflows/weekly-tech-stack-link-check.yml) · [`weekly-copilot-review.yml`](../../.github/workflows/weekly-copilot-review.yml) · [`weekly-adversarial-llm-chaos.yml`](../../.github/workflows/weekly-adversarial-llm-chaos.yml) · [`weekly-email-digest.yml`](../../.github/workflows/weekly-email-digest.yml) · [`synthetic-traffic.yml`](../../.github/workflows/synthetic-traffic.yml) | 주간, 수동 | 주간 기계 검증·운영 스냅샷·기술 스택 링크·읽기 전용 리뷰·적대적 근거 검증·통합 메일 요약·SSRF 차단 합성 프로브 |

## 3. 실패 CI 로그 자동 아카이브 및 로컬 재현 규칙

- GitHub Actions 실행이 `failure`, `cancelled`, `timed_out`으로 끝나면 수정·재실행 전에 반드시 로컬 로그를 저장한다:
  ```bash
  ~/.local/bin/ci-log-archive --repo coralstay/basisbook --run <run_id>
  ```
- 로컬 전체 게이트 사전 재현:
  ```bash
  make sync-docs-and-evidence && make lint-typecheck-pyright && make verify-gates-and-tests && make test-integration-api && make test-e2e-browser && make scan-secrets-gitleaks
  ```
