---
title: 'R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약'
description: '413 본문 상한 -> 429 3등급 속도 제한 -> 401 선택 Bearer -> 428 사전 고지 -> 422 개인정보·PDF 비반사 차단 미들웨어와 SQLite WAL v1->v2 마이그레이션, 시나리오 A/B 비교, OpenAPI 3.1 호환 게이트를 통합한다.'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약

<!-- [왜] 413 본문 상한 -> 429 3등급 속도 제한 -> 401 선택 Bearer -> 428 사전 고지 -> 422 개인정보·PDF 비반사 차단 미들웨어와 SQLite WAL v1->v2 마이그레이션, 시나리오 A/B 비교, OpenAPI 3.1 호환 게이트를 통합한다. -->
<!-- [동작] 액터(A01~A05, A11~A12, A15~A17)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->
<!-- [확인] make test-integration-api && make check-openapi-compat. -->
<!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->

> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)

## 1. 슬라이스 요약 및 경계

- **슬라이스 ID · 관점**: `R1` (`runtime_data`)
- **관여 액터**: `A01~A05`, `A11~A12`, `A15~A17`
- **연관 유즈케이스**: `UC-27`, `UC-28`, `UC-53`, `UC-54`
- **API / 진입 경로**: `/health`, `/api/v1/capabilities`, `/api/v1/history/calculations`, `/api/v1/history/compare`, `/api/v1/ref-packs`
- **핵심 요약**: 413 본문 상한 -> 429 3등급 속도 제한 -> 401 선택 Bearer -> 428 사전 고지 -> 422 개인정보·PDF 비반사 차단 미들웨어와 SQLite WAL v1->v2 마이그레이션, 시나리오 A/B 비교, OpenAPI 3.1 호환 게이트를 통합한다.

## 2. 5단계 실행 흐름

1. HTTP 413/429/401/428/422 방어 필터
2. 활성 SQLite 기준 팩 조회
3. 순수 도메인 Decimal 계산
4. ComplianceGuardedArtifact 포장
5. SQLite 이력·SHA-256 해시 체인 영속 저장

## 3. 핵심 진입 코드 파일

- [`src/basisbook/api/app.py`](../../../src/basisbook/api/app.py)
- [`src/basisbook/api/security.py`](../../../src/basisbook/api/security.py)
- [`src/basisbook/storage/sqlite_store.py`](../../../src/basisbook/storage/sqlite_store.py)
- [`src/basisbook/cli.py`](../../../src/basisbook/cli.py)
- [`contracts/openapi/basisbook-v1.openapi.json`](../../../contracts/openapi/basisbook-v1.openapi.json)

## 4. 정형 검증 · 테스트 근거 및 재현 명령

- `check_openapi_compat.py (55 paths)`
- `test_api_security.py`
- `test_local_sqlite_storage.py`
- `test_api_http_integration.py`

```bash
make test-integration-api && make check-openapi-compat
```
