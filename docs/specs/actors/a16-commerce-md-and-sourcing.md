---
title: 'A16. 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 액터 핸드북'
description: 'A16(전 품목 커머스 · 상품 기획(MD) · 소싱 담당자)의 JWT RBAC 역할(ops), 진입 워크스페이스(/ops), 담당 유즈케이스 5건, 호출 API 3건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A16. 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자

<!-- [왜] A16(전 품목 커머스 · 상품 기획(MD) · 소싱 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 5건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A16의 역할 메타데이터, 유즈케이스(UC-58, UC-59, UC-63, UC-65, UC-67), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A16 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B4`](../slices/b4-commerce-pet-wellness-and-venues.md) · [`R1`](../slices/r1-fastapi-defense-sqlite-and-openapi.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A16` · 비즈니스 액터 · 클러스터 `A15~A17` (`ROLE_COMMERCE_PARTNER`) |
| **핵심 책임** | OPEX 내부소비 대 고객판매 재고 분리, 10대 상품군 착지원가·권장 판매가·마진·주류/화장품/식품/동물용의약품/웰니스 규제 검증(/ops) |
| **진입 워크스페이스** | `/ops` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |
| **담당 규모** | 유즈케이스 `5`건 (`UC-58, UC-59, UC-63, UC-65, UC-67`) · 직접 연결 API `3`건 |

## 2. A16 담당 유즈케이스 (5건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-58` | 동일 품목(샴푸·리넨·음료·케이크)의 내부 운영 소비(OPEX) 대 고객 판매(RETAIL_MERCHANDISE) 트랙 분리 및 착지원가·마진 계산 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-59` | 주류(CM-05) 온라인 통신판매 금지(전통주 예외)·화장품 책임판매·제과 소비기한 및 이용권(CM-08) 선수금 부채 자동 판정 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-63` | 반려동물 상품(CM-09) 사료관리법 등록 확인 및 동물용 의약품 표방(PET_MEDICAL_DRUG_BLOCKED) Fail-Closed 차단 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-65` | 웰니스 상품(CM-10) 건강기능식품법 표시 확인 및 질병 치료·미허가 의료기기 표방(WELLNESS_MEDICAL_CLAIM_BLOCKED) 차단 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |
| `UC-67` | 사내 운영 · 재무 · MD 통합 웹 워크스페이스(/ops: CM-01~10 원가·36종 분류·7종 파일 가견적·USALI 12판) | [`src/basisbook/api`](../../../src/basisbook/api) | [`tests/unit/test_api_security.py`](../../../tests/unit/test_api_security.py) |

## 3. A16 호출 API 엔드포인트 (3건)

- `GET /hub`
- `GET /ops`
- `POST /api/v1/commerce/merchandise/estimate`

## 4. A16 연결 수직 슬라이스 및 검증 명령

- [`B4` · B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들](../slices/b4-commerce-pet-wellness-and-venues.md)
- [`R1` · R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약](../slices/r1-fastapi-defense-sqlite-and-openapi.md)
- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)
- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v
PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v
```

## 5. A16 Fail-Closed 금지 경계

- 내부 소모품(`OPEX`)과 판매용 재고 상품(`retail_merchandise`)을 동일 원가 트랙에 이중 계상 금지 (Alloy 6 불변식).
- 반려동물 사료 등록(`CM-09`)·건강기능식품 표시(`CM-10`) 누락 상품의 일반 소비자 판매 통과 금지.
- 부가가치세 포함/별도·포장 단위·로스율을 혼합한 비정규화 단가 비교 금지.

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A15` 일반 소비자 · 워크인·온라인 구매 고객](a15-general-consumer-and-guest.md) · 다음 액터: [`A17` 연계 장소(VN-01~08) 파트너 · 입점 운영자](a17-linked-venue-partner.md)
