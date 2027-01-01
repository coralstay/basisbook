---
title: 'P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임'
description: 'src/basisbook/domain/* 22개 패키지의 외부 라이브러리 0건·형제 도메인 무교차·Decimal 고정 정밀도·64자 SHA-256 재현성과 Python 3.14(.tool-versions 3.14.11) 기준을 AST 테스트로 강제한다.'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임

<!-- [왜] src/basisbook/domain/* 22개 패키지의 외부 라이브러리 0건·형제 도메인 무교차·Decimal 고정 정밀도·64자 SHA-256 재현성과 Python 3.14(.tool-versions 3.14.11) 기준을 AST 테스트로 강제한다. -->
<!-- [동작] 액터(A13~A14, A06~A08, A09~A10)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->
<!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_domain_policies.py -v && make lint-typecheck-pyright. -->
<!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->

> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)

## 1. 슬라이스 요약 및 경계

- **슬라이스 ID · 관점**: `P2` (`cross_cutting_policies`)
- **관여 액터**: `A13~A14`, `A06~A08`, `A09~A10`
- **연관 유즈케이스**: `UC-01`, `UC-02`, `OPS-08`
- **API / 진입 경로**: 백엔드·운영 CLI 및 워크플로 전용 (HTTP 라우트 없음)
- **핵심 요약**: src/basisbook/domain/* 22개 패키지의 외부 라이브러리 0건·형제 도메인 무교차·Decimal 고정 정밀도·64자 SHA-256 재현성과 Python 3.14(.tool-versions 3.14.11) 기준을 AST 테스트로 강제한다.

## 2. 5단계 실행 흐름

1. Python 3.14 단일 런타임(.tool-versions)
2. 22개 순수 도메인 stdlib 전용 경계
3. 14개 Protocol 포트 단방향 의존성
4. Decimal·ROUND_HALF_UP·SHA-256 결정론
5. pyright 0오류 · 커버리지 88.91% 통과

## 3. 핵심 진입 코드 파일

- [`src/basisbook/domain/models.py`](../../../src/basisbook/domain/models.py)
- [`src/basisbook/domain/ports/control_ports.py`](../../../src/basisbook/domain/ports/control_ports.py)
- [`tests/unit/test_domain_policies.py`](../../../tests/unit/test_domain_policies.py)
- [`pyproject.toml`](../../../pyproject.toml)

## 4. 정형 검증 · 테스트 근거 및 재현 명령

- `AST Pure-Core Gate (0 external imports)`
- `pyright 0 errors`
- `ruff CC <= 10`

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_domain_policies.py -v && make lint-typecheck-pyright
```
