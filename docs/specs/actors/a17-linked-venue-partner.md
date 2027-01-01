---
title: 'A17. 연계 장소(VN-01~08) 파트너 · 입점 운영자 액터 핸드북'
description: 'A17(연계 장소(VN-01~08) 파트너 · 입점 운영자)의 JWT RBAC 역할(partner), 진입 워크스페이스(/partner), 담당 유즈케이스 3건, 호출 API 2건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A17. 연계 장소(VN-01~08) 파트너 · 입점 운영자

<!-- [왜] A17(연계 장소(VN-01~08) 파트너 · 입점 운영자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A17의 역할 메타데이터, 유즈케이스(UC-60, UC-61, UC-68), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A17 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B4`](../slices/b4-commerce-pet-wellness-and-venues.md) · [`R1`](../slices/r1-fastapi-defense-sqlite-and-openapi.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A17` · 비즈니스 액터 · 클러스터 `A15~A17` (`ROLE_COMMERCE_PARTNER`) |
| **핵심 책임** | 8대 장소 기능군 × 4대 직교 속성(운영주체·K-IFRS 1115 정산·기상/우천 대체·고객군) 등록 및 번들 정산 검증(/partner) |
| **진입 워크스페이스** | `/partner` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `partner` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(partner)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |
| **담당 규모** | 유즈케이스 `3`건 (`UC-60, UC-61, UC-68`) · 직접 연결 API `2`건 |

## 2. A17 담당 유즈케이스 (3건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-60` | 연계 장소 4대 직교 속성(운영주체·K-IFRS 1115 정산·실외 우천 대체·고객군) 4,096조합 불변식 검증 및 정산 산출 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-61` | 실외 기상 의존 장소(VN-02/07) 우천 실내 대체·환불 정책 강제 및 웰니스(VN-03) 의료행위 경계 차단 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-68` | 연계 장소 파트너 정산 · 4대 직교 속성 · 우천 대체 시뮬레이션 포털(/partner) | [`src/basisbook/api`](../../../src/basisbook/api) | [`tests/unit/test_api_security.py`](../../../tests/unit/test_api_security.py) |

## 3. A17 호출 API 엔드포인트 (2건)

- `GET /partner`
- `POST /api/v1/commerce/bundle/estimate`

## 4. A17 연결 수직 슬라이스 및 검증 명령

- [`B4` · B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들](../slices/b4-commerce-pet-wellness-and-venues.md)
- [`R1` · R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약](../slices/r1-fastapi-defense-sqlite-and-openapi.md)
- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)
- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v
PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v
```

## 5. A17 Fail-Closed 금지 경계

- 비교 벤치마크 전용(`BenchmarkOnly`) 외부 장소를 실제 예약·정산 번들로 편입 금지 (Alloy 6 증명).
- 실외 날씨 의존 장소(`VN-02`/`VN-07`/`VN-08`)를 실내 우천 대체 장소나 자동 환불 조건 없이 번들 확정 금지.
- 타 파트너·사내 재무/인사/감사 API 경로 호출 차단 (`HTTP 403 insufficient_role`).

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자](a16-commerce-md-and-sourcing.md)
