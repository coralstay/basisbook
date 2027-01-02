---
title: basisbook START HERE — 업무 유형별 착수·구현·검증·완료 안내서
description: '도메인 코어·SQLite 스키마·OpenAPI 계약·역할 웹 UI·보안/규제 게이트·인프라/워크플로·장애/카오스 대응을 시작부터 Pull Request 병합까지 완결하는 업무별 플레이북'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-02'
---

# START HERE — 업무 유형별 착수 · 구현 · 검증 · 완료 안내서 (`basisbook`)

<!-- [왜] 처음 저장소를 접한 개발자나 에이전트가 도메인 계산기·SQLite 스키마·FastAPI 엔드포인트·워크스페이스 UI·보안·인프라를 수정할 때 어떤 정본을 먼저 읽고 어떤 문서·계약을 동반 갱신하며 어떤 게이트를 통과해야 완료되는지 한 페이지에서 즉시 따라할 수 있어야 한다. -->
<!-- [동작] 공통 착수 절차 4단계, 6대 업무 유형별 체크리스트(선행 확인·구현·계약 동기화·필수 검증 명령), PR 제출 전 최종 완료 게이트(Definition of Done)와 커밋·병합 규약을 단일 안내서로 제공한다. -->
<!-- [확인] make verify-gates-and-tests, ~/githubs/bin/source-header lint --strict ., ~/githubs/bin/docsync check . --strict. -->
<!-- [한계] 기술별 상세 원리는 docs/tech-stack/README.md, 아키텍처 피트니스 함수는 docs/specs/fitness-functions/README.md, 장애 복구 상세 절차는 docs/runbooks/incident-response.md를 단일 정본으로 참조한다. -->

> **다음 세션 인계 메모 (재개 명령 · 확정 결정)**: [`docs/reference/NEXT_SESSION_HANDOFF.md`](docs/reference/NEXT_SESSION_HANDOFF.md) · 저장소 대문: [`README.md`](README.md) · 상세 가이드: [`docs/GUIDE.md`](docs/GUIDE.md) · 전체 문서 색인: [`docs/README.md`](docs/README.md) · 11개 수직 슬라이스 온보딩: [`docs/specs/slices/README.md`](docs/specs/slices/README.md) · 17개 액터 핸드북: [`docs/specs/actors/README.md`](docs/specs/actors/README.md) · 공개 웹 허브: [GitHub Pages](https://coralstay.github.io/basisbook/)

---

## 0. 모든 작업의 공통 착수 절차 (최초 1회 + 매 작업 시작)

1. **로컬 보호 훅 연결 (클론 직후 1회)**:
   ```bash
   make install-git-hooks
   ```
   - `.githooks/pre-commit` (`source-header --strict`)과 `.githooks/pre-push` (전체 검증 게이트 및 공개 저장소 반출 차단)를 연결한다.
2. **최신 `origin/main`에서 단기 작업 브랜치 생성**:
   ```bash
   git fetch origin main
   git checkout -b feat/<작업-요약> origin/main
   ```
   - `main` 직접 푸시는 규칙셋(`coralstay-main-standard`)과 로컬 훅이 전면 차단한다. 모든 변경은 서명 커밋(`-S`) + Pull Request (풀 리퀘스트) + 필수 Continuous Integration (지속적 통합) 검사 3종 전원 통과 후 병합한다.
3. **로컬 전용 실행 원칙 (`127.0.0.1:8000`) 확인**:
   - 기본 운영 모드는 로컬 `SQLite 3` (`~/.local/share/basisbook/basisbook.db`, `0700/0600`) + `http://127.0.0.1:8000/hub`이며, Google Cloud Platform 배포(`basisbook-coralstay`)는 사용자가 명시 지시할 때까지 유휴(`$0`) 상태를 유지한다.
4. **코드·문서 공통 규약**:
   - 모든 소스·테스트·문서 파일은 `source-header` YAML 머리말과 `[왜] [동작] [확인] [한계]` 4절을 포함한다.
   - 순수 도메인 코어(`src/basisbook/domain/*`)는 Python 3.14 표준 라이브러리만 사용(외부 패키지 `0`개, 형제 도메인 교차 임포트 `0`개), 모든 금액·비율은 `Decimal` 결정론 + `SHA-256` + `SourceLocation` 근거 추적을 강제한다.
   - 정적 품질: `ruff` 순환 복잡도 `<= 10`, `pyright` 표준 모드 `0`오류, 커버리지 `>= 80%`, `*.bak` 격리 파일 열람·커밋 절대 금지.

---

## 1. 업무 유형별 착수 → 구현 → 검증 → 완료 체크리스트

### 1-1. 신규 도메인 계산기 · FastAPI 엔드포인트 · 역할 워크스페이스 UI 추가

| 단계 | 수행 항목 | 참조 파일 / 명령 |
| :---: | :--- | :--- |
| **1. 설계·규제 선행 확인** | 15개 국가 전문자격사 면책(`ComplianceGuardedArtifact`) · `PDF`/개인정보 `422` 차단 · 4계층 경계 확인 | [`docs/adr/0002-master-decisions-and-v3-architecture.md`](docs/adr/0002-master-decisions-and-v3-architecture.md), [`docs/legal/README.md`](docs/legal/README.md) |
| **2. 순수 도메인 구현** | `src/basisbook/domain/<pkg>/`에 표준 라이브러리 전용 `Decimal` 계산기 및 단위 테스트 작성 | `make test-unit-domain` · `make lint-typecheck-pyright` |
| **3. API · OpenAPI 3.1 계약 동기화** | `src/basisbook/api/{schemas,app}.py` 라우트 추가 -> `contracts/openapi/basisbook-v1.openapi.json` 갱신 -> 하위 호환성 Diff 확인 | `make update-openapi-contract && make check-openapi-compat` |
| **4. 워크스페이스 UI 연결** | `src/basisbook/web/{hub,shop,ops,partner,audit}.html` + `workspace.js` (무-`innerHTML`, 엄격 CSP) 연결 및 번들 예산·브라우저 E2E 확인 | `make check-web-bundle-budget && make test-integration-api && make test-e2e-browser` |
| **5. 양방향 유즈케이스 · 문서 동기화** | `docs/use-cases/catalog.json`에 라우트·모듈·심볼 매핑 후 AST 지문 잠금 및 정적 허브 재생성 | `make sync-docs-and-evidence && make render-mermaid-diagrams` |

### 1-2. 로컬 `SQLite 3` 스키마 마이그레이션 · 기준 팩 변경

| 단계 | 수행 항목 | 참조 파일 / 명령 |
| :---: | :--- | :--- |
| **1. 무파괴 확장 원칙 확인** | `DROP TABLE`/`DROP COLUMN` 금지(Expand-and-Contract), WAL 모드·`0700/0600` 권한·SHA-256 해시 체인 불변성 유지 | [`docs/specs/LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md`](docs/specs/LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md) |
| **2. 마이그레이션·백업 검증** | `src/basisbook/storage/sqlite_store.py` 버전 승급(`SCHEMA_VERSION`) 및 구버전 DB 자동 업그레이드·`PRAGMA integrity_check` 백업/복원 테스트 작성 | `PYTHONPATH=src python3 -B -m unittest tests/unit/test_local_sqlite_storage.py -v` |
| **3. 로컬 데이터베이스 감사** | 스키마·해시 체인 무결성 및 2027 기준 팩 시행일 만료 상태 확인 | `make check-local-db` |

### 1-3. 커머스 · 연계 장소 · 정형 불변식 (`Alloy 6` · `TLA+` · `Z3`) 변경

| 단계 | 수행 항목 | 참조 파일 / 명령 |
| :---: | :--- | :--- |
| **1. 정형 명세 대조** | 상품 10군(`CM-01`~`10`) × 장소 8군(`VN-01`~`08`) 관계 불변식(`Alloy 6`), 승인·정산 상태 전이(`TLA+`), 산술 보존식(`Z3`) 확인 | [`formal/README.md`](formal/README.md), [`docs/requirements/commerce-and-venue-srs.md`](docs/requirements/commerce-and-venue-srs.md) |
| **2. 3계층 정형 검증 실행** | `Alloy 6` 반례 `0`건, `TLA+ TLC` 위반 `0`건, `Z3 SMT` `6/6 unsat` 및 `4,096` 조합 전수 테스트 통과 | `make verify-formal-specs && make test-unit-domain` |

### 1-4. 보안 · 입구 방어선 · 개인정보 차단 · 라이선스 정책 변경

| 단계 | 수행 항목 | 참조 파일 / 명령 |
| :---: | :--- | :--- |
| **1. Fail-Closed 경계 확인** | `PDF` 차단, 개인·신용정보·고영향 AI HTTP `422` 비반사 차단, HTTP `428` 사전 고지, `BoundedTokenBucketLimiter` `429`, `2 MiB` `413` 유지 | [`docs/security/owasp-audit-report.md`](docs/security/owasp-audit-report.md), [`docs/specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md`](docs/specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md) |
| **2. 보안·라이선스·비밀 스캔** | API 보안 단위·통합 테스트, MIT `LICENSE` SHA-256 변조 차단, `Gitleaks` 유출 `0`건 통과 | `make check-spdx-licenses && make scan-secrets-gitleaks && make test-integration-api` |

### 1-5. 인프라(`Terraform`) · GitHub Actions 워크플로 · 비용 가드레일 변경

| 단계 | 수행 항목 | 참조 파일 / 명령 |
| :---: | :--- | :--- |
| **1. 비용·무우회 원칙 확인** | Tier 0 월 실부담 `$10` (`15,000 KRW`) 상한(`min_instance_count=0`, `cpu_idle=true`, `max<=3`), 액션 40자 커밋 SHA 고정, `ubuntu-24.04` 고정, 최소 권한 분리 확인 | [`docs/specs/DEPLOYMENT_STRATEGY.md`](docs/specs/DEPLOYMENT_STRATEGY.md), [`docs/reference/SLA_SLO_CONTRACT.md`](docs/reference/SLA_SLO_CONTRACT.md) |
| **2. 정적 인프라·워크플로 검증** | Terraform 포맷·유효성·오프라인 비용 가드·`actionlint` 통과 | `make check-terraform-format && make check-terraform-cost && actionlint .github/workflows/*.yml` |

### 1-6. 장애 대응 · CI 실패 아카이브 · 카오스 시나리오 보강

| 단계 | 수행 항목 | 참조 파일 / 명령 |
| :---: | :--- | :--- |
| **1. 실패 로그 선아카이브** | CI 실패·취소·시간초과 감지 즉시 원시 로그를 Git 저장소 밖으로 격리 아카이브 | `~/.local/bin/ci-log-archive --repo coralstay/basisbook --run <run_id>` |
| **2. 복구·사후 회고 절차** | 장애 시 런북 결정 트리 실행 후 `SEV-1`/`SEV-2`는 48시간 이내 자족형 사후 회고 작성 및 회귀 테스트 착근 | [`docs/runbooks/incident-response.md`](docs/runbooks/incident-response.md), [`docs/postmortems/PROCEDURE.md`](docs/postmortems/PROCEDURE.md) |

---

## 2. PR 제출 전 최종 완료 게이트 (Definition of Done)

Pull Request를 열기 전에 아래 명령이 모두 종료 코드 `0`으로 통과해야 한다.

```bash
# 1) 기술 스택 · 유즈케이스 · 실측 캡처 · docsync · 정적 온보딩 허브 동기화
make sync-docs-and-evidence

# 2) 정적 린트 · 타입 · 커버리지 · OpenAPI · 번들 예산 · 보안 · 전체 테스트
make lint-typecheck-pyright
make measure-test-coverage
make verify-gates-and-tests
make test-integration-api
make test-e2e-browser
make scan-secrets-gitleaks
make verify-formal-specs

# 3) Python 3.9.6 / 3.14 양쪽 AST 지문 호환 확인
/usr/bin/python3 -B scripts/sync_use_cases.py --check
```

### 커밋 · 병합 마감 규칙

1. **커밋 분할 및 서명**: 커밋당 수정 파일 `3~5개` 단위로 분할하고 `ai-antigravity` SSH 키로 서명(`-S`)한다.
2. **Continuous Integration (지속적 통합) 무우회**: `main` 보호 규칙셋(`bypass_actors: []`)의 필수 검사 3종(`CI`, `Cost Policy`, `Security & Supply Chain`)이 모두 `success`가 된 뒤 `--auto --squash --delete-branch`로만 병합한다.
3. **로컬 전용 확인**: 병합 후 로컬 `main`을 최신화하고 `make serve-local-app` (`http://127.0.0.1:8000/hub`) 및 `make check-local-db`로 최종 상태를 검증한다.
