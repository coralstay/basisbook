---
title: 01. 오케스트레이션 · 모델 라우팅 · 제어 평면
description: 'Python 3.14, LangGraph, langchain-core, LiteLLM(Google Gemini), Model Context Protocol, Temporal 기반 상태 전이·모델 계층화·내구성 실행 계층'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# 01. 오케스트레이션 · 모델 라우팅 · 제어 평면

<!-- [왜] 01. 오케스트레이션 · 모델 라우팅 · 제어 평면 영역의 기술 선택 근거와 실제 코드 사용처를 단일 정본(catalog.json)과 1:1로 동기화한다. -->
<!-- [동작] scripts/generate_tech_stack_docs.py가 catalog.json에서 버전·역할·공식 문서·코드 경로를 렌더링한다. -->
<!-- [확인] python3 -B scripts/generate_tech_stack_docs.py --check. -->
<!-- [한계] 직접 편집 시 --check에서 불일치로 거부되므로 catalog.json 수정 후 재생성한다. -->

> 상위 허브: [`README.md`](README.md) · 정본: [`catalog.json`](catalog.json)

| 기술 | 버전 범위 | 분류 | 역할 | 주요 코드 경로 |
| :--- | :--- | :--- | :--- | :--- |
| Python 3.14 (dev-toolchain 3.14.11) | `>=3.14,<3.15` | 런타임 · 언어 | 외부 의존성 0개 순수 도메인 코어(Decimal · dataclass · Protocol) 및 전체 에이전트 백엔드 런타임 | [`pyproject.toml`](../../pyproject.toml) |
| LangGraph | `>=0.3.0,<2.0.0` | 오케스트레이션 | 순환 상태 그래프, 계층적 문서 탐색 루프, PostgreSQL 체크포인트 기반 사람 개입 승인 중단·재개 | [`pyproject.toml`](../../pyproject.toml) |
| LangChain Core | `>=0.3.0,<2.0.0` | 메시지 · 도구 스키마 | LangGraph 호환 메시지 및 도구 스키마 최소 어댑터 계층(레거시 체인 미사용) | [`pyproject.toml`](../../pyproject.toml) |
| LiteLLM (Google Gemini 주 공급자) | `>=1.60.0,<2.0.0` | 모델 라우팅 · 예산 | Google AI Ultra 월간 크레딧 기반 공식 Gemini 인증 키 연동, 3계층 모델 라우팅, 명시적 컨텍스트 캐싱, 폴백 | [`pyproject.toml`](../../pyproject.toml) |
| Model Context Protocol (파이썬 소프트웨어 개발 키트) | `>=1.3.0,<2.0.0` | 도구 프로토콜 | 외부 데이터·환율·저장소 도구를 표준 스키마와 멱등성 키로 연결하는 도구 프로토콜 | [`pyproject.toml`](../../pyproject.toml) |
| Temporal (temporalio) | `>=1.9.0,<2.0.0` | 내구성 실행 제어 평면 | 장시간 다수 문서 분석, 워커 장애 복구, 장기 승인 시그널 대기, 실행 중 취소 전파 | [`pyproject.toml`](../../pyproject.toml) |

## Python 3.14 (dev-toolchain 3.14.11) (`>=3.14,<3.15`)

- **역할**: 외부 의존성 0개 순수 도메인 코어(Decimal · dataclass · Protocol) 및 전체 에이전트 백엔드 런타임
- **공식 문서**: https://docs.python.org/3.14/
- **오픈소스 저장소**: https://github.com/python/cpython
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — requires-python = '>=3.14,<3.15' 및 pyright pythonVersion = '3.14' (.tool-versions 3.14.11 연동) 선언
- **사용처**: [`src/basisbook/domain/models.py`](../../src/basisbook/domain/models.py) — 표준 라이브러리 전용 불변 도메인 값 객체 및 Decimal 기준 정규화

## LangGraph (`>=0.3.0,<2.0.0`)

- **역할**: 순환 상태 그래프, 계층적 문서 탐색 루프, PostgreSQL 체크포인트 기반 사람 개입 승인 중단·재개
- **공식 문서**: https://langchain-ai.github.io/langgraph/
- **오픈소스 저장소**: https://github.com/langchain-ai/langgraph
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — langgraph 및 langgraph-checkpoint-postgres 의존성 선언
- **사용처**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — GraphOrchestratorPort 세그먼트 실행 계약

## LangChain Core (`>=0.3.0,<2.0.0`)

- **역할**: LangGraph 호환 메시지 및 도구 스키마 최소 어댑터 계층(레거시 체인 미사용)
- **공식 문서**: https://python.langchain.com/docs/concepts/
- **오픈소스 저장소**: https://github.com/langchain-ai/langchain
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — langchain-core 최소 의존성 고정
- **사용처**: [`docs/adr/0001-architecture-and-control-layers.md`](../../docs/adr/0001-architecture-and-control-layers.md) — 최소 어댑터 경계 명문화

## LiteLLM (Google Gemini 주 공급자) (`>=1.60.0,<2.0.0`)

- **역할**: Google AI Ultra 월간 크레딧 기반 공식 Gemini 인증 키 연동, 3계층 모델 라우팅, 명시적 컨텍스트 캐싱, 폴백
- **공식 문서**: https://docs.litellm.ai/
- **오픈소스 저장소**: https://github.com/BerriAI/litellm
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — litellm 모델 라우터 의존성 선언
- **사용처**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — ModelRouterPort 계층화 및 컨텍스트 캐싱 계약

## Model Context Protocol (파이썬 소프트웨어 개발 키트) (`>=1.3.0,<2.0.0`)

- **역할**: 외부 데이터·환율·저장소 도구를 표준 스키마와 멱등성 키로 연결하는 도구 프로토콜
- **공식 문서**: https://modelcontextprotocol.io/introduction
- **오픈소스 저장소**: https://github.com/modelcontextprotocol/python-sdk
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — mcp 공식 파이썬 소프트웨어 개발 키트 선언
- **사용처**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — ToolRegistryPort 멱등 호출 계약

## Temporal (temporalio) (`>=1.9.0,<2.0.0`)

- **역할**: 장시간 다수 문서 분석, 워커 장애 복구, 장기 승인 시그널 대기, 실행 중 취소 전파
- **공식 문서**: https://docs.temporal.io/develop/python
- **오픈소스 저장소**: https://github.com/temporalio/sdk-python
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — temporalio 파이썬 소프트웨어 개발 키트 선언
- **사용처**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — RunControlPlanePort 소유권 인가 기반 제어 계약
