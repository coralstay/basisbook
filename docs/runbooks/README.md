---
title: basisbook 운영 런북 · CI/CD · 도구 인벤토리 색인
description: 'CI/CD 및 코드 리뷰 가이드, 장애 대응 런북, 운영 액터 유즈케이스 다이어그램, 적용 도구·CLI 인벤토리 통합 색인'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 운영 런북 · CI/CD · 도구 인벤토리 (`docs/runbooks/`)

<!-- [왜] 로컬 실행·지속적 통합·장애 복구·운영 유즈케이스·적용 CLI 인벤토리를 단일 진입점으로 묶어 장애나 파이프라인 점검 시 즉시 올바른 절차로 이동하게 한다. -->
<!-- [동작] docs/runbooks/ 하위 4개 운영 문서와 운영 유즈케이스 정본(ops-use-cases.json) 색인을 제공한다. -->
<!-- [확인] ~/githubs/bin/source-header lint --strict . 및 ~/githubs/bin/docsync check . --strict. -->
<!-- [한계] SEV-1/SEV-2 사후 회고 절차는 docs/postmortems/PROCEDURE.md에, SLO/오류 예산은 docs/reference/SRE_OPERATIONS_STANDARD.md에 위임한다. -->

> 상위 색인: [`docs/README.md`](../README.md) · 사후 회고 절차: [`docs/postmortems/PROCEDURE.md`](../postmortems/PROCEDURE.md) · 배포 전략: [`docs/specs/DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md)

## 1. 운영 런북 및 도구 문서 목록

| 문서 | 다루는 범위 |
| :--- | :--- |
| [CI/CD 파이프라인 및 코드 리뷰 운영 가이드](cicd-and-code-review.md) | 확장형 트렁크 전략, 무우회 규칙셋(`bypass_actors: []`), GitHub Actions 워크플로 행렬, 로컬 검증 절차 |
| [운영 장애 대응 아키텍처 및 런북](incident-response.md) | `SEV-1`~`SEV-3` 대응, 결정 트리, 로컬 SQLite 백업·복원 및 Cloud Run 10~20초 태그 롤백 6대 시나리오, 종료 판정 4항목 |
| [적용 도구 및 명령줄 인터페이스(CLI) 인벤토리](applied-tools-and-cli-inventory.md) | 실제 적용된 인프라·보안·품질·정형검증·문서 동기화 도구 목록, 실행 위치, 로컬 명령 및 의도적 미적용 도구 사유 |
| [운영 액터별 유즈케이스 Mermaid 다이어그램 (`A13`~`A14` · `OPS-01`~`08`)](ops-actor-use-case-diagrams.md) | [`ops-use-cases.json`](ops-use-cases.json)에서 자동 생성한 기준 데이터 팩·플랫폼/SRE 운영 다이어그램 및 스크립트 AST 추적 표 |
