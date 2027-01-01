---
title: 'B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이'
description: 'PDF·바이너리·XML·HTML을 입구에서 차단하고 CSV/TSV·JSON/JSONL/YAML·MD/TXT 7종 파일에서 좌표를 보존해 4종 단가 전략·Decimal 적산·사실 비교·주장 검증을 수행한다.'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이

<!-- [왜] PDF·바이너리·XML·HTML을 입구에서 차단하고 CSV/TSV·JSON/JSONL/YAML·MD/TXT 7종 파일에서 좌표를 보존해 4종 단가 전략·Decimal 적산·사실 비교·주장 검증을 수행한다. -->
<!-- [동작] 액터(A01~A05, A11~A12)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->
<!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_input_format_and_parsers.py tests/unit/test_estimation_engine.py -v. -->
<!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->

> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)

## 1. 슬라이스 요약 및 경계

- **슬라이스 ID · 관점**: `B1` (`business`)
- **관여 액터**: `A01~A05`, `A11~A12`
- **연관 유즈케이스**: `UC-01`, `UC-02`, `UC-03`, `UC-04`, `UC-05`, `UC-11`, `UC-15`, `UC-31`, `UC-55`
- **API / 진입 경로**: `/api/v1/formats/validate`, `/api/v1/estimates/from-file`, `/api/v1/estimates/compare-files`, `/api/v1/facts/compare`, `/api/v1/claims/verify`, `/api/v1/estimates/variance`
- **핵심 요약**: PDF·바이너리·XML·HTML을 입구에서 차단하고 CSV/TSV·JSON/JSONL/YAML·MD/TXT 7종 파일에서 좌표를 보존해 4종 단가 전략·Decimal 적산·사실 비교·주장 검증을 수행한다.

## 2. 5단계 실행 흐름

1. 7종 파일 검증(PDF 422 차단)
2. SHA-256 · SourceLocation 파싱
3. 부가세·단위·환율 정규화
4. 4종 단가 채택 · Decimal 적산
5. 주장-근거 1:1 검증 · 마크다운 출력

## 3. 핵심 진입 코드 파일

- [`src/basisbook/domain/policies/input_format_policy.py`](../../../src/basisbook/domain/policies/input_format_policy.py)
- [`src/basisbook/domain/ingestion/deterministic_parsers.py`](../../../src/basisbook/domain/ingestion/deterministic_parsers.py)
- [`src/basisbook/domain/estimation/engine.py`](../../../src/basisbook/domain/estimation/engine.py)
- [`src/basisbook/domain/policies/comparison_policy.py`](../../../src/basisbook/domain/policies/comparison_policy.py)
- [`src/basisbook/domain/policies/claim_verification_policy.py`](../../../src/basisbook/domain/policies/claim_verification_policy.py)

## 4. 정형 검증 · 테스트 근거 및 재현 명령

- `Z3:VatRoundTrip`
- `test_input_format_and_parsers.py`
- `test_estimation_engine.py`

```bash
PYTHONPATH=src python3 -B -m unittest tests/unit/test_input_format_and_parsers.py tests/unit/test_estimation_engine.py -v
```
