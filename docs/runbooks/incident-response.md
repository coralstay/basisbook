---
title: basisbook 운영 장애 대응 아키텍처 및 런북
description: 'Google Cloud Run v2 서버리스·이중 Git 태그 롤백(app-prod/infra-prod)·WIF 3계정·드리프트 및 고아 과금 자원 5대 장애 대응 표준 런북'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2026-12-28'
---

# `basisbook` 운영 장애 대응 아키텍처 및 런북

<!-- [왜] 장애 시 감이나 즉흥 명령이 아니라 심각도(SEV-1~3)·결정 트리·검증된 태그 롤백 명령으로 10~20초 내에 서비스를 복구하기 위한 운영 정본이다. -->
<!-- [동작] 심각도 표, 결정 트리 Mermaid, 5대 장애 시나리오별 진단·복구·종료 판정 체크리스트를 제공한다. -->
<!-- [확인] scripts/test_ops_and_rollback.py, scripts/report_workflow_incident.py, ~/githubs/bin/source-header lint --strict. -->
<!-- [한계] 이메일·외부 메신저 알림은 운영자가 GCP_ALERT_EMAIL 또는 ALERT_WEBHOOK_URL 시크릿을 등록해야 활성화된다. -->

## 1. 심각도(`Severity`) 및 목표 복구 시간(`RTO`) · 시점(`RPO`)

| 심각도 | 판정 기준 | 1차 완화 목표 | 목표 복구 시간 (`RTO`) | 우선 제어 경로 |
| :--- | :--- | :---: | :---: | :--- |
| **`SEV-1`** | `basisbook-api` 전면 중단(`5xx > 5건/5분`), 수치 계산 오차·`PDF` 차단 우회, 자격 증명 유출 | `<= 5분` | `<= 15분` *(태그 롤백 `10~20초`)* | `rollout-control.yml` (`production-rollback` 즉시 실행) |
| **`SEV-2`** | 카나리 퇴행(`오류율 > 2%` 또는 `p95 > 4s`), 라이브 프로브 실패, 고아 과금 자원 발견 | `<= 15분` | `<= 1시간` | `canary-watchdog.yml` 자동 롤백 · `check_deploy_status.py` |
| **`SEV-3`** | `drift-check.yml` `PLAN_RC: 2`(구성 드리프트), 온보딩 동기화 실패 | 영업일 내 | 영업일 `1일` 이내 | `drift-check.yml` · `terraform_tag_rollback.py` |

## 2. 장애 대응 결정 트리

```mermaid
flowchart TD
    DETECT["탐지: Cloud Monitoring · canary-watchdog(30분) · drift-check(일간)"] --> DEPLOY{"최근 배포·전환 직후 이상인가?"}
    DEPLOY -->|예 · green 0% 대기 중| ABORT["rollout-control.yml: action=abort-green"]
    DEPLOY -->|예 · 운영 트래픽 이상| RB_APP["rollout-control.yml: action=rollback 또는 action=rollback-tag (10~20초 복구)"]
    DEPLOY -->|아니오| INFRA{"Terraform 인프라·드리프트 이상인가?"}
    INFRA -->|예| RB_INFRA["terraform-ref-rollback.yml(플랜 안전성) -> terraform_tag_rollback.py apply"]
    INFRA -->|아니오| AUDIT["check_deploy_status.py · check_branch_protection.py 원인 격리"]
    ABORT --> VERIFY["종료 판정: 프로브 4종 HTTP 200 · PLAN_RC=0 · 고아 자원 0건"]
    RB_APP --> VERIFY
    RB_INFRA --> VERIFY
    AUDIT --> VERIFY
```

## 3. 5대 핵심 장애 시나리오별 표준 복구 절차

### 시나리오 1. Cloud Run 배포 이상 (카나리 퇴행 · 블루-그린 전환 직후 `HTTP 5xx` 급증)
1. 현재 트래픽·태그 확인:
   ```bash
   gh workflow run rollout-control.yml --ref main -f action=status
   ```
2. `green` 스테이징 단계 이상 시(운영 `100%` 무영향):
   ```bash
   gh workflow run rollout-control.yml --ref main -f action=abort-green
   ```
3. 운영 트래픽 즉시 복구 (`prev-stable` 자동 복구 또는 특정 서명 앱 태그 지정 복구):
   ```bash
   # 직전 안정 리비전으로 10~20초 내 즉시 복구
   gh workflow run rollout-control.yml --ref main -f action=rollback -f tier=api

   # 임의의 과거 정상 서명 태그(app-prod-YYYYMMDD-N)로 정확히 복구
   gh workflow run rollout-control.yml --ref main -f action=rollback-tag -f target_app_tag=app-prod-20261228-1
   ```

### 시나리오 2. Terraform 인프라 오변경 · 이전 기준점 태그(`infra-prod-*`) 롤백
1. 읽기 전용 롤백 플랜 및 보호 자원 파괴 차단 게이트 실행:
   ```bash
   gh workflow run terraform-ref-rollback.yml --ref main -f target_ref=infra-prod-20261228-1
   ```
2. `SAFE_TO_APPLY` 판정 확인 후 운영자 로컬에서 격리 `git worktree` 적용 및 사후 `PLAN_RC=0` 검증:
   ```bash
   python3 scripts/terraform_tag_rollback.py apply --ref infra-prod-20261228-1 --confirm-ref infra-prod-20261228-1
   ```

### 시나리오 3. 과도한 트래픽 · `HTTP 429`/`413` 급증
- `basisbook-api`의 3등급 토큰 버킷(`BoundedTokenBucketLimiter`)과 `2 MiB` 본문 상한이 정상 동작해 인스턴스·메모리를 보호하고 있는지 구조화 로그(`rate_tier`, `status_code`)로 확인한다.

### 시나리오 4. Workload Identity Federation 인증 실패 · GitHub 보호 규칙 드리프트
- `python3 scripts/check_branch_protection.py`로 `main` 보호 규칙 및 `production` 필수 리뷰어 상태를 점검한다.
- `infra/terraform/iam_wif.tf`의 `attribute_condition`과 GitHub Environment(`development`, `production`, `production-rollback`) 일치 여부를 확인한다.

### 시나리오 5. 일간 드리프트(`PLAN_RC=2`) 또는 고아 과금 자원 발견
- `python3 scripts/check_deploy_status.py --project basisbook-coralstay --region asia-northeast3`로 GKE·고정 IP·포워딩 규칙·VPC 커넥터·Cloud SQL 고아 자원 `0건`을 확인하고, 수동 변경분은 Terraform 코드에 정합화한다.

## 4. 종료 판정 4항목 (이슈 수동 종료 전 필수 확인)
1. `check_deploy_status.py` 프로브 4종(`/`, `/health`, `/ready`, `/api/v1/capabilities`) 모두 `HTTP 200` 및 `X-Content-Type-Options: nosniff` 확인
2. 고아 과금 자원 `0건`, `min_instances=0`, `cpu_throttling=true` 확인
3. `drift-check.yml` `PLAN_RC=0` 확인
4. 원인·재발 방지 회귀 테스트를 Pull Request로 반영 후 인시던트 이슈 종료
