---
title: 'O1. 무우회 CI · Code-as-SSOT 양방향 잠금 · 보안 · 정형 검증 게이트'
description: 'source-header, ruff, pyright, coverage(>=80%), OpenAPI 3.1 호환, 번들 예산, Headless Chrome E2E, 69+8 유즈케이스 AST 잠금, 25장 Mermaid SVG, 저작권 4등급, MIT SPDX, Gitleaks/Trivy/Checkov/CodeQL을 무우회로 강제한다.'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# O1. 무우회 CI · Code-as-SSOT 양방향 잠금 · 보안 · 정형 검증 게이트

<!-- [왜] source-header, ruff, pyright, coverage(>=80%), OpenAPI 3.1 호환, 번들 예산, Headless Chrome E2E, 69+8 유즈케이스 AST 잠금, 25장 Mermaid SVG, 저작권 4등급, MIT SPDX, Gitleaks/Trivy/Checkov/CodeQL을 무우회로 강제한다. -->
<!-- [동작] 액터(A13~A14, A11~A12)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->
<!-- [확인] make verify-gates-and-tests && make lint-typecheck-pyright && make scan-secrets-gitleaks. -->
<!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->

> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)

## 1. 슬라이스 요약 및 경계

- **슬라이스 ID · 관점**: `O1` (`operations_cicd`)
- **관여 액터**: `A13~A14`, `A11~A12`
- **연관 유즈케이스**: `OPS-01`, `OPS-02`, `OPS-03`, `OPS-08`
- **API / 진입 경로**: 백엔드·운영 CLI 및 워크플로 전용 (HTTP 라우트 없음)
- **핵심 요약**: source-header, ruff, pyright, coverage(>=80%), OpenAPI 3.1 호환, 번들 예산, Headless Chrome E2E, 69+8 유즈케이스 AST 잠금, 25장 Mermaid SVG, 저작권 4등급, MIT SPDX, Gitleaks/Trivy/Checkov/CodeQL을 무우회로 강제한다.

## 2. 5단계 실행 흐름

1. pre-commit source-header · pre-push 검증
2. ruff · pyright · coverage >= 80%
3. OpenAPI · 번들 예산 · Chrome E2E
4. 유즈케이스 AST · Mermaid · docsync · 사이트
5. Gitleaks · Trivy · Checkov · MIT SPDX 통과

## 3. 핵심 진입 코드 파일

- [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml)
- [`.github/workflows/security.yml`](../../../.github/workflows/security.yml)
- [`scripts/sync_use_cases.py`](../../../scripts/sync_use_cases.py)
- [`scripts/render_mermaid_diagrams.py`](../../../scripts/render_mermaid_diagrams.py)
- [`scripts/verify_formal_specs.py`](../../../scripts/verify_formal_specs.py)
- [`scripts/check_license_policy.py`](../../../scripts/check_license_policy.py)

## 4. 정형 검증 · 테스트 근거 및 재현 명령

- `docsync check --strict`
- `build_site.py --check --strict`
- `pyright 0 errors`
- `ruff 0 errors`

```bash
make verify-gates-and-tests && make lint-typecheck-pyright && make scan-secrets-gitleaks
```
