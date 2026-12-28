---
title: basisbook 사이트 신뢰성 공학(SRE) 운영 기준 명세서
description: 'Google SRE 정본 기준 4대 황금 신호, SLI/SLO(99.5%), 다중 창 소진율 경보, 오류 예산 배포 동결 정책, 속도 제한 및 복구 훈련 정본'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2026-12-28'
---

# `basisbook` 사이트 신뢰성 공학(Site Reliability Engineering) 운영 기준 명세서

<!-- [왜] settlebook 수준의 4대 황금 신호·SLI/SLO·오류 예산·소진율 경보·과부하 차단·재해 복구 훈련 기준을 Python Cloud Run 서버리스 환경에 맞게 단일 정본으로 고정한다. -->
<!-- [동작] 4대 황금 신호 계측, 4개 핵심 SLI/SLO, 다중 창 소진율 경보, 오류 예산 배포 동결 정책, FastAPI 3등급 토큰 버킷 부하 차단 기준을 명세한다. -->
<!-- [확인] infra/terraform/monitoring.tf, src/basisbook/api/security.py, tests/unit/test_api_security.py, scripts/check_deploy_status.py. -->
<!-- [한계] Tier 0 서버리스(min_instance_count=0, 월 15,000 KRW 예산) 전제 기준이며 상용 DB/워커 확장 시 Tier 1 기준을 추가한다. -->

> 관련 정본: [배포 전략](DEPLOYMENT_STRATEGY.md) · [SLA/SLO 계약](SLA_SLO_CONTRACT.md) · [장애 대응 런북](runbooks/incident-response.md) · [OWASP 보안 감사](security/owasp-audit-report.md)

## 1. 4대 황금 신호(Four Golden Signals) 계측 매핑

| 황금 신호 | 계측 원천 (`infra/terraform/monitoring.tf` · `src/basisbook/api/app.py`) | 정상 · 경고 · 위험 기준선 |
| :--- | :--- | :--- |
| **지연 시간 (`Latency`)** | `run.googleapis.com/request_latencies` (`p95`), 구조화 로그 `latency_ms` | 웜 응답 `p95 <= 500ms`, 카나리 중단 `> 4,000ms`, 5분 지속 경보 `> 4,000ms`, 콜드 스타트 `<= 5,000ms` |
| **트래픽 (`Traffic`)** | `run.googleapis.com/request_count`, `BoundedTokenBucketLimiter` `HTTP 429` | `health 300/min`, `read 120/min`, `compute 60/min`, 본문 상한 `2 MiB` (`HTTP 413`) |
| **오류 (`Errors`)** | `response_code_class="5xx"`, 로그 메트릭 `basisbook_api_severe_errors` | 카나리 5xx `> 2.0%` 즉시 중단, 5분 내 5xx `> 5건` `SEV-1`, `ERROR` 로그 `>= 3건` `SEV-1` |
| **포화도 (`Saturation`)** | `container/instance_count`, `container/memory/utilizations` (`512 MiB`) | `min=0`, `max<=3` (`tier0`), 추적 IP 테이블 상한 `10,000`개 (LRU 축출로 메모리 DoS 차단) |

## 2. 서비스 수준 지표(`SLI`) · 목표(`SLO`) · 오류 예산(`Error Budget`)

| 영역 | 서비스 수준 지표 (`SLI`) | 목표 (`SLO`) | 30일 오류 예산 | 측정·검증 수단 |
| :--- | :--- | :---: | :---: | :--- |
| **가용성 (`Availability`)** | 공개 프로브(`/`, `/health`, `/ready`, `/api/v1/capabilities`) 정상 `HTTP 200` 비율 | **`99.5%`** | `0.5%` (월 약 `216분`) | `check_deploy_status.py` · `drift-check.yml` · `Cloud Monitoring` |
| **웜 응답 지연 (`Warm Latency`)** | `basisbook-api` 계산·조회 엔드포인트 `p95` 응답 시간 | **`p95 <= 500ms`** | `p95 > 4,000ms` 구간 `< 0.5%` | `Cloud Monitoring` · `deploy/rollout.json` |
| **수치 계산 무결성 (`Numeric Integrity`)** | `Decimal` 가견적·배낭 최적화·`USALI 12판` 산출 오차 및 `PDF` 차단 정확도 | **`100.0%`** (`0원` 오차) | **오류 예산 `0원`** | `tests/unit/` 결정론·전수 대조 테스트 (`CI` 필수 게이트) |
| **비상 롤백 복구 시간 (`Rollback RTO`)** | `rollout-control.yml` (`rollback` / `rollback-tag`) 실행 후 정상 트래픽 복구 시간 | **`<= 20초`** | 초과 시 원인 분석 | `app_tag_rollback.py` · `rollout-control.yml` |

## 3. 다중 창 다중 소진율 경보 및 오류 예산 배포 동결 정책

| 경보 등급 | 소진율 (`Burn Rate`) | 장기 창 / 단기 창 | 실효 오류율 (`99.5%` SLO) | 대응 경로 |
| :--- | :---: | :---: | :---: | :--- |
| **`SEV-1` 긴급 호출** | `14.4x` | `1시간` / `5분` | `>= 7.2%` | 즉시 `rollout-control.yml` `rollback` 또는 `rollback-tag` + `Cloud Monitoring 5xx Spike` |
| **`SEV-2` 경고 호출** | `6.0x` | `6시간` / `30분` | `>= 3.0%` | `canary-watchdog.yml` 30분 자동 롤백 + `report_workflow_incident.py` 중복 방지 이슈 |
| **`SEV-3` 티켓 기록** | `1.0x` | `3일` / `6시간` | `>= 0.5%` | `drift-check.yml` 일간 감사 이슈 및 영업일 내 원인 수정 |

- **오류 예산 배포 동결 기준**:
  - 소진율 `< 50%`: **`NORMAL`** (`dev` · `canary` · `blue-green` 모두 허용)
  - 소진율 `50% ~ < 80%`: **`CANARY_ONLY`** (`blue-green` 일괄 전환 금지, `canary` 1% 시작만 허용)
  - 소진율 `>= 80%`: **`FREEZE`** (신규 기능 배포 동결, 장애 핫픽스·보안 패치·신뢰성 개선만 허용)
