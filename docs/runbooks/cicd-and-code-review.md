---
title: basisbook 지속적 통합·배포 파이프라인 및 브랜치 보호 운영 가이드
description: '확장형 트렁크 기반 개발, 무우회 브랜치 보호, CI·Security·Cost·Deploy·Rollout·Watchdog·Drift·Pages 전체 워크플로 정본'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# `basisbook` 지속적 통합·배포 파이프라인 및 브랜치 보호 운영 가이드

<!-- [왜] settlebook 수준의 무우회 CI, 공급망 보안, 비용 가드, 점진적 배포, 이중 태그 롤백, 온보딩 자동 동기화 워크플로 운영 기준을 단일 가이드로 정리한다. -->
<!-- [동작] 브랜치 보호 정책, 9종 GitHub Actions 워크플로 역할표, 필수 시크릿 및 환경 승인 절차를 명세한다. -->
<!-- [확인] ~/githubs/bin/actionlint 및 python3 scripts/check_branch_protection.py. -->
<!-- [한계] 신규 프로젝트 초기 부트스트랩 직후에는 첫 CI 실행이 완료된 시점에 필수 상태 검사를 잠근다. -->

## 1. 브랜치 전략 및 무우회 보호 정책

- **영구 브랜치**: `main` 단 1개 (`Squash and merge`, 선형 이력, 서명 커밋 필수, 강제 푸시·삭제 차단)
- **무우회 원칙 (`bypass_actors: []`, `enforce_admins: true`)**: 필수 상태 검사 3종(`Verify domain, onboarding sync, IaC, and docs`, `Secret Scan & Supply Chain Security`, `Terraform Cost Policy ($10 Serverless Gate)`)을 통과하지 않은 병합과 관리자 우회를 금지한다.
- **GitHub Environments 3단 분리**:
  - `development`: `dev` 0% 프리뷰 배포 (`main` 전용)
  - `production`: `coralstay` 사람 승인 필수 (`prod` 카나리·블루-그린 배포·승격·전환)
  - `production-rollback`: 무대기 비상 복구 (`rollback`, `rollback-tag`, `abort-green`, 최소 권한 `basisbook-ci-rollback`)

## 2. 전체 워크플로 구성 (9종 + Dependabot)

| 워크플로 | 트리거 | 핵심 검증 · 동작 |
| :--- | :--- | :--- |
| [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) | PR, `main` 푸시, `workflow_call` | `ruff`, 전체 단위 테스트(도메인·스크립트·레퍼런스), `check-tech-stack-docs`/`check-references-copyright`/`check-spdx-licenses`/`check-onboarding-site`, `docsync check --strict`, `Terraform fmt/validate`, `$10` 비용 가드, `Trivy` IaC 차단 |
| [`.github/workflows/security.yml`](../../.github/workflows/security.yml) | PR, `main` 푸시, 매일 03:00 KST | 전체 이력 `Gitleaks`, `Checkov` 하드 게이트(`Dockerfile`·`Actions`), 컨테이너 빌드 + 실 HTTP 스모크, `Trivy CVE` (`HIGH/CRITICAL`) + `SARIF` + `CycloneDX SBOM` + `SPDX` 라이선스 게이트 |
| [`.github/workflows/cost.yml`](../../.github/workflows/cost.yml) | PR, `main` 푸시 | 오프라인 Terraform `$10` 서버리스 비용 가드 + 롤백·운영 테스트 |
| [`.github/workflows/pages.yml`](../../.github/workflows/pages.yml) | `main` 푸시, 수동 | 실측 증거 캡처 -> `build_site.py` -> `OWASP ASVS` 정적 보안 감사 -> GitHub Pages 자동 배포 |
| [`.github/workflows/deploy-cloudrun.yml`](../../.github/workflows/deploy-cloudrun.yml) | 수동 (`workflow_dispatch`) | `ci.yml` 재호출 -> `Trivy`/`SBOM`/`SPDX` -> `@sha256` 푸시 -> `SLSA v1.0` 증명 -> `dev` 프리뷰 또는 `prod` 카나리/블루-그린 배포 |
| [`.github/workflows/rollout-control.yml`](../../.github/workflows/rollout-control.yml) | 수동 (`workflow_dispatch`) | 빌드 없이 10~20초 내 `status`, `advance`, `promote`, `cutover-green`, `abort-green`, `rollback`(`prev-stable`), `rollback-tag`(`app-prod-*`) |
| [`.github/workflows/canary-watchdog.yml`](../../.github/workflows/canary-watchdog.yml) | 매 30분, 수동 | 활성 카나리 관찰·퇴행 시 자동 롤백 + 분리 잡 인시던트 이슈 |
| [`.github/workflows/drift-check.yml`](../../.github/workflows/drift-check.yml) | 매일 09:30 KST, 수동 | 읽기 전용 `terraform plan -detailed-exitcode -lock=false` + `check_deploy_status.py` 고아 과금 자원 감사 + 분리 잡 인시던트 이슈 |
| [`.github/workflows/terraform-ref-rollback.yml`](../../.github/workflows/terraform-ref-rollback.yml) | 수동 (`workflow_dispatch`) | 이전 `infra-prod-*` 태그 읽기 전용 롤백 플랜 및 보호 자원 파괴 차단 게이트 |
