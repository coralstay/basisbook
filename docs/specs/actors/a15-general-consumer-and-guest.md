---
title: 'A15. 일반 소비자 · 워크인·온라인 구매 고객 액터 핸드북'
description: 'A15(일반 소비자 · 워크인·온라인 구매 고객)의 JWT RBAC 역할(shop), 진입 워크스페이스(/shop), 담당 유즈케이스 5건, 호출 API 3건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A15. 일반 소비자 · 워크인·온라인 구매 고객

<!-- [왜] A15(일반 소비자 · 워크인·온라인 구매 고객)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 5건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A15의 역할 메타데이터, 유즈케이스(UC-56, UC-57, UC-62, UC-64, UC-66), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A15 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B4`](../slices/b4-commerce-pet-wellness-and-venues.md) · [`R1`](../slices/r1-fastapi-defense-sqlite-and-openapi.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A15` · 비즈니스 액터 · 클러스터 `A15~A17` (`ROLE_COMMERCE_PARTNER`) |
| **핵심 책임** | 숙박 여부와 무관하게 화장품·의류·리넨·음료·주류·케이크·반려동물(CM-09)·웰니스(CM-10)·굿즈·이용권 및 연계 장소 번들 견적·구매(/shop) |
| **진입 워크스페이스** | `/shop` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `shop` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(shop)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` (원가·사내 마진 비노출) |
| **담당 규모** | 유즈케이스 `5`건 (`UC-56, UC-57, UC-62, UC-64, UC-66`) · 직접 연결 API `3`건 |

## 2. A15 담당 유즈케이스 (5건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-56` | 전 품목 상품 10대 카테고리(CM-01~10 · 반려동물 · 웰니스 포함) 및 연계 장소 8대 기능군(VN-01~08) × 4속성 표준 사전 조회 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-57` | 일반 소비자(워크인·온라인) 대상 화장품·의류·리넨·음료·케이크·굿즈 + 연계 장소 결합 번들 견적 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-62` | 반려동물 동반 고객 대상 펫 푸드·케어·용품(CM-09) + 펫 친화 연계 장소(VN-08/02) 우천 대체 번들 견적 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-64` | 웰니스 고객 대상 건강기능식품·아로마·리커버리(CM-10) + 비의료 웰니스 스파(VN-03) 번들 견적 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-66` | 고객 스토어 · 번들 웹 워크스페이스(/shop) 및 세그먼트 URL 프리셋(?segment=pet/wellness/goods/dining/outdoor) | [`src/basisbook/api`](../../../src/basisbook/api) | [`tests/unit/test_api_security.py`](../../../tests/unit/test_api_security.py) |

## 3. A15 호출 API 엔드포인트 (3건)

- `GET /api/v1/commerce/catalog`
- `GET /shop`
- `POST /api/v1/commerce/bundle/estimate`

## 4. A15 연결 수직 슬라이스 및 검증 명령

- [`B4` · B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들](../slices/b4-commerce-pet-wellness-and-venues.md)
- [`R1` · R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약](../slices/r1-fastapi-defense-sqlite-and-openapi.md)
- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)
- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v
PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v
```

## 5. A15 Fail-Closed 금지 경계

- 사내 운영(`/ops`), 감사 원장(`/audit`), 기준 팩 수정(`POST/PATCH /api/v1/ref-packs`) 호출 차단 (`HTTP 403`).
- 비전통주 온라인 통신판매 배송, 동물용 의약품, 질병 치료 표방 웰니스·의료 스파 결제 시나리오 차단 (Alloy 6 9/9 증명).
- 결제·예약 입력에 개인식별정보(주민번호·카드번호·휴대전화·이메일) 전송 금지 (`HTTP 422` 비반사 차단).

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A14` 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자](a14-platform-sre-and-release-operator.md) · 다음 액터: [`A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자](a16-commerce-md-and-sourcing.md)
