---
title: 03. 오케스트레이션 · Temporal 제어 평면 · 채널 · 평가
description: 'LangGraph와 Temporal 경계, Redis Streams 실시간 중계, 5개 채널 게이트웨이, OpenTelemetry/Langfuse 관측, 온보딩 동기화 장치 해부'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2026-12-28'
---

# 03. 오케스트레이션 · `Temporal` 제어 평면 · 채널 · 평가 · 온보딩 동기화

<!-- [왜] 장시간 다수 문서 연구 작업이 워커 재시작이나 승인 대기 중에도 유실되지 않고, 5개 채널로 실시간 스트리밍되며, 코드와 학습 문서가 항상 동기화되도록 제어 평면을 해부한다. -->
<!-- [동작] LangGraph 세그먼트 실행, Temporal 시그널 제어, Redis Streams 중계, Gemini 모델 계층화, 그리고 현재 동작 중인 온보딩 동기화 파이프라인을 정리한다. -->
<!-- [확인] scripts/build_site.py --check --strict --json, scripts/test_showcase_site.py, scripts/test_tech_stack_docs.py. -->
<!-- [한계] Temporal·LangGraph·Redis·5개 채널 실행 어댑터는 3~4단계에서 추가하며, 현재 동작 검증 대상은 온보딩·기술스택 동기화 엔진이다. -->

> `Temporal`이 작업 수명 주기와 승인·취소를 소유하고, `LangGraph`가 체크포인트 기반 추론 세그먼트를 실행하며, `Redis Streams`가 5개 채널로 실시간 이벤트를 중계한다.

## 1. 오케스트레이션과 내구성 제어 평면

- **`Temporal` 워크플로우 (`RunControlPlanePort`)**: 작업 1건의 결정적 수명 주기, 장기 `Human-in-the-Loop (사람 개입 승인)` 대기, 실행 중 취소 시그널, 재시도 정책을 소유한다.
- **`LangGraph` 액티비티 (`GraphOrchestratorPort`)**: 계층적 문서 탐색(목차·표 색인 -> 후보 표 조회 -> `numeric_facts` 조회 -> 샌드박스 계산 -> `ClaimVerificationPort` 검증 -> 보고서 합성)을 수행하고 노드마다 하트비트를 전송한다.
- **실시간 중계 (`EventBusPort` · `Redis Streams`)**: 워커 프로세스가 발행한 진행 상태·토큰·승인 요청 이벤트를 `last_seen_event_id` 기반으로 `FastAPI` `Server-Sent Events (서버 전송 이벤트)`, `Typer` 명령줄 인터페이스, `Slack`·`Discord`·`Telegram` 어댑터에 무손실 전달한다.

## 2. `LiteLLM` · `Gemini` 모델 계층화와 관측·평가

- **Google AI Ultra 공식 크레딧 연동**: 월간 Google AI Studio / Google Cloud 프로모션 크레딧을 공식 인증 키에 연결해 `EXTRACTION_FAST`(경량 Flash) · `REASONING_HIGH`(상위 Pro) · `MULTIMODAL_VISION`(차트 한정) 3계층으로 호출하고, 반복 조회 문서 묶음에는 명시적 컨텍스트 캐싱을 적용한다.
- **관측성 및 자동 평가**: `OpenTelemetry` + 자체 호스팅 `Langfuse` + `structlog`로 모든 모델·도구·계산·승인 단계를 단일 `run_id` 추적 트리로 묶고, `DeepEval` 골든 수치 비교 시나리오로 프롬프트·모델 변경 회귀를 차단한다.

## 3. 지금 당장 동작하는 코드 ↔ 온보딩 동기화 장치

`basisbook`는 첫 코드 작성 시점부터 실제 코드와 학습·온보딩 웹 페이지의 드리프트를 막는 3중 동기화 장치를 갖춘다.

1. **소스 헤더 게이트**: [`.githooks/pre-commit`](../../.githooks/pre-commit)와 [`.source-header.json`](../../.source-header.json)이 모든 파일의 YAML 헤더와 `[왜] [동작] [확인] [한계]` 4절을 강제한다.
2. **기술 스택 단일 정본**: [`catalog.json`](../tech-stack/catalog.json)을 [`generate_tech_stack_docs.py`](../../scripts/generate_tech_stack_docs.py)가 검증·렌더링해 [`pyproject.toml`](../../pyproject.toml)의 실제 의존성과 1:1 대조한다.
3. **정적 온보딩 웹 동기화·보안 감사**: [`site_data.py`](../../scripts/site_data.py)와 [`build_site.py`](../../scripts/build_site.py)가 실저장소 파일 수·포트·기술스택·해부 장에서 `docs/data.json`과 `docs/data.js`를 파생하고, 엄격 `Content-Security-Policy`·위험 JavaScript/CSS/SVG 싱크·로컬 홈 경로 비유출·상대 링크 실존·정적 HTML 폴백 일치를 `--check --strict --json`으로 검증한다.

- **이전 장**: [02. 문서 파싱 · 불변 저장 · 수치 원장 · 격리 샌드박스](02_ingestion_ledger_and_sandbox.md) · **처음으로**: [00. 전체 파일 의존성 역추적 해부도](00_full_dependency_blueprint.md)
