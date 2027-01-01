---
title: basisbook OWASP ASVS · Top 10 · API Security · STRIDE 보안 감사 보고서
description: 'FastAPI 방어선, PDF·개인정보·고영향 AI Fail-Closed 차단, 로컬 SQLite 0700/0600 해시 체인, 정적 웹 엄격 CSP, 비루트 컨테이너, WIF 3계정, CodeQL·Trivy·Checkov·Gitleaks·SPDX 감사 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# `basisbook` OWASP ASVS · Top 10 · API Security · STRIDE 보안 감사 보고서

<!-- [왜] API 입구 방어선, 7종 입력 경계, 개인정보·고영향 AI 비반사 차단, 로컬 SQLite 3 권한·해시 체인, 정적 웹 CSP, 컨테이너 및 오픈소스 공급망 전 계층의 위협과 기계적 검증 근거를 단일 보안 정본으로 관리한다. -->
<!-- [동작] Why·How·Verify·Limit 근거, 6대 보안 계층 통제 매트릭스, OWASP Top 10:2021 & API Security Top 10:2023 매핑, STRIDE 위협 모델 및 공급망 방어선을 명세한다. -->
<!-- [확인] make verify-gates-and-tests, make test-integration-api, make test-e2e-browser, make scan-secrets-gitleaks, security.yml, codeql.yml. -->
<!-- [한계] 현행 기본 실행은 로컬 전용(127.0.0.1:8000)이며, 다중 테넌트 외부 SaaS 개방 시 RS256 JWKS·TOTP MFA·PostgreSQL FORCE RLS 전환이 선행되어야 한다. -->

> 상위 색인: [`docs/security/README.md`](README.md) · 과부하·회복탄력성 전략: [`docs/specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md`](../specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md) · 규제 준수 표준: [`docs/reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md`](../reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md)

## 1. 설계 근거 (`Why · How · Verify · Limit`)

1. **왜 (`Why`)**: 문서·견적·재무 계산 도구는 비허용 바이너리 파서 취약점(`PDF`/오피스), 개인정보 유입·로그 반사, XSS/외부 CDN 주입, 무제한 요청 폭주, 오픈소스 라이선스 오염에 취약하므로 입구부터 저장소·프론트엔드·공급망까지 다층 방어(Defense-in-Depth)가 필요하다.
2. **어떻게 (`How`)**: `413(2 MiB) -> 429(3등급 토큰 버킷·10,000 IP LRU) -> 401(선택 Bearer 상수 시간 비교) -> 428(사전 고지) -> 422(PDF·개인정보·고영향 AI 비반사 차단)` 5단계 입구 필터, 로컬 `SQLite 3` `0700/0600` + `SHA-256` 체인, 제로-인라인 `CSP(script-src 'self')`, 비루트 컨테이너 및 `CodeQL`/`Trivy`/`Checkov`/`Gitleaks`/`SPDX` 파이프라인으로 방어한다.
3. **무엇으로 확인 (`Verify`)**: `tests/unit/test_api_security.py`, `tests/unit/test_compliance_legal_gates.py`, `tests/integration/test_api_http_integration.py`, `tests/e2e/test_workspaces_browser_e2e.py`, `scripts/build_site.py --check --strict`, `security.yml`, `codeql.yml`.
4. **한계 (`Limit`)**: 로컬 단일 사용자 기준이므로 다중 테넌트 원격 서비스로 확장할 경우 `Cloud Armor WAF`, `RS256` 다중 키 회전, `PostgreSQL FORCE RLS`가 추가로 필요하다.

## 2. OWASP Top 10 (2021) & OWASP API Security Top 10 (2023) 매핑

| 분류 | 위험 시나리오 | `basisbook` 구현 통제 (코드 정본) | 검증 게이트 |
| :--- | :--- | :--- | :--- |
| **A01 / API1 · 접근 통제** | 타 테넌트 승인 시그널 주입·무인증 계산 호출 | `control_guard_policy.py` 테넌트·역할 인가, `BASISBOOK_API_TOKENS` 상수 시간 검증, 루프백 기본 바인딩 | `test_domain_policies.py`, `test_api_security.py` |
| **A02 / A08 · 무결성·암호화** | 감사 원장·로컬 백업 변조, 비결정 계산 | `SqliteAuditHashLedger` `SHA-256` 체인 + `restore_from_backup` 사전 무결성·체인 검증, `SLSA v1.0` 출처 증명 | `test_local_sqlite_storage.py`, `deploy-cloudrun.yml` |
| **A03 / API8 · 인젝션·파서** | `PDF`/XML XXE, SQL 인젝션, DOM XSS | 7종 텍스트 형식 외 차단, `SQLite` 파라미터화 바인딩 전용, `Pydantic extra="forbid"`, 무-`innerHTML` 순수 DOM + 엄격 CSP | `test_input_format_and_parsers.py`, `build_site.py --check --strict`, `test_workspaces_browser_e2e.py` |
| **API4 · 자원 무제한 소비** | 요청 폭주, 대용량 업로드, IP 메모리 고갈 | `BoundedTokenBucketLimiter` (`HTTP 429` + `10,000 IP` LRU), `MAX_REQUEST_BODY_BYTES=2 MiB` (`HTTP 413`), 배낭 50건 상한 | `test_api_security.py`, `test_api_http_integration.py` |
| **A06 / A09 · 취약 요소·로깅** | 비밀 유출, 개인정보 로그 반사, CVE·카피레프트 | 개인정보 `422` 원문 비반사 차단, `Gitleaks` + `Trivy` + `Checkov` + `CodeQL` + `pip-audit` + `MIT SPDX` 게이트 | `security.yml`, `codeql.yml`, `check_license_policy.py` |
| **API9 · 부적절한 API 관리** | 미문서화·파괴적 API 변경 | `contracts/openapi/basisbook-v1.openapi.json` (55경로) + `check_openapi_compat.py` + `sync_use_cases.py` 100% 역방향 커버리지 | `test_openapi_contracts.py`, `test_sync_use_cases.py` |

## 3. STRIDE 위협 모델 요약

| STRIDE 범주 | 대표 위협 | 완화 통제 |
| :--- | :--- | :--- |
| **Spoofing (위장)** | 커밋 위조, 비승인 API/클라우드 호출 | `ai-antigravity` SSH 서명 커밋 필수, Keyless OIDC WIF 3계정, 상수 시간 `Bearer` 비교 |
| **Tampering (변조)** | SQLite 감사 이력·MIT `LICENSE`·원시 리포트 변조 | `SHA-256` 해시 체인 검증, `LICENSE` 정규 SHA-256 검사, `docsync` 원시 파일 재파싱 검증 |
| **Repudiation (부인)** | 계산 근거·승인·사전 고지 이력 부인 | `SourceLocation` 근거 좌표 + `64`자 아티팩트 해시 + `X-Basisbook-Notice-Ack` `428` 강제 |
| **Information Disclosure (유출)** | 주민번호·계좌번호 반사, 로컬 `/Users/` 경로·비밀키 유출 | `422` 비반사 차단, `0700/0600` DB 권한, `sanitize_public_text`, `Gitleaks` |
| **Denial of Service (서비스 거부)** | 대용량 업로드, 버스트 요청 폭주, IP 테이블 OOM | `2 MiB` `413` + 3등급 토큰 버킷 `429` + `10,000 IP` LRU 축출 |
| **Elevation of Privilege (권한 상승)** | 컨테이너 루트 탈출, CI 워크플로 권한 남용, LaunchAgent 외부 노출 | 비루트 `UID 10001`, 워크플로 최소 권한 + 40자 SHA 고정, LaunchAgent 루프백 전용 강제 |
