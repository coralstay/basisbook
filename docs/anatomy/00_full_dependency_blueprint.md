---
title: 00. 전체 파일 의존성 역추적 해부도 (3단계 학습 목표)
description: 'basisbook 순수 도메인 코어·문서 파싱/수치 원장/샌드박스·오케스트레이션/제어 평면/온보딩 동기화를 3단계 의존성 순서로 학습하는 전체 해부 지도'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# 00. 전체 파일 의존성 역추적 해부도 (1차 목표 -> 2차 목표 -> 3차 목표)

<!-- [왜] 코드를 위에서 아래로 무작정 읽지 않고, 외부 의존성이 0개인 순수 수치 불변식에서 바깥 어댑터로 나아가는 단방향 읽기 순서를 제공해 학습과 프로그래밍을 동시에 진행한다. -->
<!-- [동작] 1차(순수 코어·포트) -> 2차(파싱·원장·샌드박스) -> 3차(오케스트레이션·제어 평면·채널·평가) 목표별 진입 파일과 검증 게이트를 표로 연결한다. -->
<!-- [확인] python3 -B scripts/build_site.py --check --strict --json (본 문서의 모든 상대 링크 실존 검증). -->
<!-- [한계] 0단계 시점에는 1차 목표 코어와 온보딩 동기화 장치 코드만 실존하며 2~3차 목표 어댑터 파일은 구현 시점에 링크를 추가한다. -->

> `basisbook` 코드베이스는 바깥의 프레임워크·인프라 어댑터가 안쪽의 순수 도메인 불변식에 의존하는 단방향 구조다. 아래 3단계 순서로 읽고 1줄 파괴 반증 실험을 수행하며 학습한다.

## 1. 3단계 학습 목표 총괄표

| 목표 단계 | 담당 영역 | 진입 장 | 현재 상태 및 판정 게이트 |
| :--- | :--- | :--- | :--- |
| **1차 목표 · 순수 도메인 코어와 14개 포트** | 불변 모델(`Decimal`·좌표) · 비교 가능성 정책 · 주장 근거 검증기 · 예산/소유권 가드 · 14개 `Protocol` 포트 | [01장](01_core_numeric_policies_and_ports.md) | **구현 완료** · `make test-unit-domain`, `make lint-headers-code-srs` |
| **2차 목표 · 7종 파일 파싱 · 불변 저장 · 격리 계산** | PDF 제외 7종 파싱(`CSV`·`TSV` / `JSON`·`JSONL`·`YAML` / `Markdown`·`TXT`) · `Decimal` 적산 · 불변 저장 · 격리 계산 | [02장](02_ingestion_ledger_and_sandbox.md) | **순수 7종 파서 구현 완료** · `make test-unit-domain` |
| **3차 목표 · 오케스트레이션 · 제어 평면 · 채널 · 동기화** | `LangGraph` · `Temporal` · `Redis Streams` · `LiteLLM`/`Gemini` · 5개 채널 · 온보딩 동기화 엔진 | [03장](03_orchestration_temporal_channels_and_eval.md) | **온보딩 동기화 구현 완료** · `make check-onboarding-site` |
| **4차 목표 · 로컬 SQLite 3 · 5대 워크스페이스 · OpenAPI 3.1** | `SQLite 3` WAL `v1->v2` · 해시 체인 · 백업/복원 · FastAPI 55경로 방어선 · Headless Chrome E2E | [04장](04_local_sqlite_web_and_api_hardening.md) | **구현 완료** · `make test-integration-api`, `make test-e2e-browser` |
| **5차 목표 · 적대적 파괴 반증 20선 · 자가 점검 24문항** | 비정상 경로·법규·SQLite 변조·OpenAPI 파괴·비용 이탈 20선 반증 및 백지 복원 점검 24문항 | [05장](05_adversarial_falsification_experiments.md) · [06장](06_full_codebase_reconstruction_guide.md) | **구현 완료** · `make verify-gates-and-tests`, `make verify-formal-specs` |

## 2. 현재 실존 파일 역추적 지도 (0단계)

### 2-1. 순수 함수형 코어 (외부 의존성 `0`개)

| 파일 | 역할 |
| :--- | :--- |
| [`models.py`](../../src/basisbook/domain/models.py) | `SourceLocation`, `DocumentSnapshot`, `NumericFactRecord`, `CalculationRecord`, `DraftNumericClaim`, `ExecutionBudgetLimit`, `RunOwnershipRecord` 불변 모델 |
| [`comparison_policy.py`](../../src/basisbook/domain/policies/comparison_policy.py) | 통화·단위·기간 길이·회계기준 비교 가능성 판정 및 잠정치 대 확정치 상충 수치 탐지 |
| [`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py) | 보고서 초안의 수치 주장을 원장·계산 기록과 `Decimal` 정밀도로 1:1 대조하는 강제 검증기 |
| [`control_guard_policy.py`](../../src/basisbook/domain/policies/control_guard_policy.py) | 단계·토큰·비용·시간 회로 차단기 및 테넌트·소유자·승인자 역할 인가 규칙 |
| [`control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) | 12개 제어·도메인 계층을 고정하는 14개 추상 `Protocol` 계약 정본 |
| [`estimation/models.py`](../../src/basisbook/domain/estimation/models.py) · [`estimation/engine.py`](../../src/basisbook/domain/estimation/engine.py) · [`estimation/formatter.py`](../../src/basisbook/domain/estimation/formatter.py) | 재료·노무·경비 가견적 모델, 부가가치세·포장 단위·환율 정규화, 4종 단가 채택, `Decimal` 적산·3구간·시나리오 비교 및 마크다운 보고서 |
| [`budget_optimizer/optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) · [`remodeling/composite_unit_price.py`](../../src/basisbook/domain/remodeling/composite_unit_price.py) · [`remodeling/korea_public_rates.py`](../../src/basisbook/domain/remodeling/korea_public_rates.py) | 증빙 기반 `P0`/`P1` 분리, 다중 선택 배낭 최적화, 대한건설협회 2026 하반기 시중노임·조달청 제비율 호텔 리모델링 일위대가 |
| [`hotel_operations/standards_2026.py`](../../src/basisbook/domain/hotel_operations/standards_2026.py) · [`hotel_operations/engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) | `USALI 12판` 월간 호텔 운영 가견적, 2026 최저임금·4대보험·야간 50% 가산, 린넨 `3~5 PAR`, 2026 등급보류·레지오넬라 감사 |
| [`input_format_policy.py`](../../src/basisbook/domain/policies/input_format_policy.py) · [`deterministic_parsers.py`](../../src/basisbook/domain/ingestion/deterministic_parsers.py) | `PDF`·바이너리·`XML`/`HTML` 차단 및 `CSV`·`TSV`·`JSON`·`JSONL`·`YAML`·`Markdown`·`TXT` 7종 결정론적 파싱 |
| [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) · [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) · [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) · [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) · [`test_input_format_and_parsers.py`](../../tests/unit/test_input_format_and_parsers.py) | 순수 정책, 가견적, 배낭 최적화, 리모델링, `USALI` 호텔 운영, 7종 파서·`PDF` 차단 및 외부 `import` `0`건 AST 테스트 |

### 2-2. 학습·온보딩 동기화 및 정적 보안 감사 장치

| 파일 | 역할 |
| :--- | :--- |
| [`showcase_catalog.py`](../../scripts/showcase_catalog.py) | 12개 제어 계층, 반증 실험 시나리오, 핵심 문서 기둥 정적 메타데이터 정본 |
| [`site_data.py`](../../scripts/site_data.py) | 실저장소 파일·포트·기술스택·해부 장 파생 및 `OWASP ASVS` 정적 웹 보안 감사 순수 코어 |
| [`build_site.py`](../../scripts/build_site.py) | `docs/data.json` · `docs/data.js` 원자적 생성 및 `--check --strict --json` CLI |
| [`generate_tech_stack_docs.py`](../../scripts/generate_tech_stack_docs.py) | `docs/tech-stack/catalog.json` 정본 기반 마크다운 허브 생성 및 `pyproject.toml` 커버리지 검증기 |
| [`docs/index.html`](../index.html) · [`docs/app.js`](../app.js) · [`docs/styles.css`](../styles.css) | 외부 CDN·빌드 도구 의존성 `0`개의 정적 온보딩·학습 허브 및 안전 마크다운 모달 리더 |

- **다음 장**: [01. 순수 도메인 모델 · 수치 비교 정책 · 14개 포트 계약](01_core_numeric_policies_and_ports.md)
