---
title: basisbook 표준 비난 없는 사후 회고 절차서 (Standard Blameless Post-Mortem Procedure)
description: '서비스 복구 최우선(Stabilize First)과 증거 기반 근본 원인 규명(Evidence-First Root Cause)을 중심으로 한 6단계 표준 사후 회고 절차, 5항목 품질 루브릭 및 자족형 서류 규약'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# `basisbook` 표준 비난 없는 사후 회고 절차서

<!-- [왜] SEV-1·SEV-2 장애 또는 치명 파이프라인 결함 발생 시 복구와 근본 원인 규명의 우선순위, 로그 아카이브 보전, 자족형 서류 규격, 영구 회귀 가드 착근 절차를 단일 표준으로 고정한다. -->
<!-- [동작] 2대 최우선 원칙(Stabilize First, Evidence-First Root Cause), Phase 0~5 6단계 절차, 5항목 Google SRE 품질 루브릭, 4개 장기 프로세스 지표 및 필수 8절 템플릿을 명세한다. -->
<!-- [확인] ~/githubs/bin/source-header lint --strict ., ~/githubs/bin/docsync check . --strict, docs/runbooks/incident-response.md 상호 링크 검증. -->
<!-- [한계] 원시 Continuous Integration 로그와 logs.zip은 Git 저장소에 커밋하지 않고 ~/Library/Logs/ci-archive/에만 격리 보관한다. -->

> 상위 문서: [사후 회고 색인](README.md) · [장애 대응 런북](../runbooks/incident-response.md) · [SRE 운영 기준](../reference/SRE_OPERATIONS_STANDARD.md)

## 상단 요약문 (`Executive Summary`)

- **공식 기준선**: **Google Site Reliability Engineering (사이트 신뢰성 공학)** (*SRE Book* Ch. 15 · *SRE Workbook* Ch. 10) 골격 + **Netflix Learning Reviews** 복수 기여 요인 분리 + **기계적 회귀 테스트·정적 가드 착근**.
- **적용 대상**: `SEV-1`·`SEV-2` 인시던트 필수(종료 후 48시간 이내 작성), 반복 발생하거나 구조적 결함이 드러난 `SEV-3` 선택 적용.
- **2대 최우선 원칙**:
  1. **서비스·데이터 복구 최우선 (`Stabilize First`)**: 로컬 `SQLite 3` 백업 복원(`basisbook db restore`) 또는 Cloud Run 10~20초 태그 롤백(`rollout-control.yml`)으로 피해를 즉시 차단한다.
  2. **증거 기반 근본 원인 규명 (`Evidence-First Root Cause`)**: 실패 직후 `~/.local/bin/ci-log-archive --repo coralstay/basisbook --run <run_id>`로 로그를 격리 저장하고 1차 증거로 복수 기여 요인을 분리 규명한다.
- **저장 위치**: `docs/postmortems/YYYY-MM-DD-issue-<번호>-<슬러그>.md`.

## 1. 6단계 표준 절차 (`Phase 0 ~ Phase 5`)

| 단계 | 수행 내용 | 필수 산출물 · 명령 |
| :---: | :--- | :--- |
| **Phase 0 · 안정화·증거 보전** | 영향 판정(계산 무결성·로컬 DB 해시 체인·라이브 가용성·고아 과금) → 비상 완화(백업 복원/태그 롤백) → CI 실패 로그 아카이브 | `~/.local/bin/ci-log-archive --repo coralstay/basisbook --run <run_id>` |
| **Phase 1 · 교차 실측 원인 규명** | 실패 신호별 독립 `5-Whys` 전개, 마지막 정상 커밋 대비 `git diff` 대조, 테스트·게이트 공백 규명 | 1차 증거 타임라인 (UTC/KST · Run ID · SHA) |
| **Phase 2 · 차단 결함 수정·정식 복구** | 복구 경로 결함 선행 수정 PR 병합(규칙셋 무우회) → 로컬 DB/클라우드 정식 복구 | 단기 브랜치 PR + 필수 CI 3종 통과 |
| **Phase 3 · 종료 판정 4항목 실측** | 로컬 DB `chain_valid=true`·테스트/E2E 통과 또는 Cloud Run `stable=100%`·`PLAN_RC=0`·고아 자원 `0건` 확인 | `make check-local-db` / `make deploy-status` |
| **Phase 4 · 자족형 서류 작성** | 외부 링크 만료 후에도 이해 가능하도록 핵심 발췌·타임라인·커밋 대조표를 본문에 내재화 (48시간 이내) | `docs/postmortems/YYYY-MM-DD-issue-<N>-<slug>.md` |
| **Phase 5 · 영구 회귀 가드 착근** | 재현 회귀 테스트·정적 가드 PR 병합, `docs/postmortems/README.md` 갱신, 이슈 종료 | `make verify-gates-and-tests` |

## 2. 서류 품질 루브릭 5항목 및 장기 프로세스 지표 4항목

1. **품질 루브릭 5항목 (전원 `PASS` 기준)**: ① 영향의 정량성(수치·건수·지연), ② 1차 증거 기반 타임라인(시각·Run ID·SHA), ③ 복수 기여 요인 시스템 깊이(사람 실수에서 멈추지 않음), ④ 비난 없는 건조한 서술(감정어·느낌표 배제), ⑤ 검증 가능한 Action Item(회귀 테스트·정적 가드 PR 연결).
2. **장기 프로세스 지표 4항목**: ① 조치 완료율 `100%`, ② 동일 실패 패턴 재발률 `0건`, ③ 발행 지연 시간 `<= 48시간`, ④ `SEV-1`/`SEV-2` 발동 준수율 `100%`. (전체 장애 건수 감소는 보고 회피를 유발하므로 목표로 삼지 않는다.)

## 3. 자족형 사후 회고 서류 필수 8절 템플릿

1. 상단 요약문 (`Executive Summary`)
2. 사건 원문 및 선행 전례
3. 관련 제어면·워크플로 동작 맥락
4. 타임라인 및 1차 실측 증거 (로컬 아카이브 경로 `~/Library/Logs/ci-archive/...` 명시)
5. 근본 원인 및 복수 기여 요인 분석 (`5-Whys` + 변경 대조표)
6. 잘 동작한 방어선
7. 복구 실행 절차 · 5항목 품질 루브릭 자가 채점 · 종료 판정 4항목
8. 영구 재발 방지 조치 추적표 및 GitHub Issue 종료 댓글 초안
