---
title: 06. 코드베이스 완전 역추적 복원 가이드 (자가 점검 24문항)
description: '코드를 보지 않고도 basisbook의 순수 도메인·SQLite 영속성·FastAPI 보안·정형검증·OpenAPI 계약·CI/Terraform 가드레일을 백지에서 재설계할 수 있는지 확인하는 24문항 자가 점검표'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 06. 코드베이스 완전 역추적 복원 가이드 (자가 점검 24문항)

<!-- [왜] 해부 01~05장을 읽고 난 뒤 실제로 핵심 설계 원리와 실패 모드를 자신의 언어로 설명하고 백지에서 재구현할 수 있는지 계층별 24문항으로 자가 점검한다. -->
<!-- [동작] 순수 도메인·법규(Q1~Q8), SQLite·FastAPI·웹 UI(Q9~Q16), 정형명세·계약·IaC·SSOT 자동화(Q17~Q24) 3개 영역 24문항과 근거 파일 링크를 제공한다. -->
<!-- [확인] scripts/build_site.py --check --strict --json (모든 상대 링크 실존 검증) 및 ~/githubs/bin/source-header lint --strict .. -->
<!-- [한계] 모범 답안을 암기용으로 나열하지 않고 각 문항이 가리키는 정본 코드·명세를 직접 열어 검증하도록 유도한다. -->

> 이전 장: [05. 적대적 파괴 반증 실험 20선](05_adversarial_falsification_experiments.md) · 전체 해부도: [00. 전체 파일 의존성 역추적 해부도](00_full_dependency_blueprint.md)

## 1. 순수 도메인 코어 · 7종 입력 · 법규 면책 (`Q01 ~ Q08`)

1. **`Q01`**: `src/basisbook/domain/*`가 왜 외부 패키지와 형제 도메인 교차 임포트를 금지하며, 이를 어떤 AST 테스트가 강제하는가? ([`test_domain_policies.py`](../../tests/unit/test_domain_policies.py))
2. **`Q02`**: `PDF`·바이너리·`XML`·`HTML`을 입구에서 차단하고 7종 형식만 허용하는 이유와 각 형식의 `SourceLocation` 좌표 구조는 무엇인가? ([`input_format_policy.py`](../../src/basisbook/domain/policies/input_format_policy.py), [`deterministic_parsers.py`](../../src/basisbook/domain/ingestion/deterministic_parsers.py))
3. **`Q03`**: `comparison_policy.py`가 스케일 차이(백만원 대 조원)는 허용하면서 통화·기간·회계기준 불일치는 차단하는 판정 원리는 무엇인가? ([`comparison_policy.py`](../../src/basisbook/domain/policies/comparison_policy.py))
4. **`Q04`**: `claim_verification_policy.py`가 대규모 언어 모델의 환각 수치를 0건으로 막기 위해 원장·계산 기록을 대조하는 절차는 무엇인가? ([`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py))
5. **`Q05`**: 15개 국가 전문자격사 면책(`ComplianceGuardedArtifact`)과 개인정보·고영향 AI HTTP `422` 비반사 차단이 왜 모든 계산 API에 필수인가? ([`guard.py`](../../src/basisbook/domain/compliance/guard.py))
6. **`Q06`**: 커머스 10군(`CM-01~10`)과 연계 장소 8군(`VN-01~08`) × 4속성 조합에서 `K-IFRS 1115` 본인(총액) vs 대리인(순액) 매출 인식과 우천 대체 차단 규칙은 어떻게 동작하는가? ([`engine.py`](../../src/basisbook/domain/commerce/engine.py))
7. **`Q07`**: 증빙 없는 `P0` 요청이 왜 자동 강등되며, 다중 선택 배낭 최적화(`MCKP DP`)의 정확성은 어떻게 검증하는가? ([`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py))
8. **`Q08`**: `USALI 12판` 호텔 월간 운영 가견적과 동적 SQLite 기준 팩(`payroll_rate_overrides`, `custom_ordinance_packs`) 주입 구조는 어떻게 결합되는가? ([`engine.py`](../../src/basisbook/domain/hotel_operations/engine.py), [`ordinance_and_audit.py`](../../src/basisbook/domain/remodeling_permit/ordinance_and_audit.py))

## 2. 로컬 `SQLite 3` · FastAPI 보안 · 5대 워크스페이스 (`Q09 ~ Q16`)

9. **`Q09`**: 로컬 `SQLite 3`가 `WAL` + `synchronous=FULL` + `0700/0600` 권한을 쓰는 이유와 `v1 -> v2` 무파괴 마이그레이션 절차는 무엇인가? ([`sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py))
10. **`Q10`**: `restore_from_backup()`이 백업 파일을 실제 DB 경로로 덮어쓰기 전에 수행하는 2단계 Fail-Closed 검증은 무엇인가? ([`sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py))
11. **`Q11`**: FastAPI 입구 5단계 미들웨어(`413 -> 429 -> 401 -> 428 -> 422`)의 실행 순서와 `BoundedTokenBucketLimiter`의 `10,000 IP` LRU 상한이 막는 공격은 무엇인가? ([`app.py`](../../src/basisbook/api/app.py), [`security.py`](../../src/basisbook/api/security.py))
12. **`Q12`**: 한글 시나리오명을 `X-Basisbook-Scenario-Name` 헤더로 전송할 때 브라우저 `fetch`와 Starlette에서 깨지지 않게 처리하는 인코딩 계약은 무엇인가? ([`workspace.js`](../../src/basisbook/web/workspace.js), [`app.py`](../../src/basisbook/api/app.py))
13. **`Q13`**: 5개 워크스페이스(`/hub`, `/shop`, `/ops`, `/partner`, `/audit`)가 `innerHTML`과 외부 CDN 없이도 동적 결과·내보내기·인쇄 레이아웃을 렌더링하는 원리는 무엇인가? ([`workspace.js`](../../src/basisbook/web/workspace.js), [`styles.css`](../../src/basisbook/web/styles.css))
14. **`Q14`**: `tests/integration/test_api_http_integration.py`가 외부 `httpx` 없이 순수 ASGI 3.0 코루틴으로 48개 `/api/v1/*` 웹 연결 100%를 검증하는 방식은 무엇인가? ([`test_api_http_integration.py`](../../tests/integration/test_api_http_integration.py))
15. **`Q15`**: `tests/e2e/test_workspaces_browser_e2e.py`가 외부 드라이버 없이 실제 Headless Chrome을 제어하고 `/favicon.ico` 404까지 잡아내는 원리는 무엇인가? ([`test_workspaces_browser_e2e.py`](../../tests/e2e/test_workspaces_browser_e2e.py))
16. **`Q16`**: `manage_local_launchagent.py`가 비-루프백 호스트(`0.0.0.0`)와 특권 포트(`< 1024`)를 거부하는 이유는 무엇인가? ([`manage_local_launchagent.py`](../../scripts/manage_local_launchagent.py))

## 3. 정형명세 · 계약 · IaC · Code-as-SSOT 자동화 (`Q17 ~ Q24`)

17. **`Q17`**: `Alloy 6`, `TLA+ TLC`, `Z3 SMT` 3계층 정형명세가 각각 어떤 다른 결함 부류를 증명하는가? ([`verify_formal_specs.py`](../../scripts/verify_formal_specs.py), [`formal/README.md`](../../formal/README.md))
18. **`Q18`**: `check_openapi_compat.py`에서 요청 스키마는 반공변(Contravariant), 응답 스키마는 공변(Covariant)으로 판정하는 이유는 무엇인가? ([`check_openapi_compat.py`](../../scripts/check_openapi_compat.py))
19. **`Q19`**: `sync_use_cases.py`가 Python 3.9.6과 Python 3.14에서 동일한 정규화 소스 해시를 산출하고 주석 수정 시 거짓 경보 0건을 달성하는 원리는 무엇인가? ([`sync_use_cases.py`](../../scripts/sync_use_cases.py))
20. **`Q20`**: `render_mermaid_diagrams.py`가 브라우저 `mermaid.js` 대신 정적 SVG를 사전 렌더링하고 `foreignObject`·`<script>`를 차단하는 보안 이유는 무엇인가? ([`render_mermaid_diagrams.py`](../../scripts/render_mermaid_diagrams.py))
21. **`Q21`**: `check_cost_guardrails.py`와 `terraform_tag_rollback.py`가 클라우드 월 `$10` 상한과 보호 자원 삭제 방지를 오프라인에서 강제하는 원리는 무엇인가? ([`check_cost_guardrails.py`](../../infra/terraform/check_cost_guardrails.py), [`terraform_tag_rollback.py`](../../scripts/terraform_tag_rollback.py))
22. **`Q22`**: `app-prod-*` 앱 태그와 `infra-prod-*` 인프라 태그를 분리하고 교차 오입력을 거부하는 이유는 무엇인가? ([`app_tag_rollback.py`](../../scripts/app_tag_rollback.py), [`DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md))
23. **`Q23`**: `check_license_policy.py`가 루트 MIT `LICENSE` SHA-256과 `license-policy.json` 강한 카피레프트 차단을 동시에 검증하는 이유와 `NOTICE` 제4절의 외부 CI 도구 경계는 무엇인가? ([`check_license_policy.py`](../../scripts/check_license_policy.py))
24. **`Q24`**: `docsync check --strict`, `build_site.py --check --strict`, `source-header lint --strict` 3중 문서-코드 무결성 게이트가 어떤 드리프트를 각각 차단하는가? ([`build_site.py`](../../scripts/build_site.py), [`site_data.py`](../../scripts/site_data.py))
