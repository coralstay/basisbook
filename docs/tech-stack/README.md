---
title: basisbook 기술 스택 · 공식 문서 · 코드 역추적 허브
description: 'basisbook의 12개 제어·문서 연구 계층 기술 스택을 pyproject.toml 매니페스트 및 실제 코드 경로와 1:1 역추적하는 단일 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# basisbook 기술 스택 · 공식 문서 · 코드 역추적 허브

<!-- [왜] 프로젝트 전체 기술 스택과 4축 근거(Why·Where·How·Limit)·공식 문서·실제 코드 사용처를 catalog.json 단일 정본에서 자동 생성해 드리프트를 차단한다. -->
<!-- [동작] scripts/generate_tech_stack_docs.py가 docs/tech-stack/catalog.json을 파싱해 영역별 요약 표와 4축 상세 문서를 렌더링한다. -->
<!-- [확인] python3 -B scripts/generate_tech_stack_docs.py --check 및 make verify-gates-and-tests. -->
<!-- [한계] 본 문서는 자동 생성 산출물이므로 직접 수정하지 않고 docs/tech-stack/catalog.json을 갱신한다. -->

> 단일 정본: [`catalog.json`](catalog.json) · 총 영역 `5`개 · 총 기술 `18`항목 (4축 `Why/Where/How/Limit` 100% 구비)

| 영역 | 기술 수 | 핵심 범위 |
| :--- | :---: | :--- |
| [01. 오케스트레이션 · 모델 라우팅 · 제어 평면](01-orchestration-and-models.md) | `6` | Python 3.14, LangGraph, langchain-core, LiteLLM(Google Gemini), Model Context Protocol, Temporal 기반 상태 전이·모델 계층화·내구성 실행 계층 |
| [02. 문서 파싱 · 불변 저장 · 수치 원장](02-ingestion-and-numeric-storage.md) | `4` | 정형(CSV·TSV), 반정형 3종(JSON·JSONL·YAML), 비정형 2종(Markdown·TXT) 결정론적 파싱(PDF 제외), PyYAML·pandas·pint·markdown-it-py, 로컬 SQLite 3 영속 원장 및 선택 PostgreSQL 16+ · Google Cloud Storage 불변 저장 |
| [03. 채널 게이트웨이 · 실시간 이벤트 버스](03-channels-and-realtime-bus.md) | `4` | FastAPI, uvicorn, Pydantic 2, Typer, Rich, Redis Streams, Slack · Discord · Telegram 어댑터 및 httpx 외부 수집기 |
| [04. 보안 가드레일 · 격리 실행 샌드박스](04-security-and-sandbox.md) | `2` | Microsoft Presidio 개인식별정보 마스킹과 Docker · gVisor 기반 격리 결정적 수치 계산 런타임 |
| [05. 관측성 · 감사 · 회귀 평가 · 품질 게이트](05-observability-and-quality.md) | `2` | OpenTelemetry, Langfuse, structlog, pytest, DeepEval, ruff, pyright, source-header 기반 추적·평가·정적 품질 검증 계층 |
