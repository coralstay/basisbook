---
title: 'B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장'
description: '2026~33 연금·통상임금, 6대 법정안전·ISO 55001, 신축/리모델링 인허가·동적 지자체 조례, 보험·관광기금, 9종 가치평가, 한국 5대 세목·K-IFRS 8종 브리지, 인수실사 및 감사 원장을 통합 제공한다.'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장

<!-- [왜] 2026~33 연금·통상임금, 6대 법정안전·ISO 55001, 신축/리모델링 인허가·동적 지자체 조례, 보험·관광기금, 9종 가치평가, 한국 5대 세목·K-IFRS 8종 브리지, 인수실사 및 감사 원장을 통합 제공한다. -->
<!-- [동작] 액터(A06~A08, A09~A10, A11~A12)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->
<!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py tests/unit/test_stage3_finance_and_audit.py -v. -->
<!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->

> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)

## 1. 슬라이스 요약 및 경계

- **슬라이스 ID · 관점**: `B5` (`business`)
- **관여 액터**: `A06~A08`, `A09~A10`, `A11~A12`
- **연관 유즈케이스**: `UC-18`, `UC-26`, `UC-41`, `UC-48`, `UC-50`, `UC-52`, `UC-54`
- **API / 진입 경로**: `/api/v1/labor/payroll-projection`, `/api/v1/facility/lifecycle-cost`, `/api/v1/permitting/regional-ordinance`, `/api/v1/treasury/tourism-fund`, `/api/v1/valuation/simulate`, `/api/v1/tax/five-taxes`, `/api/v1/acquisition/due-diligence`, `/api/v1/audit/evidence-hashes`
- **핵심 요약**: 2026~33 연금·통상임금, 6대 법정안전·ISO 55001, 신축/리모델링 인허가·동적 지자체 조례, 보험·관광기금, 9종 가치평가, 한국 5대 세목·K-IFRS 8종 브리지, 인수실사 및 감사 원장을 통합 제공한다.

## 2. 5단계 실행 흐름

1. 도메인별 2027 기준 팩 로드
2. 노무·시설·인허가·조례 산출
3. 자금·가치평가·5대 세목·K-IFRS 계산
4. 인수실사 종합 패키지 집계
5. 비식별 SHA-256 감사 해시 원장 기록

## 3. 핵심 진입 코드 파일

- [`src/basisbook/domain/labor_hr_kr/payroll.py`](../../../src/basisbook/domain/labor_hr_kr/payroll.py)
- [`src/basisbook/domain/facility_mgmt/statutory_and_energy.py`](../../../src/basisbook/domain/facility_mgmt/statutory_and_energy.py)
- [`src/basisbook/domain/remodeling_permit/ordinance_and_audit.py`](../../../src/basisbook/domain/remodeling_permit/ordinance_and_audit.py)
- [`src/basisbook/domain/valuation/engine.py`](../../../src/basisbook/domain/valuation/engine.py)
- [`src/basisbook/domain/tax_accounting_kr/taxes.py`](../../../src/basisbook/domain/tax_accounting_kr/taxes.py)
- [`src/basisbook/domain/acquisition_dd/engine.py`](../../../src/basisbook/domain/acquisition_dd/engine.py)
- [`src/basisbook/domain/audit_ledger/engine.py`](../../../src/basisbook/domain/audit_ledger/engine.py)

## 4. 정형 검증 · 테스트 근거 및 재현 명령

- `Z3 (RefinancingTripleConstraint/MinimumTaxGate/TourismFundCapSplit)`
- `test_stage2_field_domains.py`
- `test_stage3_finance_and_audit.py`

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py tests/unit/test_stage3_finance_and_audit.py -v
```
