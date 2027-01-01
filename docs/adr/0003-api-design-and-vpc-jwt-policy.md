---
title: ADR-0003. VPC 내부 mTLS·비대칭 JWT · TLA+ 검증 · RFC 9457/9745 · 멱등성 · 커서/ETag · OpenAPI 3.1 API 정책
description: '로컬 API 설계 도서 7종, RFC 9110/9457/9745/8594/8288/8725/8705, Google AIP, Stripe·AWS·MongoDB·settlebook 실무 사례 및 TLA+ TLC 2개 모델 선행 반증으로 확정한 basisbook API 정책 정본(D33~D38)'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# ADR-0003: VPC 내부 mTLS·비대칭 JWT · TLA+ 선행 검증 · RFC 9457/9745 · 멱등성 · 커서/ETag · OpenAPI 3.1 정책 (`D33~D38`)

<!-- [왜] 평문 X-Tenant-Id 위조 위험, 3갈래 오류 혼재, POST 동시 경합·Dirty-Read 422 위험, JWT 무상태 폐기·알고리즘 혼동·JWKS 회전 장애 위험, RFC 9745 위반, 커서·ETag 누락을 코드 구현 전에 TLA+ 모델 검증과 표준 교차 대조로 확정한다. -->
<!-- [동작] D33(VPC mTLS+RFC 8725 비대칭 JWT·3단계 JWKS 회전), D34(RBAC·SQLite v3 테넌트 격리), D35(RFC 9457 오류 통일), D36(IETF Idempotency 400/409/422·TLC 8단계 반례 교정·커서·ETag), D37(OpenAPI 3.1·RFC 9745/8594·IETF RateLimit·HTTP 428), D38(TLA+ 선행 검증 규약)의 Why·How·Verify·Limit과 전체 참고 근거를 기록한다. -->
<!-- [확인] formal/tla/ApiIdempotencyAndLedger.tla(1,097상태 0위반), formal/tla/VpcJwtKeyRotationAndRevocation.tla(28,580상태 0위반), scripts/verify_formal_specs.py --write-evidence, docs/specs/API_POLICY.md. -->
<!-- [한계] 본 ADR은 구현 전 API 정책·정형 모델 확정 정본이며, 실제 Python/SQLite/OpenAPI 코드 반영은 후속 구현 단계에서 수행한다. -->

> 상위 색인: [`docs/adr/README.md`](README.md) · 선행 정본: [`ADR-0002`](0002-master-decisions-and-v3-architecture.md) · 리빙 API 정책 명세: [`docs/specs/API_POLICY.md`](../specs/API_POLICY.md) · 정형명세 허브: [`formal/README.md`](../../formal/README.md)

- **상태**: 확정 (`Accepted`, `2027-01-02` 유저 재검증 확정 — 구현 착수 전 정책·정형명세 고정)
- **범위**: `basisbook` HTTP API (`src/basisbook/api/app.py`, `src/basisbook/api/security.py`, `src/basisbook/storage/sqlite_store.py`, `contracts/openapi/basisbook-v1.openapi.json`, `formal/tla/*.tla`)

---

## 1. 왜 필요한가 (Why · 문제, JWT 위험, 초안 재검증에서 적발된 6건)

1. **평문 `X-Tenant-Id` 위조 및 VPC 내부 횡이동 위험**: Virtual Private Cloud (가상 사설 클라우드, VPC) 내부라 하더라도 평문 `X-Tenant-Id`는 인접 서비스 1곳이 침해·오작동하면 타 테넌트 데이터에 접근 가능한 Confused Deputy 취약점을 만든다.
2. **JWT 단독 사용 시 실무 문제점 7가지 (RFC 8725 · CVE · 실무 사고 분석)**:
   - **(1) 즉시 폐기 불가**: 서명된 JWT는 `exp` 만료 전까지 탈취·권한 박탈 시 무효화가 불가능하다(중앙 Redis 차단 목록을 두면 무상태성이 사라지고 캐시 장애 시 Fail-Open 사고 위험이 생긴다).
   - **(2) Bearer 탈취·재전송**: VPC 내부 파드·로그·SSRF로 JWT가 유출되면 전송 계층 신원 검증 없이 다른 내부 서비스로 그대로 재전송된다.
   - **(3) 알고리즘 혼동·파서 취약점 (`CVE-2024-54150` 등)**: `alg: "none"`, RSA 공개키를 `HS256` 대칭 비밀키로 오인하는 키 혼동, `kid` 인젝션, `jku`/`x5u` SSRF, `typ` 미검증(리프레시 토큰 오용).
   - **(4) 권한 지연 반영·헤더 비대화**: 세밀한 권한을 클레임에 담으면 헤더가 비대해지고 권한 회수가 `exp`까지 지연된다.
   - **(5) JWKS 회전 연쇄 `401` 및 캐시 스탬피드(DoS)**: 겹침 창 없는 키 교체는 연쇄 `401`을, 미지 `kid` 즉시 재조회는 인증 서버 DoS를 유발한다.
   - **(6) 교차 서비스 Confused Deputy**: `aud`를 서비스별로 엄격 검증하지 않으면 타 서비스 토큰이 `basisbook`에 재사용된다.
   - **(7) 대안 토큰과의 트레이드오프**: PASETO v4(`v4.public`)는 알고리즘 협상을 제거하지만 클라우드/IdP 기본 호환이 좁고, 불투명 토큰(RFC 7662)은 매 요청 중앙 DB 병목이 발생한다.
3. **구현 전 재검증과 TLA+ 선행 실행으로 적발된 설계 결함 6건 + TLC 8단계 반례 1건**:
   - **결함 1 (RFC 9745 위반)**: 초기 초안의 `Deprecation: true` 불리언은 2025년 3월 발행된 RFC 9745에서 명시적 거부 대상이며 RFC 9651 Structured Field Date(`Deprecation: @<unix-timestamp>`)가 필수다.
   - **결함 2 (IETF `Idempotency-Key` 상태 코드 오류 + TLC 8단계 Dirty-Read 반례)**: 초기 초안은 상이 본문을 `409`로 묶고 동시 `IN_PROGRESS` 경합을 누락했다. 실제 [`ApiIdempotencyAndLedger.tla`](../../formal/tla/ApiIdempotencyAndLedger.tla) 초판 TLC 실행 결과, **8단계 반례**(`c1`이 `p2`로 `IN_PROGRESS` 선점 -> `c2`가 `p1`로 영구 오류 `422` 수신 -> `c1` 커밋 전 크래시·롤백 -> `c3`가 `p1`로 락 획득 성공)가 적발되어, 미확정 `IN_PROGRESS` 상태에서는 본문과 무관하게 일괄 `409 Conflict`를 반환하고 확정된 `COMPLETED` 키에 대해서만 상이 본문 `422 Unprocessable Content`를 반환하도록 프로토콜을 교정했다.
   - **결함 3 (페이지 밀림)**: `limit` 단독 목록 조회는 신규 계산 추가 시 중복·누락이 발생하므로 Google `AIP-158` / Stripe 커서(`cursor`/`next_cursor`, `has_more`) + RFC 8288 `Link: rel="next"`가 필요하다.
   - **결함 4 (Lost Update 무방비)**: `PATCH /api/v1/ref-packs/{pack_id}` 동시 수정 시 갱신 분실을 막기 위해 RFC 9110 / Google `AIP-154` `ETag` + `If-Match`(`412 Precondition Failed`) 및 `If-None-Match`(`304 Not Modified`)가 필요하다.
   - **결함 5 (JWT 수명·`typ`·스탬피드·mTLS 공백)**: `TTL 15분 -> 5분(300초)` 축소, `typ: "at+jwt"` 강제, JWKS 60초 쿨다운, VPC 전송 계층 mTLS 병행 원칙이 필수다.
   - **결함 6 (비표준 속도 제한 헤더)**: `X-RateLimit-Remaining` 단독 송출 대신 IETF `draft-ietf-httpapi-ratelimit-headers` (`RateLimit-Policy`, `RateLimit`) 표준 헤더 도입이 필요하다.

---

## 2. 어떻게 동작하는가 (How · 확정 결정 D33~D38)

### D33. VPC 전송 계층 mTLS + RFC 8725 강화 비대칭 JWT (`EdDSA`/`RS256`) + 3단계 JWKS 회전

- **이중 방어 경계**: VPC 내부 워크로드 신원·암호화는 전송 계층 **Mutual TLS (상호 전송 계층 보안, mTLS · SPIFFE/SPIRE)**에 두고, 애플리케이션 계층 테넌트·역할 인가는 **RFC 8725 강화 비대칭 JWT**로 수행한다(향후 고보안 확장 시 **RFC 8705** 인증서 바인딩 `cnf.x5t#S256` 추가).
- **단일 고정 알고리즘 및 헤더 위생**: `BASISBOOK_JWT_ALGORITHM`을 `EdDSA`(Ed25519 기본) 또는 `RS256` 1종으로 고정한다. `alg: "none"`, 대칭 `HS*`, `typ != "at+jwt"`, 헤더 `jku`/`x5u`/`jwk` 주입, 비정규 `kid` 문자는 모두 HTTP `401`로 거부한다.
- **짧은 수명 & 3단계 겹침 키 회전**: `exp - iat <= 300초(5분)`, 시계 오차 `<= 30초`로 폐기 공백을 최소화한다. 발급기는 `UNPUBLISHED -> STAGING(JWKS 공개) -> 게이트웨이 캐시 동기화 -> ACTIVE(서명 전환, 구 키 SUNSET) -> 구 키 토큰 전량 만료 후 REVOKED` 3단계 겹침 회전을 따르며, `basisbook`은 미지 `kid` 재조회 시 최소 `60초` 쿨다운으로 인증 서버 DoS(스탬피드)를 차단한다.
- **신뢰 출처 & 무-PII 규약**: `tenant_id`와 `roles`는 검증된 JWT 클레임(`tid`, `roles`/`scope`)에서만 읽고 평문 `X-Tenant-Id` 헤더는 항상 무시한다. `email`, `name`, `phone_number`, 주민번호 등 개인식별정보 클레임이나 패턴이 포함되면 HTTP `401`(`jwt_pii_claim_prohibited`)로 차단한다.
- **로컬 실행 및 VPC 비용 경계**: 로컬 `127.0.0.1` 단독 실행(`BASISBOOK_AUTH_MODE=local_dev`)은 기존 무인증(`tenant_id="local-default"`, `roles=("admin",)`)을 유지하며, Cloud Run 배치 시 [`check_cost_guardrails.py`](../../infra/terraform/check_cost_guardrails.py)의 월 `$10` 상한을 지키기 위해 `google_vpc_access_connector` 대신 사내 VPC 또는 Direct VPC Egress + 내부 Ingress를 사용한다.

### D34. 5대 역할 기반 접근 제어(RBAC) 및 SQLite v3 테넌트 격리

- `shop`, `ops`, `partner`, `audit`, `admin` 5대 역할을 경로군과 1:1 매핑해 권한 부족 시 HTTP `403`(`insufficient_role`)으로 차단한다.
- [`sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py)의 `calculation_runs`, `audit_evidence_entries`, `reference_packs`에 `tenant_id`(기존 행 기본값 `"local-default"`)를 무손실 추가(`v2 -> v3`)해 교차 테넌트 조회·비교·수정을 HTTP `404`로 격리한다.

### D35. RFC 9457 Problem Details 오류 통일 + 성공 응답 하위 호환

- 모든 4xx/5xx 응답은 `Content-Type: application/problem+json`과 RFC 9457 필수·확장 필드(`type`, `title`, `status`, `detail`, `instance`, `code`, `request_id`)로 통일하며 원시 입력값·개인정보·스택 트레이스를 절대 반사하지 않는다.
- 성공 응답은 기존 평탄 JSON 구조 + `compliance`(`ComplianceGuardedArtifact`) 계약을 유지한다.

### D36. IETF `Idempotency-Key` 3상태 머신, 커서 페이지네이션(`AIP-158`), `ETag`/`If-Match`(`AIP-154`)

- **`Idempotency-Key` 원자 상태 머신**: `SQLite BEGIN IMMEDIATE` + `UNIQUE(tenant_id, route_path, idempotency_key)`로 `ABSENT -> IN_PROGRESS -> COMPLETED`(크래시 시 롤백하여 `ABSENT` 복귀) 3상태를 강제한다.
  - 키 누락(필수 지정 시)·형식 오류: **`400 Bad Request`**
  - `IN_PROGRESS` 동시 도착(본문 무관, TLC 반례 교정 반영): **`409 Conflict`** + `Retry-After`
  - `COMPLETED` 동일 키 + 상이 본문 SHA-256: **`422 Unprocessable Content`**
  - `COMPLETED` 동일 키 + 동일 본문 SHA-256: **`200 OK`** + `X-Idempotency-Replayed: true` (원장 중복 적재 `0`건)
- **리소스 수명주기 및 낙관적 동시성**: `GET /api/v1/history/calculations/{run_id}`, `GET /api/v1/ref-packs/{pack_id}`(`ETag: "<pack_sha256_hex>"`, `If-None-Match -> 304 Not Modified`), `PATCH /api/v1/ref-packs/{pack_id}`(소프트 비활성화/재활성화, 선택적 `If-Match` 불일치 시 **`412 Precondition Failed`**). 감사 원장은 추가 전용(append-only) 및 삭제 불가 유지.
- **커서 기반 페이지네이션**: 목록 조회는 불투명 `cursor` / `next_cursor`, `has_more`, `limit`(기본 `20`, 최대 `100`) 및 RFC 8288 `Link: <...>; rel="next"` 헤더를 제공한다.

### D37. `/api/v1` 버전, OpenAPI 3.1 정본, RFC 9745/8594 폐기, IETF `RateLimit`, HTTP 428

- **OpenAPI 3.1 완결성**: 전 오퍼레이션 도메인 태그(`untagged` `0`건), `components.securitySchemes.BearerJwt`, `components.schemas.ProblemDetails`, 주요 오류 응답 코드를 계약에 선언하고 [`check_openapi_compat.py`](../../scripts/check_openapi_compat.py)로 하위 호환성을 강제한다.
- **폐기 수명주기 (RFC 9745 + RFC 8594 + RFC 8288)**: 제거 최소 `90일` 전부터 `Deprecation: @<unix-timestamp>`(RFC 9651 Structured Field Date), `Sunset: <HTTP-date>`, `Link: <...>; rel="deprecation"`, `Link: <후속경로>; rel="successor-version"`을 송출한다.
- **표준 속도 제한 헤더 (IETF `draft-ietf-httpapi-ratelimit-headers`)**: `RateLimit-Policy`와 `RateLimit` 표준 헤더를 송출하고 기존 `X-RateLimit-Remaining`은 하위 호환으로 병행한다.
- **사전 고지(HTTP 428)**: `BASISBOOK_ENVIRONMENT=prod|vpc` 또는 `BASISBOOK_REQUIRE_NOTICE_ACK=true`에서 모든 계산 `POST` 경로에 `X-Basisbook-Notice-Ack: true` + 최신 `X-Basisbook-Notice-Version`을 강제한다.

### D38. API 프로토콜 TLA+ 선행 검증 규약 (AWS · MongoDB · Cosmos DB 패턴)

- 동시성 락, 키 회전, 상태 전이가 결합된 신규 API 정책은 구현 전에 `formal/tla/*.tla`로 상태 머신 불변식을 작성해 TLC 모델 체커(위반 `0`건, 데드락 `0`건)로 선행 반증하고, 실측 상태 수와 발견된 반례를 ADR에 기록한다.

---

## 3. 무엇으로 확인하는가 (Verify · 실측된 정형 검증 결과 및 후속 구현 검증 기준)

| 검증 대상 | 도구 · 명세 경로 | 실측 결과 |
| :--- | :--- | :--- |
| **API 멱등성 3상태 · 크래시 롤백 · 원장 1회성** | [`formal/tla/ApiIdempotencyAndLedger.tla`](../../formal/tla/ApiIdempotencyAndLedger.tla) · [`.cfg`](../../formal/tla/ApiIdempotencyAndLedger.cfg) | 초판 8단계 Dirty-Read `422` 반례 적발·교정 후 **`3,223` 생성 / `1,097` 고유 상태 · 위반 `0` · 데드락 `0`** (`PASS`) |
| **VPC JWT RFC 8725 · JWKS 3단계 회전 · mTLS** | [`formal/tla/VpcJwtKeyRotationAndRevocation.tla`](../../formal/tla/VpcJwtKeyRotationAndRevocation.tla) · [`.cfg`](../../formal/tla/VpcJwtKeyRotationAndRevocation.cfg) | 9종 적대적 공격 수락 `0`건, 회전 중 정상 토큰 `401` 오거부 `0`건, **`654,830` 생성 / `28,580` 고유 상태 · 위반 `0` · 데드락 `0`** (`PASS`) |
| **통합 정형 검증 증거 봉인** | [`scripts/verify_formal_specs.py`](../../scripts/verify_formal_specs.py) -> [`docs/reports/raw/formal-verification.json`](../reports/raw/formal-verification.json) | Alloy 6 (`9/9` + `1/1`), TLA+ TLC 3개 모델 합산 **`31,277` 고유 상태**, Z3 SMT `6/6 UNSAT` (`PASS`) |
| **후속 코드 구현 시 합격 게이트** | `make update-openapi-contract --check`, `make check-openapi-compat`, `make test-integration-api`, `make test-e2e-browser`, `pip-audit` | 전 오류 `application/problem+json`, `EdDSA`/`RS256`·`403`·`404`·`409`·`412`·`422`·`428`·`304` 통합 반증 및 `pyright` `0`오류 |

---

## 4. 어디까지이고 대가·한계는 무엇인가 (Limit & Trade-off)

- **적용 경계**: 본 ADR은 HTTP API 정책 정본과 TLA+ 선행 검증까지를 확정하며, 외부 Identity Provider 운영, 서비스 메시(mTLS) 인증서 발급·회전 인프라(SPIRE/Istio), 분산 속도 제한(Cloud Armor)은 인프라 계층으로 분리한다.
- **대가**: (1) 후속 구현 시 `pyjwt`와 `cryptography` 런타임 패키지 2종이 추가되어 `pip-audit`·Trivy·기술 스택 정본 관리 대상이 늘어난다. (2) `TTL <= 5분`과 무상태 검증은 최대 5분의 권한 회수 지연 창을 남긴다(0ms 즉시 회수가 필요한 고위험 B2B 운영 단계로 전환 시 `settlebook` `ADR-0010`의 경량 `sid`/`pwd_ver` 대조 패턴으로 확장한다). (3) `SQLite` 기반 `idempotency_keys`는 단일 인스턴스 범위에서만 원자적이므로 다중 인스턴스(Tier 1) 전환 시 PostgreSQL/Valkey로 교체한다.
- **TLA+ 한계**: 유한 모델(클라이언트 3개, 키 2개, 시계 2틱)의 설계 수준 결함을 반증하며, 실제 `SQLite` WAL 잠금 경합과 암호 라이브러리 구현 취약점은 후속 통합·동시성 테스트와 공급망 감사로 보완한다.

---

## 5. 참고 문헌 · 로컬 도서 · RFC 표준 · 산업 사례 근거

### 5-1. 로컬 보유 도서 (`~/githubs/freeride/` 기준 상대 경로)

| 도서명 (원제 · 저자) | 로컬 참조 경로 | 반영된 설계 원칙 |
| :--- | :--- | :--- |
| **모던 API 아키텍처 설계 전략** (*Mastering API Architecture*, James Gough · Daniel Bryant · Matthew Auburn) | `~/githubs/freeride/software-architecture/contents/모던-API-아키텍처-설계-전략` | API 게이트웨이 vs 서비스 메시 역할 분리, 제로 트러스트 위협 모델링, 버전 진화, 우아한 지원 중단(Graceful Deprecation) |
| **RESTful Web API** (*RESTful Web APIs*, Leonard Richardson · Mike Amundsen · Sam Ruby) | `~/githubs/freeride/software-architecture/contents/restful-api` | 리소스·표현·HTTP 메서드 의미론, 컬렉션 패턴, `Link` 하이퍼미디어, 조건부 요청(`ETag`/`304`), Lost Update 방지 |
| **서비스 디자인 패턴** (*Service Design Patterns*, Robert Daigneau) | `~/githubs/freeride/coding-style-refactoring-principles/contents/서비스-디자인-패턴` | 멱등 재시도(Idempotent Retry), 요청-응답(Request-Reply), 구조화 오류 보고, 부분 갱신 패턴 |
| **HTTP 완벽 가이드** (*HTTP: The Definitive Guide*, David Gourley · Brian Totty) | `~/githubs/freeride/networking/contents/HTTP-완벽-가이드` | HTTP 상태 코드 의미론, `ETag`/`If-Match`/`If-None-Match`, `Cache-Control: no-store, private` |
| **데이터 중심 애플리케이션 설계** (*Designing Data-Intensive Applications*, Martin Kleppmann) | `~/githubs/freeride/software-architecture/contents/데이터-중심-어플리케이션-설계` | 추가 전용 불변 원장, 원자적 트랜잭션 선점, 멱등성 키 상태 전이와 크래시 복구 |
| **소프트웨어 아키텍처 The Hard Parts** · **Design Patterns for Cloud Native Applications** | `~/githubs/freeride/software-architecture/contents/소프트웨어-아키텍처-The-Hard-Parts` | 계약 결합도(Connascence) 통제, 분산 트레이드오프 분석 |
| **Building Secure and Reliable Systems** (Heather Adkins 외, Google) | `~/githubs/freeride/cloud-devops/contents/Building-Secuire-And-Reliable-System` | 제로 트러스트, 최소 권한, 테넌트 격리, Fail-Closed 기본값 |

### 5-2. RFC · IETF 표준 · Google AIP · 학술 논문

| 규격 · 문서 | 공식 제목 · 출처 | 본 ADR 적용 항목 |
| :--- | :--- | :--- |
| **RFC 9110** | HTTP Semantics (`IETF`) | 안전·멱등 메서드 분류, `ETag`/`If-Match`/`412`/`304`, 표준 상태 코드 |
| **RFC 9111** | HTTP Caching (`IETF`) | 민감 계산·원장 응답 `Cache-Control: no-store, private` |
| **RFC 9457** | Problem Details for HTTP APIs (`IETF`, RFC 7807 대체) | 전 오류 `application/problem+json` 스키마 통일 (`D35`) |
| **RFC 9745** | The `Deprecation` HTTP Response Header Field (`IETF`, 2025-03) | `Deprecation: @<unix-timestamp>` Structured Field Date 강제 (`D37`) |
| **RFC 9651** | Structured Field Values for HTTP (`IETF`) | RFC 9745 `@timestamp` 및 IETF `RateLimit` 헤더 구문 기반 |
| **RFC 8594** | The `Sunset` HTTP Header Field (`IETF`) | API 제거 기한 예고 헤더 (`D37`) |
| **RFC 8288** | Web Linking (`IETF`) | `Link: rel="next"`, `rel="deprecation"`, `rel="successor-version"` |
| **RFC 7519 · RFC 6750 · RFC 8725** | JWT · OAuth 2.0 Bearer · JWT Best Current Practices (`IETF`) | 단일 고정 비대칭 `alg`, `typ="at+jwt"`, `iss`/`aud`/`exp`/`nbf`, `jku`/`x5u` 금지 (`D33`) |
| **RFC 8705 · RFC 9449** | OAuth 2.0 Mutual-TLS Client Auth (`cnf.x5t#S256`) · DPoP (`IETF`) | Bearer 탈취·재전송 방어 경계 및 향후 송신자 제약 확장 기준 (`D33`) |
| **`draft-ietf-httpapi-idempotency-key-header`** | The `Idempotency-Key` HTTP Request Header Field (`IETF HTTPAPI WG`) | `400`(누락/형식) · `409`(진행 중) · `422`(상이 본문) · `200`(재재생) (`D36`) |
| **`draft-ietf-httpapi-ratelimit-headers`** | RateLimit Header Fields for HTTP (`IETF HTTPAPI WG`) | `RateLimit-Policy` · `RateLimit` 표준 헤더 (`D37`) |
| **Google `AIP-132/154/155/158/193`** · JJ Geewax *API Design Patterns* | Google API Improvement Proposals & Manning | 커서 페이지네이션(`AIP-158`), ETag(`AIP-154`), 요청 식별(`AIP-155`), 구조화 오류(`AIP-193`) |
| **Roy T. Fielding (2000)** | *Architectural Styles and the Design of Network-based Software Architectures* (Ch. 5–6) | 무상태성, 자원 지향 균일 인터페이스, 계층화 시스템 제약 |

### 5-3. 산업 실무 및 TLA+ 정형 검증 사례

1. **Amazon Web Services (AWS)** — Chris Newcombe 외, *"How Amazon Web Services Uses Formal Methods"* (*Communications of the ACM*, 2015): DynamoDB 복제 프로토콜의 35단계 동시성 버그를 TLA+ TLC로 사전 적발; S3·EBS·Idempotency 상태 머신 검증에 상시 적용.
2. **MongoDB** — TLA+ 기반 다중 문서 트랜잭션·재시도 가능 쓰기(Retryable Writes) 명세 및 구현 적합성 검증(Conformance Checking).
3. **Microsoft Azure Cosmos DB** — 5단계 일관성 모델 및 클라이언트 API 계약 공개 TLA+ 명세(`azure-cosmos-tla`).
4. **Stripe / Adyen 실무 패턴** — `Idempotency-Key`의 조회-후-삽입(Check-Then-Act) 경합 사고 교훈에 따른 원자적 락 선점(`IN_PROGRESS`)·24시간 캐시·커서 기반 탐색.
5. **`settlebook` 운영 참조 아키텍처** — `ADR-0003`(RFC 9110~9114·9457·8288·`ETag`/`304`·`Link: rel="next"`) 및 `ADR-0010`(미만료 RS256 JWT 회수 공백과 경량 `sid`/`pwd_ver` 대조 트레이드오프).
