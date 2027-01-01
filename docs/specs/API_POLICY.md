---
title: basisbook API 설계 · mTLS/JWT · RFC 9457/9745 · 멱등성 · 커서/ETag · 계약 거버넌스 정책
description: 'ADR-0003(D33~D38)과 TLA+ TLC 선행 검증(31,277 고유 상태)에 따라 VPC mTLS+RFC 8725 비대칭 JWT, 5역할 RBAC, RFC 9457 오류, IETF Idempotency 400/409/422, AIP-158 커서, AIP-154 ETag, RFC 9745 폐기, IETF RateLimit 헤더를 정의하는 리빙 API 정책 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# basisbook API 설계 · 보안 · 계약 정책 (`API_POLICY.md`)

<!-- [왜] API 구현·테스트·OpenAPI 3.1 계약·로컬 웹 워크스페이스가 RFC 표준, API 디자인 패턴, TLA+ 정형 검증 불변식에 부합하는 단일 정책 정본을 따르도록 고정한다. -->
<!-- [동작] 인증 모드와 VPC mTLS+RFC 8725 비대칭 JWT 규약, 5역할 RBAC 매트릭스, RFC 9457 오류 코드표, IETF Idempotency 3상태 머신(400/409/422), AIP-158 커서 페이지네이션, AIP-154 ETag/If-Match(412/304), RFC 9745/8594 폐기, IETF RateLimit, HTTP 428, 출처 근거를 명세한다. -->
<!-- [확인] formal/tla/ApiIdempotencyAndLedger.tla(1,097상태), formal/tla/VpcJwtKeyRotationAndRevocation.tla(28,580상태), scripts/verify_formal_specs.py, scripts/check_openapi_compat.py. -->
<!-- [한계] 본 문서는 구현 전 확정된 /api/v1 HTTP 계층 정책 정본이며, 외부 Identity Provider 운영과 서비스 메시 mTLS 인증서 발급 인프라는 배포 인프라 계층의 책임으로 분리한다. -->

> 상위 색인: [`docs/specs/README.md`](README.md) · 결정 근거·참고 문헌: [`ADR-0003`](../adr/0003-api-design-and-vpc-jwt-policy.md) · TLA+ 정형명세: [`formal/README.md`](../../formal/README.md) · OpenAPI 3.1 정본: [`contracts/openapi/basisbook-v1.openapi.json`](../../contracts/openapi/basisbook-v1.openapi.json) · 과부하 방어 전략: [`OVERLOAD_AND_RESILIENCE_STRATEGY.md`](OVERLOAD_AND_RESILIENCE_STRATEGY.md)

---

## 1. 인증 모드 · VPC mTLS 이중 경계 · RFC 8725 비대칭 JWT 규약

### 1-1. 인증 모드 전환 (`BASISBOOK_AUTH_MODE`)

| 모드 | 기본 활성 조건 | 동작 및 테넌트 컨텍스트 | 실패·미설정 시 판정 |
| :--- | :--- | :--- | :--- |
| `local_dev` | `BASISBOOK_ENVIRONMENT=dev`이며 JWT 키·고정 토큰 미설정 시 기본값 | 로컬 `127.0.0.1` 무인증 허용 (`tenant_id="local-default"`, `roles=("admin",)`) | 해당 없음 (로컬 개발 전용) |
| `static_token` | `BASISBOOK_API_TOKEN` 설정 또는 `BASISBOOK_AUTH_MODE=static_token` | 상수 시간 `Bearer` / `X-API-Key` 비교 (`tenant_id="local-default"`, `roles=("admin",)`) | 미설정 `503`, 불일치 `401` |
| `jwt` (VPC 표준) | `BASISBOOK_AUTH_MODE=jwt` 또는 `BASISBOOK_ENVIRONMENT=prod\|vpc` 또는 공개키/JWKS 설정 시 | VPC 전송 계층 **mTLS** 전제 + `Authorization: Bearer <jwt>` 비대칭 서명 검증 (`EdDSA` 또는 `RS256` 단일 고정) | 키 미설정 `503`, 무효/만료/PII `401`, 역할 부족 `403` |

### 1-2. RFC 8725 강화 JWT 검증 및 3단계 JWKS 키 회전 규칙

1. **신뢰 출처 단일화**: `tenant_id`와 `roles`는 검증된 JWT 클레임(`tid`, `roles`/`scope`)에서만 읽는다. 클라이언트 평문 `X-Tenant-Id` 헤더는 모든 모드에서 무시한다.
2. **전송 계층 mTLS 병행**: VPC 내부 서비스 간 통신은 mTLS(SPIFFE/SPIRE 또는 서비스 메시)로 워크로드 신원을 보장해 탈취된 Bearer JWT의 내부 횡이동을 차단한다(고보안 확장 시 RFC 8705 `cnf.x5t#S256` 인증서 바인딩 적용).
3. **단일 알고리즘 고정 및 헤더 위생 (RFC 8725)**:
   - `BASISBOOK_JWT_ALGORITHM`은 `EdDSA`(Ed25519 기본) 또는 `RS256` 중 **1종만 코드 레벨 고정**한다. `alg: "none"` 및 대칭 `HS256`/`HS384`/`HS512`는 항상 거부한다.
   - 헤더 `typ`은 반드시 `"at+jwt"`여야 하며 리프레시·ID 토큰 오용을 거부한다.
   - 헤더 `jku`, `x5u`, `jwk` 외부 키 주입 필드는 무시·거부하고 `kid`는 `^[A-Za-z0-9._-]{1,64}$` 정규식만 허용한다.
4. **짧은 수명 및 필수 클레임**: `iss`(`BASISBOOK_JWT_ISSUER` 일치), `aud` (`"basisbook-api"` 엄격 일치), `exp`(`exp - iat <= 300초(5분)`, 시계 오차 `<= 30초`), `nbf`, `iat`, `sub`(불투명 비식별 ID), `tid`(테넌트 ID), `roles`가 필수다.
5. **무-개인식별정보(Zero-PII) 토큰 가드**: 페이로드에 `email`, `name`, `given_name`, `family_name`, `phone_number`, `address`, `birthdate`, `rrn` 키가 있거나 `sub`/`tid`에 개인정보 패턴이 탐지되면 즉시 HTTP `401`(`jwt_pii_claim_prohibited`)로 차단한다.
6. **3단계 겹침 JWKS 키 회전 및 60초 스탬피드 쿨다운**:
   - 정형 검증 모델 [`VpcJwtKeyRotationAndRevocation.tla`](../../formal/tla/VpcJwtKeyRotationAndRevocation.tla) (`28,580` 고유 상태 · 위반 `0`건)에 따라 발급기는 반드시 `UNPUBLISHED -> STAGING(JWKS 공개) -> 캐시 동기화 완료 -> ACTIVE(서명 전환, 구 키 SUNSET) -> 구 키 토큰 전량 만료 후 REVOKED` 순서를 준수한다.
   - 미지 `kid` 수신 시 JWKS 원격 재조회는 최소 `60초` 쿨다운으로 제한해 인증 서버 캐시 스탬피드(DoS)를 차단한다.
7. **전송·로그·CORS 경계**: URL 쿼리 스트링 토큰 금지, 로그 `Authorization` 원문 기록 금지, VPC 내부 통신 원칙에 따라 `Access-Control-Allow-Origin` 헤더 기본 미송출.

---

## 2. 역할 기반 접근 제어 (Role-Based Access Control) 매트릭스

| 경로 범위 | 허용 역할 (`roles`) | 비고 |
| :--- | :--- | :--- |
| `GET /`, `/health`, `/ready`, `/docs`, `/openapi.json`, `/api/v1/capabilities`, `/api/v1/compliance/notice`, `/hub`, `/shop`, `/ops`, `/partner`, `/audit`, `/static/*` | 공개 (무인증) | 헬스 프로브·면책 고지·정적 셸 |
| `/api/v1/commerce/*` | `shop`, `ops`, `partner`, `admin` | 소비자 상품·연계 장소 번들 계산 |
| `/api/v1/partners/*` | `partner`, `ops`, `admin` | 제휴 공급사·패키지 비교 |
| `GET /api/v1/audit/*` | `audit`, `ops`, `admin` | 테넌트 격리 비식별 감사 해시 원장 조회 |
| `GET /api/v1/ref-packs`, `GET /api/v1/ref-packs/{pack_id}` | `shop`, `ops`, `partner`, `audit`, `admin` | 활성 공표 기준 팩·테넌트 기준 팩 조회 (`ETag`/`304`) |
| `POST /api/v1/ref-packs`, `PATCH /api/v1/ref-packs/{pack_id}` | `ops`, `admin` | 기준 팩 등록·갱신·소프트 비활성화 (`If-Match`/`412`) |
| `GET /api/v1/history/calculations`, `GET /api/v1/history/calculations/{run_id}` | `ops`, `audit`, `admin` | 테넌트 격리 계산 이력 목록(커서)·단건 조회 |
| `POST /api/v1/history/compare` 및 그 외 모든 계산·분석 `POST /api/v1/*` | `ops`, `admin` | 가견적·호텔·인사·시설·인허가·재무·세무·실사 계산 |

---

## 3. 성공 응답 및 RFC 9457 Problem Details 오류 계약

### 3-1. 성공 응답 · HTTP 시맨틱 (`RFC 9110`) · 직렬화 규약

- **평탄 구조 + `compliance` 유지**: 모든 계산 `POST` 응답은 기존 평탄 JSON 필드와 최상위 `compliance`(`ComplianceGuardedArtifact`) 객체를 유지한다.
- **프로토콜 메서드 분류 (`RFC 9110 §9.2`)**: 모든 `POST`는 프로토콜 계층에서 비안전·비멱등으로 취급해 `HTTP/3 0-RTT` 및 중개자 자동 재시도 대상에서 제외하며, 중복 억제는 애플리케이션 계층 `Idempotency-Key`로 보장한다.
- **수치·날짜 직렬화**: 모든 금액·비율·단가는 `Decimal` 문자열(`"1800000000"`)로 직렬화하며 통화 단위(`_krw`, `currency_code`)를 필드에 명시한다. 날짜는 ISO-8601 `YYYY-MM-DD`, 타임스탬프는 UTC `YYYY-MM-DDTHH:MM:SSZ`로 고정한다.
- **민감 응답 캐시 금지 (`RFC 9111`)**: 계산 결과·감사 원장·이력 응답에는 `Cache-Control: no-store, private`를 부여한다.

### 3-2. RFC 9457 Problem Details (`application/problem+json`) 오류 규격

모든 4xx/5xx 응답은 `Content-Type: application/problem+json`과 공통 필드를 반환한다(원시 입력값·개인정보·스택 트레이스 비반사 강제).

```json
{
  "type": "https://coralstay.github.io/basisbook/problems/<error_code>",
  "title": "Human-readable problem summary",
  "status": 422,
  "detail": "Safe non-echoing diagnostic message",
  "instance": "/api/v1/valuation/simulate",
  "code": "<error_code>",
  "request_id": "9f2a1b4c8d7e6f01"
}
```

| HTTP 상태 | 대표 `code` | 발생 조건 및 필수 헤더·확장 필드 |
| :---: | :--- | :--- |
| `400` | `invalid_idempotency_key`, `missing_required_header`, `malformed_cursor` | `Idempotency-Key` 형식 오류·필수 헤더 누락·손상된 `cursor` |
| `401` | `unauthorized`, `jwt_expired`, `jwt_invalid_signature`, `jwt_invalid_claims`, `jwt_algorithm_rejected`, `jwt_pii_claim_prohibited` | 인증 누락·만료·변조·`alg`/`typ` 불일치·PII 클레임 (`WWW-Authenticate: Bearer`) |
| `403` | `insufficient_role` | 유효 JWT이나 해당 경로 필요 역할 부족 (`required_roles`) |
| `404` | `resource_not_found` | 미존재 또는 타 테넌트 소유의 `run_id` / `pack_id` |
| `409` | `idempotency_in_progress` | 동일 `(tenant_id, route_path, Idempotency-Key)` 선행 요청이 아직 `IN_PROGRESS` 처리 중 (`Retry-After`) |
| `412` | `etag_precondition_failed` | `PATCH`/`POST /api/v1/ref-packs*`의 `If-Match` 헤더가 현재 `ETag`와 불일치 (Lost Update 차단) |
| `413` | `payload_too_large` | 요청 본문 `2 MiB` 초과 (`max_bytes`) |
| `415` | `unsupported_document_format` | 허용 7종 외 PDF/XML/HTML 등 비허용 형식 업로드 |
| `422` | `idempotency_key_payload_mismatch`, `prohibited_personal_or_credit_data`, `high_impact_ai_prohibited`, `forbidden_statutory_title`, `request_validation_failed`, `domain_validation_error` | 확정(`COMPLETED`) 멱등 키 상이 본문 재사용, 입구 개인정보·고영향 AI·금지 법정명칭·스키마 검증 실패(비반사) |
| `428` | `notice_acknowledgment_required` | `prod`/`vpc` 또는 강제 모드에서 사전 고지 헤더 미충족 (`required_notice_version`, `notice_endpoint`) |
| `429` | `rate_limit_exceeded` | 3등급 토큰 버킷 초과 (`Retry-After`, `RateLimit-Policy`, `RateLimit`, `tier`) |
| `500` | `internal_server_error` | 예기치 않은 서버 오류(내부 예외·파일 경로 미노출) |
| `503` | `auth_not_configured` | `jwt` 또는 `static_token` 강제 모드에서 키·토큰 미설정(Fail-Closed) |

---

## 4. 멱등성(`Idempotency-Key`), 커서 페이지네이션(`AIP-158`), 낙관적 동시성(`ETag`)

### 4-1. IETF `Idempotency-Key` 3상태 머신 (TLA+ TLC `1,097` 고유 상태 검증 완료)

정형 모델 [`ApiIdempotencyAndLedger.tla`](../../formal/tla/ApiIdempotencyAndLedger.tla)로 검증된 원자 전이를 따른다.

1. **형식 및 적용 범위**: 모든 `POST /api/v1/*` 계산·기준 팩 등록 경로에서 선택적으로 지원한다. 키 정규식은 `^[A-Za-z0-9._:-]{1,128}$`이며 위반 시 HTTP `400`(`invalid_idempotency_key`)을 반환한다.
2. **원자적 선점 (`ABSENT -> IN_PROGRESS`)**: `SQLite BEGIN IMMEDIATE` + `UNIQUE(tenant_id, route_path, idempotency_key)` 제약으로 최초 요청만 `IN_PROGRESS` 행을 생성한다.
3. **진행 중 동시 충돌 (`IN_PROGRESS -> 409 Conflict`)**: 선행 요청이 커밋 전(`IN_PROGRESS`)인 동안 동일 키로 도착한 동시 요청은 본문 일치 여부와 무관하게 **일괄 HTTP `409 Conflict` + `Retry-After`**를 반환한다(TLC 8단계 반례로 적발된 미확정 Dirty-Read `422` 모순 방지).
4. **크래시·실패 롤백 (`IN_PROGRESS -> ABSENT`)**: 커밋 전 예외나 크래시가 발생하면 트랜잭션을 롤백하고 `IN_PROGRESS` 행을 제거해 클라이언트가 동일 키로 안전하게 재시도할 수 있게 한다.
5. **확정 완료 후 재시도 (`COMPLETED`)**:
   - 동일 요청 본문 SHA-256 -> 저장된 2xx 응답을 그대로 반환 + `X-Idempotency-Replayed: true` (중복 `calculation_runs`·중복 감사 해시 생성 `0`건).
   - 상이한 요청 본문 SHA-256 -> **HTTP `422 Unprocessable Content`** (`idempotency_key_payload_mismatch`).
   - 보관 기한: `24시간`.

### 4-2. 리소스 수명주기, 커서 페이지네이션(`AIP-158`), `ETag`/`If-Match`(`AIP-154`)

1. **커서 기반 페이지네이션 (`GET /api/v1/history/calculations`, `GET /api/v1/audit/evidence-hashes`)**:
   - 쿼리 파라미터: `limit`(기본 `20`, 허용 `1..100`), `cursor`(불투명 Base64URL 커서 토큰; 손상 시 HTTP `400`).
   - 응답 필드: `next_cursor`(`string | null`), `has_more`(`boolean`) + 다음 페이지 존재 시 **RFC 8288** `Link: </api/v1/...?...&cursor=...>; rel="next"` 헤더 부착.
2. **조건부 요청 및 낙관적 동시성 (`ref-packs`, RFC 9110 · `AIP-154`)**:
   - `GET /api/v1/ref-packs/{pack_id}`: 강한 `ETag: "<pack_sha256_hex>"`와 `Cache-Control: private, no-cache`를 반환하며, `If-None-Match` 일치 시 **`304 Not Modified`**를 반환한다.
   - `PATCH /api/v1/ref-packs/{pack_id}` (소프트 비활성화/재활성화 `is_active`, `reason`) 및 `POST /api/v1/ref-packs` 갱신: 선택적 `If-Match` 헤더가 현재 `ETag`와 불일치하면 **`412 Precondition Failed`**로 Lost Update를 차단한다.
3. **추가 전용 감사 원장 경계**: `audit_evidence_entries`는 `GET /api/v1/audit/evidence-hashes` 읽기 전용으로만 노출하며 삭제·수정 API를 영구 금지한다.

---

## 5. 버전 관리, OpenAPI 3.1 정본, RFC 9745/8594 폐기, IETF `RateLimit`, HTTP 428

1. **경로 버전 및 하위 호환 게이트**: `/api/v1/*`를 고정하고 [`scripts/update_openapi_contract.py`](../../scripts/update_openapi_contract.py)와 [`scripts/check_openapi_compat.py`](../../scripts/check_openapi_compat.py)로 스냅샷 드리프트 및 파괴적 계약 변경을 차단한다.
2. **OpenAPI 3.1 완결성**: 전 오퍼레이션 도메인 태그(`untagged` `0`건), `components.securitySchemes.BearerJwt`(`http`, `bearer`, `JWT`), `components.schemas.ProblemDetails`, 주요 오류 상태 코드(`400`/`401`/`403`/`404`/`409`/`412`/`413`/`422`/`428`/`429`/`503`)를 선언한다.
3. **RFC 9745 · RFC 8594 · RFC 8288 폐기 수명주기**:
   - 폐기 예정 엔드포인트는 제거 최소 `90일` 전부터 **RFC 9745** Structured Field Date 형식의 `Deprecation: @<unix-timestamp>`(예: `Deprecation: @1798761600`, 불리언 `true` 금지), **RFC 8594** `Sunset: <HTTP-date>`, **RFC 8288** `Link: <문서URL>; rel="deprecation"` 및 `Link: <후속경로>; rel="successor-version"` 헤더를 함께 송출한다.
4. **표준 속도 제한 헤더 (IETF `draft-ietf-httpapi-ratelimit-headers`)**:
   - 모든 응답에 `RateLimit-Policy: "<tier>";q=<burst>;w=<window_seconds>` 및 `RateLimit: "<tier>";r=<remaining>;t=<reset_seconds>`를 송출하며, 기존 클라이언트 호환을 위해 `X-RateLimit-Remaining`을 병행 유지한다.
5. **사전 고지(HTTP 428) 게이트**: `BASISBOOK_ENVIRONMENT=prod|vpc` 또는 `BASISBOOK_REQUIRE_NOTICE_ACK=true`일 때 모든 계산 `POST` 경로는 `X-Basisbook-Notice-Ack: true` 및 최신 `X-Basisbook-Notice-Version` 헤더를 검증한다.
6. **VPC 배포 비용 경계**: [`infra/terraform/check_cost_guardrails.py`](../../infra/terraform/check_cost_guardrails.py)의 월 `$10` 가드레일을 준수해 Cloud Run 배치 시 `google_vpc_access_connector` 대신 사내 VPC 호스팅 또는 Direct VPC Egress + 내부 Ingress를 사용한다.

---

## 6. 참조 규격 · 도서 · TLA+ 근거 요약

- **결정 정본 및 전체 참고 문헌 표**: [`docs/adr/0003-api-design-and-vpc-jwt-policy.md`](../adr/0003-api-design-and-vpc-jwt-policy.md) 5절 (로컬 보유 도서 7종, RFC 9110·9111·9457·9745·9651·8594·8288·7519·6750·8725·8705·9449, IETF `httpapi` 초안 2종, Google `AIP-132/154/155/158/193`, Roy Fielding 2000, AWS·MongoDB·Cosmos DB·Stripe·`settlebook` 실무 사례).
- **선행 정형 검증 모델**: [`formal/tla/ApiIdempotencyAndLedger.tla`](../../formal/tla/ApiIdempotencyAndLedger.tla) (`1,097` 고유 상태 · 위반 `0`건), [`formal/tla/VpcJwtKeyRotationAndRevocation.tla`](../../formal/tla/VpcJwtKeyRotationAndRevocation.tla) (`28,580` 고유 상태 · 위반 `0`건).
