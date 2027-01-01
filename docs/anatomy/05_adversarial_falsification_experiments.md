---
title: 05. 적대적 파괴 반증 실험 20선 (비정상 경로 · 법규 · SQLite · 계약 · 공급망)
description: '순수 코어, 7종 입력 경계, 15개 전문업역 면책, SQLite 백업 변조, OpenAPI 파괴 변경, 웹 XSS/CDN, Terraform 비용 이탈 20종 적대적 반증 시나리오와 영구 회귀 테스트 매핑'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 05. 적대적 파괴 반증 실험 20선 (비정상 경로 · 법규 · 영속성 · 계약 · 공급망)

<!-- [왜] 정상 경로(Happy Path) 통과만으로는 비허용 입력, 환각 수치, 법규 우회, SQLite 변조, 계약 파괴, 비용 누수를 막을 수 없으므로 20종 적대적 파괴 시나리오를 실제 방어 코드·테스트와 1:1로 연결해 반증 학습한다. -->
<!-- [동작] 도메인·법규·영속성/API·웹/계약/인프라 4개 영역 20개 파괴 시나리오의 공격 입력, 방어 코드 경로, 영구 봉쇄 테스트를 표로 제공한다. -->
<!-- [확인] scripts/build_site.py --check --strict --json (모든 상대 링크 실존 검증) 및 make verify-gates-and-tests. -->
<!-- [한계] 실제 파괴 주입 시 작업 트리를 변경한 경우에는 반증 확인 직후 반드시 git checkout으로 원복한다. -->

> 이전 장: [04. 로컬 SQLite 3 · 5대 워크스페이스 · API 방어선](04_local_sqlite_web_and_api_hardening.md) · 다음 장: [06. 코드베이스 완전 역추적 복원 자가 점검 24문항](06_full_codebase_reconstruction_guide.md)

## 1. 순수 도메인 · 입력 경계 · 법규 면책 파괴 실험 (1 ~ 8번)

| 번호 | 파괴 · 우회 시나리오 | 방어 위치 | 영구 회귀 테스트 |
| :---: | :--- | :--- | :--- |
| **1** | `src/basisbook/domain/*`에 외부 패키지(`fastapi`, `requests`) 임포트 삽입 | [`models.py`](../../src/basisbook/domain/models.py) | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |
| **2** | `KRW`와 `USD` 또는 연간과 분기 수치를 환율 근거 없이 직접 비교 시도 | [`comparison_policy.py`](../../src/basisbook/domain/policies/comparison_policy.py) | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |
| **3** | 보고서 초안에 원장·계산 기록과 1자리 어긋난 환각 수치 삽입 | [`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py) | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |
| **4** | `PDF` 매직 바이트(`%PDF-1.7`) 또는 `.xml`/`.html` 파일 업로드 시도 | [`input_format_policy.py`](../../src/basisbook/domain/policies/input_format_policy.py) | [`test_input_format_and_parsers.py`](../../tests/unit/test_input_format_and_parsers.py) |
| **5** | 주민등록번호·계좌번호·고영향 AI(개인 대출·채용 판정) 문구 주입 | [`guard.py`](../../src/basisbook/domain/compliance/guard.py) | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |
| **6** | 반려동물 동물용 의약품·웰니스 질병 치료·비전통주 온라인 배송 판매 시도 | [`engine.py`](../../src/basisbook/domain/commerce/engine.py) | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |
| **7** | 증빙 없는 `P0` 요청 강등 우회 또는 배낭 최적화 국소해 오류 | [`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |
| **8** | 최저임금 미만 시급 입력, 야간 50% 가산 누락, 레지오넬라 60℃ 미달 무시 | [`engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |

## 2. SQLite 영속성 · API 과부하 · 웹 보안 · 계약 · 공급망 파괴 실험 (9 ~ 20번)

| 번호 | 파괴 · 우회 시나리오 | 방어 위치 | 영구 회귀 테스트 |
| :---: | :--- | :--- | :--- |
| **9** | 구버전 `v1` SQLite DB 업그레이드 시 기존 계산 이력 유실 여부 | [`sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py) | [`test_local_sqlite_storage.py`](../../tests/unit/test_local_sqlite_storage.py) |
| **10** | `audit_hash_entries` 1행 변조된 SQLite 백업으로 `db restore` 시도 | [`sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py) | [`test_local_sqlite_storage.py`](../../tests/unit/test_local_sqlite_storage.py) |
| **11** | `X-Basisbook-Notice-Ack` 사전 고지 헤더 누락 상태로 계산 API 호출 (`HTTP 428`) | [`app.py`](../../src/basisbook/api/app.py) | [`test_api_http_integration.py`](../../tests/integration/test_api_http_integration.py) |
| **12** | 한글 시나리오명(`"B안 증액"`)을 원시 UTF-8 HTTP 헤더로 전송 시 Latin-1 깨짐 | [`app.py`](../../src/basisbook/api/app.py) · [`workspace.js`](../../src/basisbook/web/workspace.js) | [`test_api_http_integration.py`](../../tests/integration/test_api_http_integration.py) · [`test_workspaces_browser_e2e.py`](../../tests/e2e/test_workspaces_browser_e2e.py) |
| **13** | 10,000개 초과 IP 폭주(메모리 DoS) 및 버스트 초과 요청 (`HTTP 429`) | [`security.py`](../../src/basisbook/api/security.py) | [`test_api_security.py`](../../tests/unit/test_api_security.py) |
| **14** | 정적 온보딩 웹(`docs/app.js`)에 `innerHTML`·외부 CDN·`/Users/` 홈 경로 유입 | [`site_data.py`](../../scripts/site_data.py) · [`check_web_bundle_budget.py`](../../scripts/check_web_bundle_budget.py) | [`test_showcase_site.py`](../../scripts/test_showcase_site.py) · [`test_web_bundle_budget.py`](../../scripts/test_web_bundle_budget.py) |
| **15** | OpenAPI 3.1 계약에 필수 요청 필드 추가 또는 응답 필드 삭제 | [`check_openapi_compat.py`](../../scripts/check_openapi_compat.py) | [`test_openapi_contracts.py`](../../scripts/test_openapi_contracts.py) |
| **16** | 코드 로직 1줄 변경 후 `catalog.json` / `code-sync.lock.json` 미갱신 | [`sync_use_cases.py`](../../scripts/sync_use_cases.py) | [`test_sync_use_cases.py`](../../scripts/test_sync_use_cases.py) |
| **17** | `pyproject.toml`에 신규 패키지 추가 후 `docs/tech-stack/catalog.json` 누락 | [`generate_tech_stack_docs.py`](../../scripts/generate_tech_stack_docs.py) | [`test_tech_stack_docs.py`](../../scripts/test_tech_stack_docs.py) |
| **18** | 무단 외부 HTML 스크래핑(`--docs`) 또는 저작권 4등급 미분류 스냅샷 커밋 | [`sync_references.py`](../../references/sync_references.py) | [`test_sync_references.py`](../../references/test_sync_references.py) |
| **19** | Terraform `min_instance_count=1`·VPC Connector·보호 자원 삭제 플랜 유입 | [`check_cost_guardrails.py`](../../infra/terraform/check_cost_guardrails.py) · [`check_terraform_plan_safety.py`](../../scripts/check_terraform_plan_safety.py) | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) |
| **20** | 루트 MIT `LICENSE` 1바이트 변조 또는 LaunchAgent `0.0.0.0` 외부 노출 | [`check_license_policy.py`](../../scripts/check_license_policy.py) · [`manage_local_launchagent.py`](../../scripts/manage_local_launchagent.py) | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) · [`test_manage_local_launchagent.py`](../../scripts/test_manage_local_launchagent.py) |
