---
title: basisbook 과부하 차단·속도 제한·회복 탄력성 전략 명세서
description: '3등급 BoundedTokenBucketLimiter(HTTP 429), 2 MiB 요청 본문 상한(HTTP 413), 개인정보·PDF Fail-Closed(HTTP 422), 사전 고지(HTTP 428) 및 예산 회로 차단기 전략 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 과부하 차단 · 속도 제한 · 회복 탄력성 전략 명세서

<!-- [왜] 단일 요청 폭주, 대용량 업로드, 무제한 예산 루프, 비허용 바이너리·개인정보 유입이 프로세스 메모리 고갈이나 보안 사고로 이어지지 않도록 입구에서 결정론적으로 차단(Fail-Closed)해야 한다. -->
<!-- [동작] FastAPI 미들웨어 5단계 방어선(413 본문 상한 -> 429 속도 제한 -> 401 선택 Bearer -> 428 사전 고지 -> 422 개인정보·PDF 차단)과 도메인 예산 회로 차단기 구조를 명세한다. -->
<!-- [확인] tests/unit/test_api_security.py, tests/unit/test_domain_policies.py, tests/integration/test_api_http_integration.py. -->
<!-- [한계] 로컬 단말 또는 Cloud Run 단일 인스턴스 메모리 기반 토큰 버킷이므로 다중 리전 분산 속도 제한 시 Cloud Armor WAF를 앞단에 배치한다. -->

> 상위 색인: [`docs/specs/README.md`](README.md) · OWASP 보안 감사: [`../security/owasp-audit-report.md`](../security/owasp-audit-report.md) · SLA/SLO 용량 한계: [`../reference/SLA_SLO_CONTRACT.md`](../reference/SLA_SLO_CONTRACT.md)

## 1. FastAPI 입구 5단계 과부하 · 보안 방어선 (`src/basisbook/api/app.py`)

| 순서 | 방어선 | HTTP 상태 | 구현 위치 | 임계치 · 동작 |
| :---: | :--- | :---: | :--- | :--- |
| **1** | 요청 본문 크기 상한 | `413` | `_register_defense_middleware` | `MAX_REQUEST_BODY_BYTES = 2 MiB` 초과 시 파싱 전 즉시 거절 |
| **2** | 3등급 IP 토큰 버킷 | `429` | `BoundedTokenBucketLimiter` | `health 300/m`, `read 120/m`(버스트 30), `compute 60/m`(버스트 15), IP 테이블 상한 `10,000` LRU 축출 + `Retry-After` |
| **3** | 선택 Bearer 토큰 인증 | `401` | `security.py` | `BASISBOOK_API_TOKENS` 설정 시 계산 경로 `hmac.compare_digest` 상수 시간 검증 |
| **4** | 참고 시뮬레이션 사전 고지 | `428` | `app.py` | `X-Basisbook-Notice-Ack` 버전 불일치·누락 시 `Precondition Required` 차단 |
| **5** | `PDF` · 개인정보 · 고영향 AI 차단 | `422` | `guard.py`, `input_format_policy.py` | 원문 비반사(Non-Echoing) 구조화 차단 응답 반환 |

## 2. 도메인 연산 폭주 차단 (`control_guard_policy.py` · `budget_optimizer`)

- **실행 예산 회로 차단기 (`ExecutionBudgetLimit`)**: 단계 수(`max_steps`), 토큰 수(`max_tokens`), 비용(`max_cost_usd`), 경과 시간(`max_elapsed_seconds`) 중 하나라도 상한에 도달하면 즉시 `BLOCK` 판정한다.
- **배낭 최적화 입력 상한**: `BudgetOptimizeRequest`의 항목 리스트 최대 길이를 `50`건으로 고정해 다항 시간(`< 250ms`) 내 종료를 보장한다.
- **로컬 보안 헤더 강제**: 모든 응답에 `Content-Security-Policy` (`script-src 'self'`, 인라인 금지), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store`를 부여한다.
