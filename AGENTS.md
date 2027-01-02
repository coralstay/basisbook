---
title: basisbook 에이전트 자동 인계 및 불변 작업 지침 (AGENTS.md)
description: 'basisbook 저장소에서 새 세션을 시작하거나 사용자가 다음 할 일을 물을 때 인계 메모·확정 의사결정·미착수 단계를 자동 조회하도록 지정하는 상시 에이전트 규칙'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# `basisbook` 에이전트 자동 인계 및 작업 규칙 (`AGENTS.md`)

<!-- [왜] 사용자가 새 세션에서 명령어나 파일 경로를 기억하지 않고 "다음 할 일 뭐니?"라고만 물어도 에이전트가 확정 의사결정과 대기 중인 구현 단계를 스스로 복원해 즉시 보고해야 한다. -->
<!-- [동작] 새 세션 시작 또는 다음 할 일 질의 시 인계 문서·ADR·체크포인트 조회 순서, 유지해야 할 확정 전제, 선행 금지 경계를 상시 규칙으로 지정한다. -->
<!-- [확인] ~/githubs/bin/source-header lint --strict AGENTS.md, make verify-gates-and-tests, make scan-secrets-gitleaks. -->
<!-- [한계] 상세 정책 규격과 정형 증명 원문은 docs/adr/0003-api-design-and-vpc-jwt-policy.md와 docs/specs/API_POLICY.md를 단일 정본으로 참조한다. -->

## 1. 사용자가 "다음 할 일 뭐니?" / "이어서 하자"라고 물었을 때 자동 수행 순서

사용자에게 별도 명령어나 파일 경로 입력을 요구하지 말고, 에이전트가 아래 파일을 먼저 읽고 바로 답한다.

1. [`docs/reference/NEXT_SESSION_HANDOFF.md`](docs/reference/NEXT_SESSION_HANDOFF.md) — 최신 `main` 기준선, 확정 의사결정 10항목, 사용자 확인 대기 중인 다음 작업 단계 확인
2. [`docs/adr/0003-api-design-and-vpc-jwt-policy.md`](docs/adr/0003-api-design-and-vpc-jwt-policy.md) — 재검증 완료된 API 정책(`D33~D38`) 및 선행 TLA+ 반증 결과 확인
3. 로컬 환경에 `~/githubs/bin/ck`가 있으면 `~/githubs/bin/ck show basisbook`으로 로컬 체크포인트(`CURRENT.json`)의 최신 완료/대기 목록을 교차 확인한다.

## 2. 반드시 유지해야 하는 확정 전제 (재논의·임의 변경 금지)

- **라이선스 · 런타임**: `MIT` 라이선스 유지(AGPL 미도입), `Python 3.14` 기준(`scripts/sync_use_cases.py --check`는 macOS `Python 3.9.6` 동시 호환).
- **로컬 전용 실행 · 클라우드 유휴**: 로컬 `SQLite 3` + `http://127.0.0.1:8000/hub` 및 정적 허브 `http://127.0.0.1:8787/`에서만 실행한다. Google Cloud Platform (`basisbook-coralstay`) 배포는 사용자가 최종 시점에 명시 지시할 때까지 `$0` 유휴 상태를 유지한다.
- **비즈니스 범위 · 액터**: 호텔에 국한하지 않고 일반 소비자(`A15`)·전 상품군(화장품·의류·식음·제과·리넨·반려동물·웰니스)·연계 장소 8군(`VN-01~08`)을 포함하며, 17개 액터(`A01~A17`) 개별 핸드북([`docs/specs/actors/README.md`](docs/specs/actors/README.md))을 유지한다.
- **코어 · 법규 경계**: `src/basisbook/domain/*`는 `Python 3.14` 표준 라이브러리 전용(`Decimal` 결정론·64자 `SHA-256`·`SourceLocation`), 모든 계산 응답에 `ComplianceGuardedArtifact` 강제, `PDF`·개인정보·고영향 AI 입구 HTTP `422` 비반사 차단.

## 3. 착수 전 확인 필수 경계

- `ADR-0003` 런타임 구현(`src/basisbook/api/`, `src/basisbook/storage/`)은 정책·정형 검증만 병합 완료된 대기 상태이므로, 사용자 착수 확인을 받은 뒤 1~3단계 Pull Request (풀 리퀘스트)로 분할해 진행한다.
- 모든 변경은 단기 브랜치 + 커밋당 3~5파일 분할 + `ai-antigravity` 키 서명(`-S`) + 필수 Continuous Integration (지속적 통합) 검사 전원 통과 후 `gh pr merge --auto --squash --delete-branch`로만 병합한다(`--admin`·`--force`·`main` 직접 푸시 금지).
- Continuous Integration (지속적 통합) 비정상 종료 감지 즉시 `~/.local/bin/ci-log-archive --repo coralstay/basisbook --run <run_id>`를 먼저 실행한다.
- `*.bak` 격리 파일은 어떤 경우에도 열람·검색·커밋하지 않는다.
