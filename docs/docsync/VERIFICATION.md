---
title: docsync-verification
description: 'coralstay/basisbook 표준 기계 실측 검증 및 문서일치 리포트 (docsync v2)'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-19'
updated_date: '2027-01-01'
---

# 표준 기계 실측 검증 리포트 (`coralstay/basisbook`)

<!-- [왜] 수작업 문서 전사 드리프트를 차단하고 프로젝트 유형별 문서 포맷과 실측 스냅샷을 통일한다. -->
<!-- [동작] docsync가 오프라인 원시 산출물(XML/JSON)만 재파싱해 facts.v1.json에서 결정론적으로 생성한다. -->
<!-- [확인] docsync check --strict 실행 시 원시 파일 SHA-256·재파싱 수치·문서 매트릭스·본문 일치를 검증한다. -->
<!-- [한계] 무거운 빌드 스냅샷은 비동기 갱신되며, 전환 이전 구 포맷 문서는 .legacy/에 읽기 전용으로 보존한다. -->

## 1. 요약 카드

| 항목 | 값 |
| :--- | :--- |
| **대상 저장소** | `coralstay/basisbook` |
| **프로젝트 유형** | `web_service` |
| **종합 판정** | **`PASS`** (`6/6` 스냅샷 통과) |
| **단일 사실 원장 (`facts.v1.json`)** | `docs/docsync/facts.v1.json` (`SHA-256` `ab5ca3a8be1440fe...`) |
| **증거 매니페스트 (`evidence.v1.json`)** | `docs/docsync/evidence.v1.json` |
| **구 포맷 아카이브 (`.legacy`)** | `docs/.legacy` |

## 2. 기계 실측 스냅샷 (`snapshot_report` · 원시 파일 재파싱 봉인)

| 검증 항목 | 판정 | 출처 | 기계 추출 수치 | 원시 경로 | `SHA-256` |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **파이썬 줄·분기 커버리지 (coverage.py)** | `PASS` | `collected` | 줄 91.48% (6452/7053) · 분기 73.42% · 종합 88.91% | `docs/reports/raw/coverage.json` | `a37dce3566003e82...` |
| **비밀 키 유출 감사 (gitleaks)** | `PASS` | `collected` | 발견 0건 | `docs/reports/raw/gitleaks.json` | `37517e5f3dc66819...` |
| **파이썬 정적 린트 및 복잡도 검사 (ruff)** | `PASS` | `collected` | security_s_violations=0, violations=0 | `docs/reports/raw/ruff.json` | `37517e5f3dc66819...` |
| **소스·문서 4절 헤더 엄격 검사 (source-header)** | `PASS` | `collected` | exit_code=0 | `docs/reports/raw/source-header.json` | `81868a6e94ffc017...` |
| **기술 스택 정본 및 pyproject 역방향 커버리지 검사** | `PASS` | `collected` | exit_code=0 | `docs/reports/raw/tech-stack.json` | `81868a6e94ffc017...` |
| **도메인 코어 및 동기화 스크립트 단위 테스트 (JUnit XML)** | `PASS` | `collected` | 100/100 통과 (3 스위트) | `docs/reports/raw/unit-tests.xml` | `36ab3f6ed1d730dd...` |

## 3. 재현 및 무결성 검증 명령

```bash
docsync check --strict .
```
