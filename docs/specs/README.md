---
title: basisbook 코드 연동 명세 · 피트니스 함수 · 정형 검증 허브
description: '코드·테스트·정형명세·계약 변경 시 같은 Pull Request에서 함께 갱신하는 5대 시스템 전략, 피트니스 함수, 카오스 정본, 수직 슬라이스 및 EARS 요구사항 단일 색인'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-02'
---

# 코드 연동 명세 · 피트니스 함수 · 정형 검증 허브 (`docs/specs/`)

<!-- [왜] 코드·스키마·계약·정형명세와 1:1로 맞물려 함께 갱신해야 하는 핵심 엔지니어링 전략, 피트니스 함수 정본, 카오스 명세, 수직 슬라이스 허브를 한곳에 집약한다. -->
<!-- [동작] 5대 시스템 전략 명세, 피트니스 함수, 카오스 정본, 11개 수직 슬라이스, EARS 요구사항 4종, Alloy·TLA+·Z3 정형명세로의 진입표를 제공한다. -->
<!-- [확인] make verify-gates-and-tests, scripts/verify_formal_specs.py, scripts/sync_use_cases.py --check. -->
<!-- [한계] 프로젝트 계약·장기 전략 로드맵은 docs/reference/에, 의사결정 이력은 docs/adr/에, 장애 런북은 docs/runbooks/에 유지한다. -->

> 상위 문서 색인: [`docs/README.md`](../README.md) · 업무 플레이북: [`START_HERE.md`](../../START_HERE.md) · 프로젝트 표준 참고: [`docs/reference/README.md`](../reference/README.md) · 정형명세 허브: [`formal/README.md`](../../formal/README.md)

## 1. 코드 연동 명세 · 전략 · 피트니스 함수 · 정형 검증 목록

| 문서 | 관련 결정 기록 | 다루는 범위 | 기계적 검증 게이트 |
| :--- | :--- | :--- | :--- |
| [액터 · 관점 · 수직 슬라이스 온보딩 허브 (`slices/README.md`)](slices/README.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | 17대 액터, 5대 독자 5분 진입 경로, 4대 관점 11개 개별 수직 슬라이스(`b1`~`p2`), 100% 역방향 커버리지 | `scripts/sync_use_cases.py --check` (`69/69` + `8/8`, `PLANNED 0`) |
| [17대 액터별 전용 핸드북 허브 (`actors/README.md`)](actors/README.md) | [ADR-0003](../adr/0003-api-design-and-vpc-jwt-policy.md) | `A01`~`A17` 개별 액터별 워크스페이스·JWT RBAC·유즈케이스·호출 API·Fail-Closed 금지 경계 핸드북 17종 | `scripts/sync_actor_docs.py --check --json` (`17`액터 `18`파일 드리프트 `0`) |
| [아키텍처 피트니스 함수 정본 (`fitness-functions/README.md`)](fitness-functions/README.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | 6대 영역 15종 자동 검증 게이트의 코드·워크플로·표준·명령·증거 5중 계보 | `scripts/sync_fitness_functions.py --check --strict` |
| [API 설계 · VPC mTLS/JWT · RFC 9457/9745 · 멱등성 · 커서/ETag 정책 (`API_POLICY.md`)](API_POLICY.md) | [ADR-0003](../adr/0003-api-design-and-vpc-jwt-policy.md) | VPC mTLS + RFC 8725 비대칭 JWT(5분 TTL), 5역할 RBAC, RFC 9457 오류, IETF `Idempotency-Key`(400/409/422), `AIP-158` 커서, `AIP-154` `ETag`/`412`, RFC 9745 `@timestamp` 폐기, IETF `RateLimit` | `make verify-formal-specs`, `make check-openapi-compat`, `make test-integration-api` |
| [서버리스 배포 전략 · 이중 서명 태그 롤백 (`DEPLOYMENT_STRATEGY.md`)](DEPLOYMENT_STRATEGY.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | Cloud Run v2 카나리·블루-그린, `app-prod-*`/`infra-prod-*` 이중 태그 롤백, WIF 3계정 최소 권한 | `test_ops_and_rollback.py`, `check_cost_guardrails.py` |
| [로컬 SQLite 3 영속 저장·마이그레이션·백업 전략](LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | WAL 모드, `0700/0600` 권한, `v1->v2` 무파괴 확장, 시나리오 A/B 비교, 무결성 백업/복원 | `test_local_sqlite_storage.py`, `make check-local-db` |
| [동시성 제어 · 수치 결정론 전략](CONCURRENCY_AND_DETERMINISM_STRATEGY.md) | [ADR-0001](../adr/0001-architecture-and-control-layers.md) | 부동소수점 `0`건 `Decimal`, 10회 `SHA-256` 재현성, 로컬 `threading.Lock`·`SQLite WAL` 동시성 | `test_domain_policies.py`, `test_estimation_engine.py` |
| [과부하 차단 · 속도 제한 · 회복 탄력성 전략](OVERLOAD_AND_RESILIENCE_STRATEGY.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | `413`·`429`(`10,000 IP` LRU)·`401`·`428`·`422` 5단계 입구 방어선 및 예산 회로 차단기 | `test_api_security.py`, `test_api_http_integration.py` |
| [재해 복구 · 4대 영역 카오스 엔지니어링 전략](DR_AND_CHAOS_ENGINEERING_STRATEGY.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | `Chaos Toolkit` 4대 영역 12종 실험 정본([`chaos/experiments.json`](chaos/experiments.json)) 및 위험 범위 가드 | `scripts/run_chaos_suite.py --check` |
| [EARS 요구사항 명세서 4종 (`docs/requirements/`)](../requirements/operations-and-enterprise-srs.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | [`preliminary-estimation`](../requirements/preliminary-estimation-srs.md) · [`hotel-ops-and-remodeling`](../requirements/hotel-ops-and-remodeling-srs.md) · [`commerce-and-venue`](../requirements/commerce-and-venue-srs.md) · [`operations-and-enterprise`](../requirements/operations-and-enterprise-srs.md) | `req-lint --strict` (`66/66` · 오류 `0` · 경고 `0`) |
| [정형명세 허브 — Alloy 6 · TLA+ TLC · Z3 (`formal/`)](../../formal/README.md) | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) | `Alloy 6` 9/9 + 1/1, `TLA+ TLC` 1,600상태 0위반, `Z3 SMT` 6/6 `unsat` | `scripts/verify_formal_specs.py --write-evidence` |
