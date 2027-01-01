---
title: 'A10. 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자 액터 핸드북'
description: 'A10(소유주 · 자산운용 · 재무 · 세무 · 회계 담당자)의 JWT RBAC 역할(ops), 진입 워크스페이스(/ops), 담당 유즈케이스 6건, 호출 API 6건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A10. 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자

<!-- [왜] A10(소유주 · 자산운용 · 재무 · 세무 · 회계 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 6건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A10의 역할 메타데이터, 유즈케이스(UC-22, UC-25, UC-26, UC-50, UC-51, UC-52), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A10 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B4`](../slices/b4-commerce-pet-wellness-and-venues.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A10` · 비즈니스 액터 · 클러스터 `A09~A10` (`ROLE_FINANCE_TREASURY`) |
| **핵심 책임** | 다중 가치평가 9종·리파이낸싱·입찰가 역산, 한국 5대 세목·취득세 6분기, K-IFRS 8종 브리지·인수 실사 |
| **진입 워크스페이스** | `/ops` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |
| **담당 규모** | 유즈케이스 `6`건 (`UC-22, UC-25, UC-26, UC-50, UC-51, UC-52`) · 직접 연결 API `6`건 |

## 2. A10 담당 유즈케이스 (6건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `UC-22` | 다중 가치평가 시뮬레이션(Tier 1 5종 + Tier 2 4종) · 러시모어 가치분리 · 리파이낸싱 3중 제약 | [`src/basisbook/domain/valuation`](../../../src/basisbook/domain/valuation) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-25` | 2026 한국 5대 세목 시뮬레이션 (법인세·대도시 6분기 취득세·보유세·부가세·특례) | [`src/basisbook/domain/tax_accounting_kr`](../../../src/basisbook/domain/tax_accounting_kr) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-26` | K-IFRS 8개 기준서 이중 원장 요약 브리지 및 2027 K-IFRS 1118 MPM 차이조정표 | [`src/basisbook/domain/tax_accounting_kr`](../../../src/basisbook/domain/tax_accounting_kr) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-50` | 평가 목적 3모드(시장가치/K-IFRS 1113/1036)·리파이낸싱 3중 제약·목표 IRR 입찰가 역산 | [`src/basisbook/domain/valuation`](../../../src/basisbook/domain/valuation) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-51` | 대도시 6분기 취득세·리츠/PFV 2년 추징·스프링클러·창업감면·사치성 중과 특례 분기 | [`src/basisbook/domain/tax_accounting_kr`](../../../src/basisbook/domain/tax_accounting_kr) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |
| `UC-52` | 기존 호텔 인수·전환 종합 실사(Due Diligence: 건축·설비·노무·세무·가치평가 통합) | [`src/basisbook/domain/acquisition_dd`](../../../src/basisbook/domain/acquisition_dd) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |

## 3. A10 호출 API 엔드포인트 (6건)

- `POST /api/v1/accounting/kifrs-bridge`
- `POST /api/v1/acquisition/due-diligence`
- `POST /api/v1/tax/acquisition-tax-branches`
- `POST /api/v1/tax/korea-five-taxes`
- `POST /api/v1/valuation/refinancing-and-bid`
- `POST /api/v1/valuation/simulate`

## 4. A10 연결 수직 슬라이스 및 검증 명령

- [`B4` · B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들](../slices/b4-commerce-pet-wellness-and-venues.md)
- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)
- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)
- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v
```

## 5. A10 Fail-Closed 금지 경계

- 가치평가·세무·K-IFRS 브리지 결과를 감정평가서·세무조정계산서·감사보고서 명칭으로 발행 금지 (`HTTP 422`).
- 이진 부동소수점(`float`) 반올림을 이용한 세액·리파이낸싱 한도 산출 금지 (`Decimal` 및 Z3 보존식 준수).
- 공인회계사·세무사·감정평가사·변호사 최종 검토 전 단계의 참고 시뮬레이션을 법정 신고서로 제출 금지.

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A09` 자금 · 보험 · 리스 · 결제(Treasury) 담당자](a09-treasury-insurance-and-payments.md) · 다음 액터: [`A11` 보안 · 개인정보 보호 책임자 · 내부 감사자](a11-security-privacy-and-internal-audit.md)
