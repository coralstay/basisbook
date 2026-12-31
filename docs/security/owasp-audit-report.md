---
title: basisbook OWASP ASVS 보안 감사 및 공급망 방어 보고서
description: 'FastAPI 방어선, PDF 차단 입력 형식 정책, 정적 온보딩 웹 보안, 비루트 컨테이너, WIF 3계정 무키 OIDC, Trivy·Checkov·Gitleaks·SPDX 라이선스 감사 정본'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# `basisbook` OWASP ASVS 보안 감사 및 공급망 방어 보고서

<!-- [왜] API 계층, 도메인 입력 경계, 정적 온보딩 페이지, 컨테이너 이미지, 클라우드 인증, 오픈소스 공급망 전 계층의 보안 통제를 검증 근거와 함께 단일 감사 문서로 정리한다. -->
<!-- [동작] 6개 보안 영역별 위협 모델, 구현 통제, 자동 검증 도구를 표로 매핑한다. -->
<!-- [확인] make verify-gates-and-tests, make scan-secrets-gitleaks, security.yml, tests/unit/test_api_security.py, tests/unit/test_input_format_and_parsers.py. -->
<!-- [한계] 1단계 API는 공개 시연·계산 엔드포인트이며 멀티테넌트 고객 데이터 저장 시 2단계에서 JWT 인증과 PostgreSQL 행 수준 보안(RLS)을 추가한다. -->

## 1. 계층별 보안 통제 및 자동 검증 매트릭스

| 보안 영역 | 방어 대상 위협 | 구현된 통제 (코드 정본) | 자동 검증 게이트 |
| :--- | :--- | :--- | :--- |
| **1. 입력 형식·파싱 경계** | `PDF`/오피스 바이너리 파서 취약점·변환 오차, `XML` XXE, `HTML` 스크래핑 SSRF | `input_format_policy.py` 허용 7종(`CSV`/`TSV`, `JSON`/`JSONL`/`YAML`, `MD`/`TXT`) 외 `Fail-Closed` 차단, `Pydantic 2 extra="forbid"` | `tests/unit/test_input_format_and_parsers.py` |
| **2. API DoS · HTTP 보안 헤더** | 요청 폭주, 대용량 JSON 메모리 고갈, 클릭재킹, MIME 스니핑 | `BoundedTokenBucketLimiter`(3등급 · `10,000 IP` LRU 상한 · `HTTP 429`), 본문 `2 MiB` 상한(`HTTP 413`), `CSP`/`HSTS`/`nosniff`/`DENY`/`no-store` | `tests/unit/test_api_security.py` · `security.yml` 실 HTTP 스모크 |
| **3. 정적 온보딩 웹 (`docs/`)** | XSS, 외부 CDN 변조, 로컬 홈 경로 유출, DOM 싱크 주입 | `strict CSP`, 외부 CDN `0건`, `innerHTML`/`eval` 금지, Allowlist URL 검사, `/Users/` 경로 살균 | `scripts/build_site.py --check --strict --json` |
| **4. 컨테이너 런타임 (`Dockerfile`)** | 루트 탈출, OS CVE, 셸 주입, 불필요 개발 도구 노출 | 멀티스테이지 `python:3.12-slim-bookworm`, `apt-get upgrade`, 비루트 `UID 10001`, 셸 없는 `python -m basisbook.api` 진입점, `HEALTHCHECK` | `Checkov` 하드 게이트 · `Trivy CVE HIGH/CRITICAL` |
| **5. 클라우드 인증·권한 (`iam_wif.tf`)** | 장기 JSON 키 유출, 배포 권한 과다 부여, 자동 인프라 파괴 | 장기 키 `0건` Keyless OIDC WIF, 3계정 분리(`deployer`/`rollback`/`drift-ro`), 커스텀 트래픽 전용 역할, 보호 자원 파괴 차단 | `Trivy config` · `check_terraform_plan_safety.py` · `check_branch_protection.py` |
| **6. 공급망 · 비밀 · 라이선스** | 시크릿 커밋 유출, 출처 위조, AGPL/GPL/SSPL 전이 유입 | `Gitleaks` 전체 이력 스캔, 불변 `@sha256` 배포, `SLSA v1.0` 출처 증명, `CycloneDX SBOM` + `SPDX` 재귀 파서(`license-policy.json`), 40자 SHA 액션 고정 | `security.yml` · `deploy-cloudrun.yml` · `scripts/check_license_policy.py` |
