---
title: basisbook 배포 전략 — 서버리스 카나리 · 블루-그린 · 이중 서명 Git 태그 롤백 명세
description: 'Google Cloud Run v2 스케일-투-제로 배포, 불변 @sha256·SLSA v1.0, WIF 3계정 최소 권한, app-prod-* 및 infra-prod-* 이중 태그 롤백 단일 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# `basisbook` 배포 전략 — 서버리스 카나리 · 블루-그린 · 이중 태그 롤백 명세

<!-- [왜] 애플리케이션(Cloud Run)과 인프라(Terraform)의 배포·승인·롤백 경로를 단일 정본으로 고정해 전면 배포 장애와 비가역 인프라 파괴를 동시에 차단한다. -->
<!-- [동작] Why·How·Verify·Limit 구조로 dev 프리뷰, prod 카나리(1%->5%->25%->50%->100%), prod 블루-그린(0% green), 이중 서명 태그 롤백(app-prod-* / infra-prod-*), WIF 3계정 권한 경계를 명세한다. -->
<!-- [확인] scripts/test_ops_and_rollback.py, ~/githubs/bin/actionlint, ~/githubs/bin/docsync check --strict. -->
<!-- [한계] 월 실부담 $10(15,000 KRW) 이하 Tier 0 서버리스 구성 기준이며 상용 고가용성 전환 시 SLA_SLO_CONTRACT.md의 Tier 1 기준을 적용한다. -->

> 연계 운영 정본: [SRE 운영 기준 명세서](../reference/SRE_OPERATIONS_STANDARD.md) · [SLA/SLO 및 용량 계약](../reference/SLA_SLO_CONTRACT.md) · [장애 대응 런북](../runbooks/incident-response.md) · [CI/CD 운영 가이드](../runbooks/cicd-and-code-review.md) · [OWASP 보안 감사](../security/owasp-audit-report.md)

## 1. 왜 이 전략이 필요한가 (`Why`)

1. **전면 배포 위험 차단 및 10~20초 즉시 복구**: 배포 직후 오류·지연·회귀가 발생해도 재빌드 없이 직전 안정 리비전(`prev-stable`) 또는 임의의 과거 서명 릴리스 태그(`app-prod-YYYYMMDD-N`)로 10~20초 안에 복구할 수 있어야 한다.
2. **애플리케이션 롤백과 인프라 롤백의 엄격한 분리**: Cloud Run 리비전 롤백(`app-prod-*`)과 Terraform 상태 롤백(`infra-prod-*`)을 혼용하면 Artifact Registry·Workload Identity Federation 풀 같은 제어 평면 자원이 파괴될 수 있으므로 태그 네임스페이스와 안전성 게이트를 물리적으로 분리한다.
3. **월 `$0~$10` 서버리스 비용 가드 유지**: `min_instance_count=0`, `cpu_idle=true`, `max_instance_count<=3`, VPC Access Connector 미사용 원칙 아래 추가 인프라 비용 `$0`으로 카나리·블루-그린·태그 롤백을 모두 달성한다.

## 2. 어떻게 동작하는가 (`How`)

```mermaid
flowchart TD
    PR["단기 브랜치 PR -> main Squash 병합 (서명 필수)"] --> CI["ci.yml · security.yml · cost.yml (전 게이트 통과 필수)"]
    CI --> DISPATCH["수동 배포: deploy-cloudrun.yml (dev / prod)"]
    DISPATCH --> GATE{"GitHub Environment: production (coralstay 승인 필수)"}
    GATE -->|승인| BUILD["Docker 빌드 -> Trivy CVE -> CycloneDX SBOM -> SPDX 라이선스 -> @sha256 푸시 -> SLSA v1.0 증명"]
    BUILD -->|blue-green| GREEN["0% green 태그 스테이징 + 15/15 합성 프로브"]
    BUILD -->|canary| CANARY["coralstay/canary-rollout-lab 1% 개방 + 60s 관찰"]
    GREEN --> CUT["rollout-control.yml: cutover-green (production 승인) -> green=100%, blue=prev-stable"]
    CANARY --> ADV["rollout-control.yml: advance/promote (production 승인)"]
    CUT --> TAG_APP["서명 앱 태그 봉인: app-prod-YYYYMMDD-N (revision + @sha256)"]
    CUT -->|장애| RB_APP["rollout-control.yml (production-rollback 즉시 실행): rollback 또는 rollback-tag"]
```

### 2.1 이중 서명 Git 태그 롤백 계약 (`app-prod-*` vs `infra-prod-*`)

| 구분 | 애플리케이션 태그 (`app-prod-YYYYMMDD-N`) | 인프라 기준점 태그 (`infra-prod-YYYYMMDD-N`) |
| :--- | :--- | :--- |
| **관리 도구** | [`scripts/app_tag_rollback.py`](../../scripts/app_tag_rollback.py) · [`.github/workflows/rollout-control.yml`](../../.github/workflows/rollout-control.yml) | [`scripts/terraform_tag_rollback.py`](../../scripts/terraform_tag_rollback.py) · [`scripts/check_terraform_plan_safety.py`](../../scripts/check_terraform_plan_safety.py) · [`.github/workflows/terraform-ref-rollback.yml`](../../.github/workflows/terraform-ref-rollback.yml) |
| **봉인 내용** | 서명 주석 안에 Cloud Run `revision`, 불변 `@sha256` 다이제스트, `service`, `region`, `commit_sha` JSON 기록 | 깨끗한 `main` 작업 트리 및 `PLAN_RC=0` 확인 후 `infra/terraform/` 시점을 서명 태그로 고정 |
| **교차 오입력 차단** | `infra-prod-*` 입력 시 즉시 거부(`ValueError`) | `app-prod-*` 입력 시 즉시 거부(`ValueError`) |
| **실행 방식** | `production-rollback` 환경에서 10~20초 내 `update-traffic` 100% 전환 (`prev-stable` 보존) | 임시 격리 `git worktree`에서 `terraform plan` -> 파괴적·보호 자원 안전성 게이트 통과 시 로컬 운영자가 동일 `.tfplan` 적용 -> 사후 `PLAN_RC=0` 확인 -> `finally` 워크트리 삭제 |

### 2.2 최소 권한 Workload Identity Federation 3계정 분리 (`infra/terraform/iam_wif.tf`)

| 서비스 계정 | 허용 OIDC 주체 | 부여 권한 | 명시적 차단 |
| :--- | :--- | :--- | :--- |
| `basisbook-ci-deployer` | `environment:production`, `environment:development` (`main` 전용) | `artifactregistry.writer`, `run.admin`, `monitoring.viewer`, `actAs(api-runtime)` | Terraform 상태 버킷·IAM·프로젝트 변경 불가 |
| `basisbook-ci-rollback` | `environment:production-rollback`, `canary-watchdog.yml@refs/heads/main` | 커스텀 `basisbookCloudRunTrafficOperator`(트래픽 전환만), `monitoring.viewer`, `artifactregistry.reader` | 서비스 생성/삭제·이미지 푸시·IAM 변경 불가 |
| `basisbook-ci-drift-ro` | `drift-check.yml`, `rollout-control.yml`, `terraform-ref-rollback.yml` (`main` 전용) | 읽기 전용 뷰어 + `tfstate` `objectViewer` + `billing.viewer` | 쓰기·배포 권한 `0건` |

## 3. 무엇으로 확인하는가 (`Verify`)

```bash
# 1. 오프라인 롤백·비용·라이선스·브랜치 보호·Terraform 목(mock) 단위 테스트 10종·TFLint
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_ops_and_rollback.py -v
make test-terraform-unit && make lint-terraform-tflint
python3 -B scripts/check_prod_cutover_readiness.py --json && python3 -B scripts/live_pricing.py --mode tier0 --markdown

# 2. 라이브 Cloud Run 상태·고아 과금 자원·보안 헤더 감사
python3 scripts/check_deploy_status.py --project basisbook-coralstay --region asia-northeast3

# 3. 서명 앱 태그 롤백 (드라이런 -> 실행)
python3 scripts/app_tag_rollback.py rollback --tag app-prod-20261228-1
gh workflow run rollout-control.yml --ref main -f action=rollback-tag -f target_app_tag=app-prod-20261228-1

# 4. 서명 인프라 태그 롤백 플랜 (읽기 전용 워크플로 또는 로컬 격리 worktree)
gh workflow run terraform-ref-rollback.yml --ref main -f target_ref=infra-prod-20261228-1
python3 scripts/terraform_tag_rollback.py plan --ref infra-prod-20261228-1
```

## 4. 적용 경계와 한계 (`Limit`)

- GitHub Actions에는 최소 권한 원칙상 Terraform 쓰기 권한을 부여하지 않으며, `terraform-ref-rollback.yml`은 읽기 전용 플랜과 파괴적 변경 차단 게이트만 실행한다. 실제 인프라 롤백 적용은 로컬 운영자가 `terraform_tag_rollback.py apply --ref <tag> --confirm-ref <tag>`로 수행한다.
- Cloud Run 과거 리비전이 보관 한도를 넘어 정리된 경우, `app_tag_rollback.py`는 다이제스트 불일치 시 맹목 전환을 차단하고 태그에 기록된 불변 `@sha256` 이미지 재기동을 안내한다.
