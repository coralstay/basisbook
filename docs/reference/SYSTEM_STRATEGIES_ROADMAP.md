---
title: basisbook 전 계층 시스템 아키텍처 전략 로드맵 (01~15)
description: 'L1~L6 전 계층을 관통하는 15대 시스템 아키텍처 전략(수치 결정론·영속성·동시성·과부하·보안·OpenAPI·번들예산·정형검증·카오스·FinOps·문서 SSOT 등)의 적용 현황과 확장 로드맵'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 전 계층(`L1~L6`) 시스템 아키텍처 전략 로드맵 (`01 ~ 15`)

<!-- [왜] 개별 기능 구현만 이어가면 동시성·과부하·영속성·계약 호환·프론트엔드 번들·정형 검증·카오스·비용 통제 같은 횡단 전략이 누락되기 쉬우므로 15대 시스템 전략의 적용 현황과 검증 게이트를 단일 로드맵으로 추적한다. -->
<!-- [동작] 15대 횡단 전략별 적용 계층, 현재 구현 상태, 단일 정본 문서, 기계적 검증 게이트 및 향후 확장 조건을 매트릭스로 정리한다. -->
<!-- [확인] ~/githubs/bin/docsync check . --strict, scripts/sync_fitness_functions.py --check --strict, ~/githubs/bin/source-header lint --strict .. -->
<!-- [한계] 본 로드맵은 로컬 전용 운영(SQLite 3 + 127.0.0.1) 기준 완료 항목과 Tier 1 클라우드 확장 시 활성화할 항목을 구분해 기록한다. -->

> 상위 색인: [`docs/reference/README.md`](README.md) · 마스터 의사결정: [`docs/adr/0002-master-decisions-and-v3-architecture.md`](../adr/0002-master-decisions-and-v3-architecture.md) · 피트니스 함수 정본: [`docs/specs/fitness-functions/README.md`](../specs/fitness-functions/README.md)

## 1. 15대 횡단 아키텍처 전략 적용 매트릭스

| 번호 | 전략 영역 | 대상 계층 | 현재 상태 | 단일 정본 문서 / 코드 | 기계적 검증 게이트 |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **01** | **함수형 코어 · 순수 `Decimal` 결정론** | `L1` | **적용 완료** | [`CONCURRENCY_AND_DETERMINISM_STRATEGY.md`](../specs/CONCURRENCY_AND_DETERMINISM_STRATEGY.md) | `test_domain_policies.py` (외부 import `0`건 AST 게이트), `Z3` 6/6 `unsat` |
| **02** | **입력 형식 통제 (7종 허용 · `PDF` 차단)** | `L1~L2` | **적용 완료** | [`input_format_policy.py`](../../src/basisbook/domain/policies/input_format_policy.py) | `test_input_format_and_parsers.py` (`PDF`/XML/HTML 100% 차단) |
| **03** | **로컬 영속성 · 스키마 확장 · 감사 해시 체인** | `L2` | **적용 완료** | [`LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md`](../specs/LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md) | `test_local_sqlite_storage.py` (`v1->v2` · `backup/restore` · 변조 차단) |
| **04** | **동시성 제어 · 스냅샷 일관성 · 결정적 해시** | `L1~L2` | **적용 완료** | [`CONCURRENCY_AND_DETERMINISM_STRATEGY.md`](../specs/CONCURRENCY_AND_DETERMINISM_STRATEGY.md) | `SQLite WAL` + `busy_timeout=5000ms` + 10회 반복 SHA-256 일치 테스트 |
| **05** | **과부하 차단 · 속도 제한 · 본문 상한 · 회로 차단기** | `L2~L3` | **적용 완료** | [`OVERLOAD_AND_RESILIENCE_STRATEGY.md`](../specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md) | `test_api_security.py` (`429`/`413`/`10,000 IP` LRU), `control_guard_policy.py` |
| **06** | **15개 국가 전문자격사 면책 · 개인정보/AI 422 차단** | `L1~L3` | **적용 완료** | [`SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md`](SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md) | `test_privacy_and_compliance.py`, HTTP `422`/`428` ASGI 통합 테스트 |
| **07** | **정적 웹 보안 (`OWASP ASVS` · 제로-인라인 CSP)** | `L4` | **적용 완료** | [`owasp-audit-report.md`](../security/owasp-audit-report.md) | `build_site.py --check --strict`, `test_api_security.py`, Headless Chrome E2E |
| **08** | **정적 타입 · 커버리지 · 코드 복잡도 게이트** | `L1~L5` | **적용 완료** | [`pyproject.toml`](../../pyproject.toml) | `ruff` (`CC<=10`), `pyright` (`0`오류), `coverage` (`88.91% >= 80%`) |
| **09** | **OpenAPI 3.1 계약 스냅샷 · 하위 호환성 Diff** | `L3~L4` | **적용 완료** | [`contracts/openapi/basisbook-v1.openapi.json`](../../contracts/openapi/basisbook-v1.openapi.json) | `update_openapi_contract.py --check`, `check_openapi_compat.py` (10규칙) |
| **10** | **정적 웹 번들 gzip 예산 · 외부 CDN 차단** | `L4` | **적용 완료** | [`scripts/check_web_bundle_budget.py`](../../scripts/check_web_bundle_budget.py) | `test_web_bundle_budget.py`, `ci.yml` Step Summary |
| **11** | **3계층 정형 명세 (`Alloy 6` · `TLA+` · `Z3`)** | `L1` | **적용 완료** | [`formal/README.md`](../../formal/README.md) | `scripts/verify_formal_specs.py` (Alloy 9/9 + TLA+ 1,600상태 + Z3 6/6) |
| **12** | **재해 복구 · 4대 영역 카오스 엔지니어링** | `L2~L6` | **적용 완료** | [`DR_AND_CHAOS_ENGINEERING_STRATEGY.md`](../specs/DR_AND_CHAOS_ENGINEERING_STRATEGY.md) | `docs/specs/chaos/experiments.json`, `scripts/run_chaos_suite.py` |
| **13** | **배포 · 이중 서명 태그 롤백 · 무우회 CI/CD** | `L5~L6` | **적용 완료** | [`DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md) | `test_ops_and_rollback.py`, `actionlint`, `test_pipeline_and_reports.py` |
| **14** | **FinOps 비용 가드 (`$0` 로컬 · `$10` 서버리스)** | `L6` | **적용 완료** | [`SLA_SLO_CONTRACT.md`](SLA_SLO_CONTRACT.md) | `check_cost_guardrails.py`, `terraform test`, `tflint`, `infracost.yml` |
| **15** | **Code-as-SSOT 양방향 문서 · 피트니스 · 중복 차단** | `L1~L6` | **적용 완료** | [`START_HERE.md`](../../START_HERE.md) | `sync_use_cases.py`, `sync_fitness_functions.py`, `code_doc_impact_guard.py`, `doc_dedup_guard.py`, `docsync --strict` |

## 2. 향후 Tier 1 클라우드 · 멀티 에이전트 확장 백로그 (현재 의도적 유휴 경계)

- **Tier 1 영속·분산 저장소**: 다중 법인 동시 쓰기가 필요할 때 `SQLite 3`에서 `PostgreSQL 16+` (`FORCE RLS` + `pgvector`) + `MinIO/GCS WORM`으로 `StoragePort` 어댑터 교체.
- **Temporal · LangGraph 장기 워크플로 어댑터**: 다문서 비동기 장시간 분석 및 외부 모델(`LiteLLM`/`Gemini`) 호출이 필요할 때 14개 `Protocol` 포트 뒤에 어댑터 결합(현재 순수 결정론 로컬 계산으로 100% 자족 동작).
