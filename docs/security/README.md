---
title: basisbook 보안 감사 · 위협 모델링 허브
description: 'OWASP ASVS · Top 10 · API Security Top 10 · STRIDE 위협 모델링 및 공급망 방어 문서 색인'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 보안 감사 · 위협 모델링 허브 (`docs/security/`)

<!-- [왜] API 보안, 입력 형식 차단, 개인정보 비반사 차단, 정적 웹 CSP, 컨테이너 및 공급망 방어 근거를 단일 보안 디렉터리에서 감사할 수 있어야 한다. -->
<!-- [동작] OWASP ASVS/STRIDE 감사 보고서 및 연계 컴플라이언스·과부하 전략 문서로의 색인을 제공한다. -->
<!-- [확인] ~/githubs/bin/source-header lint --strict . 및 ~/githubs/bin/docsync check . --strict. -->
<!-- [한계] 법령·15개 전문업역 이용약관 초안은 docs/legal/에, 개인정보·규제 추적표는 docs/reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md에 유지한다. -->

> 상위 색인: [`docs/README.md`](../README.md) · 컴플라이언스 허브: [`docs/legal/README.md`](../legal/README.md) · 규제 표준: [`docs/reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md`](../reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md)

## 1. 보안 문서 목록

| 문서 | 다루는 범위 |
| :--- | :--- |
| [OWASP ASVS · Top 10 · API Top 10 · STRIDE 보안 감사 보고서](owasp-audit-report.md) | `Why · How · Verify · Limit` 구조의 전 계층 보안 통제, OWASP Top 10:2021 & API Top 10:2023 매핑, STRIDE 위협 모델, `CodeQL`·`Trivy`·`Checkov`·`Gitleaks`·`SPDX` 공급망 방어 |
