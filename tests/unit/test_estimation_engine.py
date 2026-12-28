#!/usr/bin/env python3
# ---
# title: tests.unit.test_estimation_engine
# description: '재료비·노무비·경비 가견적 엔진의 정규화·4종 단가 채택·Decimal 적산·시나리오 비교·승인 게이트·결정론 단위 테스트(TEST-001~TEST-010)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] docs/requirements/preliminary-estimation-srs.md의 기능·비기능 요구사항(FR-001~FR-008, NFR-001~NFR-003)을
#   1:1 자동 단위 테스트로 반증 검증해 0원 오차와 근거 누락 차단을 보장한다.
# [동작] 입력: 합성 재료·노무·경비 EstimateLineRequest와 PricingPolicy 픽스처 ->
#   처리: 정규화, 4종 전략 단가 선택, 적산·3구간, 시나리오 비교, 승인 게이트, 마크다운 출력, 100품목 성능·10회 결정론 검증 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_estimation_engine.py -v.
# [한계] 실제 웹 화면 연동 및 MinIO/PostgreSQL 영속화는 2~3단계 통합 테스트에서 검증한다(PDF 변환은 제외).

"""Unit tests mapped 1:1 to TEST-001..TEST-010 in preliminary-estimation-srs.md."""

from __future__ import annotations

import sys
import time
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPOSITORY_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from basisbook.domain.estimation.engine import (  # noqa: E402
    compare_estimates,
    compute_preliminary_estimate,
    normalize_unit_price_candidate,
    validate_pricing_policy,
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


def _make_location(doc_id: str, quote_text: str, page_number: int = 1) -> SourceLocation:
    return SourceLocation(
        document_id=doc_id,
        document_sha256_hex="d" * 64,
        page_number=page_number,
        table_identifier="quote-table-1",
        row_label="item-row",
        column_label="unit-price",
        exact_quote_text=quote_text,
    )


def _make_candidate(
    *,
    candidate_id: str,
    price: str,
    unit_name: str = "EA",
    package_quantity: str = "1",
    currency_code: str = "KRW",
    tax_mode: TaxInclusionMode = TaxInclusionMode.TAX_EXCLUDED,
    source_kind: EvidenceSourceKind = EvidenceSourceKind.VENDOR_QUOTE,
    quoted_on_date: date = date(2026, 12, 1),
    valid_until_date: date | None = date(2026, 12, 31),
) -> UnitPriceCandidate:
    return UnitPriceCandidate(
        candidate_id=candidate_id,
        vendor_or_source_name=f"source-{candidate_id}",
        exact_unit_price_decimal=Decimal(price),
        unit_name=unit_name,
        package_quantity=Decimal(package_quantity),
        currency_code=currency_code,
        tax_mode=tax_mode,
        source_kind=source_kind,
        quoted_on_date=quoted_on_date,
        valid_until_date=valid_until_date,
        source_location=_make_location(f"doc-{candidate_id}", f"unit_price={price} {currency_code}/{unit_name}"),
    )


def _make_policy(
    strategy: UnitPriceSelectionStrategy = UnitPriceSelectionStrategy.LOWEST_PRICE,
    *,
    approval_threshold: Decimal | None = None,
    exchange_rates: dict[str, Decimal] | None = None,
    unit_conversions: dict[tuple[str, str], Decimal] | None = None,
) -> PricingPolicy:
    return PricingPolicy(
        policy_id=f"policy-{strategy.value}",
        policy_name=f"Policy ({strategy.value})",
        price_selection_strategy=strategy,
        quote_reference_date=date(2026, 12, 28),
        target_currency_code="KRW",
        indirect_labor_rate_percent=Decimal("10"),
        overhead_rate_percent=Decimal("6"),
        profit_rate_percent=Decimal("10"),
        contingency_rate_percent=Decimal("0"),
        value_added_tax_rate_percent=Decimal("10"),
        rounding_unit_decimal=Decimal("1000"),
        approval_amount_threshold=approval_threshold,
        exchange_rates_to_target=exchange_rates or {"USD": Decimal("1400")},
        unit_conversion_factors=unit_conversions or {("BOX", "EA"): Decimal("10")},
    )


class TestEstimationEngine(unittest.TestCase):
    """Verify FR-001..FR-008 and NFR-001..NFR-003 for preliminary cost estimation."""

    def test_001_rejects_invalid_policy_rates_and_preserves_sources(self) -> None:
        invalid_policy = PricingPolicy(
            policy_id="bad-policy",
            policy_name="Invalid",
            price_selection_strategy=UnitPriceSelectionStrategy.LOWEST_PRICE,
            quote_reference_date=date(2026, 12, 28),
            overhead_rate_percent=Decimal("-1"),
        )
        with self.assertRaises(ValueError):
            validate_pricing_policy(invalid_policy)

        candidate = _make_candidate(candidate_id="c1", price="50000")
        self.assertEqual(candidate.source_kind, EvidenceSourceKind.VENDOR_QUOTE)
        self.assertEqual(len(candidate.source_location.document_sha256_hex), 64)

    def test_002_normalizes_vat_package_unit_and_foreign_currency(self) -> None:
        policy = _make_policy()
        vat_box_candidate = _make_candidate(
            candidate_id="vat-box",
            price="1100000",
            unit_name="BOX",
            package_quantity="1",
            tax_mode=TaxInclusionMode.TAX_INCLUDED,
        )
        normalized_box, box_error = normalize_unit_price_candidate(vat_box_candidate, "EA", policy)
        self.assertIsNone(box_error)
        assert normalized_box is not None
        self.assertEqual(normalized_box.normalized_unit_price, Decimal("100000.0000"))

        usd_candidate = _make_candidate(candidate_id="usd-1", price="100", currency_code="USD")
        normalized_usd, usd_error = normalize_unit_price_candidate(usd_candidate, "EA", policy)
        self.assertIsNone(usd_error)
        assert normalized_usd is not None
        self.assertEqual(normalized_usd.normalized_unit_price, Decimal("140000.0000"))

        missing_fx_policy = PricingPolicy(
            policy_id="no-fx",
            policy_name="No FX",
            price_selection_strategy=UnitPriceSelectionStrategy.LOWEST_PRICE,
            quote_reference_date=date(2026, 12, 28),
        )
        normalized_missing, fx_error = normalize_unit_price_candidate(usd_candidate, "EA", missing_fx_policy)
        self.assertIsNone(normalized_missing)
        self.assertIsNotNone(fx_error)
        assert fx_error is not None
        self.assertIn("exchange_rate_missing", fx_error)

    def test_003_supports_all_four_unit_price_selection_strategies(self) -> None:
        candidates = (
            _make_candidate(candidate_id="q-low", price="9000", source_kind=EvidenceSourceKind.VENDOR_QUOTE),
            _make_candidate(candidate_id="q-mid1", price="10000", source_kind=EvidenceSourceKind.VENDOR_QUOTE),
            _make_candidate(candidate_id="q-mid2", price="12000", source_kind=EvidenceSourceKind.VENDOR_QUOTE),
            _make_candidate(candidate_id="q-high", price="30000", source_kind=EvidenceSourceKind.VENDOR_QUOTE),
            _make_candidate(
                candidate_id="ord-old",
                price="10500",
                source_kind=EvidenceSourceKind.ACTUAL_ORDER,
                quoted_on_date=date(2026, 6, 1),
            ),
            _make_candidate(
                candidate_id="ord-new",
                price="11500",
                source_kind=EvidenceSourceKind.ACTUAL_ORDER,
                quoted_on_date=date(2026, 11, 15),
            ),
            _make_candidate(
                candidate_id="ref-std",
                price="13000",
                source_kind=EvidenceSourceKind.REFERENCE_RATE_TABLE,
            ),
        )
        line = EstimateLineRequest(
            line_id="MAT-01",
            category=CostCategory.MATERIAL,
            item_name="Aluminum Frame",
            specification="40x40",
            requested_quantity=Decimal("10"),
            unit_name="EA",
            candidates=candidates,
        )

        lowest = compute_preliminary_estimate("e-low", "Low", (line,), _make_policy(UnitPriceSelectionStrategy.LOWEST_PRICE))
        trimmed = compute_preliminary_estimate("e-trim", "Trim", (line,), _make_policy(UnitPriceSelectionStrategy.TRIMMED_MEAN_PRICE))
        latest = compute_preliminary_estimate("e-ord", "Order", (line,), _make_policy(UnitPriceSelectionStrategy.LATEST_ACTUAL_ORDER))
        reference = compute_preliminary_estimate("e-ref", "Ref", (line,), _make_policy(UnitPriceSelectionStrategy.REFERENCE_RATE_TABLE))

        self.assertEqual(lowest.line_results[0].selected_unit_price, Decimal("9000.0000"))
        self.assertEqual(trimmed.line_results[0].selected_unit_price, Decimal("11400.0000"))
        self.assertEqual(latest.line_results[0].selected_unit_price, Decimal("11500.0000"))
        self.assertEqual(reference.line_results[0].selected_unit_price, Decimal("13000.0000"))

    def test_004_computes_exact_decimal_rollup_loss_moq_and_three_band_totals(self) -> None:
        lines = (
            EstimateLineRequest(
                line_id="MAT-01",
                category=CostCategory.MATERIAL,
                item_name="Steel Plate",
                specification="3T",
                requested_quantity=Decimal("40"),
                loss_rate_percent=Decimal("5"),
                minimum_order_quantity=Decimal("50"),
                unit_name="EA",
                candidates=(
                    _make_candidate(candidate_id="m1", price="10000"),
                    _make_candidate(candidate_id="m2", price="12000"),
                ),
            ),
            EstimateLineRequest(
                line_id="LAB-01",
                category=CostCategory.LABOR,
                item_name="Assembly Technician",
                specification="Senior",
                requested_quantity=Decimal("2"),
                unit_name="man-day",
                candidates=(_make_candidate(candidate_id="l1", price="300000", unit_name="man-day"),),
            ),
            EstimateLineRequest(
                line_id="EXP-01",
                category=CostCategory.EXPENSE,
                item_name="Freight Truck",
                specification="5-ton",
                requested_quantity=Decimal("1"),
                unit_name="trip",
                candidates=(_make_candidate(candidate_id="x1", price="200000", unit_name="trip"),),
            ),
        )
        result = compute_preliminary_estimate("est-001", "Workshop Build", lines, _make_policy())
        # Material effective qty = max(40 * 1.05 = 42, MOQ 50) = 50 -> 50 * 10,000 = 500,000
        self.assertEqual(result.material_subtotal, Decimal("500000"))
        self.assertEqual(result.labor_subtotal, Decimal("600000"))
        self.assertEqual(result.expense_subtotal, Decimal("200000"))
        self.assertEqual(result.direct_cost_subtotal, Decimal("1300000"))
        self.assertEqual(result.indirect_labor_amount, Decimal("60000"))
        # overhead = (1,300,000 + 60,000) * 6% = 81,600
        self.assertEqual(result.overhead_amount, Decimal("81600"))
        # profit = (600,000 + 60,000 + 200,000 + 81,600) * 10% = 94,160
        self.assertEqual(result.profit_amount, Decimal("94160"))
        # supply = 1,300,000 + 60,000 + 81,600 + 94,160 = 1,535,760
        self.assertEqual(result.supply_amount_before_tax, Decimal("1535760"))
        self.assertEqual(result.value_added_tax_amount, Decimal("153576"))
        # gross = 1,689,336 -> floor to 1,000 KRW = 1,689,000
        self.assertEqual(result.grand_total_amount, Decimal("1689000"))
        self.assertEqual(result.lower_bound_grand_total, result.grand_total_amount)
        self.assertGreater(result.upper_bound_grand_total, result.grand_total_amount)
        self.assertFalse(result.requires_human_approval)

    def test_005_and_006_compares_scenarios_and_links_all_sources_and_hash(self) -> None:
        line = EstimateLineRequest(
            line_id="MAT-01",
            category=CostCategory.MATERIAL,
            item_name="Controller Board",
            specification="Rev-C",
            requested_quantity=Decimal("10"),
            unit_name="EA",
            candidates=(
                _make_candidate(candidate_id="q-low", price="50000"),
                _make_candidate(candidate_id="ord-1", price="60000", source_kind=EvidenceSourceKind.ACTUAL_ORDER),
            ),
        )
        low_est = compute_preliminary_estimate("est-low", "Compare", (line,), _make_policy(UnitPriceSelectionStrategy.LOWEST_PRICE))
        ord_est = compute_preliminary_estimate("est-ord", "Compare", (line,), _make_policy(UnitPriceSelectionStrategy.LATEST_ACTUAL_ORDER))
        comparison = compare_estimates(low_est, ord_est)

        self.assertGreater(comparison.grand_total_delta, Decimal("0"))
        self.assertEqual(comparison.line_diffs[0].subtotal_delta, Decimal("100000"))
        self.assertEqual(comparison.line_diffs[0].subtotal_delta_percent, Decimal("20.00"))
        self.assertEqual(len(low_est.calculation_hash_sha256), 64)
        self.assertEqual(len(low_est.line_results[0].selected_source_locations), 1)
        self.assertIn("selected_unit_price", low_est.line_results[0].formula_explanation)

    def test_007_triggers_human_approval_on_ungrounded_expired_or_threshold(self) -> None:
        expired_line = EstimateLineRequest(
            line_id="MAT-EXP",
            category=CostCategory.MATERIAL,
            item_name="Expired Sensor",
            specification="S1",
            requested_quantity=Decimal("1"),
            unit_name="EA",
            candidates=(_make_candidate(candidate_id="exp-1", price="100000", valid_until_date=date(2026, 11, 1)),),
        )
        missing_line = EstimateLineRequest(
            line_id="LAB-MISS",
            category=CostCategory.LABOR,
            item_name="Unquoted Specialist",
            specification="Custom",
            requested_quantity=Decimal("1"),
            unit_name="man-day",
            candidates=(),
        )
        result = compute_preliminary_estimate(
            "est-gate",
            "Approval Gate Check",
            (expired_line, missing_line),
            _make_policy(approval_threshold=Decimal("50000")),
        )
        self.assertTrue(result.requires_human_approval)
        joined_reasons = ",".join(result.approval_reasons)
        self.assertIn("expired_quote:MAT-EXP", joined_reasons)
        self.assertIn("ungrounded_line:LAB-MISS", joined_reasons)
        self.assertIn("grand_total_exceeds_threshold", joined_reasons)

    def test_008_markdown_formatter_includes_totals_comparison_and_source_citations(self) -> None:
        line = EstimateLineRequest(
            line_id="MAT-01",
            category=CostCategory.MATERIAL,
            item_name="Sensor Pack",
            specification="IP67",
            requested_quantity=Decimal("5"),
            unit_name="EA",
            candidates=(
                _make_candidate(candidate_id="q1", price="20000"),
                _make_candidate(candidate_id="ord1", price="25000", source_kind=EvidenceSourceKind.ACTUAL_ORDER),
            ),
        )
        est_a = compute_preliminary_estimate("est-a", "Sensor Estimate", (line,), _make_policy(UnitPriceSelectionStrategy.LOWEST_PRICE))
        est_b = compute_preliminary_estimate("est-b", "Sensor Estimate", (line,), _make_policy(UnitPriceSelectionStrategy.LATEST_ACTUAL_ORDER))
        markdown_text = render_estimate_markdown(est_a, compare_estimates(est_a, est_b))
        self.assertIn(f"{est_a.grand_total_amount:,.0f} KRW", markdown_text)
        self.assertIn("doc-q1", markdown_text)
        self.assertIn("가격 결정 기준 비교 시뮬레이션", markdown_text)

    def test_010_deterministic_ten_runs_and_hundred_items_under_200ms(self) -> None:
        lines = tuple(
            EstimateLineRequest(
                line_id=f"ITEM-{index:03d}",
                category=CostCategory.MATERIAL,
                item_name=f"Part {index}",
                specification="Std",
                requested_quantity=Decimal("12"),
                unit_name="EA",
                candidates=(
                    _make_candidate(candidate_id=f"c-{index}-a", price="10000"),
                    _make_candidate(candidate_id=f"c-{index}-b", price="11000"),
                    _make_candidate(candidate_id=f"c-{index}-c", price="12500"),
                ),
            )
            for index in range(100)
        )
        policy = _make_policy(UnitPriceSelectionStrategy.MEDIAN_PRICE)
        started_at = time.perf_counter()
        hashes = {
            compute_preliminary_estimate("perf-100", "Perf", lines, policy).calculation_hash_sha256
            for _ in range(10)
        }
        elapsed_millis = (time.perf_counter() - started_at) * 1000
        self.assertEqual(len(hashes), 1)
        self.assertLess(elapsed_millis / 10.0, 200.0)


if __name__ == "__main__":
    unittest.main()
