---
title: basisbook 비난 없는 사후 회고(Post-Mortems) 색인
description: 'SEV-1·SEV-2 운영 및 파이프라인 인시던트 사후 회고 절차서와 영구 회고 서류 색인'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 비난 없는 사후 회고 색인 (`docs/postmortems/`)

<!-- [왜] 장애나 파이프라인 치명 결함이 발생했을 때 사람 탓으로 끝내지 않고, 복구 우선·증거 우선 원칙에 따라 영구 회귀 테스트와 가드레일로 축적하기 위한 단일 색인이다. -->
<!-- [동작] 표준 사후 회고 절차서(PROCEDURE.md) 링크와 작성 완료된 사후 회고 서류 목록을 유지한다. -->
<!-- [확인] ~/githubs/bin/source-header lint --strict . 및 ~/githubs/bin/docsync check . --strict. -->
<!-- [한계] 원시 실패 로그 전문과 logs.zip은 저장소에 커밋하지 않고 ~/Library/Logs/ci-archive/에만 격리 보관한다. -->

> 상위 색인: [`docs/README.md`](../README.md) · 표준 절차서: [`PROCEDURE.md`](PROCEDURE.md) · 장애 대응 런북: [`../runbooks/incident-response.md`](../runbooks/incident-response.md)

## 1. 표준 사후 회고 절차

- [표준 비난 없는 사후 회고 절차서 (`PROCEDURE.md`)](PROCEDURE.md): **Google SRE + Netflix Learning Review** 기반 `Phase 0 ~ Phase 5` 6단계 절차, 5항목 서류 품질 루브릭, 4개 장기 프로세스 건강 지표, 필수 8절 자족형 서류 템플릿.

## 2. 작성된 사후 회고 서류 목록

| 일자 | 심각도 | 사건 요약 | 영구 회귀 가드 | 서류 |
| :---: | :---: | :--- | :--- | :--- |
| - | - | 현재까지 `SEV-1`·`SEV-2` 운영 인시던트 `0건` (신규 발생 시 `YYYY-MM-DD-issue-<번호>-<슬러그>.md` 등록) | `make verify-gates-and-tests` | [`PROCEDURE.md`](PROCEDURE.md) |
