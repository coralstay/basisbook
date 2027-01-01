# ---
# title: basisbook.domain.valuation.engine
# description: 'Tier 1 5종 + Tier 2 4종 다중 가치평가·러시모어 분리(UC-22) 및 3모드·리파이낸싱 3중 제약·목표 IRR 입찰가 역산(UC-50) 엔진'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 호텔·실물자산 거래 및 리파이낸싱 시 9종 참고 가치 범위와 러시모어 순수 부동산 분리, 평가 목적 3모드(시장가치·
#   K-IFRS 1113·K-IFRS 1036) 경계, LTV/DSCR/Debt Yield 3중 제약, 목표 세후 IRR 입찰가를 결정론적으로 계산한다.
# [동작] simulate_multi_method_valuation: 10년 DCF·직접환원·거래사례·원가법·러시모어 분리 + 잔여토지·최유효이용·GIM·객실당 범위 + 민감도표.
#   evaluate_refinancing_and_target_irr_bid: 3모드 강제, 리파이낸싱 3중 제약 최솟값, 결정론적 1차원 이분탐색 입찰가 역산.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 POST /api/v1/valuation/*.
# [한계] 참고 시뮬레이션 범위이며 대외 법정 가치 확정 문서를 대체하지 않는다.

"""Pure stdlib 9-method hospitality valuation (UC-22) and 3-mode refinancing/IRR bid engine (UC-50)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

_ONE_WON = Decimal("1")
_TWO_DECIMAL = Decimal("0.01")
_HUNDRED = Decimal("100")
_SENSITIVITY_SHIFTS_PERCENT: tuple[Decimal, ...] = (Decimal("-0.50"), Decimal("0.00"), Decimal("0.50"))
_MAX_KIFRS_1036_YEARS = 5
_SOLVER_ITERATIONS = 64


class ValuationPurposeMode(StrEnum):
    """Three mutually incompatible valuation modes enforced without cross-mixing (UC-50)."""

    MARKET_VALUE = "market_value"
    KIFRS_1113_FAIR_VALUE = "kifrs_1113_fair_value"
    KIFRS_1036_VALUE_IN_USE = "kifrs_1036_value_in_use"


@dataclass(frozen=True, slots=True)
class MultiMethodValuationInput:
    """Inputs for Tier 1 (5 methods) and Tier 2 (4 bands) multi-method simulation (UC-22)."""

    property_name: str
    room_count: int
    stabilized_annual_noi_krw: Decimal
    annual_noi_growth_percent: Decimal = Decimal("2.50")
    going_in_cap_rate_percent: Decimal = Decimal("6.00")
    terminal_cap_rate_percent: Decimal = Decimal("6.50")
    discount_rate_percent: Decimal = Decimal("8.50")
    holding_period_years: int = 10
    selling_cost_percent: Decimal = Decimal("2.00")
    comparable_price_per_key_krw: Decimal = Decimal("280000000")
    land_value_krw: Decimal = Decimal("12000000000")
    replacement_construction_cost_krw: Decimal = Decimal("24000000000")
    physical_depreciation_percent: Decimal = Decimal("15.00")
    ff_and_e_value_krw: Decimal = Decimal("2500000000")
    annual_gross_revenue_krw: Decimal = Decimal("9000000000")
    gross_income_multiplier: Decimal = Decimal("4.20")
    management_and_brand_fee_deduction_krw: Decimal = Decimal("350000000")
    alternative_use_floor_value_krw: Decimal = Decimal("18000000000")
    development_total_cost_krw: Decimal = Decimal("26000000000")


@dataclass(frozen=True, slots=True)
class CapRateSensitivityRow:
    """Direct capitalization sensitivity row for cap-rate shift analysis (UC-22)."""

    cap_rate_shift_percent_points: Decimal
    applied_cap_rate_percent: Decimal
    direct_cap_reference_value_krw: Decimal
    per_key_reference_value_krw: Decimal


@dataclass(frozen=True, slots=True)
class MultiMethodValuationReport:
    """Tier 1 (5) + Tier 2 (4) reference valuation bands and Rushmore separation report (UC-22)."""

    property_name: str
    room_count: int
    dcf_10yr_reference_value_krw: Decimal
    direct_capitalization_reference_value_krw: Decimal
    sales_comparison_reference_value_krw: Decimal
    replacement_cost_reference_value_krw: Decimal
    rushmore_going_concern_value_krw: Decimal
    rushmore_pure_real_estate_value_krw: Decimal
    rushmore_business_and_ffe_value_krw: Decimal
    residual_land_value_krw: Decimal
    highest_and_best_use_floor_krw: Decimal
    gross_income_multiplier_value_krw: Decimal
    per_key_low_krw: Decimal
    per_key_median_krw: Decimal
    per_key_high_krw: Decimal
    reference_value_low_krw: Decimal
    reference_value_median_krw: Decimal
    reference_value_high_krw: Decimal
    cap_rate_sensitivity: tuple[CapRateSensitivityRow, ...]
    deterministic_hash_sha256: str


@dataclass(frozen=True, slots=True)
class RefinancingAndBidInput:
    """Inputs for 3-mode valuation rules, refinancing triple constraint, and target-IRR bid solver (UC-50)."""

    property_name: str
    valuation_mode: ValuationPurposeMode
    stabilized_annual_noi_krw: Decimal
    reference_property_value_krw: Decimal
    max_ltv_percent: Decimal = Decimal("65.00")
    min_dscr_ratio: Decimal = Decimal("1.30")
    min_debt_yield_percent: Decimal = Decimal("8.00")
    debt_annual_interest_percent: Decimal = Decimal("5.50")
    debt_amortization_years: int = 20
    target_after_tax_irr_percent: Decimal = Decimal("12.00")
    annual_noi_growth_percent: Decimal = Decimal("2.50")
    holding_period_years: int = 5
    exit_cap_rate_percent: Decimal = Decimal("6.50")
    selling_cost_percent: Decimal = Decimal("2.00")
    effective_tax_rate_percent: Decimal = Decimal("22.00")
    bid_ltv_percent: Decimal = Decimal("60.00")


@dataclass(frozen=True, slots=True)
class RefinancingAndBidReport:
    """3-mode enforcement summary, binding refinancing limit, and target-IRR solved bid price (UC-50)."""

    property_name: str
    valuation_mode: ValuationPurposeMode
    applied_holding_years: int
    applied_selling_cost_percent: Decimal
    enhancement_capex_excluded: bool
    mode_boundary_note: str
    max_debt_by_ltv_krw: Decimal
    max_debt_by_dscr_krw: Decimal
    max_debt_by_debt_yield_krw: Decimal
    binding_max_loan_krw: Decimal
    binding_constraint_name: str
    implied_ltv_at_binding_percent: Decimal
    implied_dscr_at_binding_ratio: Decimal
    implied_debt_yield_at_binding_percent: Decimal
    solved_target_irr_bid_price_krw: Decimal
    solved_bid_equity_required_krw: Decimal
    solved_bid_debt_amount_krw: Decimal
    verification_npv_at_target_irr_krw: Decimal
    deterministic_hash_sha256: str


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _round_two(amount: Decimal) -> Decimal:
    return amount.quantize(_TWO_DECIMAL, rounding=ROUND_HALF_UP)


def _compute_sha256(payload: dict[str, object]) -> str:
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _compute_dcf_value(
    stabilized_noi_krw: Decimal,
    noi_growth_percent: Decimal,
    discount_rate_percent: Decimal,
    terminal_cap_rate_percent: Decimal,
    holding_years: int,
    selling_cost_percent: Decimal,
) -> Decimal:
    growth_factor = Decimal("1") + (noi_growth_percent / _HUNDRED)
    discount_factor_base = Decimal("1") + (discount_rate_percent / _HUNDRED)
    terminal_cap = terminal_cap_rate_percent / _HUNDRED
    net_sale_ratio = Decimal("1") - (selling_cost_percent / _HUNDRED)

    present_value_sum = Decimal("0")
    projected_noi = stabilized_noi_krw
    for year_index in range(1, holding_years + 1):
        if year_index > 1:
            projected_noi *= growth_factor
        present_value_sum += projected_noi / (discount_factor_base**year_index)

    terminal_year_next_noi = projected_noi * growth_factor
    gross_reversion_value = terminal_year_next_noi / terminal_cap
    net_reversion_value = gross_reversion_value * net_sale_ratio
    present_value_reversion = net_reversion_value / (discount_factor_base**holding_years)
    return _round_won(present_value_sum + present_value_reversion)


def _build_cap_rate_sensitivity(
    stabilized_noi_krw: Decimal,
    base_cap_rate_percent: Decimal,
    room_count: int,
) -> tuple[CapRateSensitivityRow, ...]:
    rows: list[CapRateSensitivityRow] = []
    for shift in _SENSITIVITY_SHIFTS_PERCENT:
        applied_cap = max(Decimal("1.00"), base_cap_rate_percent + shift)
        direct_value = _round_won(stabilized_noi_krw / (applied_cap / _HUNDRED))
        rows.append(
            CapRateSensitivityRow(
                cap_rate_shift_percent_points=shift,
                applied_cap_rate_percent=_round_two(applied_cap),
                direct_cap_reference_value_krw=direct_value,
                per_key_reference_value_krw=_round_won(direct_value / Decimal(room_count)),
            )
        )
    return tuple(rows)


def simulate_multi_method_valuation(
    valuation_input: MultiMethodValuationInput,
) -> MultiMethodValuationReport:
    """Compute Tier 1 (5) + Tier 2 (4) reference valuation bands and Rushmore separation (UC-22)."""
    if valuation_input.room_count <= 0 or valuation_input.stabilized_annual_noi_krw <= Decimal("0"):
        raise ValueError("room_count and stabilized_annual_noi_krw must be positive.")
    if valuation_input.going_in_cap_rate_percent <= Decimal("0") or valuation_input.terminal_cap_rate_percent <= Decimal("0"):
        raise ValueError("Capitalization rates must be positive.")

    dcf_value = _compute_dcf_value(
        valuation_input.stabilized_annual_noi_krw,
        valuation_input.annual_noi_growth_percent,
        valuation_input.discount_rate_percent,
        valuation_input.terminal_cap_rate_percent,
        valuation_input.holding_period_years,
        valuation_input.selling_cost_percent,
    )
    going_in_cap = valuation_input.going_in_cap_rate_percent / _HUNDRED
    direct_cap_value = _round_won(valuation_input.stabilized_annual_noi_krw / going_in_cap)
    sales_comp_value = _round_won(Decimal(valuation_input.room_count) * valuation_input.comparable_price_per_key_krw)
    depreciated_building = valuation_input.replacement_construction_cost_krw * (
        Decimal("1") - (valuation_input.physical_depreciation_percent / _HUNDRED)
    )
    replacement_cost_value = _round_won(valuation_input.land_value_krw + depreciated_building)

    rushmore_going_concern = direct_cap_value
    pure_real_estate_noi = max(
        Decimal("0"),
        valuation_input.stabilized_annual_noi_krw - valuation_input.management_and_brand_fee_deduction_krw,
    )
    rushmore_pure_real_estate = _round_won(
        max(Decimal("0"), (pure_real_estate_noi / going_in_cap) - valuation_input.ff_and_e_value_krw)
    )
    rushmore_business_and_ffe = _round_won(max(Decimal("0"), rushmore_going_concern - rushmore_pure_real_estate))

    residual_land = _round_won(max(Decimal("0"), direct_cap_value - valuation_input.development_total_cost_krw))
    hbu_floor = _round_won(max(valuation_input.alternative_use_floor_value_krw, residual_land))
    gim_value = _round_won(valuation_input.annual_gross_revenue_krw * valuation_input.gross_income_multiplier)

    tier1_sorted = sorted([
        dcf_value,
        direct_cap_value,
        sales_comp_value,
        replacement_cost_value,
        rushmore_pure_real_estate,
    ])
    low_value = tier1_sorted[0]
    median_value = tier1_sorted[2]
    high_value = tier1_sorted[-1]
    room_decimal = Decimal(valuation_input.room_count)
    sensitivity_rows = _build_cap_rate_sensitivity(
        valuation_input.stabilized_annual_noi_krw,
        valuation_input.going_in_cap_rate_percent,
        valuation_input.room_count,
    )

    digest = _compute_sha256({
        "property_name": valuation_input.property_name,
        "dcf_value": str(dcf_value),
        "direct_cap_value": str(direct_cap_value),
        "rushmore_pure_real_estate": str(rushmore_pure_real_estate),
        "median_value": str(median_value),
    })
    return MultiMethodValuationReport(
        property_name=valuation_input.property_name,
        room_count=valuation_input.room_count,
        dcf_10yr_reference_value_krw=dcf_value,
        direct_capitalization_reference_value_krw=direct_cap_value,
        sales_comparison_reference_value_krw=sales_comp_value,
        replacement_cost_reference_value_krw=replacement_cost_value,
        rushmore_going_concern_value_krw=rushmore_going_concern,
        rushmore_pure_real_estate_value_krw=rushmore_pure_real_estate,
        rushmore_business_and_ffe_value_krw=rushmore_business_and_ffe,
        residual_land_value_krw=residual_land,
        highest_and_best_use_floor_krw=hbu_floor,
        gross_income_multiplier_value_krw=gim_value,
        per_key_low_krw=_round_won(low_value / room_decimal),
        per_key_median_krw=_round_won(median_value / room_decimal),
        per_key_high_krw=_round_won(high_value / room_decimal),
        reference_value_low_krw=low_value,
        reference_value_median_krw=median_value,
        reference_value_high_krw=high_value,
        cap_rate_sensitivity=sensitivity_rows,
        deterministic_hash_sha256=digest,
    )


def _resolve_mode_constraints(
    request: RefinancingAndBidInput,
) -> tuple[int, Decimal, bool, str]:
    if request.valuation_mode == ValuationPurposeMode.KIFRS_1113_FAIR_VALUE:
        return (
            request.holding_period_years,
            Decimal("0.00"),
            False,
            "K-IFRS 1113 공정가치 모드: 거래원가(매각수수료) 0% 적용, 타 평가 모드 결과와 혼합 금지.",
        )
    if request.valuation_mode == ValuationPurposeMode.KIFRS_1036_VALUE_IN_USE:
        capped_years = min(request.holding_period_years, _MAX_KIFRS_1036_YEARS)
        return (
            capped_years,
            request.selling_cost_percent,
            True,
            "K-IFRS 1036 사용가치 모드: 명시적 현금흐름 최대 5년 제한·성능개선 자본적지출 제외·세전 기준.",
        )
    return (
        request.holding_period_years,
        request.selling_cost_percent,
        False,
        "시장가치 참고 시뮬레이션 모드: 매각비용 차감 반영, 타 회계기준 모드 결과와 혼합 금지.",
    )


def _compute_annual_debt_constant(annual_interest_percent: Decimal, amortization_years: int) -> Decimal:
    annual_rate = annual_interest_percent / _HUNDRED
    if amortization_years <= 0:
        return annual_rate
    if annual_rate == Decimal("0"):
        return Decimal("1") / Decimal(amortization_years)
    compound = (Decimal("1") + annual_rate) ** amortization_years
    return (annual_rate * compound) / (compound - Decimal("1"))


def _evaluate_equity_npv_for_bid(
    candidate_bid_price_krw: Decimal,
    request: RefinancingAndBidInput,
    applied_years: int,
    applied_selling_cost_percent: Decimal,
) -> Decimal:
    ltv_ratio = request.bid_ltv_percent / _HUNDRED
    debt_amount = candidate_bid_price_krw * ltv_ratio
    initial_equity = candidate_bid_price_krw - debt_amount
    annual_interest = debt_amount * (request.debt_annual_interest_percent / _HUNDRED)
    tax_ratio = (
        Decimal("0")
        if request.valuation_mode == ValuationPurposeMode.KIFRS_1036_VALUE_IN_USE
        else request.effective_tax_rate_percent / _HUNDRED
    )
    growth_factor = Decimal("1") + (request.annual_noi_growth_percent / _HUNDRED)
    target_discount_base = Decimal("1") + (request.target_after_tax_irr_percent / _HUNDRED)

    equity_npv = -initial_equity
    projected_noi = request.stabilized_annual_noi_krw
    for year_index in range(1, applied_years + 1):
        if year_index > 1:
            projected_noi *= growth_factor
        pre_tax_cashflow = projected_noi - annual_interest
        tax_due = max(Decimal("0"), pre_tax_cashflow) * tax_ratio
        after_tax_cashflow = pre_tax_cashflow - tax_due
        equity_npv += after_tax_cashflow / (target_discount_base**year_index)

    exit_next_noi = projected_noi * growth_factor
    gross_exit_price = exit_next_noi / (request.exit_cap_rate_percent / _HUNDRED)
    net_exit_price = gross_exit_price * (Decimal("1") - (applied_selling_cost_percent / _HUNDRED))
    capital_gain = max(Decimal("0"), net_exit_price - candidate_bid_price_krw)
    exit_equity_proceeds = net_exit_price - debt_amount - (capital_gain * tax_ratio)
    equity_npv += exit_equity_proceeds / (target_discount_base**applied_years)
    return equity_npv


def _solve_target_irr_bid_price(
    request: RefinancingAndBidInput,
    applied_years: int,
    applied_selling_cost_percent: Decimal,
) -> tuple[Decimal, Decimal]:
    low_bid = Decimal("1000000")
    high_bid = max(request.reference_property_value_krw * Decimal("3"), Decimal("1000000000000"))
    for _step in range(_SOLVER_ITERATIONS):
        mid_bid = (low_bid + high_bid) / Decimal("2")
        mid_npv = _evaluate_equity_npv_for_bid(mid_bid, request, applied_years, applied_selling_cost_percent)
        if mid_npv > Decimal("0"):
            low_bid = mid_bid
        else:
            high_bid = mid_bid
        if (high_bid - low_bid) <= Decimal("1"):
            break
    solved_bid = _round_won((low_bid + high_bid) / Decimal("2"))
    verification_npv = _round_won(
        _evaluate_equity_npv_for_bid(solved_bid, request, applied_years, applied_selling_cost_percent)
    )
    return solved_bid, verification_npv


def evaluate_refinancing_and_target_irr_bid(
    request: RefinancingAndBidInput,
) -> RefinancingAndBidReport:
    """Enforce 3 valuation modes, compute LTV/DSCR/Debt Yield limits, and solve target-IRR bid price (UC-50)."""
    if request.stabilized_annual_noi_krw <= Decimal("0") or request.reference_property_value_krw <= Decimal("0"):
        raise ValueError("stabilized_annual_noi_krw and reference_property_value_krw must be positive.")
    if request.exit_cap_rate_percent <= Decimal("0") or request.min_dscr_ratio <= Decimal("0"):
        raise ValueError("exit_cap_rate_percent and min_dscr_ratio must be positive.")

    applied_years, applied_selling_cost, enhancement_excluded, mode_note = _resolve_mode_constraints(request)
    debt_constant = _compute_annual_debt_constant(
        request.debt_annual_interest_percent,
        request.debt_amortization_years,
    )
    max_debt_ltv = _round_won(request.reference_property_value_krw * (request.max_ltv_percent / _HUNDRED))
    max_debt_dscr = _round_won((request.stabilized_annual_noi_krw / request.min_dscr_ratio) / debt_constant)
    max_debt_yield = _round_won(request.stabilized_annual_noi_krw / (request.min_debt_yield_percent / _HUNDRED))

    constraints = [
        ("LTV", max_debt_ltv),
        ("DSCR", max_debt_dscr),
        ("DEBT_YIELD", max_debt_yield),
    ]
    binding_name, binding_loan = min(constraints, key=lambda pair: pair[1])
    implied_ltv = _round_two((binding_loan / request.reference_property_value_krw) * _HUNDRED)
    implied_debt_service = binding_loan * debt_constant
    implied_dscr = (
        _round_two(request.stabilized_annual_noi_krw / implied_debt_service)
        if implied_debt_service > Decimal("0")
        else Decimal("0.00")
    )
    implied_debt_yield = (
        _round_two((request.stabilized_annual_noi_krw / binding_loan) * _HUNDRED)
        if binding_loan > Decimal("0")
        else Decimal("0.00")
    )

    solved_bid, verification_npv = _solve_target_irr_bid_price(request, applied_years, applied_selling_cost)
    solved_debt = _round_won(solved_bid * (request.bid_ltv_percent / _HUNDRED))
    solved_equity = _round_won(solved_bid - solved_debt)

    digest = _compute_sha256({
        "property_name": request.property_name,
        "valuation_mode": request.valuation_mode.value,
        "binding_constraint_name": binding_name,
        "binding_max_loan_krw": str(binding_loan),
        "solved_target_irr_bid_price_krw": str(solved_bid),
    })
    return RefinancingAndBidReport(
        property_name=request.property_name,
        valuation_mode=request.valuation_mode,
        applied_holding_years=applied_years,
        applied_selling_cost_percent=_round_two(applied_selling_cost),
        enhancement_capex_excluded=enhancement_excluded,
        mode_boundary_note=mode_note,
        max_debt_by_ltv_krw=max_debt_ltv,
        max_debt_by_dscr_krw=max_debt_dscr,
        max_debt_by_debt_yield_krw=max_debt_yield,
        binding_max_loan_krw=binding_loan,
        binding_constraint_name=binding_name,
        implied_ltv_at_binding_percent=implied_ltv,
        implied_dscr_at_binding_ratio=implied_dscr,
        implied_debt_yield_at_binding_percent=implied_debt_yield,
        solved_target_irr_bid_price_krw=solved_bid,
        solved_bid_equity_required_krw=solved_equity,
        solved_bid_debt_amount_krw=solved_debt,
        verification_npv_at_target_irr_krw=verification_npv,
        deterministic_hash_sha256=digest,
    )
