---
title: basisbook 재해 복구 및 4대 영역 카오스 엔지니어링 전략 명세서
description: 'Principles of Chaos Engineering 및 Chaos Toolkit 오픈 API 기반 4대 영역 12종 결함 주입 회귀 안전망, 위험 범위 가드, 로컬 SQLite 복원 훈련 및 주간 카오스 리포트 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 재해 복구 및 4대 영역 카오스 엔지니어링 전략 명세서 (`basisbook`)

<!-- [왜] 정상 경로 단위 테스트만으로는 손상된 SQLite 백업, 변조된 감사 해시 체인, 만료 기준 팩, 비허용 바이너리·개인정보 폭주, 속도 제한·본문 상한 초과, Terraform 비용 가드 이탈 같은 부분 장애를 상시 검증할 수 없으므로 표준화된 카오스 실험 체계가 필요하다. -->
<!-- [동작] Chaos Toolkit 오픈 API 스키마(docs/specs/chaos/experiments.json 4대 영역 12종)와 scripts/run_chaos_suite.py 실행기를 연결해 위험 범위 가드(blast_radius_guard) 아래 사전/사후 정상 상태 검증과 SHA-256 봉인 리포트를 생성한다. -->
<!-- [확인] python3 -B scripts/run_chaos_suite.py --check, python3 -B scripts/run_chaos_suite.py --mode fast --environment ci-ephemeral, scripts/test_pipeline_and_reports.py. -->
<!-- [한계] 실제 상용 트래픽 쓰기 장애 주입은 prod_write_forbidden=true로 차단하며, 모든 파괴적 주입은 임시 디렉터리·에뮬레이터·CI 격리 환경에서만 실행한다. -->

> 상위 색인: [`docs/specs/README.md`](README.md) · 개념·사례·도구 가이드: [`../reference/CHAOS_ENGINEERING_CONCEPTS_CASES_AND_TOOLS.md`](../reference/CHAOS_ENGINEERING_CONCEPTS_CASES_AND_TOOLS.md) · 실험 정본: [`chaos/experiments.json`](chaos/experiments.json)

## 1. 4대 영역 12종 카오스 결함 주입 매트릭스

| 영역 | 실험 ID | 주입 장애 · 시나리오 | 검증 실행기 · 근거 테스트 |
| :--- | :--- | :--- | :--- |
| **1. 저장소 · 재해 복구** (`storage-dr`) | `CHAOS-DB-01` | 손상된 SQLite 백업 파일 및 변조된 `audit_hash_entries` 백업 복원 시도 → Fail-Closed 거부 및 원본 무손상 유지 | `test_local_sqlite_storage.py` |
| **1. 저장소 · 재해 복구** | `CHAOS-DB-02` | 구버전 `v1` SQLite DB 파일 업그레이드(`v1 -> v2`) 중 기존 계산 이력·해시 체인 무손실 보존 | `test_local_sqlite_storage.py` |
| **1. 저장소 · 재해 복구** | `CHAOS-DB-03` | 만료된 2026 기준 팩 또는 비정상 JSON 기준 팩 주입 시 `ref-packs audit` 만료 경보 및 계산 차단 | `test_stage1_ops_and_analytics.py` |
| **2. 도메인 · 수치 정합성** (`domain-determinism`) | `CHAOS-DOM-01` | 통화(`KRW` vs `USD`)·기간·회계기준 불일치 및 환각 수치 초안 주입 → `VALUE_MISMATCH` 차단 | `test_domain_policies.py` |
| **2. 도메인 · 수치 정합성** | `CHAOS-DOM-02` | 미증빙 `P0` 요청 강등, 4,096개 연계 장소 조합 및 `Alloy 6`·`TLA+`·`Z3` 정형 반례 탐색 | `test_commerce_and_venue_engine.py`, `verify_formal_specs.py` |
| **2. 도메인 · 수치 정합성** | `CHAOS-DOM-03` | `PDF`/바이너리/`XML`/`HTML` 비허용 파일 주입 → `UnsupportedDocumentFormatError` (`HTTP 422`) 차단 | `test_input_format_and_parsers.py` |
| **3. 보안 · 법규 · 과부하** (`security-overload`) | `CHAOS-SEC-01` | 주민등록번호·계좌번호·고영향 AI 키워드 주입 → `HTTP 422` 원문 비반사(Non-Echoing) 차단 | `test_privacy_and_compliance.py`, `test_api_http_integration.py` |
| **3. 보안 · 법규 · 과부하** | `CHAOS-SEC-02` | 버스트 초과 속도 제한(`HTTP 429`), `> 2 MiB` 본문 폭주(`HTTP 413`), `10,000+` IP 메모리 DoS LRU 축출 | `test_api_security.py`, `test_api_http_integration.py` |
| **3. 보안 · 법규 · 과부하** | `CHAOS-SEC-03` | 정적 웹 `innerHTML`/외부 CDN/`/Users/` 경로 유출/위험 Mermaid SVG `foreignObject` 주입 차단 | `test_showcase_site.py`, `test_web_bundle_budget.py` |
| **4. 공급망 · 인프라 · 계약** (`ops-supply-chain`) | `CHAOS-OPS-01` | OpenAPI 3.1 파괴적 계약 변경(필수 입력 추가·응답 필드 삭제·null 전환) 주입 → Diff 게이트 차단 | `test_openapi_contracts.py` |
| **4. 공급망 · 인프라 · 계약** | `CHAOS-OPS-02` | Terraform `$10` 비용 가드 이탈(`min_instance_count=1`, `VPC Connector`, `GKE`) 및 보호 자원 삭제 플랜 차단 | `check_cost_guardrails.py`, `test_ops_and_rollback.py` |
| **4. 공급망 · 인프라 · 계약** | `CHAOS-OPS-03` | MIT `LICENSE` 변조·AGPL 런타임 의존성·교차 태그(`infra-prod-*` -> 앱 롤백) 오입력 차단 | `test_ops_and_rollback.py`, `check_license_policy.py` |

## 2. 위험 범위 가드 (`blast_radius_guard`) 및 실행 방법

- `prod_write_forbidden: true`: 상용 클라우드 쓰기 장애 주입은 코드 차원에서 원천 차단한다.
- 허용 환경: `local-ephemeral`, `ci-ephemeral`만 실행 허용.
- 검증 명령:
  ```bash
  python3 -B scripts/run_chaos_suite.py --check
  python3 -B scripts/run_chaos_suite.py --mode fast --environment ci-ephemeral
  ```
