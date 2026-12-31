#!/usr/bin/env python3
# ---
# title: scripts.run_estimate_demo
# description: '재료비·노무비·경비 다품목 가견적 산출 및 2종 가격 기준 비교 마크다운을 즉시 출력하는 명령줄 데모'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 1단계 순수 가견적 엔진이 재료(포장·부가세·외화)·노무·경비에 대해 4종 단가 채택 기준과
#   시나리오 비교, 출처 좌표 부록을 어떻게 출력하는지 외부 인프라 없이 즉시 실행해 확인할 수 있게 한다.
# [동작] 입력: [--strategy lowest|median|trimmed|latest_order|reference] ->
#   처리: 샘플 재료·노무·경비 내역에 대해 기준 정책과 비교 정책으로 compute_preliminary_estimate · compare_estimates 실행 ->
#   출력: 마크다운 가견적서 표준출력 및 종료 코드 0.
# [확인] make demo-preliminary-estimate 또는 PYTHONPATH=src python3 -B scripts/run_estimate_demo.py.
# [한계] 샘플 인메모리 픽스처를 사용하며 실제 CSV·TSV·JSON·JSONL·YAML·Markdown·TXT 파일 적재는 domain/ingestion/deterministic_parsers.py로 수행한다(PDF 제외).

"""Runnable command-line demonstration for the basisbook preliminary cost estimation engine."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = REPOSITORY_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from basisbook.domain.estimation.engine import (  # noqa: E402
    compare_estimates,
    compute_preliminary_estimate,
)
from basisbook.domain.estimation.formatter import render_estimate_markdown  # noqa: E402
from basisbook.domain.estimation.models import (  # noqa: E402
    CostCategory,
    EstimateLineRequest,
    EvidenceSourceKind,
    PricingPolicy,
    TaxInclusionMode,
    UnitPriceCandidate,
    UnitPriceSelectionStrategy,
)
from basisbook.domain.models import SourceLocation  # noqa: E402

_STRATEGY_MAP: dict[str, UnitPriceSelectionStrategy] = {
    "lowest": UnitPriceSelectionStrategy.LOWEST_PRICE,
    "median": UnitPriceSelectionStrategy.MEDIAN_PRICE,
    "trimmed": UnitPriceSelectionStrategy.TRIMMED_MEAN_PRICE,
    "latest_order": UnitPriceSelectionStrategy.LATEST_ACTUAL_ORDER,
    "reference": UnitPriceSelectionStrategy.REFERENCE_RATE_TABLE,
}


def build_sample_requests() -> tuple[EstimateLineRequest, ...]:
    """Build representative material (VAT/box/USD), labor, and expense line requests."""
    return (
        EstimateLineRequest(
            line_id="MAT-01",
            category=CostCategory.MATERIAL,
            item_name="알루미늄 프레임 프로파일",
            specification="40x40x2000mm",
            requested_quantity=Decimal("45"),
            loss_rate_percent=Decimal("5"),
            minimum_order_quantity=Decimal("50"),
            unit_name="EA",
            candidates=(
                UnitPriceCandidate(
                    candidate_id="quote-vendor-a",
                    vendor_or_source_name="거래처 A 견적서 (박스·부가세 포함)",
                    exact_unit_price_decimal=Decimal("264000"),
                    unit_name="BOX",
                    currency_code="KRW",
                    tax_mode=TaxInclusionMode.TAX_INCLUDED,
                    source_kind=EvidenceSourceKind.VENDOR_QUOTE,
                    quoted_on_date=date(2026, 12, 10),
                    valid_until_date=date(2027, 1, 10),
                    source_location=SourceLocation(
                        document_id="quote-vendor-a-202612.csv",
                        document_sha256_hex="1" * 64,
                        page_number=2,
                        row_label="알루미늄 프레임",
                        column_label="박스단가(VAT포함)",
                        exact_quote_text="40x40 프로파일 1BOX(10EA): 264,000원 (VAT포함)",
                    ),
                ),
                UnitPriceCandidate(
                    candidate_id="order-history-202611",
                    vendor_or_source_name="2026년 11월 실발주 단가",
                    exact_unit_price_decimal=Decimal("25500"),
                    unit_name="EA",
                    currency_code="KRW",
                    tax_mode=TaxInclusionMode.TAX_EXCLUDED,
                    source_kind=EvidenceSourceKind.ACTUAL_ORDER,
                    quoted_on_date=date(2026, 11, 20),
                    source_location=SourceLocation(
                        document_id="purchase-ledger-2026Q4.xlsx",
                        document_sha256_hex="2" * 64,
                        sheet_name="발주내역",
                        row_label="Row 18",
                        column_label="단가(별도)",
                        exact_quote_text="25,500 KRW / EA (부가세 별도)",
                    ),
                ),
            ),
        ),
        EstimateLineRequest(
            line_id="MAT-02",
            category=CostCategory.MATERIAL,
            item_name="제어 보드 모듈 (수입품)",
            specification="PLC-IO-16",
            requested_quantity=Decimal("4"),
            unit_name="EA",
            candidates=(
                UnitPriceCandidate(
                    candidate_id="quote-us-supplier",
                    vendor_or_source_name="해외 공급사 USD 견적서",
                    exact_unit_price_decimal=Decimal("180"),
                    unit_name="EA",
                    currency_code="USD",
                    tax_mode=TaxInclusionMode.TAX_EXCLUDED,
                    source_kind=EvidenceSourceKind.VENDOR_QUOTE,
                    quoted_on_date=date(2026, 12, 15),
                    valid_until_date=date(2027, 1, 15),
                    source_location=SourceLocation(
                        document_id="us-supplier-quote.json",
                        document_sha256_hex="3" * 64,
                        page_number=1,
                        row_label="PLC-IO-16",
                        column_label="Unit Price (USD)",
                        exact_quote_text="PLC-IO-16: $180.00 / EA (FOB)",
                    ),
                ),
            ),
        ),
        EstimateLineRequest(
            line_id="LAB-01",
            category=CostCategory.LABOR,
            item_name="설비 조립 및 시운전 기술자",
            specification="특급 기능사",
            requested_quantity=Decimal("3"),
            unit_name="인·일",
            candidates=(
                UnitPriceCandidate(
                    candidate_id="std-labor-2026h2",
                    vendor_or_source_name="2026년 하반기 노임단가 기준표",
                    exact_unit_price_decimal=Decimal("320000"),
                    unit_name="인·일",
                    currency_code="KRW",
                    tax_mode=TaxInclusionMode.TAX_EXCLUDED,
                    source_kind=EvidenceSourceKind.REFERENCE_RATE_TABLE,
                    quoted_on_date=date(2026, 9, 1),
                    source_location=SourceLocation(
                        document_id="labor-rate-2026-h2.tsv",
                        document_sha256_hex="4" * 64,
                        page_number=7,
                        row_label="기계설비공",
                        column_label="1일 노임",
                        exact_quote_text="기계설비공 1일 기준 노임: 320,000원",
                    ),
                ),
            ),
        ),
        EstimateLineRequest(
            line_id="EXP-01",
            category=CostCategory.EXPENSE,
            item_name="5톤 화물 운반 및 현장 양중",
            specification="수도권 왕복",
            requested_quantity=Decimal("1"),
            unit_name="식",
            candidates=(
                UnitPriceCandidate(
                    candidate_id="logistics-quote-1",
                    vendor_or_source_name="운송사 견적서",
                    exact_unit_price_decimal=Decimal("280000"),
                    unit_name="식",
                    currency_code="KRW",
                    tax_mode=TaxInclusionMode.TAX_EXCLUDED,
                    source_kind=EvidenceSourceKind.VENDOR_QUOTE,
                    quoted_on_date=date(2026, 12, 18),
                    valid_until_date=date(2027, 1, 18),
                    source_location=SourceLocation(
                        document_id="freight-quote-202612.yaml",
                        document_sha256_hex="5" * 64,
                        page_number=1,
                        row_label="5톤 카고 운반",
                        column_label="공급가액",
                        exact_quote_text="5톤 화물 운반 및 양중 1식: 280,000원 (VAT별도)",
                    ),
                ),
            ),
        ),
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Run sample preliminary estimation and print Markdown report with policy comparison."""
    parser = argparse.ArgumentParser(description="Run basisbook preliminary cost estimation demo.")
    parser.add_argument("--strategy", choices=tuple(_STRATEGY_MAP.keys()), default="lowest")
    parsed_args = parser.parse_args(argv)

    line_requests = build_sample_requests()
    base_policy = PricingPolicy(
        policy_id="policy-base-v1",
        policy_name=f"기본안 ({parsed_args.strategy})",
        price_selection_strategy=_STRATEGY_MAP[parsed_args.strategy],
        quote_reference_date=date(2026, 12, 28),
        indirect_labor_rate_percent=Decimal("10"),
        overhead_rate_percent=Decimal("6"),
        profit_rate_percent=Decimal("10"),
        contingency_rate_percent=Decimal("3"),
        value_added_tax_rate_percent=Decimal("10"),
        rounding_unit_decimal=Decimal("1000"),
        exchange_rates_to_target={"USD": Decimal("1400")},
        unit_conversion_factors={("BOX", "EA"): Decimal("10")},
    )
    alt_policy = PricingPolicy(
        policy_id="policy-latest-order-v1",
        policy_name="비교안 (최근 실거래가 우선)",
        price_selection_strategy=UnitPriceSelectionStrategy.LATEST_ACTUAL_ORDER,
        quote_reference_date=date(2026, 12, 28),
        indirect_labor_rate_percent=Decimal("10"),
        overhead_rate_percent=Decimal("6"),
        profit_rate_percent=Decimal("10"),
        contingency_rate_percent=Decimal("3"),
        value_added_tax_rate_percent=Decimal("10"),
        rounding_unit_decimal=Decimal("1000"),
        exchange_rates_to_target={"USD": Decimal("1400")},
        unit_conversion_factors={("BOX", "EA"): Decimal("10")},
    )
    base_estimate = compute_preliminary_estimate("DEMO-2026-001", "자동화 설비 제작·설치 가견적", line_requests, base_policy)
    alt_estimate = compute_preliminary_estimate("DEMO-2026-002", "자동화 설비 제작·설치 가견적", line_requests, alt_policy)
    comparison = compare_estimates(base_estimate, alt_estimate)
    print(render_estimate_markdown(base_estimate, comparison))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
