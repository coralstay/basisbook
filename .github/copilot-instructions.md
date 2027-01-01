---
title: .github/copilot-instructions.md
description: 'basisbook 저장소의 GitHub Copilot 코드 리뷰 기준과 순수 Decimal 코어·15개 전문업역 면책·SQLite 무결성·보안 경계 지침'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# GitHub Copilot 코드 리뷰 지침 (`basisbook`)

<!-- [왜] 자동 코드 리뷰어가 basisbook의 순수 Decimal 코어 경계, 15개 국가 전문자격사 법규 면책, 개인정보 422 비반사 차단, 로컬 SQLite 무결성 및 정적 웹 CSP 규칙을 일관되게 점검하도록 단일 기준을 제공한다. -->
<!-- [동작] 도메인·영속성·보안·인프라·리뷰 출력 원칙 3절로 최우선 지적 항목과 제외 경로를 정의한다. -->
<!-- [확인] ~/githubs/bin/source-header lint --strict . 및 Pull Request 리뷰 실행으로 확인한다. -->
<!-- [한계] 경로별 세부 규칙은 .github/instructions/*.instructions.md에 분리한다. -->

이 저장소는 근거 추적형 문서 연구·결정적 수치 비교·가견적·운영 시뮬레이션 플랫폼(`src/basisbook`, `tests`, `contracts`, `infra`, `scripts`, `formal`, `docs`)입니다. 코드 리뷰 시 아래 기준을 우선 적용합니다.

## 1. 순수 도메인 코어 · 수치 결정론 · 영속성 경계

- `src/basisbook/domain/*` 하위 모듈에 외부 써드파티 패키지 임포트나 형제 도메인 패키지 교차 임포트가 유입되지 않았는지 확인합니다(Python 3.14 표준 라이브러리만 허용).
- 금액·세율·수수료·지분·단가 계산에 부동소수점(`float`)을 쓰지 않고 `Decimal`과 명시적 반올림, `SHA-256` 해시, `SourceLocation` 근거 추적을 지키는지 점검합니다.
- `src/basisbook/storage/sqlite_store.py` 변경 시 무파괴 스키마 마이그레이션(Expand-and-Contract), `0700`/`0600` 권한, 비식별 `SHA-256` 감사 해시 체인 무결성 및 `PRAGMA integrity_check` 백업/복원 가드가 약화되지 않았는지 확인합니다.

## 2. 법규 면책 · 보안 · 로컬 전용 경계 · 비용 가드

- 모든 계산 API 응답에 `ComplianceGuardedArtifact` (15개 국가 전문자격사 면책·금지명칭 차단)가 강제되고, `PDF`/바이너리 입력·개인식별정보·신용정보·고영향 AI 요청이 입구에서 HTTP `422` 비반사로 차단되는지 확인합니다.
- 로컬 웹 워크스페이스(`src/basisbook/web/*`)와 정적 온보딩 허브(`docs/*`)에 `innerHTML`, `eval`, 인라인 이벤트 핸들러, 외부 CDN URL이 유입되지 않았는지 `High` 이상으로 지적합니다.
- `infra/terraform/` 및 `.github/workflows/` 변경이 월간 실부담 비용 가드(`$10 USD` / `15,000 KRW`, `min_instance_count=0`, `cpu_idle=true`)나 40자 커밋 SHA 고정, 최소 권한 원칙을 깨뜨리지 않는지 점검합니다.

## 3. 리뷰 출력 원칙

- 한국어로 작성하고, 임의의 줄임말 대신 풀 네임(예: 풀 리퀘스트, 명령줄 인터페이스, 추상 구문 트리, 콘텐츠 보안 정책)을 사용합니다.
- 추측이나 미확인 단정을 피하고 **파일 경로·줄 번호·관측 근거·검증 명령**을 함께 제시합니다.
- `docs/reviews/`, `docs/reports/`, `docs/ops-reports/`, `docs/docsync/`, `references/`, `*.bak` 경로는 리뷰 대상에서 제외합니다.
