---
title: basisbook 아키텍처 피트니스 함수 단일 정본 (Fitness Functions Catalog)
description: '6대 아키텍처 영역 15종 자동 검증 게이트의 코드 경로·CI 워크플로·표준 근거·검증 명령·실측 증거 5중 계보 매트릭스'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 아키텍처 피트니스 함수 단일 정본 (`docs/specs/fitness-functions/`)

<!-- [왜] 아키텍처 불변식(순수 도메인, 15개 전문업역 면책, SQLite 무결성, OpenAPI 호환, 정적 웹 CSP, 3계층 정형검증, FinOps $10 가드, 문서 동기화)이 말로만 남지 않고 코드·워크플로·표준·원시 증거와 5중으로 결속되어 있는지 단일 정본으로 감사한다. -->
<!-- [동작] catalog.json에서 6대 영역 15개 아키텍처 피트니스 함수의 기준 지표, 코드 경로, CI 워크플로, 표준 근거, 실행 명령, 증거 경로를 1:1 매트릭스로 제공한다. -->
<!-- [확인] python3 -B scripts/sync_fitness_functions.py --check --strict --json (PR #28에서 자동 동기화·역방향 게이트 결합) 및 ~/githubs/bin/source-header lint --strict .. -->
<!-- [한계] 신규 아키텍처 게이트나 워크플로를 추가할 때는 catalog.json에 함께 등록해야 역방향 커버리지 검사를 통과한다. -->

> 단일 정본 JSON: [`catalog.json`](catalog.json) · 상위 명세 허브: [`docs/specs/README.md`](../README.md) · 업무 플레이북: [`START_HERE.md`](../../../START_HERE.md)

## 1. 6대 영역 · 15종 아키텍처 피트니스 함수 5중 근거 매트릭스

| ID | 영역 | 피트니스 함수 | 통과 기준 (`Metric`) | 코드 · 워크플로 | 표준 근거 · 실측 증거 |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **`FF-01`** | 순수 코어 | Pure Domain Stdlib-Only AST Boundary | `src/basisbook/domain/*` 외부 import `0`건 | [`test_domain_policies.py`](../../../tests/unit/test_domain_policies.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`ADR-0002`](../../adr/0002-master-decisions-and-v3-architecture.md) · [`unit-tests.xml`](../../reports/raw/unit-tests.xml) |
| **`FF-02`** | 순수 코어 | 7-Format Input Policy & PDF Fail-Closed Block | `PDF`/`XML`/`HTML` 허용 `0`건 · 7종 좌표 파싱 | [`input_format_policy.py`](../../../src/basisbook/domain/policies/input_format_policy.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`preliminary-estimation-srs.md`](../../requirements/preliminary-estimation-srs.md) · [`unit-tests.xml`](../../reports/raw/unit-tests.xml) |
| **`FF-03`** | 순수 코어 | 15 Regulated Professions & Non-Echoing PII/AI Guard | 계산 응답 100% 면책 봉투 · 개인정보/AI `422` 비반사 | [`guard.py`](../../../src/basisbook/domain/compliance/guard.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md`](../../reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md) · [`unit-tests.xml`](../../reports/raw/unit-tests.xml) |
| **`FF-04`** | 순수 코어 | 4,096 Exhaustive Commerce & Venue Invariant Matrix | `4,096/4,096` 조합 `K-IFRS 1115`·안전 불변식 통과 | [`commerce/engine.py`](../../../src/basisbook/domain/commerce/engine.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`commerce-and-venue-srs.md`](../../requirements/commerce-and-venue-srs.md) · [`unit-tests.xml`](../../reports/raw/unit-tests.xml) |
| **`FF-05`** | 저장소·API | SQLite 3 Migration, Hash Chain, & Verified Backup/Restore | `v1->v2` 무손실 · `0700/0600` · 변조 백업 거부 | [`sqlite_store.py`](../../../src/basisbook/storage/sqlite_store.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md`](../LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md) · [`unit-tests.xml`](../../reports/raw/unit-tests.xml) |
| **`FF-06`** | 저장소·API | FastAPI Defense Middleware & 100% Web Route Coverage | 48/48 `/api/v1/*` 웹 연결 · ASGI `6/6` 통과 | [`app.py`](../../../src/basisbook/api/app.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`OVERLOAD_AND_RESILIENCE_STRATEGY.md`](../OVERLOAD_AND_RESILIENCE_STRATEGY.md) · [`unit-tests.xml`](../../reports/raw/unit-tests.xml) |
| **`FF-07`** | 저장소·API | OpenAPI 3.1 Contract Snapshot & Breaking-Change Diff | 스냅샷 드리프트 `0`건 · 55경로 파괴 변경 `0`건 | [`check_openapi_compat.py`](../../../scripts/check_openapi_compat.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`basisbook-v1.openapi.json`](../../../contracts/openapi/basisbook-v1.openapi.json) |
| **`FF-08`** | 웹·E2E | Static Web OWASP ASVS CSP & Bundle Gzip Budget | 위험 싱크 `0`건 · 워크스페이스 `<= 70 KiB` · 외부 CDN `0`건 | [`check_web_bundle_budget.py`](../../../scripts/check_web_bundle_budget.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`owasp-audit-report.md`](../../security/owasp-audit-report.md) · [`data.json`](../../data.json) |
| **`FF-09`** | 웹·E2E | Real Headless Chrome (CDP) 5-Workspace E2E Suite | 5개 워크스페이스 콘솔 오류 `0`건 · 예외 `0`건 · HTTP 4xx/5xx `0`건 | [`test_workspaces_browser_e2e.py`](../../../tests/e2e/test_workspaces_browser_e2e.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`GUIDE.md`](../../GUIDE.md) · [`facts.v1.json`](../../docsync/facts.v1.json) |
| **`FF-10`** | 정형·카오스 | 3-Layer Formal Verification (`Alloy 6` · `TLA+` · `Z3`) | Alloy `9/9` + `1/1` · TLA+ `1,600`상태 `0`위반 · Z3 `6/6 unsat` | [`verify_formal_specs.py`](../../../scripts/verify_formal_specs.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`formal/README.md`](../../../formal/README.md) · [`formal-verification.json`](../../reports/raw/formal-verification.json) |
| **`FF-11`** | 정형·카오스 | 4-Domain Chaos Toolkit Fault-Injection Baseline | 4대 영역 12종 실험 유효 · `prod_write_forbidden=true` | [`experiments.json`](../chaos/experiments.json) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`DR_AND_CHAOS_ENGINEERING_STRATEGY.md`](../DR_AND_CHAOS_ENGINEERING_STRATEGY.md) |
| **`FF-12`** | IaC·비용 | Terraform `$10` Serverless Cost Guard & Rollback Safety | `min=0` · `cpu_idle=true` · `<= 15,000 KRW` · 보호 자원 삭제 차단 | [`check_cost_guardrails.py`](../../../infra/terraform/check_cost_guardrails.py) · [`cost.yml`](../../../.github/workflows/cost.yml) | [`DEPLOYMENT_STRATEGY.md`](../DEPLOYMENT_STRATEGY.md) · [`facts.v1.json`](../../docsync/facts.v1.json) |
| **`FF-13`** | 공급망·보안 | Gitleaks, Trivy, Checkov, & MIT SPDX License Policy | 비밀 유출 `0`건 · Trivy `HIGH/CRITICAL 0`건 · MIT `LICENSE` SHA-256 일치 | [`check_license_policy.py`](../../../scripts/check_license_policy.py) · [`security.yml`](../../../.github/workflows/security.yml) | [`open-source-and-copyright-compliance.md`](../../legal/open-source-and-copyright-compliance.md) · [`gitleaks.json`](../../reports/raw/gitleaks.json) |
| **`FF-14`** | 품질·SSOT | Ruff `CC<=10`, Pyright `0` Errors, Coverage `>= 80%` | `ruff 0` · `pyright 0` · 통합 커버리지 `88.91% >= 80%` | [`measure_coverage.py`](../../../scripts/measure_coverage.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`pyproject.toml`](../../../pyproject.toml) · [`coverage.json`](../../reports/raw/coverage.json) |
| **`FF-15`** | 품질·SSOT | Bidirectional Use-Case AST Lock, Tech Stack, SVGs, `docsync` | `69/69` + `8/8` 구현 · AST 드리프트 `0` · SVG `25/25` · `docsync 0` | [`sync_use_cases.py`](../../../scripts/sync_use_cases.py) · [`ci.yml`](../../../.github/workflows/ci.yml) | [`START_HERE.md`](../../../START_HERE.md) · [`code-sync.lock.json`](../../use-cases/code-sync.lock.json) |
