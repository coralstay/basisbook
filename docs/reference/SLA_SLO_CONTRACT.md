---
title: basisbook 서비스 수준 계약(SLA)·목표(SLO) 및 용량 한계 명세서
description: '로컬 전용 기본 실행($0), Tier 0 서버리스($0~$10), Tier 1 상용 표준 간 가용성 상한, 합성 직렬 가용성 산출, 리틀의 법칙 용량 한계, 심각도 응답 SLA 및 전환 임계치 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# `basisbook` 서비스 수준 계약(`SLA`) · 목표(`SLO`) 및 용량 한계 명세서

<!-- [왜] 로컬 전용 실행 환경과 선택적 클라우드 서버리스(Tier 0/Tier 1)가 보증할 수 있는 가용성 상한·속도 제한·연산 용량 한계를 정량 분리해 과장된 약속을 방지하고 확장 전환 임계치를 고정한다. -->
<!-- [동작] 로컬 전용 vs Tier 0 vs Tier 1 등급 비교표, 직렬 합성 가용성 계산, 리틀의 법칙 계층별 수용 한계, 심각도별 대응 SLA 및 제외 사유를 명세한다. -->
<!-- [확인] infra/terraform/cloudrun.tf, src/basisbook/api/security.py, src/basisbook/storage/sqlite_store.py, infra/terraform/check_cost_guardrails.py. -->
<!-- [한계] 현행 실행 기준은 로컬 전용(127.0.0.1:8000, 외부 상용 SLA 미적용)이며, Tier 1 상용 수치는 Google Cloud Run·Cloud SQL 공식 SLA 기반 이론 상한치로 실제 전환 전 부하 실측이 필요하다. -->

> 상위 색인: [`docs/reference/README.md`](README.md) · SRE 운영 기준: [`SRE_OPERATIONS_STANDARD.md`](SRE_OPERATIONS_STANDARD.md) · 배포 전략: [`../specs/DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md) · 과부하 전략: [`../specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md`](../specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md)

## 1. 서비스 등급 경계 (`Local-Only` 기본 vs `Tier 0` 유휴 vs `Tier 1` 상용)

| 구분 | 로컬 전용 모드 (현행 기본 실행) | Tier 0: 서버리스 기준선 (클라우드 유휴) | Tier 1: 상용 Standard (향후 확장) |
| :--- | :--- | :--- | :--- |
| **목적 · 계약 성격** | 개인·법인 로컬 `127.0.0.1:8000` 정밀 계산·시나리오 비교·감사(`$0/월`, 외부 SLA 미적용) | 검증·시연용 Cloud Run v2 서버리스(`$0~$10/월`, `Best-Effort`) | 고객사 다중 테넌트 실운영 표준 계약 (상용 SLA 적용) |
| **컴퓨트 구성** | 로컬 `Python 3.14` + `uvicorn` (`127.0.0.1` 루프백 전용) | `Cloud Run v2` `min=0, max<=3`, `1 vCPU / 512 MiB`, `cpu_idle=true`, 동시성 `32` | `Cloud Run v2` `min>=2, max=10`, `2 vCPU / 1~2 GiB`, `cpu_idle=false`, `Cloud Armor WAF` |
| **영속 저장소** | 로컬 `SQLite 3` (`WAL`, `schema v2`, `0700/0600`, `SHA-256` 해시 체인) | 상태 비저장 순수 `Decimal` 코어 (`$0/월`) | `Cloud SQL PostgreSQL` (`REGIONAL HA`, `PITR`) + `pgvector` + `GCS WORM` |
| **직렬 인프라 SLA 상한** | 호스트 OS·디스크 의존 (로컬 백업·복원 CLI 제공) | Google Cloud Run `99.95%` (콜드 스타트 허용) | `99.95% × 99.95% × 99.95% ≈ 99.85%` |
| **내부 SLO / 외부 SLA** | 로컬 결정론 정확도 `100.0%` (`0원` 오차) | 내부 SLO `99.50%` / 외부 SLA 미적용 | 내부 SLO `99.80%` / 외부 SLA `99.50%` |

## 2. 계층별 병목 및 리틀의 법칙(`L = λ × W`) 수용 한계

| 계층 | 현행 코드 정본 설정 | 실질 수용 한계 | 과부하 · 장애 방어선 |
| :--- | :--- | :--- | :--- |
| **애플리케이션 속도 제한** (`src/basisbook/api/security.py`) | IP당 `health 300/min`, `read 120/min`(버스트 `30`), `compute 60/min`(버스트 `15`), IP 상한 `10,000` | 단일 클라이언트당 계산 `1 req/s`, 조회 `2 req/s` | 초과 시 `HTTP 429` + `Retry-After` 즉시 반환, LRU 축출 |
| **요청 본문 상한** (`src/basisbook/api/app.py`) | `MAX_REQUEST_BODY_BYTES = 2 MiB` | 초대형 업로드 메모리 고갈 차단 | 초과 시 `HTTP 413` 즉시 차단 |
| **로컬 `SQLite 3` 저장소** (`src/basisbook/storage/sqlite_store.py`) | `journal_mode=WAL`, `synchronous=FULL`, `busy_timeout=5000ms` | 단일 호스트 동시 읽기 다수 + 직렬 쓰기 수백 tx/s | `PRAGMA integrity_check` + 감사 해시 체인 검증 복원 |
| **배낭 최적화 알고리즘** (`budget_optimizer/optimizer.py`) | 요청 `<= 50건` (`BudgetOptimizeRequest`), `20항목 × 3옵션` 실측 `< 250ms` | 다항 시간 결정론적 종료 보장 | Pydantic 길이 제한(`max_length=50`)으로 CPU 폭주 차단 |
| **Cloud Run v2 컴퓨트** (`infra/terraform/cloudrun.tf`) | `max=3` × `concurrency=32` = 동시 요청 `96건` (`W = 20ms` 기준 `~150+ req/s/vCPU`) | Python 3.14 콜드 스타트 `~1~2초`, 웜 계산 `5~30ms` | `timeout=60s`, `max<=3` 상한으로 비용 폭주 차단 |

## 3. 심각도별 대응 목표 및 상용 전환(`Tier 0 -> Tier 1`) 트리거

| 심각도 | 정의 | 1차 인지 · 완화 목표 | 목표 복구 시간 (`RTO`) | 우선 제어 경로 |
| :---: | :--- | :---: | :---: | :--- |
| **`SEV-1`** | 전면 가용성 중단(`5xx > 5건/5분`), `Decimal` 오차 또는 `PDF`/개인정보 차단 우회, 비밀 유출 | `<= 5분` | `<= 15분` *(태그 롤백 `10~20초`)* | `rollout-control.yml` `rollback` / `rollback-tag` |
| **`SEV-2`** | 카나리 퇴행(`5xx > 2%` 또는 `p95 > 4s`), 라이브 프로브 실패, 고아 과금 자원 탐지 | `<= 15분` | `<= 1시간` | `canary-watchdog.yml` 자동 롤백 · `check_deploy_status.py` |
| **`SEV-3`** | `drift-check.yml` `PLAN_RC=2`, 기준 팩 만료 임박, 문서·온보딩 동기화 실패 | 영업일 내 | 영업일 `1일` | `terraform_tag_rollback.py` · `basisbook ref-packs audit` |

- **Tier 1 전환 임계치**: ① 외부 고객사 상용 SLA(`99.5%`) 계약 체결, ② `p95` 콜드 스타트 `<= 2s` 요구(`min_instance_count >= 2` 필요), ③ 다중 사용자 동시 쓰기 영속화(`SQLite` 단일 호스트 한계 초과 -> `PostgreSQL HA`), ④ 월간 예산 한도 `$10 -> $150+` 운영자 명시 승인.
- **SLA 제외 경계 (`ISO/IEC 20000-1` 기준)**: ① 사용자 로컬 장비·전원·디스크 장애, ② 사전 공지된 유지보수 창, ③ 사용자가 입력한 비정형/미검증 단가 가정 오류(15개 국가 전문자격사 최종 검토 영역), ④ 외부 공표 기관 원천 사이트 장애.
