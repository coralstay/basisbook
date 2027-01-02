---
title: basisbook 다음 세션 인계 메모 및 확정 의사결정 연속성 기준서
description: '세션 간 맥락 유실을 막기 위해 확정 의사결정(D01~D38), 세션 재개 명령어, 현재 기준선, 미착수 구현 단계 및 안전 경계를 저장소 정본으로 고정한 인계 메모'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# 다음 세션 인계 메모 및 확정 의사결정 기준서 (`basisbook`)

<!-- [왜] 새 대화 세션을 열 때 사용자가 체크포인트 명령어나 과거 확정 의사결정을 기억하지 못해도 저장소 문서만으로 즉시 동일한 전제와 다음 단계로 작업을 이어갈 수 있어야 한다. -->
<!-- [동작] 세션 재개 명령어와 복붙용 시작 문장, 최신 main 병합 기준선, 다음 세션으로 반드시 승계할 확정 의사결정 10항목, 사용자 확인 후 착수할 ADR-0003 런타임 구현 3단계 계획을 단일 인계 문서로 제공한다. -->
<!-- [확인] make verify-gates-and-tests (source-header lint --strict, doc_dedup_guard, code_doc_impact_guard, docsync check --strict, check-onboarding-site, scan-secrets-gitleaks). -->
<!-- [한계] 본 문서는 세션 인계용 색인·요약이며, 개별 정책의 세부 규격과 정형 증명 원문은 ADR-0002·ADR-0003·API_POLICY.md·formal/을 단일 정본으로 따른다. -->

> 상위 색인: [`docs/reference/README.md`](README.md) · 업무 플레이북: [`START_HERE.md`](../../START_HERE.md) · API 결정 정본: [`ADR-0003`](../adr/0003-api-design-and-vpc-jwt-policy.md) · API 정책 명세: [`API_POLICY.md`](../specs/API_POLICY.md) · 17개 액터 핸드북: [`docs/specs/actors/README.md`](../specs/actors/README.md)

---

## 1. 다음 세션 즉시 재개 방법 (명령어 암기 불필요)

### 경로 A — 터미널에서 체크포인트 명령어 1줄 실행

```bash
# 새 에이전트 세션을 열면서 저장된 다음 지시문(next_prompt)을 자동 주입
cd ~/githubs/basisbook && ~/githubs/bin/ck go --new

# 저장된 체크포인트 상태와 재개 지시문만 조회할 때
~/githubs/bin/ck resume basisbook
~/githubs/bin/ck show basisbook
```

### 경로 B — 새 채팅창에 아래 1문장 그대로 입력

```text
docs/reference/NEXT_SESSION_HANDOFF.md와 docs/adr/0003-api-design-and-vpc-jwt-policy.md를 먼저 읽고 확정된 전제를 유지한 채 다음 단계를 이어서 진행해줘.
```

### 로컬 웹 워크스페이스 및 정적 문서 허브 재실행 명령

```bash
# 1) 로컬 SQLite 3 + FastAPI 역할별 워크스페이스 (http://127.0.0.1:8000/hub)
make serve-local-app

# 2) 로컬 GitHub Pages 쇼케이스·17개 액터 핸드북 미리보기 (http://127.0.0.1:8787/)
make serve-onboarding-site
```

---

## 2. 현재 저장소 기준선 (`main` 병합 완료 항목)

| 구분 | Pull Request / 커밋 | 반영 완료 산출물 |
| :--- | :--- | :--- |
| **로컬 DB · E2E · 품질 게이트** | `#25` (`5161af8`), `#26` (`d1a2f07`) | 로컬 SQLite 3 (`v2`, 해시 체인·동적 팩·시나리오 비교), Headless Chrome 종단간 테스트, `pyright` `0`오류, OpenAPI 3.1 호환성 10규칙, 번들 예산 |
| **`settlebook` 문서·자동화·Pages 이식** | `#27` (`9d2821c`), `#28` (`c02138f`), `#30` (`ac3a520`) | 12차원 GitHub Pages 쇼케이스, [전수 이식 총람](SETTLEBOOK_PARITY_INVENTORY.md), 피트니스 함수 15종, 카오스 스위트, 주간 파이프라인 |
| **API 정책 재검증 · TLA+ 선행 검증** | `#31` (`081bab4`) | [`ADR-0003`](../adr/0003-api-design-and-vpc-jwt-policy.md) (`D33~D38`), [`API_POLICY.md`](../specs/API_POLICY.md), 신규 TLA+ 2모델 검증(누적 `31,277` 고유 상태), 로컬 도서 7권·RFC/AIP 12건·사례 5건 참고문헌 |
| **17개 액터별 핸드북 · Pages 모달 리더** | `#32` (`3fc3243`) | [`docs/specs/actors/README.md`](../specs/actors/README.md) 및 `a01`~`a17` 핸드북 17종, `scripts/sync_actor_docs.py` 드리프트 게이트, GitHub Pages 배포 완료 |

- **검증 정량 기준선**: 비즈니스 유즈케이스 `69/69` + 운영 유즈케이스 `8/8` (`77/77` `IMPLEMENTED`, `PLANNED 0`), 17개 액터 핸드북 `17/17`, 정형 검증(`Alloy 6` `9/9`, `TLA+ TLC` 3모델 `31,277` 고유 상태, `Z3` `6/6 unsat`), `ruff` `0건`, `pyright` `0건`, `gitleaks` `0건`.
- **공개 온보딩 허브**: [https://coralstay.github.io/basisbook/](https://coralstay.github.io/basisbook/)

---

## 3. 다음 세션으로 반드시 승계할 확정 의사결정 10항목

| 번호 | 확정 결정 | 적용 경계 및 금지 사항 | 정본 문서 |
| :---: | :--- | :--- | :--- |
| **01** | **MIT 라이선스 고정** | AGPL 미도입, 루트 `LICENSE` SHA-256 변조 차단 유지 | [`LICENSE`](../../LICENSE) |
| **02** | **Python 3.14 전역 기준** | `scripts/sync_use_cases.py --check`는 macOS `/usr/bin/python3` (3.9.6) 동시 통과 유지 | [`docs/tech-stack/README.md`](../tech-stack/README.md) |
| **03** | **로컬 전용 실행 · 클라우드 유휴** | `http://127.0.0.1:8000/hub` 중심 개발, Google Cloud Platform (`basisbook-coralstay`) 최종 지시 전까지 `$0` 유휴 | [`DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md) |
| **04** | **일반 소비자·전 상품군·연계 장소 8군** | 호텔 국한 금지 — 화장품·의류·식음·제과·리넨·반려동물·웰니스(`CM-01~10`)와 연계 장소 8군(`VN-01~08`)·일반 소비자(`A15`) 포함 | [`ADR-0002`](../adr/0002-master-decisions-and-v3-architecture.md) |
| **05** | **17개 액터별 개별 핸드북 유지** | `A01`~`A17` 변경 시 `make sync-actor-docs`로 문서·GitHub Pages 모달 리더 자동 동기화 | [`docs/specs/actors/README.md`](../specs/actors/README.md) |
| **06** | **VPC 상호 전송 계층 보안 + 강화 비대칭 JWT** | `EdDSA` 또는 `RS256` 단일 고정, `typ="at+jwt"`, 수명 `300초` 이하, `jku`/`x5u`/`jwk` 무시, 60초 미지 `kid` 쿨다운, 개인식별정보 `0건`, `X-Tenant-Id` 헤더 무시, 로컬 `127.0.0.1`은 무인증(`local_dev`) 유지 | [`ADR-0003`](../adr/0003-api-design-and-vpc-jwt-policy.md) |
| **07** | **멱등성 3상태 머신 (TLA+ 8단계 반례 교정)** | `IN_PROGRESS` 경합은 본문 일치 여부와 무관하게 무조건 `409 Conflict`, `422`는 불변 `COMPLETED` 키의 본문 해시 불일치에만 반환 | [`ApiIdempotencyAndLedger.tla`](../../formal/tla/ApiIdempotencyAndLedger.tla) |
| **08** | **6대 표준 헤더·페이지네이션·조건부 쓰기** | RFC 9457 `application/problem+json`, RFC 9745 `Deprecation: @<unix-timestamp>` (`true` 거부) + RFC 8594 `Sunset` + RFC 8288 `Link`, Google `AIP-158` 커서(`limit` 기본 20·최대 100), `ref-packs` `ETag`/`If-Match`(`412`/`304`), IETF `RateLimit-Policy`/`RateLimit` | [`API_POLICY.md`](../specs/API_POLICY.md) |
| **09** | **런타임 API·저장소 코드 미착수 대기** | 정책·정형 검증만 병합 완료 상태이며 `src/basisbook/api/`와 `src/basisbook/storage/`는 다음 세션 사용자 확인 후 구현 착수 | [`ADR-0003`](../adr/0003-api-design-and-vpc-jwt-policy.md) |
| **10** | **무우회 CI · 실패 로그 선아카이브 · 격리 규칙** | 서명 커밋(`-S`, 3~5파일 분할), `gh pr merge --auto --squash --delete-branch` 전용, CI 비정상 종료 즉시 `~/.local/bin/ci-log-archive --repo coralstay/basisbook --run <run_id>` 선실행, `*.bak` 열람 금지 | [`cicd-and-code-review.md`](../runbooks/cicd-and-code-review.md) |

---

## 4. 다음 세션 대기 작업 (사용자 확인 후 3단계 Pull Request 분할 착수)

1. **1단계 Pull Request (`ADR-0003` 인증 · 오류 · 표준 헤더)**:
   - `PyJWT` + `cryptography` 기반 가상 사설 클라우드 비대칭 JWT 검증기(`EdDSA`/`RS256`, 60초 미지 `kid` 쿨다운, 로컬 `127.0.0.1` `local_dev` 무인증 유지)
   - RFC 9457 `application/problem+json` 전역 예외 처리기, RFC 9745/8594/8288 폐기 헤더 및 IETF `RateLimit-Policy`/`RateLimit` 응답 헤더
2. **2단계 Pull Request (`SQLite v3` · 멱등성 · 조건부 쓰기)**:
   - `SQLite 3` `v2 -> v3` 무파괴 스키마 마이그레이션(테넌트 격리 열 + `ApiIdempotencyAndLedger.tla` 3상태 테이블)
   - 상태 변경 `POST` `Idempotency-Key`(`400`/`409`/`422`/캐시 재생) 및 `ref-packs` `ETag`/`If-Match`(`412`)/`If-None-Match`(`304`) 적용
3. **3단계 Pull Request (커서 페이지네이션 · OpenAPI 3.1 · 최종 통합 검증)**:
   - 원장·감사 목록 엔드포인트 Google `AIP-158` 불투명 커서 페이지네이션 적용
   - OpenAPI 3.1 도메인 태그·`securitySchemes` 갱신, `contracts/openapi/basisbook-v1.openapi.json` 하위 호환성 검사 및 전체 단위·통합·Headless Chrome 종단간·정형 검증 통과
4. **최종 배포 보류 경계**:
   - Google Cloud Platform (`basisbook-coralstay`) 실제 클라우드 배포는 사용자가 최종 시점에 명시 지시할 때까지 실행하지 않고 `$0` 유휴 상태를 유지한다.
