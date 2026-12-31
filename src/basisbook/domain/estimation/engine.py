# ---
# title: basisbook.domain.estimation.engine
# description: '재료비·노무비·경비 정규화·4종 단가 채택·Decimal 적산·3구간 산출·시나리오 비교 순수 엔진'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 대규모 언어 모델의 암산과 기준 혼동을 배제하고, 포장 단위·부가가치세·외화 환산 정규화와
#   4종 단가 채택 전략, 간접비·관리비·이윤·부가가치세·절사 적산을 0원 오차 Decimal 연산으로 보장한다.
# [동작] 입력: estimate_id, estimate_title, line_requests, pricing_policy ->
#   처리: 정책 검증 -> 후보 단가 정규화 -> 4종 전략 단가 선택 -> 원가 적산·3구간 합계·승인 판정·SHA-256 해시 ->
#   출력: EstimateSummaryResult 및 compare_estimates 비교 결과(EstimateComparisonDiff).
# [확인] tests/unit/test_estimation_engine.py (TEST-001~TEST-010) 및 make test-unit-domain.
# [한계] 실시간 외환 환율 수집은 외곽 어댑터가 수행하며, 입력 파일은 PDF를 제외한 CSV/TSV/JSON/JSONL/YAML/Markdown/TXT로 한정한다.

"""Deterministic pure Decimal preliminary cost estimation and comparison engine."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from datetime import date
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal

from basisbook.domain.estimation.models import (
    CostCategory,
    EstimateComparisonDiff,
    EstimatedLineResult,
    EstimateLineDiff,
    EstimateLineRequest,
    EstimateSummaryResult,
    EvidenceSourceKind,
    NormalizedCandidate,
    PricingPolicy,
    TaxInclusionMode,
    UnitPriceCandidate,
    UnitPriceSelectionStrategy,
)

_HUNDRED = Decimal("100")
_ZERO = Decimal("0")
_ONE = Decimal("1")
_UNIT_QUANT = Decimal("0.0001")
_PERCENT_QUANT = Decimal("0.01")


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE, rounding=ROUND_HALF_UP)


def _floor_to_unit(amount: Decimal, rounding_unit: Decimal) -> Decimal:
    if rounding_unit <= _ZERO:
        return _round_won(amount)
    units = (amount / rounding_unit).to_integral_value(rounding=ROUND_DOWN)
    return units * rounding_unit


def validate_pricing_policy(pricing_policy: PricingPolicy) -> None:
    """Validate pricing policy rates and rounding parameters (fail-closed)."""
    rate_fields = (
        ("indirect_labor_rate_percent", pricing_policy.indirect_labor_rate_percent),
        ("overhead_rate_percent", pricing_policy.overhead_rate_percent),
        ("profit_rate_percent", pricing_policy.profit_rate_percent),
        ("contingency_rate_percent", pricing_policy.contingency_rate_percent),
        ("value_added_tax_rate_percent", pricing_policy.value_added_tax_rate_percent),
    )
    for field_name, rate_value in rate_fields:
        if rate_value < _ZERO or rate_value > _HUNDRED:
            raise ValueError(f"Policy rate out of bounds [0, 100]: {field_name}={rate_value}")
    if pricing_policy.rounding_unit_decimal <= _ZERO:
        raise ValueError("rounding_unit_decimal must be positive")
    if pricing_policy.approval_amount_threshold is not None and pricing_policy.approval_amount_threshold <= _ZERO:
        raise ValueError("approval_amount_threshold must be positive when set")


def normalize_unit_price_candidate(
    candidate: UnitPriceCandidate,
    target_unit_name: str,
    pricing_policy: PricingPolicy,
) -> tuple[NormalizedCandidate | None, str | None]:
    """Normalize a candidate to tax-excluded, single target unit, and target currency basis."""
    if candidate.package_quantity <= _ZERO or candidate.exact_unit_price_decimal < _ZERO:
        return None, f"invalid_candidate_values:{candidate.candidate_id}"

    normalization_notes: list[str] = []
    unit_price = candidate.exact_unit_price_decimal / candidate.package_quantity
    if candidate.package_quantity != _ONE:
        normalization_notes.append(f"unpacked_by_{candidate.package_quantity}")

    if candidate.tax_mode == TaxInclusionMode.TAX_INCLUDED:
        tax_divisor = _ONE + (candidate.tax_rate_percent / _HUNDRED)
        unit_price = unit_price / tax_divisor
        normalization_notes.append(f"stripped_vat_{candidate.tax_rate_percent}pct")

    if candidate.unit_name != target_unit_name:
        conversion_factor = pricing_policy.unit_conversion_factors.get((candidate.unit_name, target_unit_name))
        if conversion_factor is None or conversion_factor <= _ZERO:
            return None, f"unit_conversion_missing:{candidate.unit_name}->{target_unit_name}"
        unit_price = unit_price / conversion_factor
        normalization_notes.append(f"converted_unit_{candidate.unit_name}_to_{target_unit_name}_x{conversion_factor}")

    if candidate.currency_code != pricing_policy.target_currency_code:
        exchange_rate = pricing_policy.exchange_rates_to_target.get(candidate.currency_code)
        if exchange_rate is None or exchange_rate <= _ZERO:
            return None, f"exchange_rate_missing:{candidate.currency_code}->{pricing_policy.target_currency_code}"
        unit_price = unit_price * exchange_rate
        normalization_notes.append(f"fx_{candidate.currency_code}_to_{pricing_policy.target_currency_code}_@{exchange_rate}")

    is_expired = (
        candidate.valid_until_date is not None
        and candidate.valid_until_date < pricing_policy.quote_reference_date
    )
    return (
        NormalizedCandidate(
            original_candidate=candidate,
            normalized_unit_price=unit_price.quantize(_UNIT_QUANT, rounding=ROUND_HALF_UP),
            is_expired=is_expired,
            normalization_notes=tuple(normalization_notes),
        ),
        None,
    )


def _median_decimal(sorted_values: Sequence[Decimal]) -> Decimal:
    count = len(sorted_values)
    middle = count // 2
    if count % 2 == 1:
        return sorted_values[middle]
    return ((sorted_values[middle - 1] + sorted_values[middle]) / Decimal("2")).quantize(
        _UNIT_QUANT, rounding=ROUND_HALF_UP
    )


def _select_by_statistical_rule(
    sorted_candidates: Sequence[NormalizedCandidate],
    strategy: UnitPriceSelectionStrategy,
) -> tuple[Decimal, tuple[NormalizedCandidate, ...]]:
    prices = [item.normalized_unit_price for item in sorted_candidates]
    if strategy == UnitPriceSelectionStrategy.LOWEST_PRICE:
        return sorted_candidates[0].normalized_unit_price, (sorted_candidates[0],)
    if strategy == UnitPriceSelectionStrategy.TRIMMED_MEAN_PRICE and len(sorted_candidates) >= 4:
        trimmed_items = sorted_candidates[1:-1]
        trimmed_mean = (
            sum((item.normalized_unit_price for item in trimmed_items), _ZERO) / Decimal(len(trimmed_items))
        ).quantize(_UNIT_QUANT, rounding=ROUND_HALF_UP)
        return trimmed_mean, tuple(trimmed_items)
    median_value = _median_decimal(prices)
    return median_value, tuple(sorted_candidates)


def _select_unit_price(
    normalized_candidates: Sequence[NormalizedCandidate],
    strategy: UnitPriceSelectionStrategy,
) -> tuple[Decimal, tuple[NormalizedCandidate, ...], tuple[str, ...]]:
    warnings: list[str] = []
    sorted_by_price = sorted(normalized_candidates, key=lambda item: (item.normalized_unit_price, item.original_candidate.candidate_id))

    if strategy == UnitPriceSelectionStrategy.LATEST_ACTUAL_ORDER:
        order_candidates = [
            item for item in sorted_by_price if item.original_candidate.source_kind == EvidenceSourceKind.ACTUAL_ORDER
        ]
        if order_candidates:
            latest_order = max(
                order_candidates,
                key=lambda item: (item.original_candidate.quoted_on_date or date.min, item.original_candidate.candidate_id),
            )
            return latest_order.normalized_unit_price, (latest_order,), tuple(warnings)
        warnings.append("fallback_no_actual_order_used_median")
        selected_price, chosen_items = _select_by_statistical_rule(sorted_by_price, UnitPriceSelectionStrategy.MEDIAN_PRICE)
        return selected_price, chosen_items, tuple(warnings)

    if strategy == UnitPriceSelectionStrategy.REFERENCE_RATE_TABLE:
        reference_candidates = [
            item
            for item in sorted_by_price
            if item.original_candidate.source_kind == EvidenceSourceKind.REFERENCE_RATE_TABLE
        ]
        if reference_candidates:
            chosen_reference = reference_candidates[0]
            return chosen_reference.normalized_unit_price, (chosen_reference,), tuple(warnings)
        warnings.append("fallback_no_reference_rate_table_used_median")
        selected_price, chosen_items = _select_by_statistical_rule(sorted_by_price, UnitPriceSelectionStrategy.MEDIAN_PRICE)
        return selected_price, chosen_items, tuple(warnings)

    selected_price, chosen_items = _select_by_statistical_rule(sorted_by_price, strategy)
    return selected_price, chosen_items, tuple(warnings)


def _compute_effective_quantity(line_request: EstimateLineRequest) -> Decimal:
    if line_request.requested_quantity < _ZERO:
        raise ValueError(f"Negative requested_quantity for line {line_request.line_id}")
    if line_request.loss_rate_percent < _ZERO or line_request.loss_rate_percent > _HUNDRED:
        raise ValueError(f"Invalid loss_rate_percent for line {line_request.line_id}")
    with_loss = line_request.requested_quantity * (_ONE + (line_request.loss_rate_percent / _HUNDRED))
    return max(with_loss, line_request.minimum_order_quantity).quantize(_UNIT_QUANT, rounding=ROUND_HALF_UP)


def _estimate_single_line(
    line_request: EstimateLineRequest,
    pricing_policy: PricingPolicy,
) -> EstimatedLineResult:
    effective_quantity = _compute_effective_quantity(line_request)
    normalized_items: list[NormalizedCandidate] = []
    warnings: list[str] = []

    for candidate in line_request.candidates:
        normalized_item, error_code = normalize_unit_price_candidate(
            candidate,
            line_request.unit_name,
            pricing_policy,
        )
        if error_code:
            warnings.append(error_code)
        elif normalized_item is not None:
            normalized_items.append(normalized_item)

    if not normalized_items:
        warnings.append("ungrounded_missing_valid_candidate")
        return EstimatedLineResult(
            line_id=line_request.line_id,
            category=line_request.category,
            item_name=line_request.item_name,
            specification=line_request.specification,
            unit_name=line_request.unit_name,
            requested_quantity=line_request.requested_quantity,
            effective_quantity=effective_quantity,
            selected_unit_price=_ZERO,
            line_subtotal=_ZERO,
            lower_bound_subtotal=_ZERO,
            upper_bound_subtotal=_ZERO,
            is_grounded=False,
            warning_codes=tuple(warnings),
            selected_candidate_ids=(),
            selected_source_locations=(),
            formula_explanation="no_valid_unit_price_candidate",
        )

    selected_price, chosen_items, selection_warnings = _select_unit_price(
        normalized_items,
        pricing_policy.price_selection_strategy,
    )
    warnings.extend(selection_warnings)
    if any(item.is_expired for item in chosen_items):
        warnings.append("expired_quote_selected")
    has_estimated_fallback = any(
        item.original_candidate.source_kind == EvidenceSourceKind.ESTIMATED_FALLBACK for item in chosen_items
    )
    if has_estimated_fallback:
        warnings.append("estimated_fallback_used")

    all_prices = [item.normalized_unit_price for item in normalized_items]
    min_price = min(all_prices)
    max_price = max(all_prices)
    line_subtotal = _round_won(effective_quantity * selected_price)
    lower_subtotal = _round_won(effective_quantity * min_price)
    upper_subtotal = _round_won(effective_quantity * max_price)
    formula_text = (
        f"effective_qty({effective_quantity}) * selected_unit_price({selected_price}) "
        f"[{pricing_policy.price_selection_strategy.value}] = {line_subtotal}"
    )
    return EstimatedLineResult(
        line_id=line_request.line_id,
        category=line_request.category,
        item_name=line_request.item_name,
        specification=line_request.specification,
        unit_name=line_request.unit_name,
        requested_quantity=line_request.requested_quantity,
        effective_quantity=effective_quantity,
        selected_unit_price=selected_price,
        line_subtotal=line_subtotal,
        lower_bound_subtotal=lower_subtotal,
        upper_bound_subtotal=upper_subtotal,
        is_grounded=not has_estimated_fallback,
        warning_codes=tuple(warnings),
        selected_candidate_ids=tuple(item.original_candidate.candidate_id for item in chosen_items),
        selected_source_locations=tuple(item.original_candidate.source_location for item in chosen_items),
        formula_explanation=formula_text,
    )


def _compute_rollup_amounts(
    material_subtotal: Decimal,
    labor_subtotal: Decimal,
    expense_subtotal: Decimal,
    pricing_policy: PricingPolicy,
) -> tuple[Decimal, Decimal, Decimal, Decimal, Decimal, Decimal, Decimal, Decimal]:
    direct_cost = material_subtotal + labor_subtotal + expense_subtotal
    indirect_labor = _round_won(labor_subtotal * pricing_policy.indirect_labor_rate_percent / _HUNDRED)
    overhead = _round_won((direct_cost + indirect_labor) * pricing_policy.overhead_rate_percent / _HUNDRED)
    profit_base = labor_subtotal + indirect_labor + expense_subtotal + overhead
    profit = _round_won(profit_base * pricing_policy.profit_rate_percent / _HUNDRED)
    contingency_base = direct_cost + indirect_labor + overhead + profit
    contingency = _round_won(contingency_base * pricing_policy.contingency_rate_percent / _HUNDRED)
    supply_before_tax = direct_cost + indirect_labor + overhead + profit + contingency
    vat_amount = _round_won(supply_before_tax * pricing_policy.value_added_tax_rate_percent / _HUNDRED)
    grand_total = _floor_to_unit(supply_before_tax + vat_amount, pricing_policy.rounding_unit_decimal)
    return (
        direct_cost,
        indirect_labor,
        overhead,
        profit,
        contingency,
        supply_before_tax,
        vat_amount,
        grand_total,
    )


def _collect_approval_reasons(
    line_results: Sequence[EstimatedLineResult],
    grand_total: Decimal,
    pricing_policy: PricingPolicy,
) -> tuple[str, ...]:
    reasons: list[str] = []
    for line_result in line_results:
        if not line_result.is_grounded:
            reasons.append(f"ungrounded_line:{line_result.line_id}")
        if "expired_quote_selected" in line_result.warning_codes:
            reasons.append(f"expired_quote:{line_result.line_id}")
        for code in line_result.warning_codes:
            if code.startswith(("unit_conversion_missing:", "exchange_rate_missing:")):
                reasons.append(f"{code}:{line_result.line_id}")
    if (
        pricing_policy.approval_amount_threshold is not None
        and grand_total > pricing_policy.approval_amount_threshold
    ):
        reasons.append(
            f"grand_total_exceeds_threshold:{grand_total}>{pricing_policy.approval_amount_threshold}"
        )
    return tuple(reasons)


def _compute_calculation_hash(
    estimate_id: str,
    policy_id: str,
    line_results: Sequence[EstimatedLineResult],
    grand_total: Decimal,
) -> str:
    canonical_payload = {
        "estimate_id": estimate_id,
        "policy_id": policy_id,
        "grand_total": str(grand_total),
        "lines": [
            {
                "line_id": item.line_id,
                "effective_quantity": str(item.effective_quantity),
                "selected_unit_price": str(item.selected_unit_price),
                "line_subtotal": str(item.line_subtotal),
                "candidate_ids": list(item.selected_candidate_ids),
            }
            for item in line_results
        ],
    }
    encoded = json.dumps(canonical_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def compute_preliminary_estimate(
    estimate_id: str,
    estimate_title: str,
    line_requests: Sequence[EstimateLineRequest],
    pricing_policy: PricingPolicy,
) -> EstimateSummaryResult:
    """Compute a deterministic material/labor/expense preliminary estimate with 3-band totals."""
    validate_pricing_policy(pricing_policy)
    line_results = tuple(_estimate_single_line(request, pricing_policy) for request in line_requests)

    material_total = sum((item.line_subtotal for item in line_results if item.category == CostCategory.MATERIAL), _ZERO)
    labor_total = sum((item.line_subtotal for item in line_results if item.category == CostCategory.LABOR), _ZERO)
    expense_total = sum((item.line_subtotal for item in line_results if item.category == CostCategory.EXPENSE), _ZERO)

    (
        direct_cost,
        indirect_labor,
        overhead,
        profit,
        contingency,
        supply_before_tax,
        vat_amount,
        grand_total,
    ) = _compute_rollup_amounts(material_total, labor_total, expense_total, pricing_policy)

    lower_material = sum((item.lower_bound_subtotal for item in line_results if item.category == CostCategory.MATERIAL), _ZERO)
    lower_labor = sum((item.lower_bound_subtotal for item in line_results if item.category == CostCategory.LABOR), _ZERO)
    lower_expense = sum((item.lower_bound_subtotal for item in line_results if item.category == CostCategory.EXPENSE), _ZERO)
    lower_grand_total = _compute_rollup_amounts(lower_material, lower_labor, lower_expense, pricing_policy)[7]

    upper_material = sum((item.upper_bound_subtotal for item in line_results if item.category == CostCategory.MATERIAL), _ZERO)
    upper_labor = sum((item.upper_bound_subtotal for item in line_results if item.category == CostCategory.LABOR), _ZERO)
    upper_expense = sum((item.upper_bound_subtotal for item in line_results if item.category == CostCategory.EXPENSE), _ZERO)
    upper_grand_total = _compute_rollup_amounts(upper_material, upper_labor, upper_expense, pricing_policy)[7]

    approval_reasons = _collect_approval_reasons(line_results, grand_total, pricing_policy)
    calculation_hash = _compute_calculation_hash(estimate_id, pricing_policy.policy_id, line_results, grand_total)

    return EstimateSummaryResult(
        estimate_id=estimate_id,
        estimate_title=estimate_title,
        policy_id=pricing_policy.policy_id,
        policy_name=pricing_policy.policy_name,
        price_selection_strategy=pricing_policy.price_selection_strategy,
        currency_code=pricing_policy.target_currency_code,
        material_subtotal=material_total,
        labor_subtotal=labor_total,
        expense_subtotal=expense_total,
        direct_cost_subtotal=direct_cost,
        indirect_labor_amount=indirect_labor,
        overhead_amount=overhead,
        profit_amount=profit,
        contingency_amount=contingency,
        supply_amount_before_tax=supply_before_tax,
        value_added_tax_amount=vat_amount,
        grand_total_amount=grand_total,
        lower_bound_grand_total=lower_grand_total,
        upper_bound_grand_total=upper_grand_total,
        requires_human_approval=bool(approval_reasons),
        approval_reasons=approval_reasons,
        line_results=line_results,
        calculation_hash_sha256=calculation_hash,
    )


def _compute_delta_percent(baseline_value: Decimal, delta_value: Decimal) -> Decimal | None:
    if baseline_value == _ZERO:
        return None
    return ((delta_value / baseline_value) * _HUNDRED).quantize(_PERCENT_QUANT, rounding=ROUND_HALF_UP)


def compare_estimates(
    baseline_estimate: EstimateSummaryResult,
    alternative_estimate: EstimateSummaryResult,
) -> EstimateComparisonDiff:
    """Compare two preliminary estimates line-by-line and compute exact deltas and percentages."""
    alternative_by_id = {item.line_id: item for item in alternative_estimate.line_results}
    line_diffs: list[EstimateLineDiff] = []
    for base_line in baseline_estimate.line_results:
        alt_line = alternative_by_id.get(base_line.line_id)
        alt_price = alt_line.selected_unit_price if alt_line else _ZERO
        alt_subtotal = alt_line.line_subtotal if alt_line else _ZERO
        subtotal_delta = alt_subtotal - base_line.line_subtotal
        line_diffs.append(
            EstimateLineDiff(
                line_id=base_line.line_id,
                item_name=base_line.item_name,
                category=base_line.category,
                baseline_unit_price=base_line.selected_unit_price,
                alternative_unit_price=alt_price,
                baseline_subtotal=base_line.line_subtotal,
                alternative_subtotal=alt_subtotal,
                subtotal_delta=subtotal_delta,
                subtotal_delta_percent=_compute_delta_percent(base_line.line_subtotal, subtotal_delta),
            )
        )
    total_delta = alternative_estimate.grand_total_amount - baseline_estimate.grand_total_amount
    return EstimateComparisonDiff(
        baseline_estimate_id=baseline_estimate.estimate_id,
        alternative_estimate_id=alternative_estimate.estimate_id,
        baseline_policy_name=baseline_estimate.policy_name,
        alternative_policy_name=alternative_estimate.policy_name,
        baseline_grand_total=baseline_estimate.grand_total_amount,
        alternative_grand_total=alternative_estimate.grand_total_amount,
        grand_total_delta=total_delta,
        grand_total_delta_percent=_compute_delta_percent(baseline_estimate.grand_total_amount, total_delta),
        line_diffs=tuple(line_diffs),
    )
