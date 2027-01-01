---
title: basisbook 기계 실측 검증 리포트 허브
description: '원시 테스트·커버리지·정형검증·보안 산출물(raw/)과 SHA-256 봉인 종합 검증 리포트(summary.json · VERIFICATION_REPORT.md) 안내'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 기계 실측 검증 리포트 허브 (`docs/reports/`)

<!-- [왜] 단위 테스트 JUnit XML, 커버리지 JSON, 정형검증 증거, 린트·비밀 스캔 원시 산출물과 SHA-256 봉인 종합 리포트의 위치를 단일 허브로 안내한다. -->
<!-- [동작] VERIFICATION_REPORT.md, summary.json, raw/ 하위 산출물과 docsync 단일 사실 원장 간의 관계를 설명한다. -->
<!-- [확인] ~/githubs/bin/docsync check . --strict 및 python3 -B scripts/generate_verification_reports.py --check. -->
<!-- [한계] docs/reports/summary.json과 VERIFICATION_REPORT.md는 자동 생성 산출물이므로 수동 편집하지 않는다. -->

> 상위 색인: [`docs/README.md`](../README.md) · 표준 사실 원장: [`docs/docsync/VERIFICATION.md`](../docsync/VERIFICATION.md) · 운영 스냅샷: [`docs/ops-reports/README.md`](../ops-reports/README.md)

## 1. 산출물 구성

| 경로 | 역할 | 생성 도구 |
| :--- | :--- | :--- |
| [`VERIFICATION_REPORT.md`](VERIFICATION_REPORT.md) | `SHA-256` 봉인 종합 기계 실측 리포트 (GitHub Step Summary 출력용) | `scripts/generate_verification_reports.py` |
| [`summary.json`](summary.json) | 원시 파일 `SHA-256` 다이제스트와 지표 통합 기계 정본 | `scripts/generate_verification_reports.py` |
| [`raw/unit-tests.xml`](raw/unit-tests.xml) | 도메인·스크립트·레퍼런스 단위 테스트 JUnit XML | `scripts/capture_evidence.py` |
| [`raw/coverage.json`](raw/coverage.json) | `src/basisbook` 줄·분기 커버리지 정규화 JSON | `scripts/measure_coverage.py` |
| [`raw/formal-verification.json`](raw/formal-verification.json) | `Alloy 6` · `TLA+ TLC` · `Z3 SMT` 정형명세 검증 증거 | `scripts/verify_formal_specs.py` |
| [`raw/experiments.json`](raw/experiments.json) | 13대 반증 실험 실행 로그 | `scripts/capture_evidence.py` |
| [`raw/ruff.json`](raw/ruff.json) · [`raw/gitleaks.json`](raw/gitleaks.json) · [`raw/source-header.json`](raw/source-header.json) · [`raw/tech-stack.json`](raw/tech-stack.json) | 정적 린트·비밀 스캔·헤더·기술 스택 원시 JSON | `scripts/capture_evidence.py` |
