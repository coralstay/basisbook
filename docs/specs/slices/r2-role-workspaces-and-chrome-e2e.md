---
title: 'R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E'
description: '빌드 도구와 외부 CDN 없이 로컬 FastAPI가 직접 서빙하는 5개 역할 분리 워크스페이스(제로-인라인 CSP, 구조화 입력 행 빌더, 다중 파일 업로드, 시나리오 A/B 비교, 전문가 검토용 인쇄)와 실제 Headless Chrome CDP E2E를 연결한다.'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E

<!-- [왜] 빌드 도구와 외부 CDN 없이 로컬 FastAPI가 직접 서빙하는 5개 역할 분리 워크스페이스(제로-인라인 CSP, 구조화 입력 행 빌더, 다중 파일 업로드, 시나리오 A/B 비교, 전문가 검토용 인쇄)와 실제 Headless Chrome CDP E2E를 연결한다. -->
<!-- [동작] 액터(A15~A17, A01~A05, A11~A12)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->
<!-- [확인] make check-web-bundle-budget && make test-e2e-browser. -->
<!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->

> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)

## 1. 슬라이스 요약 및 경계

- **슬라이스 ID · 관점**: `R2` (`runtime_data`)
- **관여 액터**: `A15~A17`, `A01~A05`, `A11~A12`
- **연관 유즈케이스**: `UC-66`, `UC-67`, `UC-68`, `UC-69`
- **API / 진입 경로**: `/hub`, `/shop`, `/ops`, `/partner`, `/audit`
- **핵심 요약**: 빌드 도구와 외부 CDN 없이 로컬 FastAPI가 직접 서빙하는 5개 역할 분리 워크스페이스(제로-인라인 CSP, 구조화 입력 행 빌더, 다중 파일 업로드, 시나리오 A/B 비교, 전문가 검토용 인쇄)와 실제 Headless Chrome CDP E2E를 연결한다.

## 2. 5단계 실행 흐름

1. /hub 로컬 SQLite 상태 대시보드
2. 역할 분리 진입(/shop·/ops·/partner·/audit)
3. 구조화 폼·다중 파일·한글 시나리오명 전송
4. 무-innerHTML 순수 DOM 렌더링 · JSON/MD 내보내기
5. 전문가 검토용 @media print · Chrome E2E 검증

## 3. 핵심 진입 코드 파일

- [`src/basisbook/web/hub.html`](../../../src/basisbook/web/hub.html)
- [`src/basisbook/web/shop.html`](../../../src/basisbook/web/shop.html)
- [`src/basisbook/web/ops.html`](../../../src/basisbook/web/ops.html)
- [`src/basisbook/web/partner.html`](../../../src/basisbook/web/partner.html)
- [`src/basisbook/web/audit.html`](../../../src/basisbook/web/audit.html)
- [`src/basisbook/web/workspace.js`](../../../src/basisbook/web/workspace.js)
- [`src/basisbook/web/styles.css`](../../../src/basisbook/web/styles.css)
- [`tests/e2e/test_workspaces_browser_e2e.py`](../../../tests/e2e/test_workspaces_browser_e2e.py)

## 4. 정형 검증 · 테스트 근거 및 재현 명령

- `test_workspaces_browser_e2e.py (0 console/HTTP errors)`
- `check_web_bundle_budget.py (<= 70 KiB)`

```bash
make check-web-bundle-budget && make test-e2e-browser
```
