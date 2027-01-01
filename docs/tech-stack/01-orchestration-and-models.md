---
title: 01. 오케스트레이션 · 모델 라우팅 · 제어 평면
description: 'Python 3.14, LangGraph, langchain-core, LiteLLM(Google Gemini), Model Context Protocol, Temporal 기반 상태 전이·모델 계층화·내구성 실행 계층'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# 01. 오케스트레이션 · 모델 라우팅 · 제어 평면

<!-- [왜] 01. 오케스트레이션 · 모델 라우팅 · 제어 평면 영역의 기술 선택 근거(Why·Where·How·Limit)와 실제 코드 사용처를 단일 정본(catalog.json)과 1:1로 동기화한다. -->
<!-- [동작] scripts/generate_tech_stack_docs.py가 catalog.json에서 버전·역할·4축 근거·공식 문서·코드 경로를 렌더링한다. -->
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
- **왜 채택했는가 (Why)**: 외부 프레임워크 없이 순수 표준 라이브러리(Decimal, dataclasses, Protocol, sqlite3)만으로 결정론적 수치·규제 코어를 격리하고 전역 도구체인(3.14.11)과 단일 버전 정합성을 맞추기 위해 채택했다.
- **어떻게 동작하는가 (How)**: src/basisbook/domain/* 22개 패키지가 표준 라이브러리만 임포트하고 AST 단위 테스트가 외부 의존성 유입을 0건으로 차단한다.
- **경계와 한계 (Limit)**: CPython GIL 특성상 CPU 집약 연산의 진정한 다중 스레드 병렬화는 제한되므로 대량 작업 시 프로세스 분리 또는 비동기 큐로 확장한다.
- **공식 문서**: https://docs.python.org/3.14/
- **오픈소스 저장소**: https://github.com/python/cpython
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — requires-python = '>=3.14,<3.15' 및 pyright pythonVersion = '3.14' (.tool-versions 3.14.11 연동) 선언
- **사용처 (Where)**: [`src/basisbook/domain/models.py`](../../src/basisbook/domain/models.py) — 표준 라이브러리 전용 불변 도메인 값 객체 및 Decimal 기준 정규화

## LangGraph (`>=0.3.0,<2.0.0`)

- **역할**: 순환 상태 그래프, 계층적 문서 탐색 루프, PostgreSQL 체크포인트 기반 사람 개입 승인 중단·재개
- **왜 채택했는가 (Why)**: 다문서 탐색·표 색인·수치 검증·사람 승인 중단(interrupt) 같은 순환 상태 전이를 명시적 그래프로 제어하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: GraphOrchestratorPort 뒤에 체크포인트 기반 상태 머신을 결합해 단계별 재개와 승인 대기를 제어한다.
- **경계와 한계 (Limit)**: 현행 로컬 전용 결정론 계산 경로에서는 선택 의존성(agents extra)으로 분리되어 있으며 멀티 에이전트 확장 시 활성화한다.
- **공식 문서**: https://langchain-ai.github.io/langgraph/
- **오픈소스 저장소**: https://github.com/langchain-ai/langgraph
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — langgraph 및 langgraph-checkpoint-postgres 의존성 선언
- **사용처 (Where)**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — GraphOrchestratorPort 세그먼트 실행 계약

## LangChain Core (`>=0.3.0,<2.0.0`)

- **역할**: LangGraph 호환 메시지 및 도구 스키마 최소 어댑터 계층(레거시 체인 미사용)
- **왜 채택했는가 (Why)**: LangGraph 호환 메시지·도구 스키마 표준 인터페이스만 최소 어댑터로 사용하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: 레거시 체인 추상화 없이 모델·도구 스키마 변환 경계에서만 제한적으로 참조한다.
- **경계와 한계 (Limit)**: 비즈니스 계산·검증 로직에는 절대 침투시키지 않고 순수 도메인 포트 바깥에 격리한다.
- **공식 문서**: https://python.langchain.com/docs/concepts/
- **오픈소스 저장소**: https://github.com/langchain-ai/langchain
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — langchain-core 최소 의존성 고정
- **사용처 (Where)**: [`docs/adr/0001-architecture-and-control-layers.md`](../../docs/adr/0001-architecture-and-control-layers.md) — 최소 어댑터 경계 명문화

## LiteLLM (Google Gemini 주 공급자) (`>=1.60.0,<2.0.0`)

- **역할**: Google AI Ultra 월간 크레딧 기반 공식 Gemini 인증 키 연동, 3계층 모델 라우팅, 명시적 컨텍스트 캐싱, 폴백
- **왜 채택했는가 (Why)**: Google Gemini 모델 계층화(Flash/Pro)와 공급자 교체·컨텍스트 캐싱·비용 추적을 단일 인터페이스로 통합하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: ModelRouterPort 계약 뒤에서 프롬프트 라우팅·예산 회로 차단·폴백 호출을 수행한다.
- **경계와 한계 (Limit)**: 모델 추론은 절대 금액 암산에 쓰지 않으며, 모든 수치 산출은 결정론적 Decimal 도메인 코어가 전담한다.
- **공식 문서**: https://docs.litellm.ai/
- **오픈소스 저장소**: https://github.com/BerriAI/litellm
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — litellm 모델 라우터 의존성 선언
- **사용처 (Where)**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — ModelRouterPort 계층화 및 컨텍스트 캐싱 계약

## Model Context Protocol (파이썬 소프트웨어 개발 키트) (`>=1.3.0,<2.0.0`)

- **역할**: 외부 데이터·환율·저장소 도구를 표준 스키마와 멱등성 키로 연결하는 도구 프로토콜
- **왜 채택했는가 (Why)**: 외부 환율·저장소·검색 도구를 벤더 종속 없는 표준 JSON-RPC 스키마와 멱등 키로 연결하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: ToolRegistryPort를 통해 도구 스키마 검증과 멱등성 키 기록을 수행한다.
- **경계와 한계 (Limit)**: 로컬 오프라인 실행 시 외부 네트워크 도구 호출 없이 내장 SQLite 기준 팩만으로 자족 동작한다.
- **공식 문서**: https://modelcontextprotocol.io/introduction
- **오픈소스 저장소**: https://github.com/modelcontextprotocol/python-sdk
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — mcp 공식 파이썬 소프트웨어 개발 키트 선언
- **사용처 (Where)**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — ToolRegistryPort 멱등 호출 계약

## Temporal (temporalio) (`>=1.9.0,<2.0.0`)

- **역할**: 장시간 다수 문서 분석, 워커 장애 복구, 장기 승인 시그널 대기, 실행 중 취소 전파
- **왜 채택했는가 (Why)**: 장시간 다문서 분석·승인 시그널 대기·워커 장애 복구를 내구성 워크플로(Durable Execution)로 보장하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: RunControlPlanePort 계약으로 실행 소유권·취소·승인 시그널을 영속 이벤트 히스토리로 관리한다.
- **경계와 한계 (Limit)**: 단기 로컬 동기 계산에는 과도한 오버헤드이므로 agents 선택 의존성으로 두고 장기 비동기 확장 시 연결한다.
- **공식 문서**: https://docs.temporal.io/develop/python
- **오픈소스 저장소**: https://github.com/temporalio/sdk-python
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — temporalio 파이썬 소프트웨어 개발 키트 선언
- **사용처 (Where)**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — RunControlPlanePort 소유권 인가 기반 제어 계약
