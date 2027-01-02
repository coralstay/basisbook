---
title: 'A14. 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자 액터 핸드북'
description: 'A14(플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자)의 JWT RBAC 역할(admin), 진입 워크스페이스(/hub · CLI · GitHub Actions), 담당 유즈케이스 5건, 호출 API 0건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A14. 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자

<!-- [왜] A14(플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 5건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A14의 역할 메타데이터, 유즈케이스(OPS-04, OPS-05, OPS-06, OPS-07, OPS-08), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A14 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`O1`](../slices/o1-ci-ssot-security-and-formal-gates.md) · [`O2`](../slices/o2-terraform-cost-guard-and-dual-tag-rollback.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A14` · 운영 · 플랫폼 액터 · 클러스터 `A13~A14` (`ROLE_PLATFORM_SRE`) |
| **핵심 책임** | Tier 0 Cloud Run 카나리/블루-그린 배포, 이중 서명 Git 태그 롤백(app-prod-*/infra-prod-*), 고아 과금 자원·비용 가드·거버넌스 감사 |
| **진입 워크스페이스** | `/hub · CLI · GitHub Actions` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `admin` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | 서명 커밋(`-S`) · 무우회 규칙셋(`bypass_actors: []`) · WIF 3계정 최소 권한 · TLA+/Z3 CI 게이트 |
| **담당 규모** | 유즈케이스 `5`건 (`OPS-04, OPS-05, OPS-06, OPS-07, OPS-08`) · 직접 연결 API `0`건 |

## 2. A14 담당 유즈케이스 (5건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `OPS-04` | Tier 0 Cloud Run 카나리(1->5->25->50->100%)·블루-그린(0% green) 배포 승격 및 장애 보고 | [`scripts/report_workflow_incident.py`](../../../scripts/report_workflow_incident.py) | [`scripts/test_ops_and_rollback.py`](../../../scripts/test_ops_and_rollback.py) |
| `OPS-05` | 서명 앱 태그(app-prod-*) 봉인, 10~20초 즉시 롤백 및 30분 카나리 워치독 자동 롤백 | [`scripts/app_tag_rollback.py`](../../../scripts/app_tag_rollback.py) | [`scripts/test_ops_and_rollback.py`](../../../scripts/test_ops_and_rollback.py) |
| `OPS-06` | 서명 인프라 태그(infra-prod-*) 봉인 및 격리 워크트리 terraform plan/apply 안전 롤백 | [`scripts/terraform_tag_rollback.py`](../../../scripts/terraform_tag_rollback.py) | [`scripts/test_ops_and_rollback.py`](../../../scripts/test_ops_and_rollback.py) |
| `OPS-07` | 라이브 Cloud Run 프로브·보안 헤더·고아 과금 자원 5종·월 $10 비용 가드 일간 감사 | [`scripts/check_deploy_status.py`](../../../scripts/check_deploy_status.py) | [`scripts/test_ops_and_rollback.py`](../../../scripts/test_ops_and_rollback.py) |
| `OPS-08` | 브랜치 보호·SPDX 라이선스/공급망·코드-유즈케이스 양방향 드리프트·온보딩 허브 거버넌스 검증 | [`scripts/sync_use_cases.py`](../../../scripts/sync_use_cases.py) | [`scripts/test_sync_use_cases.py`](../../../scripts/test_sync_use_cases.py) |

## 3. A14 관장 GitHub Actions 워크플로 (9건)

- [`.github/workflows/canary-watchdog.yml`](../../../.github/workflows/canary-watchdog.yml)
- [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml)
- [`.github/workflows/cost.yml`](../../../.github/workflows/cost.yml)
- [`.github/workflows/deploy-cloudrun.yml`](../../../.github/workflows/deploy-cloudrun.yml)
- [`.github/workflows/drift-check.yml`](../../../.github/workflows/drift-check.yml)
- [`.github/workflows/pages.yml`](../../../.github/workflows/pages.yml)
- [`.github/workflows/rollout-control.yml`](../../../.github/workflows/rollout-control.yml)
- [`.github/workflows/security.yml`](../../../.github/workflows/security.yml)
- [`.github/workflows/terraform-ref-rollback.yml`](../../../.github/workflows/terraform-ref-rollback.yml)

## 4. A14 연결 수직 슬라이스 및 검증 명령

- [`O1` · O1. 무우회 CI · Code-as-SSOT 양방향 잠금 · 보안 · 정형 검증 게이트](../slices/o1-ci-ssot-security-and-formal-gates.md)
- [`O2` · O2. 로컬 전용 런처 · Tier 0 $10 비용 가드 · 이중 서명 태그 롤백](../slices/o2-terraform-cost-guard-and-dual-tag-rollback.md)
- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_ops_and_rollback.py -v
PYTHONDONTWRITEBYTECODE=1 python3 -B infra/terraform/check_cost_guardrails.py && PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_ops_and_rollback.py -v
make verify-gates-and-tests
```

## 5. A14 Fail-Closed 금지 경계

- `gh pr merge --admin`, `main` 직접 푸시, `--force` 푸시, 필수 CI 검사 우회 영구 금지.
- `google_vpc_access_connector`, GPU, GKE 노드풀 등 월 `$10` 비용 가드레일 위반 리소스 추가 금지.
- CI 비정상 종료 감지 시 로컬 로그 아카이브(`~/.local/bin/ci-log-archive`) 선행 저장 없이 원인 분석·재실행 금지.

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A13` 기준 데이터 팩 · 외곽 전처리 운영자](a13-data-pack-and-prestaging-operator.md) · 다음 액터: [`A15` 일반 소비자 · 워크인·온라인 구매 고객](a15-general-consumer-and-guest.md)
