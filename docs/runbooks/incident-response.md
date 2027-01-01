---
title: basisbook 운영 장애 대응 아키텍처 및 런북
description: '로컬 SQLite 3 손상·변조 복원, Google Cloud Run v2 서버리스·이중 태그 롤백(app-prod/infra-prod)·WIF 3계정·드리프트·고아 과금 자원 6대 장애 대응 표준 런북'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# `basisbook` 운영 장애 대응 아키텍처 및 런북

<!-- [왜] 로컬 SQLite 3 손상이나 클라우드 배포·인프라 이상 발생 시 감이나 즉흥 명령이 아니라 심각도(SEV-1~3)·결정 트리·검증된 백업 복원 및 10~20초 태그 롤백 명령으로 즉시 복구하기 위한 정본이다. -->
<!-- [동작] 심각도 표, 결정 트리 Mermaid, 3AM 10초 대응표, 6대 장애 시나리오별 진단·복구 명령, 종료 판정 4항목 및 사후 회고 연계를 명세한다. -->
<!-- [확인] scripts/test_ops_and_rollback.py, tests/unit/test_local_sqlite_storage.py, scripts/report_workflow_incident.py, ~/githubs/bin/source-header lint --strict .. -->
<!-- [한계] 이메일·외부 웹훅 알림은 운영자가 시크릿을 설정한 경우에만 외부 발송된다. -->

> 상위 색인: [`docs/runbooks/README.md`](README.md) · 사후 회고 절차: [`docs/postmortems/PROCEDURE.md`](../postmortems/PROCEDURE.md) · SRE 운영 기준: [`docs/reference/SRE_OPERATIONS_STANDARD.md`](../reference/SRE_OPERATIONS_STANDARD.md) · 배포 전략: [`docs/specs/DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md)

## 1. 심각도(`Severity`) 및 10초 즉시 대응표

| 심각도 | 판정 기준 | 1차 완화 목표 | 목표 복구 시간 (`RTO`) | 10초 즉시 명령 |
| :--- | :--- | :---: | :---: | :--- |
| **`SEV-1`** | 로컬 DB 해시 체인 변조·손상, 수치 계산 오차·`PDF`/개인정보 차단 우회, `basisbook-api` 전면 중단(`5xx > 5건/5분`), 비밀 유출 | `<= 5분` | `<= 15분` *(복원/롤백 `10~20초`)* | `basisbook db restore <backup> --yes` 또는 `gh workflow run rollout-control.yml --ref main -f action=rollback` |
| **`SEV-2`** | 카나리 퇴행(`5xx > 2%` 또는 `p95 > 4s`), 라이브 프로브 실패, 고아 과금 자원 발견 | `<= 15분` | `<= 1시간` | `canary-watchdog.yml` 자동 롤백 · `python3 scripts/check_deploy_status.py` |
| **`SEV-3`** | `drift-check.yml` `PLAN_RC=2`, 기준 팩 시행일 만료, 온보딩 동기화 실패 | 영업일 내 | 영업일 `1일` | `basisbook ref-packs audit` · `terraform_tag_rollback.py plan` |

## 2. 장애 대응 결정 트리

```mermaid
flowchart TD
    DETECT["탐지: 로컬 check-local-db · Cloud Monitoring · canary-watchdog(30분) · drift-check(일간)"] --> LOCAL{"로컬 SQLite 3 손상·변조인가?"}
    LOCAL -->|예| RESTORE["basisbook db restore <검증된 백업> --yes (PRAGMA integrity_check + 해시 체인 검증)"]
    LOCAL -->|아니오| DEPLOY{"최근 배포·전환 직후 이상인가?"}
    DEPLOY -->|예 · green 0% 대기 중| ABORT["rollout-control.yml: action=abort-green"]
    DEPLOY -->|예 · 운영 트래픽 이상| RB_APP["rollout-control.yml: action=rollback 또는 rollback-tag (10~20초 복구)"]
    DEPLOY -->|아니오| INFRA{"Terraform 인프라·드리프트 이상인가?"}
    INFRA -->|예| RB_INFRA["terraform-ref-rollback.yml(플랜 안전성) -> terraform_tag_rollback.py apply"]
    INFRA -->|아니오| AUDIT["check_deploy_status.py · check_branch_protection.py 원인 격리"]
    RESTORE --> VERIFY["종료 판정 4항목 확인 + SEV-1/2 사후 회고(PROCEDURE.md)"]
    ABORT --> VERIFY
    RB_APP --> VERIFY
    RB_INFRA --> VERIFY
    AUDIT --> VERIFY
```

## 3. 6대 핵심 장애 시나리오별 표준 복구 절차

### 시나리오 1. 로컬 `SQLite 3` 파일 손상 · 감사 해시 체인 불일치 (`chain_valid=false`)
1. 현재 상태 확인 및 기존 손상 파일 보존:
   ```bash
   make check-local-db
   cp ~/.local/share/basisbook/basisbook.db ~/Library/Logs/basisbook-corrupt-$(date +%Y%m%d%H%M%S).db
   ```
2. 직전 검증된 백업에서 무결성·해시 체인 사전 검증 후 복원:
   ```bash
   PYTHONPATH=src python3 -B -m basisbook.cli db restore <검증된_백업_경로.db> --yes
   make check-local-db
   ```

### 시나리오 2. Cloud Run 배포 이상 (카나리 퇴행 · 블루-그린 전환 직후 `HTTP 5xx` 급증)
```bash
gh workflow run rollout-control.yml --ref main -f action=status
gh workflow run rollout-control.yml --ref main -f action=rollback -f tier=api
gh workflow run rollout-control.yml --ref main -f action=rollback-tag -f target_app_tag=app-prod-20261228-1
```

### 시나리오 3. Terraform 인프라 오변경 · 이전 기준점 태그(`infra-prod-*`) 롤백
```bash
gh workflow run terraform-ref-rollback.yml --ref main -f target_ref=infra-prod-20261228-1
python3 scripts/terraform_tag_rollback.py apply --ref infra-prod-20261228-1 --confirm-ref infra-prod-20261228-1
```

### 시나리오 4. 과도한 트래픽 · `HTTP 429`/`413` 급증
- `BoundedTokenBucketLimiter` (`10,000 IP` LRU)와 `2 MiB` 본문 상한이 정상 동작해 인스턴스를 보호하는지 JSON 로그(`rate_tier`, `status_code`, `request_id`)로 확인한다.

### 시나리오 5. Workload Identity Federation 인증 실패 · GitHub 보호 규칙 드리프트
- `python3 scripts/check_branch_protection.py`로 `main` 규칙셋(`bypass_actors: []`) 및 `production` 필수 리뷰어 상태를 점검한다.

### 시나리오 6. 일간 드리프트(`PLAN_RC=2`) 또는 고아 과금 자원 발견
- `python3 scripts/check_deploy_status.py --project basisbook-coralstay --region asia-northeast3`로 고아 자원 `0건`을 확인하고, CI 실패 시 즉시 `~/.local/bin/ci-log-archive --repo coralstay/basisbook --run <run_id>`를 실행한다.

## 4. 종료 판정 4항목 및 사후 회고 연계
1. 로컬 모드: `make check-local-db` (`is_audit_chain_valid=true`, `schema_version=2`) + `make test-integration-api` + `make test-e2e-browser` 통과
2. 클라우드 모드(활성 시): `check_deploy_status.py` 프로브 4종 `HTTP 200`, 고아 자원 `0건`, `drift-check.yml` `PLAN_RC=0`
3. 재발 방지 회귀 테스트 Pull Request 병합 완료
4. `SEV-1`·`SEV-2`는 종료 후 48시간 이내 [`docs/postmortems/PROCEDURE.md`](../postmortems/PROCEDURE.md)에 따라 자족형 사후 회고 서류 작성
