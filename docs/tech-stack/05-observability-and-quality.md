---
title: 05. 관측성 · 감사 · 회귀 평가 · 품질 게이트
description: 'OpenTelemetry, Langfuse, structlog, pytest, DeepEval, ruff, pyright, source-header 기반 추적·평가·정적 품질 검증 계층'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# 05. 관측성 · 감사 · 회귀 평가 · 품질 게이트

<!-- [왜] 05. 관측성 · 감사 · 회귀 평가 · 품질 게이트 영역의 기술 선택 근거와 실제 코드 사용처를 단일 정본(catalog.json)과 1:1로 동기화한다. -->
<!-- [동작] scripts/generate_tech_stack_docs.py가 catalog.json에서 버전·역할·공식 문서·코드 경로를 렌더링한다. -->
<!-- [확인] python3 -B scripts/generate_tech_stack_docs.py --check. -->
<!-- [한계] 직접 편집 시 --check에서 불일치로 거부되므로 catalog.json 수정 후 재생성한다. -->

> 상위 허브: [`README.md`](README.md) · 정본: [`catalog.json`](catalog.json)

| 기술 | 버전 범위 | 분류 | 역할 | 주요 코드 경로 |
| :--- | :--- | :--- | :--- | :--- |
| OpenTelemetry · Langfuse · structlog | `otel>=1.29.0 / langfuse>=2.57.0 / structlog>=24.4.0` | 관측성 · 감사 로그 | 전 계층 분산 추적, 단계별 토큰·크레딧 비용 집계, 승인·도구·계산 불변 감사 로그 기록 | [`pyproject.toml`](../../pyproject.toml) |
| pytest · DeepEval · ruff · pyright · coverage · source-header | `pytest>=8.3 / deepeval>=2.1 / ruff>=0.8 / pyright>=1.1.390 / coverage>=7.6` | 평가 · 정적 품질 · 커버리지 · 헤더 게이트 | 단위/통합/보안 테스트, 줄·분기 커버리지 측정, 골든 수치 비교 회귀 평가, 정적 린트·타입·4절 헤더 검증 | [`pyproject.toml`](../../pyproject.toml) |

## OpenTelemetry · Langfuse · structlog (`otel>=1.29.0 / langfuse>=2.57.0 / structlog>=24.4.0`)

- **역할**: 전 계층 분산 추적, 단계별 토큰·크레딧 비용 집계, 승인·도구·계산 불변 감사 로그 기록
- **공식 문서**: https://opentelemetry.io/docs/languages/python/
- **오픈소스 저장소**: https://github.com/langfuse/langfuse-python
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — opentelemetry-sdk, langfuse, structlog 선언
- **사용처**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — ObservabilityAuditPort 계약

## pytest · DeepEval · ruff · pyright · coverage · source-header (`pytest>=8.3 / deepeval>=2.1 / ruff>=0.8 / pyright>=1.1.390 / coverage>=7.6`)

- **역할**: 단위/통합/보안 테스트, 줄·분기 커버리지 측정, 골든 수치 비교 회귀 평가, 정적 린트·타입·4절 헤더 검증
- **공식 문서**: https://docs.confident-ai.com/
- **오픈소스 저장소**: https://github.com/confident-ai/deepeval
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — dev 선택 의존성 및 ruff/pyright/pytest 설정
- **사용처**: [`Makefile`](../../Makefile) — make lint-headers-code-srs · make test-unit-all · make verify-gates-and-tests 게이트
