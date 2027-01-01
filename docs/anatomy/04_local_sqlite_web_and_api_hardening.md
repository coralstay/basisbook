---
title: 04. 로컬 SQLite 3 영속 저장 · 5대 역할 웹 워크스페이스 · API 방어선 해부
description: 'SQLite 3 WAL/v1->v2 마이그레이션·해시 체인·백업/복원, 48개 FastAPI 라우트·5단계 미들웨어 방어선, 제로-인라인 5개 워크스페이스 UI 및 OpenAPI 3.1 계약 해부'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 04. 로컬 `SQLite 3` 영속 저장 · 5대 역할 웹 워크스페이스 · API 방어선 해부

<!-- [왜] 순수 도메인 코어 바깥의 실제 실행 셸(로컬 SQLite 3 저장소, FastAPI 55경로 서버, 5개 역할 분리 웹 워크스페이스, CLI)이 어떻게 무결성과 보안을 유지하며 연결되는지 코드 단위로 해부한다. -->
<!-- [동작] SQLite 영속성·동적 기준 팩 주입·FastAPI 5단계 미들웨어·제로-인라인 DOM 렌더링·OpenAPI 3.1 계약 호환성 구조를 실제 소스 파일 링크와 함께 추적한다. -->
<!-- [확인] scripts/build_site.py --check --strict --json, make test-integration-api, make test-e2e-browser. -->
<!-- [한계] 다중 서버 분산 PostgreSQL 어댑터는 Tier 1 전환 시 StoragePort 구현체로 추가하며 본 장은 현행 로컬 SQLite 3 + FastAPI 셸을 다룬다. -->

> 이전 장: [03. 오케스트레이션 · 제어 평면 · 채널 · 동기화](03_orchestration_temporal_channels_and_eval.md) · 다음 장: [05. 적대적 파괴 반증 실험 20선](05_adversarial_falsification_experiments.md)

## 1. 로컬 `SQLite 3` 영속 저장소와 무파괴 `v1 -> v2` 마이그레이션

- 핵심 파일: [`sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py) · [`registry.py`](../../src/basisbook/ref_packs/registry.py) · [`cli.py`](../../src/basisbook/cli.py) · [`test_local_sqlite_storage.py`](../../tests/unit/test_local_sqlite_storage.py)
- `LocalSqliteDatabase`는 `~/.local/share/basisbook/basisbook.db` (`0700`/`0600`)에 `WAL` + `synchronous=FULL` + `busy_timeout=5000`으로 연결하고, `schema_migrations`로 구버전 `v1` DB를 무손실 `v2`(`scenario_name`, `tags_json`, `input_payload_json`)로 자동 확장한다.
- `SqliteAuditHashLedger`는 모든 계산 산출물의 비식별 해시를 이전 체인 해시와 연쇄해 기록하며, `restore_from_backup()`은 복원 전에 임시 연결에서 `PRAGMA integrity_check`와 `verify_chain()`을 통과하지 못한 백업을 즉시 거부한다.
- 2027 기준 팩은 `reference_packs` 테이블에 저장되어 [`engine.py`](../../src/basisbook/domain/hotel_operations/engine.py), [`payroll.py`](../../src/basisbook/domain/labor_hr_kr/payroll.py), [`ordinance_and_audit.py`](../../src/basisbook/domain/remodeling_permit/ordinance_and_audit.py)에 런타임 주입된다.

## 2. FastAPI 55경로 입구 방어선과 OpenAPI 3.1 계약

- 핵심 파일: [`app.py`](../../src/basisbook/api/app.py) · [`schemas.py`](../../src/basisbook/api/schemas.py) · [`security.py`](../../src/basisbook/api/security.py) · [`basisbook-v1.openapi.json`](../../contracts/openapi/basisbook-v1.openapi.json)
- 요청은 `413(2 MiB)` -> `429(BoundedTokenBucketLimiter 10,000 IP LRU)` -> `401(선택 Bearer)` -> `428(X-Basisbook-Notice-Ack 사전 고지)` -> `422(PDF·개인정보·고영향 AI 비반사 차단)` 5단계 필터를 통과한다.
- 모든 스키마 변경은 [`update_openapi_contract.py`](../../scripts/update_openapi_contract.py)와 [`check_openapi_compat.py`](../../scripts/check_openapi_compat.py)로 10대 공변/반공변 파괴 변경을 CI에서 자동 차단한다.

## 3. 제로-인라인 5대 역할 웹 워크스페이스와 Headless Chrome E2E

- 핵심 파일: [`hub.html`](../../src/basisbook/web/hub.html) · [`shop.html`](../../src/basisbook/web/shop.html) · [`ops.html`](../../src/basisbook/web/ops.html) · [`partner.html`](../../src/basisbook/web/partner.html) · [`audit.html`](../../src/basisbook/web/audit.html) · [`workspace.js`](../../src/basisbook/web/workspace.js) · [`styles.css`](../../src/basisbook/web/styles.css)
- 모든 워크스페이스는 `Content-Security-Policy: script-src 'self'` 아래 순수 `document.createElement` + `textContent`만 사용하며, 한글 시나리오명은 RFC-9110 헤더 안전성을 위해 `encodeURIComponent` / `urllib.parse.unquote`로 왕복 인코딩한다.
- [`test_workspaces_browser_e2e.py`](../../tests/e2e/test_workspaces_browser_e2e.py)가 실제 Headless Chrome(CDP)으로 5개 화면 전체에서 JS 콘솔 오류 `0건`, HTTP `>= 400` `0건`, 시나리오 A/B 비교 렌더링을 검증하고, [`check_web_bundle_budget.py`](../../scripts/check_web_bundle_budget.py)가 gzip 예산과 외부 CDN 차단을 강제한다.
