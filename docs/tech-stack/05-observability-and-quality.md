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

<!-- [왜] 05. 관측성 · 감사 · 회귀 평가 · 품질 게이트 영역의 기술 선택 근거(Why·Where·How·Limit)와 실제 코드 사용처를 단일 정본(catalog.json)과 1:1로 동기화한다. -->
<!-- [동작] scripts/generate_tech_stack_docs.py가 catalog.json에서 버전·역할·4축 근거·공식 문서·코드 경로를 렌더링한다. -->
<!-- [확인] python3 -B scripts/generate_tech_stack_docs.py --check. -->
<!-- [한계] 직접 편집 시 --check에서 불일치로 거부되므로 catalog.json 수정 후 재생성한다. -->

> 상위 허브: [`README.md`](README.md) · 정본: [`catalog.json`](catalog.json)

| 기술 | 버전 범위 | 분류 | 역할 | 주요 코드 경로 |
| :--- | :--- | :--- | :--- | :--- |
| OpenTelemetry · Langfuse · structlog | `otel>=1.29.0 / langfuse>=2.57.0 / structlog>=24.4.0` | 관측성 · 감사 로그 | 전 계층 분산 추적, 단계별 토큰·크레딧 비용 집계, 승인·도구·계산 불변 감사 로그 기록 | [`pyproject.toml`](../../pyproject.toml) |
| pytest · DeepEval · ruff · pyright · coverage · source-header | `pytest>=8.3 / deepeval>=2.1 / ruff>=0.8 / pyright>=1.1.390 / coverage>=7.6` | 평가 · 정적 품질 · 커버리지 · 헤더 게이트 | 단위/통합/보안 테스트, 줄·분기 커버리지 측정, 골든 수치 비교 회귀 평가, 정적 린트·타입·4절 헤더 검증 | [`pyproject.toml`](../../pyproject.toml) |

## OpenTelemetry · Langfuse · structlog (`otel>=1.29.0 / langfuse>=2.57.0 / structlog>=24.4.0`)

- **역할**: 전 계층 분산 추적, 단계별 토큰·크레딧 비용 집계, 승인·도구·계산 불변 감사 로그 기록
- **왜 채택했는가 (Why)**: 요청 ID·지연·상태 코드·감사 이벤트와 향후 LLM 비용 추적을 구조화 JSON 로그와 분산 추적으로 단일화하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: FastAPI 미들웨어가 모든 요청의 request_id·latency_ms·rate_tier를 구조화 로그로 기록하고 ObservabilityAuditPort가 추적 트리를 확장한다.
- **경계와 한계 (Limit)**: 로그에는 입력 본문과 개인식별정보를 절대 기록하지 않는다.
- **공식 문서**: https://opentelemetry.io/docs/languages/python/
- **오픈소스 저장소**: https://github.com/langfuse/langfuse-python
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — opentelemetry-sdk, langfuse, structlog 선언
- **사용처 (Where)**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — ObservabilityAuditPort 계약

## pytest · DeepEval · ruff · pyright · coverage · source-header (`pytest>=8.3 / deepeval>=2.1 / ruff>=0.8 / pyright>=1.1.390 / coverage>=7.6`)

- **역할**: 단위/통합/보안 테스트, 줄·분기 커버리지 측정, 골든 수치 비교 회귀 평가, 정적 린트·타입·4절 헤더 검증
- **왜 채택했는가 (Why)**: 단위/통합/브라우저 E2E, 줄·분기 커버리지(>=80%), 순환 복잡도(<=10), 정적 타입 0오류, 4절 헤더를 CI에서 무우회로 강제하기 위해 채택했다.
- **어떻게 동작하는가 (How)**: ruff·pyright·coverage·unittest·source-header가 로컬 Makefile과 GitHub Actions ci.yml에서 매 PR마다 자동 실행된다.
- **경계와 한계 (Limit)**: 정적 분석과 단위 테스트는 런타임 UI 상호작용을 대체하지 못하므로 Headless Chrome CDP E2E 및 3계층 정형명세와 병행한다.
- **공식 문서**: https://docs.confident-ai.com/
- **오픈소스 저장소**: https://github.com/confident-ai/deepeval
- **사용처 (Where)**: [`pyproject.toml`](../../pyproject.toml) — dev 선택 의존성 및 ruff/pyright/pytest 설정
- **사용처 (Where)**: [`Makefile`](../../Makefile) — make lint-headers-code-srs · make test-unit-all · make verify-gates-and-tests 게이트
