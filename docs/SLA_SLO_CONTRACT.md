---
title: basisbook 서비스 수준 계약(SLA)·목표(SLO) 및 용량 한계 명세서
description: 'Tier 0 서버리스($0~$10)와 Tier 1 상용 표준 간 가용성 상한, 리틀의 법칙 용량 한계, 스케일 기준을 분리 고정한 계약 정본'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2026-12-28'
---

# `basisbook` 서비스 수준 계약(`SLA`) · 목표(`SLO`) 및 용량 한계 명세서

<!-- [왜] 하위 클라우드 인프라가 보증하는 가용성 상한과 애플리케이션 속도 제한·CPU/메모리 용량 한계를 분리해 과장된 약속을 방지하고 상용 확장 트리거를 정량화한다. -->
<!-- [동작] Tier 0(현행 서버리스) vs Tier 1(상용 표준) 등급 비교, 계층별 병목·리틀의 법칙 용량 한계, 4단계 확장 트리거를 명세한다. -->
<!-- [확인] infra/terraform/cloudrun.tf, src/basisbook/api/security.py, infra/terraform/check_cost_guardrails.py. -->
<!-- [한계] Tier 1 상용 수치는 Google Cloud Run 공식 SLA(99.95%) 기반 이론 산출치이며 상용 부하 실측은 별도 k6 검증 후 갱신한다. -->

## 1. 서비스 등급 경계 (`Tier 0` 현행 vs `Tier 1` 상용)

| 구분 | Tier 0: 서버리스 운영 기준선 (현행 배포) | Tier 1: 상용 Standard (확장 예정) |
| :--- | :--- | :--- |
| **목적 · 계약 성격** | 실시간 API 검증 · 자동화 · 월 실부담 `$0~$10` 유지 (`Best-Effort`, 외부 상용 SLA 미적용) | 고객사 실운영 표준 계약 (상용 SLA 적용) |
| **Cloud Run v2 구성** | `min=0, max=3`, `1 vCPU / 512 MiB`, `cpu_idle=true`, 동시성 `32` | `min=1+, max=10`, `2 vCPU / 1~2 GiB`, `cpu_idle=false`, `Cloud Armor` |
| **영속 저장소** | 상태 비저장 순수 `Decimal` 코어 (`$0/월`) | `PostgreSQL 16+` (`REGIONAL HA`) + `pgvector` + `MinIO/GCS` (`SHA-256`) |
| **하위 인프라 SLA 상한** | Google Cloud Run `99.95%` (단, `min=0` 콜드 스타트 허용) | `99.85%` (`Cloud Run × Cloud SQL HA × Secret Manager`) |
| **내부 운영 SLO / 외부 SLA** | 내부 SLO `99.50%` / 외부 SLA 미적용 | 내부 SLO `99.80%` / 외부 SLA `99.50%` |

## 2. 계층별 병목 및 리틀의 법칙(`L = λ × W`) 수용 한계

| 계층 | 현행 Tier 0 설정 (코드 정본) | 실질 수용 한계 | 과부하 방어선 |
| :--- | :--- | :--- | :--- |
| **애플리케이션 속도 제한** (`src/basisbook/api/security.py`) | IP당 `health 300/min`, `read 120/min`(버스트 `30`), `compute 60/min`(버스트 `15`), IP 상한 `10,000` | 단일 클라이언트당 계산 `1 req/s`, 조회 `2 req/s` | 초과 시 `HTTP 429` + `Retry-After` 즉시 반환 |
| **요청 본문 상한** (`src/basisbook/api/app.py`) | `MAX_REQUEST_BODY_BYTES = 2 MiB` | 대용량 파일 DoS 원천 차단 | 초과 시 `HTTP 413` 즉시 차단 |
| **Cloud Run v2 컴퓨트** (`infra/terraform/cloudrun.tf`) | `max=3` × `concurrency=32` = 동시 요청 `96건` (평균 처리 `W = 20ms` 기준 이론 상한 `~150+ req/s` per vCPU) | Python 3.12 콜드 스타트 `~1~2초`, 웜 계산 `5~30ms` | `timeout=60s`, `max=3` 상한으로 비용 폭주 차단 |
| **배낭 최적화 알고리즘** (`budget_optimizer/optimizer.py`) | 요청 `<= 50건` (`BudgetOptimizeRequest`), `20항목 × 3옵션` 실측 `< 250ms` | 단일 요청당 다항 시간 결정론적 종료 | Pydantic 길이 제한(`max_length=50`)으로 CPU 점유 상한 강제 |
