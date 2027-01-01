---
title: basisbook 카오스 엔지니어링 개념 · 산업 사례 · 도구 생태계 참고 가이드
description: 'Principles of Chaos Engineering 본래 개념, 결함 주입 회귀 안전망과의 구분, 6대 산업 사례, 10종 도구 분류 및 basisbook 로컬·CI 적용 경계 참고 가이드'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 카오스 엔지니어링 개념 · 산업 사례 · 도구 생태계 참고 가이드

<!-- [왜] 카오스 엔지니어링(미지의 약점 탐색)과 결함 주입 회귀 테스트(이미 아는 장애의 재발 차단)를 혼동하지 않고, 1차 표준과 산업 사례에 근거해 basisbook 로컬·CI 환경에 알맞은 경계를 정립한다. -->
<!-- [동작] Principles of Chaos Engineering 4단계, 회귀 안전망과의 역할 구분, 6대 산업 사례, 6계층 10종 도구 비교 및 basisbook 적용 경계를 정리한다. -->
<!-- [확인] docs/specs/DR_AND_CHAOS_ENGINEERING_STRATEGY.md, docs/specs/chaos/experiments.json, scripts/run_chaos_suite.py. -->
<!-- [한계] 커널 수준 네트워크 패킷 손실(tc netem/eBPF)이나 상용 클라우드 쓰기 장애 주입은 로컬·서버리스 특성상 제외하며 격리된 프로세스·파일·API 계층 주입으로 대체한다. -->

> 상위 색인: [`docs/reference/README.md`](README.md) · 실행 전략 명세: [`docs/specs/DR_AND_CHAOS_ENGINEERING_STRATEGY.md`](../specs/DR_AND_CHAOS_ENGINEERING_STRATEGY.md) · 실험 정본: [`docs/specs/chaos/experiments.json`](../specs/chaos/experiments.json)

## 1. 카오스 엔지니어링 4단계 원형 vs 결함 주입 회귀 안전망

1. **정상 상태 가설 정의 (`Steady-State Hypothesis`)**: 시스템의 정상 동작을 계측 가능한 출력(예: `HTTP 200`, `Decimal` 오차 `0원`, `SQLite` 해시 체인 `is_chain_valid=true`, `PDF` 차단 `422`)으로 정의한다.
2. **가설 수립**: 대조군과 실험군 모두에서 정상 상태가 유지될 것이라 가정한다.
3. **실제 변수 주입 (`Inject Real-World Variables`)**: 손상된 백업 파일, 만료된 기준 팩, 비허용 바이너리, 속도 제한 폭주, 본문 크기 초과, 고영향 AI/개인정보 입력, 비용 가드레일 위반 Terraform 변수 같은 변수를 주입한다.
4. **반증 및 자산화 (`Disprove & Codify`)**: 정상 상태 편차가 발견되면 원인을 수정하고 영구 회귀 안전망(`docs/specs/chaos/experiments.json`)에 편입한다.

- **핵심 구분**: `experiments.json`의 자동 실험은 이미 식별된 실패 경로의 재발을 차단하는 **결함 주입 회귀 안전망(Fault Injection Regression Baseline)**이며, 아직 모르는 약점을 찾는 탐색은 **주간 적대적 LLM 카오스 분석(`scripts/run_llm_adversarial_chaos.py`)**, **로컬 SQLite 변조/복원 훈련**, **카나리 1% 대조군 감시**가 담당한다.

## 2. 대표 산업 사례 6선

| 기관 · 사례 | 핵심 기법 | `basisbook` 시사점 |
| :--- | :--- | :--- |
| **Amazon GameDay** | 정해진 시간 내 실제 장애 시뮬레이션과 런북 수행 훈련 | 로컬 SQLite 손상 백업 복원 및 Cloud Run 태그 롤백 사전 훈련 |
| **Netflix FIT / ChAP** | 요청 단위 장애 주입(Failure Injection Testing)과 카나리 자동 실험 | 위험 범위 제한(`blast_radius_guard`) 및 카나리 1% 대조군 비교 |
| **Google DiRT** | 전사 재해 복구 연례 훈련 및 다중 리전 백업 검증 | `basisbook db backup/restore` 무결성·해시 체인 검증 자동화 |
| **Shopify Toxiproxy** | 애플리케이션·DB 사이 프록시 지연/단절/손상 주입 | HTTP `413`/`422`/`428`/`429` 입구 방어선 및 타임아웃 회귀 검증 |
| **Jepsen** | 분산 시스템 선형성·분할 내성 적대적 반증 | `Alloy 6`·`TLA+ TLC`·`Z3 SMT` 정형 반례 탐색과 결합 |
| **EU DORA (TLPT)** | 금융권 디지털 운영 복원력 및 정기 복구 검증 의무화 | 감사 원장 해시 체인 불변성 및 48시간 사후 회고 절차 정착 |

## 3. 도구 생태계 분류 및 `basisbook` 적용 경계

| 계층 | 대표 도구 | `basisbook` 적용 여부 및 사유 |
| :--- | :--- | :--- |
| **오픈 명세 · 오케스트레이터** | `Chaos Toolkit` JSON 명세 | **적용** — `docs/specs/chaos/experiments.json` + `scripts/run_chaos_suite.py` |
| **정형 반증 · 적대적 분석** | `Alloy 6`, `TLA+`, `Z3`, 다중 LLM 적대적 감사 | **적용** — `scripts/verify_formal_specs.py` + `scripts/run_llm_adversarial_chaos.py` |
| **애플리케이션 · DB 결함 주입** | Python `unittest` · ASGI 통합 · Headless Chrome CDP | **적용** — 손상 SQLite 백업, 변조 해시 체인, `422`/`428`/`429`/`413` 주입 |
| **인프라 · 배포 가드** | `terraform test`, `check_cost_guardrails.py`, `canary-rollout-lab` | **적용** — 모의 비용 위반 주입 및 10~20초 태그 롤백 검증 |
| **Kubernetes / 커널 주입** | `Chaos Mesh`, `LitmusChaos`, `Gremlin`, `tc netem` | **미적용** — `basisbook`은 로컬 SQLite 및 서버리스 Cloud Run 대상이므로 K8s 데몬셋 불필요 |
