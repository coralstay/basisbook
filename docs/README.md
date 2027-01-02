---
title: basisbook 전체 문서 색인
description: 'settlebook 4분할 문서 체계를 계승한 basisbook 코드 연동 명세·수직 슬라이스·피트니스 함수·정형검증·ADR·해부 6장·기계실측·운영표준·사후회고·외부원문 단일 색인'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-02'
---

# basisbook 전체 문서 색인 (`docs/`)

<!-- [왜] 운영 단계 문서 4분할 규약을 따라 ① 코드·테스트와 동반 갱신되는 명세·정형검증·ADR·해부·런북·보안·기술스택, ② 기계 실측·운영 리포트·주간 리뷰, ③ 프로젝트 계약·운영 표준·법령 허브, ④ 외부 1차 원문(references/)을 명확히 분리한다. -->
<!-- [동작] 4개 영역별 상대 링크 표와 역할 분류를 단일 진입점으로 유지한다. -->
<!-- [확인] make check-onboarding-site (상대 링크 실존·경로 비유출 검증), make check-docsync-ledger, make lint-headers-code-srs. -->
<!-- [한계] docs/ 루트에는 README.md와 GUIDE.md만 유지하며 모든 상세 명세와 계약은 하위 분류 디렉터리에 배치한다. -->

> 저장소 대문: [`README.md`](../README.md) · 업무별 플레이북: [`START_HERE.md`](../START_HERE.md) · 상세 운영·비용 가이드: [`docs/GUIDE.md`](GUIDE.md) · 수직 슬라이스 허브: [`docs/specs/slices/README.md`](specs/slices/README.md) · 정형명세 허브: [`formal/README.md`](../formal/README.md) · 정적 온보딩 웹 허브: [`docs/index.html`](index.html)

---

## 1. 코드 변경 시 동반 갱신 문서 (Living · Code-Coupled Docs)

### 1-1. 구현 명세 · 수직 슬라이스 · 피트니스 함수 · 정형 검증 (`specs/` · `requirements/` · `use-cases/` · `formal/`)

| 문서 | 다루는 범위 |
| :--- | :--- |
| [코드 연동 명세 · 정형 검증 허브 (`specs/README.md`)](specs/README.md) | 5대 시스템 전략 명세, 피트니스 함수, 카오스 정본, EARS 요구사항 4종, 수직 슬라이스 허브, Alloy·TLA+·Z3 통합 진입점 |
| [액터 · 관점 · 수직 슬라이스 온보딩 허브 (`specs/slices/README.md`)](specs/slices/README.md) | 17대 액터, 5대 독자 5분 진입 경로, 4대 관점 11개 개별 슬라이스 문서(`b1`~`p2`), 역방향 커버리지 100% 지도 |
| [17대 액터별 전용 핸드북 허브 (`specs/actors/README.md`)](specs/actors/README.md) | `A01`~`A17` 각 액터의 JWT RBAC 역할·워크스페이스·담당 유즈케이스·호출 API·금지 경계 개별 문서 17종 자동 동기화 |
| [아키텍처 피트니스 함수 정본 (`specs/fitness-functions/README.md`)](specs/fitness-functions/README.md) | 6대 영역 15종 아키텍처 피트니스 함수 5중 근거 계보 매트릭스([`catalog.json`](specs/fitness-functions/catalog.json)) |
| [API 설계 · VPC mTLS/JWT · RFC 9457/9745 · 멱등성 · 커서/ETag 정책 (`specs/API_POLICY.md`)](specs/API_POLICY.md) | VPC mTLS + RFC 8725 비대칭 JWT, TLA+ 선행 검증 2모델, RFC 9457 오류, IETF `Idempotency-Key`(400/409/422), 커서·`ETag`, RFC 9745 폐기 정본 |
| [서버리스 배포 전략 · 이중 서명 태그 롤백 (`specs/DEPLOYMENT_STRATEGY.md`)](specs/DEPLOYMENT_STRATEGY.md) | Cloud Run v2 카나리·블루-그린, `app-prod-*`/`infra-prod-*` 이중 태그 롤백, WIF 3계정 최소 권한 |
| [로컬 SQLite 3 영속 저장·마이그레이션·백업 전략 (`specs/LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md`)](specs/LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md) | WAL 모드, `0700/0600` 권한, `v1->v2` 확장, 비식별 해시 체인, 무결성 백업/복원 |
| [동시성 제어 · 수치 결정론 전략 (`specs/CONCURRENCY_AND_DETERMINISM_STRATEGY.md`)](specs/CONCURRENCY_AND_DETERMINISM_STRATEGY.md) | 부동소수점 `0`건 `Decimal`, 10회 `SHA-256` 재현성, 로컬 동시성 락 경계 |
| [과부하 차단 · 속도 제한 · 회복 탄력성 전략 (`specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md`)](specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md) | `413`·`429`(`10,000 IP` LRU)·`401`·`428`·`422` 5단계 방어선 및 예산 회로 차단기 |
| [재해 복구 · 4대 영역 카오스 엔지니어링 전략 (`specs/DR_AND_CHAOS_ENGINEERING_STRATEGY.md`)](specs/DR_AND_CHAOS_ENGINEERING_STRATEGY.md) | `Chaos Toolkit` 4대 영역 12종 실험 정본([`experiments.json`](specs/chaos/experiments.json)) 및 위험 범위 가드 |
| [정형명세 허브 — Alloy 6 · TLA+ TLC 3종 · Z3 (`formal/README.md`)](../formal/README.md) | 상품 10군 × 장소 8군 불변식 9건(`Alloy`), 상태 머신 3종 `31,277`상태(`TLA+`), 산술 보존식 6건(`Z3`) |
| [EARS 요구사항 명세서 4종 (`requirements/`)](requirements/operations-and-enterprise-srs.md) | [`preliminary-estimation-srs.md`](requirements/preliminary-estimation-srs.md) · [`hotel-ops-and-remodeling-srs.md`](requirements/hotel-ops-and-remodeling-srs.md) · [`commerce-and-venue-srs.md`](requirements/commerce-and-venue-srs.md) · [`operations-and-enterprise-srs.md`](requirements/operations-and-enterprise-srs.md) |
| [비즈니스 유즈케이스 · 액터 다이어그램 (`use-cases/README.md`)](use-cases/README.md) | 15대 액터 · `UC-01`~`69` [완전 명세서](use-cases/00-complete-user-use-case-specification.md) · [Mermaid 16장](use-cases/01-actor-use-case-diagrams.md) · [지출 36종](use-cases/16-full-expenditure-taxonomy-and-crawl-boundary.md) |

### 1-2. 아키텍처 결정 기록 (`adr/`)

| 문서 | 다루는 범위 |
| :--- | :--- |
| [ADR 색인 및 작성 규약 (`adr/README.md`)](adr/README.md) | `Why · How · Verify · Limit` 작성 규약 및 전체 결정 기록 색인 |
| [ADR-0001: 12계층 아키텍처 · 수치 비교 3단계](adr/0001-architecture-and-control-layers.md) | 함수형 코어·명령형 셸, 14개 `Protocol` 포트 계약 (`ADR-0002`로 일부 대체) |
| [ADR-0002: 마스터 의사결정 정본 (`D01~D32` · `O1~O4`)](adr/0002-master-decisions-and-v3-architecture.md) | 11개 적대적 반증 감사, 15개 국가 전문자격사 경계, 개인정보·저작권 4등급 확정표 |
| [ADR-0003: VPC mTLS·비대칭 JWT · TLA+ 검증 · RFC 9457/9745 · 멱등성 · 커서/ETag (`D33~D38`)](adr/0003-api-design-and-vpc-jwt-policy.md) | 로컬 API 도서 7종·RFC 12종·TLA+ TLC 2모델(`29,677` 신규 상태·8단계 Dirty-Read 반례 교정) 기반 API 정책 확정 |

### 1-3. 해부 교안 6장 · 기술 스택 · 운영 런북 · 보안 · 사후 회고

| 문서 | 다루는 범위 |
| :--- | :--- |
| [반증 기반 코드베이스 해부 지도 (`anatomy/00_full_dependency_blueprint.md`)](anatomy/00_full_dependency_blueprint.md) | 01~03장(코어·파서·오케스트레이션) · [04장(SQLite·웹·API)](anatomy/04_local_sqlite_web_and_api_hardening.md) · [05장(적대적 반증 20선)](anatomy/05_adversarial_falsification_experiments.md) · [06장(복원 자가 점검 24문항)](anatomy/06_full_codebase_reconstruction_guide.md) |
| [기술 스택 4축 추적 허브 (`tech-stack/README.md`)](tech-stack/README.md) | Python 3.14 포함 18종 기술 스택 `Why · Where · How · Limit` 정본([`catalog.json`](tech-stack/catalog.json)) |
| [운영 런북 · 도구 인벤토리 허브 (`runbooks/README.md`)](runbooks/README.md) | [CI/CD 가이드](runbooks/cicd-and-code-review.md) · [장애 대응 런북](runbooks/incident-response.md) · [적용 도구·CLI 인벤토리](runbooks/applied-tools-and-cli-inventory.md) · [운영 액터 다이어그램](runbooks/ops-actor-use-case-diagrams.md) |
| [보안 감사 · 위협 모델링 허브 (`security/README.md`)](security/README.md) | [OWASP ASVS · Top 10 · API Top 10 · STRIDE 보안 감사 보고서](security/owasp-audit-report.md) |
| [비난 없는 사후 회고 허브 (`postmortems/README.md`)](postmortems/README.md) | [표준 6단계 사후 회고 절차서 (`PROCEDURE.md`)](postmortems/PROCEDURE.md) |

---

## 2. 기계 실측 · 검증 · 운영 · 주간 리뷰 기록 (`docsync/` · `reports/` · `ops-reports/` · `reviews/`)

| 문서 | 다루는 범위 |
| :--- | :--- |
| [표준 기계 실측 리포트 (`docsync/VERIFICATION.md`)](docsync/VERIFICATION.md) | 원시 산출물 재파싱 단일 사실 원장([`facts.v1.json`](docsync/facts.v1.json)) · 증거 매니페스트([`evidence.v1.json`](docsync/evidence.v1.json)) |
| [기계 실측 검증 리포트 허브 (`reports/README.md`)](reports/README.md) | [`VERIFICATION_REPORT.md`](reports/VERIFICATION_REPORT.md) · [`summary.json`](reports/summary.json) · [`raw/coverage.json`](reports/raw/coverage.json) · [`raw/formal-verification.json`](reports/raw/formal-verification.json) |
| [주간 서비스 운영 리포트 허브 (`ops-reports/README.md`)](ops-reports/README.md) | [`OPS_REPORT.md`](ops-reports/OPS_REPORT.md) · [`summary.json`](ops-reports/summary.json) (로컬 전용 · 클라우드 유휴 `$0` 감사) |
| [주간 코드 리뷰 아카이브 (`reviews/README.md`)](reviews/README.md) | [`LATEST.md`](reviews/LATEST.md) · `.github/copilot-instructions.md` 기반 주간 증분 리뷰 |
| [레거시 격리 보관소 (`docs/.legacy/README.md`)](.legacy/README.md) | `docsync archive-legacy` 과거 산출물 격리 디렉터리 |

---

## 3. 프로젝트 계약 · 운영 표준 · 컴플라이언스 허브 (`reference/` · `legal/`)

| 문서 | 다루는 범위 |
| :--- | :--- |
| [프로젝트 표준 · 계약 · 규제 · 로드맵 허브 (`reference/README.md`)](reference/README.md) | [다음 세션 인계 메모](reference/NEXT_SESSION_HANDOFF.md) · [SLA/SLO 계약](reference/SLA_SLO_CONTRACT.md) · [SRE 운영 표준](reference/SRE_OPERATIONS_STANDARD.md) · [규제 준수 추적표](reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md) · [15대 전략 로드맵](reference/SYSTEM_STRATEGIES_ROADMAP.md) · [카오스 개념·도구 가이드](reference/CHAOS_ENGINEERING_CONCEPTS_CASES_AND_TOOLS.md) · [settlebook 전수 이식 총람](reference/SETTLEBOOK_PARITY_INVENTORY.md) |
| [컴플라이언스 · 법규 · 라이선스 검토 허브 (`legal/README.md`)](legal/README.md) | 대한민국 법령-코드 1:1 추적표, 이용약관·15개 전문업역 면책 초안, 개인정보·AI 거버넌스 초안, 오픈소스·저작권 4등급 준수 증명 |

---

## 4. 외부 1차 원문 허브 (`references/`)

| 문서 | 다루는 범위 |
| :--- | :--- |
| [통합 레퍼런스 · 도서 · 공표 기준 허브 (`references/README.md`)](../references/README.md) | 보유 도서·법령·국가건설기준 색인, 2026 공표 노임·제비율 요약 및 저작권 4등급 위생 게이트 |
