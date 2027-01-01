---
title: basisbook 사이트 신뢰성 공학(SRE) 운영 기준 명세서
description: 'Google SRE 및 DORA Four Keys 기준 4대 황금 신호, SLI/SLO(99.5%), 다중 창 소진율 경보, 오류 예산 배포 동결 정책, 로컬 SQLite 백업·복원 및 Cloud Run 롤백 훈련 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# `basisbook` 사이트 신뢰성 공학(Site Reliability Engineering) 운영 기준 명세서

<!-- [왜] 4대 황금 신호, SLI/SLO, 오류 예산 배포 동결, 구조화 상관 로그, 로컬 SQLite 백업·복원 훈련, Cloud Run 롤백 훈련 및 DORA 4대 지표를 Python 로컬·서버리스 환경에 맞춰 단일 정본으로 고정한다. -->
<!-- [동작] 4대 황금 신호 계측, 핵심 SLI/SLO 4종, 다중 창 소진율 경보, 오류 예산 정책, 보존·백업 훈련, 상용 전환 체크리스트 및 DORA 4대 지표 매핑을 명세한다. -->
<!-- [확인] infra/terraform/monitoring.tf, src/basisbook/api/security.py, src/basisbook/storage/sqlite_store.py, scripts/check_deploy_status.py. -->
<!-- [한계] 현재 기본 실행은 로컬 전용(127.0.0.1:8000, 클라우드 유휴 $0)이며, Cloud Monitoring·카나리 경보는 Cloud Run 배포 활성화 시 함께 동작한다. -->

> 상위 색인: [`docs/reference/README.md`](README.md) · 배포 전략: [`../specs/DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md) · SLA/SLO 계약: [`SLA_SLO_CONTRACT.md`](SLA_SLO_CONTRACT.md) · 장애 대응 런북: [`../runbooks/incident-response.md`](../runbooks/incident-response.md) · 사후 회고 절차: [`../postmortems/PROCEDURE.md`](../postmortems/PROCEDURE.md)

## 1. 4대 황금 신호(Four Golden Signals) 계측 매핑

| 황금 신호 | 계측 원천 (`src/basisbook/api/app.py` · `infra/terraform/monitoring.tf`) | 정상 · 경고 · 위험 기준선 |
| :--- | :--- | :--- |
| **지연 시간 (`Latency`)** | 구조화 JSON 로그 `latency_ms` (`request_id`, `k_revision`), `run.googleapis.com/request_latencies` | 로컬·웜 응답 `p95 <= 500ms`, 카나리 중단 `> 4,000ms`, 5분 경보 `> 4,000ms` |
| **트래픽 (`Traffic`)** | `BoundedTokenBucketLimiter` `rate_tier` · `HTTP 429`, `run.googleapis.com/request_count` | `health 300/min`, `read 120/min`, `compute 60/min`, 본문 상한 `2 MiB` (`HTTP 413`) |
| **오류 (`Errors`)** | `status_code >= 500`, 로그 메트릭 `basisbook_api_severe_errors` | 카나리 5xx `> 2.0%` 중단, 5분 내 5xx `> 5건` `SEV-1`, `ERROR` 로그 `>= 3건` `SEV-1` |
| **포화도 (`Saturation`)** | `container/instance_count`, `memory/utilizations` (`512 MiB`), IP 테이블 크기 | `min=0`, `max<=3` (`tier0`), 추적 IP 테이블 `<= 10,000` (LRU 축출) |

## 2. 서비스 수준 지표(`SLI`) · 목표(`SLO`) · 오류 예산(`Error Budget`)

| 영역 | 서비스 수준 지표 (`SLI`) | 목표 (`SLO`) | 30일 오류 예산 | 측정·검증 수단 |
| :--- | :--- | :---: | :---: | :--- |
| **가용성 (`Availability`)** | 프로브(`/`, `/health`, `/ready`, `/api/v1/capabilities`) 정상 `HTTP 200` 비율 | **`99.5%`** | `0.5%` (월 약 `216분`) | `check_deploy_status.py` · `drift-check.yml` · `tests/e2e/` |
| **웜 응답 지연 (`Warm Latency`)** | 계산·조회 엔드포인트 `p95` 응답 시간 | **`p95 <= 500ms`** | `p95 > 4,000ms` 구간 `< 0.5%` | 구조화 로그 `latency_ms` · `Cloud Monitoring` |
| **수치·법규 무결성 (`Numeric & Compliance Integrity`)** | `Decimal` 산출 오차 `0원`, `PDF`/개인정보 `422` 차단 및 감사 해시 체인 무결성 | **`100.0%`** | **오류 예산 `0건`** | `tests/unit/`, `tests/integration/`, `verify_formal_specs.py` |
| **복구 시간 (`Recovery RTO`)** | 로컬 SQLite 백업 복원 또는 Cloud Run 서명 태그 롤백 소요 시간 | **`<= 20초`** | 초과 시 사후 회고 | `basisbook db restore`, `app_tag_rollback.py` |

## 3. 다중 창 다중 소진율 경보 및 오류 예산 배포 동결 정책

| 경보 등급 | 소진율 (`Burn Rate`) | 장기 창 / 단기 창 | 실효 오류율 (`99.5%` SLO) | 대응 경로 |
| :--- | :---: | :---: | :---: | :--- |
| **`SEV-1` 긴급 호출** | `14.4x` | `1시간` / `5분` | `>= 7.2%` | 즉시 `rollout-control.yml` `rollback`/`rollback-tag` + `docs/postmortems/PROCEDURE.md` |
| **`SEV-2` 경고 호출** | `6.0x` | `6시간` / `30분` | `>= 3.0%` | `canary-watchdog.yml` 30분 자동 롤백 + `report_workflow_incident.py` 이슈 |
| **`SEV-3` 티켓 기록** | `1.0x` | `3일` / `6시간` | `>= 0.5%` | `drift-check.yml` 일간 감사 이슈 및 영업일 내 수정 |

- **오류 예산 배포 동결 정책**:
  - 소진율 `< 50%`: **`NORMAL`** (`dev` · `canary` · `blue-green` 허용)
  - 소진율 `50% ~ < 80%`: **`CANARY_ONLY`** (`blue-green` 전환 금지, `canary 1%` 시작만 허용)
  - 소진율 `>= 80%`: **`FREEZE`** (신규 기능 배포 동결, 장애 핫픽스·보안 패치·신뢰성 개선만 허용)

## 4. 데이터 보존 · 로컬 백업/복원 훈련 · 운영 주기 (`Operational Cadence`)

| 주기 | 수행 항목 | 실행 명령 / 워크플로 |
| :--- | :--- | :--- |
| **매 Pull Request** | 정적 린트·`pyright`·커버리지·OpenAPI 호환·번들 예산·Headless Chrome E2E·Terraform·보안 스캔 | `.github/workflows/ci.yml`, `security.yml`, `cost.yml`, `codeql.yml` |
| **일간** | 로컬 SQLite 무결성 및 기준 팩 시행일 만료 점검(로컬), Cloud Run 드리프트·고아 과금 감사(클라우드 배포 시) | `make check-local-db`, `.github/workflows/drift-check.yml` |
| **주간** | 기계 검증 리포트 봉인, 운영 스냅샷, 기술 스택 링크 확인, 카오스 스위트, 통합 주간 요약 | `weekly-report.yml`, `weekly-ops-report.yml`, `weekly-email-digest.yml` |
| **월간 / 변경 전** | 로컬 SQLite 온라인 백업 및 격리 복원(`PRAGMA integrity_check` + 감사 해시 체인 검증) 훈련 | `basisbook db backup <dest>` → `basisbook db restore <src> --yes` |

## 5. DORA Four Keys 운영 지표 매핑

| DORA 지표 | `basisbook` 계측 근거 | 목표 경계 |
| :--- | :--- | :--- |
| **배포 빈도 (`Deployment Frequency`)** | `main` 병합 PR 수 및 로컬/릴리스 태그(`app-prod-*`) 빈도 | 주 1회 이상 소단위 병합 |
| **변경 리드 타임 (`Lead Time for Changes`)** | 단기 브랜치 커밋 ~ `main` Squash 병합 소요 시간 | `< 1일` (3~5파일 슬라이스 분할) |
| **변경 실패율 (`Change Failure Rate`)** | `rollout-control.yml` 롤백 + `SEV-1`/`SEV-2` 사후 회고 비율 | `< 5%` |
| **서비스 복구 시간 (`MTTR`)** | 서명 태그 롤백(`<= 20초`) · 로컬 백업 복원(`<= 5초`) | `<= 15분` (`SEV-1`) |
