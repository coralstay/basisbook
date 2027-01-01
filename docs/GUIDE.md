---
title: basisbook 상세 아키텍처·로컬 SQLite·비용·마일스톤·검증 가이드
description: '12계층 아키텍처·69+8 유즈케이스·로컬 SQLite 3 영속 저장·Tier 0 서버리스 비용 가드레일·마일스톤 M1~M5·로컬 실행 및 OpenAPI/브라우저 E2E 검증 상세 가이드'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# basisbook 상세 운영 · 로컬 저장소 · 비용 · 검증 가이드

<!-- [왜] 루트 README.md를 5단 요약과 통일 5절(220줄 이하)로 간결하게 유지하면서, 로컬 SQLite 3 아키텍처·Tier 0 서버리스 비용 구조·마일스톤 M1~M5·로컬 실행/계약/브라우저 E2E 절차를 손실 없이 보존한다. -->
<!-- [동작] docsync 자동 바인딩 실측 스냅샷, 로컬 SQLite 3 및 Tier 0 서버리스 비용 비교표, 마일스톤 M1~M5 이력, 로컬·OpenAPI·E2E·정형 검증 실행 절차를 정리한다. -->
<!-- [확인] ~/githubs/bin/docsync check . --strict 및 ~/githubs/bin/source-header lint --strict .로 상대 링크·슬롯·헤더 정합성을 검증한다. -->
<!-- [한계] 기계 실측 수치 정본은 docs/docsync/VERIFICATION.md, 배포 전략은 docs/specs/DEPLOYMENT_STRATEGY.md, 마스터 의사결정은 docs/adr/0002-master-decisions-and-v3-architecture.md에 위임한다. -->

> 루트 개요: [`README.md`](../README.md) · 업무 플레이북: [`START_HERE.md`](../START_HERE.md) · 전체 문서 색인: [`docs/README.md`](README.md) · SRE 운영 기준: [`docs/reference/SRE_OPERATIONS_STANDARD.md`](reference/SRE_OPERATIONS_STANDARD.md) · SLA/SLO 계약: [`docs/reference/SLA_SLO_CONTRACT.md`](reference/SLA_SLO_CONTRACT.md) · 규제 준수: [`docs/reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md`](reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md) · 표준 기계 실측 리포트: [`docs/docsync/VERIFICATION.md`](docsync/VERIFICATION.md)

---

## 1. 기술 스택 · 기계 실측 요약 단일 정본

기술 스택 전체 버전·역할·채택 이유(`Why`)·원리(`How`)·한계(`Limit`)·코드 경로(`Where`) 4축 추적은 [기술 스택 추적 허브 (`docs/tech-stack/README.md`)](tech-stack/README.md)([`catalog.json`](tech-stack/catalog.json)), 수직 슬라이스 진입 경로는 [액터·관점·11슬라이스 허브 (`docs/specs/slices/README.md`)](specs/slices/README.md)를 단일 정본으로 유지한다.

- **기계 실측 스냅샷 (`docsync v2` 자동 바인딩)**: 단위 테스트 <!-- ds:guide.tests_snapshot -->`100/100` 통과<!-- /ds:guide.tests_snapshot --> · 파이썬 커버리지 <!-- ds:guide.coverage_snapshot -->줄 `91.48%`·분기 `73.42%` (`>= 80%`)<!-- /ds:guide.coverage_snapshot --> · 정적 린트 <!-- ds:guide.ruff_snapshot -->`ruff 0건`<!-- /ds:guide.ruff_snapshot --> — 상세 근거는 [표준 실측 리포트](docsync/VERIFICATION.md).
- **현행 런타임 요약**: `Python 3.14` (`Decimal` 순수 코어 `0` 외부 의존성 · `22` 도메인 패키지 · `14` `Protocol` 포트), `FastAPI` + `Pydantic 2` (`55` OpenAPI 경로 · `52` 비즈니스 매핑), 로컬 `SQLite 3` (`WAL` 모드 · 스키마 `v2` · `0700/0600` · 비식별 `SHA-256` 해시 체인 원장 · 2027 기준 팩), 제로-인라인 5개 로컬 워크스페이스(`/hub`, `/shop`, `/ops`, `/partner`, `/audit`), 3계층 정형명세(`Alloy 6` + `TLA+ TLC` + `Z3 SMT`).

---

## 2. 로컬 전용 실행 모델 (`$0/월`) vs 선택적 Cloud Run v2 Tier 0 비용 구조

`basisbook`의 기본 운영 모델은 **로컬호스트 전용 실행(`http://127.0.0.1:8000/hub`, 월 비용 `$0.00`)**이다. 클라우드(`Google Cloud Platform`, 프로젝트 `basisbook-coralstay`)는 사용자가 명시적으로 배포를 요청할 때까지 유휴(`$0.00/월`) 상태로 유지하며, 향후 배포 시에도 월 실부담 `$10 USD (15,000 KRW)` 상한을 초과하지 않도록 `infra/terraform/check_cost_guardrails.py` 오프라인 가드레일이 매 Pull Request마다 강제된다.

| 구성 요소 | 로컬 전용 기본 모드 (현행 실행) | 선택 Cloud Run v2 Tier 0 (유휴 대기) | 비고 |
| :--- | :--- | :--- | :--- |
| **애플리케이션 런타임** | `uvicorn` (`127.0.0.1:8000`, `basisbook serve`) | `Cloud Run v2` (`min=0, max<=3`, `cpu_idle=true`) | 로컬 `$0`, 클라우드 무료 티어 내 `$0` |
| **영속 저장소** | 로컬 `SQLite 3` (`~/.local/share/basisbook/basisbook.db`, `WAL`, `0600`) | 상태 비저장 코어 + 필요 시 Tier 1 PostgreSQL 확장 | `basisbook db backup/restore` 해시 검증 지원 |
| **보안·접근 통제** | 루프백 바인딩 + 선택 `Bearer` 토큰 + HTTP `422`/`428`/`429`/`413` | Keyless OIDC WIF 3계정 + `Trivy` + `Checkov` | 비-루프백 LaunchAgent 차단 |
| **월 추정 실부담** | **`$0.00`** | **`$0.00 ~ <= $10.00`** (`15,000 KRW` 예산 경보) | `make check-terraform-cost` 자동 차단 |

---

## 3. 마일스톤 완료 이력 (`M1` ~ `M5`)

- [x] **M1. 순수 도메인 코어·7종 파일 파서·가견적·호텔 운영/리모델링 엔진**: 외부 패키지 `0`개 `Decimal` 코어, `PDF`/바이너리/`XML`/`HTML` 원천 차단, 7종 파서(`CSV`/`TSV`, `JSON`/`JSONL`/`YAML`, `MD`/`TXT`), `USALI 12판`, `P0`/`P1` 다중 선택 배낭 최적화, 전사 36종 `OPEX`/`CAPEX` 분류 체계.
- [x] **M2. 전 품목 커머스(반려동물·웰니스)·연계 장소 8군·69+8 유즈케이스 전량 구현**: 15대 비즈니스 액터 `69/69`건(`PLANNED 0`) + 2대 운영 액터 `8/8`건(`PLANNED 0`) 구현, 15개 국가 전문자격사 `ComplianceGuardedArtifact` 면책 봉투, `Alloy 6` + `TLA+ TLC` + `Z3 SMT` 정형명세, 정적 Mermaid SVG 25장, MIT 라이선스 확정(PR #22).
- [x] **M3. 로컬 `SQLite 3` 영속 DB · 2027 기준 팩 · 역할별 워크스페이스 5종**: `SQLite 3` WAL 모드, 스키마 `v1->v2` 자동 마이그레이션, 시나리오 A/B `Decimal` 차액 비교, `basisbook db backup/restore`, 동적 기준 팩 계산기 주입, 다중 파일 업로드 비교, 구조화 입력 행 빌더, 전문가 검토용 `@media print`, 100% 웹 라우트 커버리지(PR #23~#25).
- [x] **M4. 정적 타입·커버리지·OpenAPI 3.1 계약·번들 예산·Headless Chrome E2E**: `pyright` 0오류, `coverage` 88.91% + `coverage.svg` 배지, OpenAPI 3.1 55경로 계약 스냅샷 및 공변/반공변 Diff 게이트, 정적 웹 번들 gzip 예산 게이트, 실 Headless Chrome CDP 5개 워크스페이스 종단간 테스트, 옵트인 macOS LaunchAgent 도우미(PR #26).
- [x] **M5. `settlebook` 수준의 문서 체계·자동화·GitHub Pages 쇼케이스 패리티**: `START_HERE.md`, `docs/GUIDE.md`, `docs/reference/`, `docs/specs/` 전략·피트니스 함수·카오스 명세, `docs/postmortems/`, `docs/reports/`, `docs/ops-reports/`, `docs/reviews/`, `CodeQL`·주간 자동화·`tflint`·`terraform test`, 인터랙티브 C4 지도·OpenAPI 탐색기·4축 기술 스택 탐색기(PR #27~#29).

---

## 4. 로컬 실행 · 계약 테스트 · 검증 상세 절차

### 4.1 로컬 전용 FastAPI + SQLite 3 워크스페이스 기동
```bash
# 1) 로컬 SQLite 3 상태 및 2027 기준 팩 만료 감사
make check-local-db

# 2) 로컬 전용 서버 실행 (http://127.0.0.1:8000/hub)
make serve-local-app

# 3) 데이터베이스 온라인 백업 및 무결성·해시체인 검증 복원
PYTHONPATH=src python3 -B -m basisbook.cli db backup /tmp/basisbook-backup.db
PYTHONPATH=src python3 -B -m basisbook.cli db restore /tmp/basisbook-backup.db --yes

# 4) (선택) macOS 로그인 시 127.0.0.1:8000 자동 기동 LaunchAgent 미리보기
python3 -B scripts/manage_local_launchagent.py print
```

### 4.2 OpenAPI 3.1 계약 동기화 및 하위 호환성 Diff 검증
```bash
make update-openapi-contract                                        # FastAPI 라이브 스키마 -> contracts/openapi/basisbook-v1.openapi.json
python3 -B scripts/check_openapi_compat.py --base-ref origin/main   # 요청 반공변·응답 공변 파괴적 변경 차단
```

### 4.3 전체 단위 · 통합 · 커버리지 · Headless Chrome E2E · 정형 검증
```bash
make lint-typecheck-pyright       # pyright 표준 모드 0오류
make measure-test-coverage        # 줄·분기 커버리지 >= 80% + docs/reports/raw/coverage.json
make verify-gates-and-tests       # 헤더·ruff·actionlint·req-lint·기술스택·유즈케이스·Mermaid·OpenAPI·번들예산·비용·라이선스·docsync·사이트·단위테스트
make test-integration-api         # FastAPI ASGI 3.0 HTTP 통합 테스트
make test-e2e-browser             # Headless Chrome CDP 5개 워크스페이스 종단간 테스트
make verify-formal-specs          # Alloy 6 + TLA+ TLC + Z3 SMT
```
