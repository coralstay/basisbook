---
title: ADR-0002 basisbook 마스터 의사결정 정본 (D01~D32) 및 v3.0 아키텍처
description: '3차례 11개 독립 적대적 반증 감사를 거쳐 확정된 basisbook 1안(D01~D32, D26=C freeride 현 상태 유지) 마스터 의사결정 기록'
authors: [coralstay, ai-antigravity]
reviewers: [coralstay]
license: MIT
status: published
created_date: '2026-12-28'
reviewed_date: '2026-12-28'
published_date: '2026-12-28'
updated_date: '2027-01-01'
---

# ADR-0002: `basisbook` 마스터 의사결정 정본 (`D01` ~ `D32`) 및 `v3.0` 비순환 아키텍처

<!-- [왜] 3차례 11개 독립 적대적 반증 감사(호텔/FM·가치평가·세법·노무·인허가·개인정보·저작권·운영 파이프라인)를 거쳐 사용자가 확정한 1안(D01~D32, D26=C)을 저장소 내부 단일 정본으로 고정해 후속 PR 간 모순과 재논의를 차단한다. -->
<!-- [동작] Why·How·Verify·Limit 프레임워크로 v3.0 5계층 플러그인 아키텍처, D01~D32 확정표, 15개 국가 전문자격사 협업 경계, 4등급 저작권 위생 규칙, P0->Tier 0->플러그인 PR 실행 순서를 명문화한다. -->
<!-- [확인] docs/use-cases/00-complete-user-use-case-specification.md(UC-01~28 1:1 매핑), make verify-gates-and-tests. -->
<!-- [한계] 본 문서는 의사결정 정본이며 각 결정의 실제 코드 반영 여부는 PR별 테스트와 docs/docsync/VERIFICATION.md 기계 실측으로만 완료 판정한다. -->

## 1. 왜 이 결정이 필요한가 (Why · 배경과 반증 요약)

- 초기 `factdiff`에서 확장된 `basisbook`은 호텔 운영 구매·시설관리·고용/노무·실내건축/인허가·다중 가치평가·한국 5대 세목·`K-IFRS` 회계 브리지를 포괄하는 **근거 추적형 가견적·의사결정 지원 엔진**이다.
- 3차례 11개 독립 적대적 반증(1차 3종, 2차 5종, 3차 무문맥 Cold-Read 3종)에서 아래 핵심 결함과 경계 조건이 실측 확인되었다.
  1. **공개 저장소 위생 결함**: 루트 `LICENSE` 변조(`non-commercial` 및 고의·중과실 유보 삭제), `scripts/terraform_tag_rollback.py` 청구 계정 식별자 하드코딩, `references/` 4등급 저작권·공공누리 비호환 위험.
  2. **개인정보·신용정보·국외이전 공백**: 고용·노무 및 금융 모듈 유입 시 `개인정보 보호법`(제23·24·24조의2·28조의8·37조의2)·`신용정보법`·`인공지능 기본법`(제31조·제2조 제4호 사목) 위반 위험과 422 원문 반사.
  3. **인증·프로브·배포 드리프트 충돌**: `/api/v1/*` 인증 시 5개 비인증 CI/프로브 경로 동시 실패, `cloudrun.tf` `env` 드리프트, `check_deploy_status.py` 거짓 통과, `apis_and_registry.tf` 태그 이미지 무한 누적.
  4. **2026년 한국 법령·수리 정정**: 대도시 5년 미만 법인 취득세 6분기(`9.4%/5.08%/9.08%/2.2%/6.6%/0%`), 2025 개정 산업안전보건관리비(`2,000만` 임계치·`3.11%/2.28%+432.5만/2.37%`), 민간 `50억+` 퇴직공제(`8,700원/일`), 8단계 상시근로자 임계치(`5~300인`), 15개 국가 전문자격사·법정 등록업종 경계.
- 사용자는 **`1안` 확정 + `D26=C`(`~/githubs/freeride`는 타 세션 작업 중이므로 수정·OCR 보강 없이 현 상태 유지) + 전체 이용자 유즈케이스 완전 명세 최우선**을 지시했다(2026-12-28).

---

## 2. 어떻게 동작하는가 (How · `v3.0` 확정 구조와 `D01` ~ `D32` 정본)

### 2.1 `v3.0` 단방향 비순환 5계층 플러그인 구조

```text
[외곽 전처리] Document Pre-Staging | 공공 Open API 팩 | crawl-forge(동결)
                             | (7종 계약 파일 · 익명 집계만 유입)
                             v
[Ingress Guard] api/privacy_guard.py (HTTP 422 차단 + 비반사) + JWT/IAM
                             |
                             v
[Layer 0: kernel/]      Decimal · SourceLocation · 7종 파서 · 금융수학
[Layer 1: ref_packs/]   시행일 버전 팩 · 4등급 저작권 위생 · 15업역 면책팩
[Layer 2: engines/]     8대 순수 stdlib 엔진 (형제 import 0건 AST 강제)
[Layer 3: orch/]        단방향 비순환 그래프(DAG) · 순환참조 원천 차단
[Layer 4: compliance/]  ComplianceGuardedArtifact (금지명칭·면책·AI표시)
[Layer 5: Stage]        Tier 0($0~$10 + GCS Lock) -> Tier 1($35~$80)
```

### 2.2 확정 의사결정 정본표 (`D01` ~ `D32`, 1안 기준 · `D26=C` 예외 반영)

| ID | 영역 | 확정 결정 | 핵심 구현 경계 |
| :---: | :--- | :---: | :--- |
| `D01` | 배포 순서 | **A** | 전 이용자 유즈케이스 명세 -> P0 차단 7건 봉합 -> `Tier 0` GCP 실배포·이중 태그 롤백 실증 -> 8대 플러그인 순차 PR |
| `D02` | 클라우드 티어 | **A** | `Tier 0`(`$0~$10/월`) 무상태 8엔진 + 증적 `Cloud Logging Sink -> GCS Bucket Lock(3~5년, <$0.05/월)` -> 영속 필요 시 `Tier 1` |
| `D03` | 인증·프로브 계약 | **A** | Cloud Run `allUsers` 유지 + `/`,`/health`,`/ready` 공개 프로브, 계산·분류(`/api/v1/*`) 앱 계층 `JWT/IAM` + `X-Forwarded-For` 우측 홉 + CI/프로브 동시 정합 |
| `D04` | 수집·전처리 | **A** | `crawl-forge` 독립 동결 보관(삭제 안 함) + 공공 `Open API` 우선 + 외곽 사람 서명 `Document Pre-Staging Gate` |
| `D05` | AI·오케스트레이션 | **A** | 고정 결정론 파이썬 수식 전용(`gVisor` 동적 재무코드 금지), `Gemini` 추출·요약 한정 + `AI 기본법 제31조` 표시 + 고영향 AI(채용·대출심사) 차단 |
| `D06` | 유통·사업 경계 | **A** | 1단계 사내 자가 의사결정 전용 -> 2단계 국가 전문자격사 협업 보조 도구 |
| `D07` | 면책·금지명칭 강제 | **A** | `ComplianceGuardedArtifact` 비우회 내장 + 금지명칭 Fail-Closed + `약관법 제7조` 고의·중과실 유보 + `표시광고법 제10조` 산술 한정 + `HTTP 428` 동의 확인 |
| `D08` | 전문자격사 핸드오프 | **A** | **15개 법정 업역**(기존 8 + 공인중개사·보험·금융자문·소방시설관리·안전진단전문기관·전기/기계/승강기·특수건강진단기관) 자동 매핑·핸드오프(유상 알선 금지) |
| `D09` | 지출 분류·3트랙 | **A** | 전사 36+ 유지 + 3트랙(`OPEX` / `FF&E Reserve` / `CAPEX`) + 구조화 `P0` 증빙(`SHA-256`·만기·계측값) |
| `D10` | `USALI 12판` 깊이 | **A** | `Schedule 1~11, 1-1, 15, 16` 완전형 + 일회성 표식 + 별도 `AnnualStabilizedNoiAdapter` 단방향 연결 |
| `D11` | 시설관리·`LCC` | **A** | 연면적·층수·설비 기반 6대+ 법정 의무·`P0` 바닥원가 + `ISO 55001/15686-5` `LCC`(`NPV`/`EUAC`) + 읽기 포트 |
| `D12` | 공통 노무 엔진 | **A** | `engines/labor_hr_kr/` 신설(2026~33 연금 인상·상한·통상임금·건설 4대보험, 익명 집계 스키마 전용) |
| `D13` | 고용·노무 범위 | **A** | 1단계 8단계 임계치(`5/10/30/50/100/150/200/300`)·장애인부담금 5구간·5인미만/휴게/공휴일·일용세(`2.97%`)·민간 `50억+` 퇴직공제 -> 2단계 4조3교대·E-9·불법파견 |
| `D14` | 배낭·다년투자 분리 | **A** | 배낭은 단기 `OPEX` 전용 + `max_buckets <= 50,000` 상한, 다년 투자는 `NPV`/`IRR`/`Yield on Cost` 분리 |
| `D15` | 인허가·3단 총사업비 | **A** | 신축 10/리모 5분기 인허가 + 3단 총사업비(공사+부담금+공기이자/공헌이익 휴업손실) + 위반건축·생활숙박·관광진흥개발기금·상가 환산보증금 |
| `D16` | 지자체 조례 팩 | **A** | 5대 권역 + 지자체 코드·연도 고시 외부 데이터팩(YAML/JSON), 미등록 시·군 타지역 대체 금지(`Fail-Closed`) |
| `D17` | 실내건축·제비율 | **A** | 누락 6직종 + 2025 산안비(`2,000만` 임계치·`3.11%/2.28%+432.5만/2.37%`) + 산재 `3.56%` + 경미공사 면허 예외 + `AACE Class 4~5` 표기 |
| `D18` | 기준 팩 만료 정책 | **A** | `effective_from`/`effective_to` 버전 조회 + 만료 시 경고 및 사람 승인 강제 |
| `D19` | 가치평가 기법 | **A** | `Tier 1` 5종 상시 + `Tier 2` 4종 목적별 선택, `Tier 3` 코어 제외 |
| `D20` | 소유권·회계 3모드 | **A** | 1단계 자가소유 + 시장가치 / `K-IFRS 1113` / `K-IFRS 1036` 3모드 엄격 분리 |
| `D21` | 가치분리·금융제약 | **A** | 러시모어 방법론 기본 + 리파이낸싱 3중 제약(`LTV`/`DSCR`/`Debt Yield`) |
| `D22` | 한국 5대 세목 | **A** | 2026 법인세(리츠/PFV 제외), 대도시 취득세 6분기(`9.4%/5.08%/9.08%/2.2%/6.6%/0%`), 외투 일몰, 리츠/PFV 2년 추징, 스프링클러 `47조의6`, 창업감면, 사치성 중과, 보유세, 부가세(`2028-12-31`+`10%`·의제매입 `6/106`) |
| `D23` | `K-IFRS` 8종 브리지 | **A** | 이중 원장 요약(`1016/1040`, `1012` 비할인 이연법인세, `1116`, `1036`, `1118` 2027 `MPM` 차이조정표) |
| `D24` | 순환참조 차단 | **A** | 단방향 비순환 그래프(DAG) + 외생 공시가격 보유세 + 세후 `IRR` 역산은 외부 `Brent` 1차원 탐색기 전용 |
| `D25` | `references/` 저작권 | **A** | 8주제 재편성 + 4등급 저작권(`Public-Domain-KR-Copyright-Art7`, `KOGL-Type-1`+`NOTICE`만 커밋 허용; `KOGL-2~4`·민간 DB권·유료 표준·상업 PDF 커밋 금지) + 무단 HTML 스크래핑 제거 |
| `D26` | `freeride` 보강 | **C (예외 확정)** | **타 세션에서 `freeride` 도서 배치·교안 작업 진행 중이므로 `~/githubs/freeride`는 현 상태 유지(수정·법령 추가·OCR 미수행)** |
| `D27` | GitHub 거버넌스 | **A** | `coralstay/basisbook` `Public`·Pages·무우회 `main` 보호 완료; `app-prod-*`/`infra-prod-*` Tag Protection Ruleset 및 워크스페이스 등록 보강 |
| `D28` | 아키텍처 경계 | **A** | 형제 엔진 임포트 `0`건 AST 테스트 + `hotel_operations/engine.py` 분해 + 4대보험 요율 단일화 + 액터 유즈케이스 `Mermaid` 다이어그램 자동 생성 |
| `D29` | 개인·신용정보 차단 | **A** | `api/privacy_guard.py` 입구 `HTTP 422 Fail-Closed` 차단 + 예외/로그 원문 비반사 + 익명 집계 스키마 + 불변 원장 개인정보 적재 금지 |
| `D30` | 국외이전 차단 | **A** | `BASISBOOK_ALLOW_OVERSEAS_LLM=false` 기본 + 국내 `Vertex AI asia-northeast3` 우선 + 해외 전송 시 익명 증명 토큰·2차 재스캔 강제 |
| `D31` | 라이선스·`NOTICE` | **A (2027-01-01 MIT 개정)** | 초기 루트 `LICENSE` `Apache-2.0` 복구 후 2027-01-01 단독 저작권자(`coralstay`) 결정으로 `MIT`로 전환·공식 본문 SHA-256 검증 유지 + `NOTICE` 정보성 귀속 유지 + `references/` 라이선스 세탁 차단 + `canary-rollout-lab`(`AGPL-3.0-only`) CI 비배포 경계 명문화 |
| `D32` | P0 운영 결함 7건 | **A** | 청구계정 하드코딩 제거·인자화, `cloudrun.tf` `env` ignore, `check_deploy_status.py` 고아자원/`nosniff` Fail-Closed, Rulesets 지원, Artifact Registry `ANY` 정리, `pages.yml` SHA 고정, `app_tag_rollback.py` 서명·태그정리·프로브, 최초 롤백 실증 |

### 2.3 후속 실행 확정 결정 (`O1` ~ `O4`, 2027-01-01) 및 비즈니스·운영 유즈케이스 물리 분리

| ID | 사안 | 확정안 | 실행 기준 |
| :---: | :--- | :---: | :--- |
| `O1` | `ADR-0001` 대 `ADR-0002` 충돌 해소 | **A** | `ADR-0001`의 `gVisor` 동적 재무코드(`D05`)·해외 `Google AI Studio` 직접 전송(`D30`)을 공식 대체하고, `Temporal`·`LangGraph`·영속 저장소·메신저 채널은 `Tier 1+` 선택 확장으로 격리 |
| `O2` | 패키지 디렉터리 구조 | **A** | 현행 `src/basisbook/domain/<모듈>` + `src/basisbook/api/` 구조 유지, 형제 도메인 `import` `0`건 추상 구문 트리 검사로 내부 경계 강제 |
| `O3` | `D03` 앱 계층 인증 방식 | **A** | 공개 프로브 4종(`/`, `/health`, `/ready`, `/api/v1/capabilities`) 비인증 유지 + 계산·분류 경로 앱 계층 `Bearer`/API Key 인증(`Secret Manager` 주입) -> 추후 `OIDC JWT` 확장 |
| `O4` | 저장소 경계 및 유즈케이스 분리 | **단일 저장소 + 2-트랙 분리** | 현 단계 단일 저장소(`basisbook`) 유지(비공개 데이터팩·`Tier 1` 영속 원장·독립 제품화 신호 시 추출); **비즈니스(`A01`~`A12`, `UC-01`~`UC-55`)**는 `docs/use-cases/`에, **기준 데이터·플랫폼 운영(`A13`~`A14`, `OPS-01`~`OPS-08`)**은 `docs/runbooks/`에 물리 분리하고 각각 `Mermaid` 액터 다이어그램을 자동 생성 |

---

## 3. 무엇으로 확인하는가 (Verify · 판정 기준)

1. **명세 및 다이어그램 정합성**: 비즈니스 정본([`docs/use-cases/catalog.json`](../use-cases/catalog.json), `12`대 액터 `55`건)과 운영 정본([`docs/runbooks/ops-use-cases.json`](../runbooks/ops-use-cases.json), `2`대 액터 `8`건), 자동 생성 `Mermaid` 액터 다이어그램 2종([`01-actor-use-case-diagrams.md`](../use-cases/01-actor-use-case-diagrams.md), [`ops-actor-use-case-diagrams.md`](../runbooks/ops-actor-use-case-diagrams.md))이 `make check-use-cases-and-ast` 및 `make check-onboarding-site`에서 `0`건 위반으로 통과한다.
2. **공개 저장소 위생**: `scripts/check_license_policy.py`가 루트 `LICENSE` 공식 `MIT` 본문 무결성을 검증하고, 저장소 전체에서 청구 계정 하드코딩 문자열이 `0`건임을 확인한다.
3. **후속 PR 단계 검증**: 각 PR에서 P0 차단 해제 -> `Tier 0` 실배포·이중 태그 롤백(`10~20초`) 실증 -> 도메인별 골든 테스트 및 추상 구문 트리 경계 테스트 통과로 단계별 완료를 판정한다.

---

## 4. 어디까지이고 대가 · 한계는 무엇인가 (Limit & Trade-off)

- **적용 경계**: `D26=C`에 따라 `~/githubs/freeride` 저장소는 읽기 전용으로만 취급하며 일절 쓰기·OCR·법령 다운로드를 수행하지 않는다. 공개 법령 스냅샷이 필요하면 `basisbook/references/` 내부에만 저작권 4등급 규칙(`저작권법 제7조`)에 맞춰 저장한다.
- **대가 · 한계**: 1안은 P0 봉합과 `Tier 0` 실배포·롤백 실증을 먼저 끝낸 뒤 2차(노무·시설·인허가·조례)와 3차(가치평가·5대세목·`K-IFRS`) 엔진을 순차 PR로 합류시키므로, 첫 라이브 배포 직후에는 `UC-01~11, 13~17, 27~28` 범위가 먼저 가동된다.
