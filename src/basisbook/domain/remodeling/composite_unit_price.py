# ---
# title: basisbook.domain.remodeling.composite_unit_price
# description: '호텔 리모델링 건축·실내건축 일위대가 산출, 조달청 제비율 적산, 영업중단 기회비용 계산 및 예산 최적화 어댑터'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 호텔 리모델링 공종(철거·석고보드·방수·타일·도장 등)의 단위 면적당 일위대가와
#   조달청 제비율(재료비 제외 이윤·2026 사회보험료·산업안전보건관리비) 및 휴업 객실 기회비용을
#   0원 오차 Decimal로 계산하고, 미검증 품셈 레시피에 사람 승인 플래그를 강제한다.
# [동작] 입력: CompositeRateRecipe 목록, 수량, PublicLaborRateEntry 테이블, PpsConstructionOverheadPolicy ->
#   처리: 일위대가 분해 -> 직접 재료/노무/경비 합산 -> 조달청 제비율·사회보험·이윤(재료비 제외)·부가가치세·절사 산출 ->
#   출력: RemodelingCostSummary 및 BudgetOptimizer용 ProcurementOption 변환.
# [확인] tests/unit/test_hotel_budget_and_remodeling.py (TEST-105, TEST-106).
# [한계] 공식 한국건설기술연구원 표준품셈 정형(CSV/JSON/YAML) 검증표에서 적재하지 않은 예시 품셈은 is_verified_official_pumsem=False로 표시되어 사람 검토를 강제한다.

"""Composite unit price (일위대가) and PPS overhead engine for hotel remodeling."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal

from basisbook.domain.budget_optimizer.models import ProcurementOption
from basisbook.domain.remodeling.korea_public_rates import (
    KOREA_CAK_2026_H2_LABOR_RATES,
    PpsConstructionOverheadPolicy,
    PublicLaborRateEntry,
)

_ZERO = Decimal("0")
_ONE = Decimal("1")
_HUNDRED = Decimal("100")


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE, rounding=ROUND_HALF_UP)


def _floor_to_unit(amount: Decimal, rounding_unit: Decimal) -> Decimal:
    if rounding_unit <= _ZERO:
        return _round_won(amount)
    return (amount / rounding_unit).to_integral_value(rounding=ROUND_DOWN) * rounding_unit


@dataclass(frozen=True, slots=True)
class MaterialComponentInput:
    """Material portion inside 1 unit of a composite remodeling work item."""

    material_name: str
    quantity_per_work_unit: Decimal
    unit_price_krw: Decimal
    loss_rate_percent: Decimal = Decimal("0")
    source_reference: str = ""


@dataclass(frozen=True, slots=True)
class LaborComponentInput:
    """Labor portion (worker-days per 1 unit of work) referencing a published trade code."""

    trade_code: str
    worker_days_per_work_unit: Decimal
    field_surcharge_percent: Decimal = Decimal("0")
    source_reference: str = ""


@dataclass(frozen=True, slots=True)
class ExpenseComponentInput:
    """Direct equipment, disposal, or small-tool expense inside 1 unit of work."""

    expense_name: str
    fixed_cost_per_work_unit_krw: Decimal = Decimal("0")
    labor_cost_ratio_percent: Decimal = Decimal("0")
    source_reference: str = ""


@dataclass(frozen=True, slots=True)
class CompositeRateRecipe:
    """Recipe defining 1 work unit (e.g. 1 m2 gypsum wall, 1 m2 bathroom tile) for hotel remodeling."""

    recipe_id: str
    work_item_name: str
    work_category: str
    unit_name: str
    materials: tuple[MaterialComponentInput, ...]
    labors: tuple[LaborComponentInput, ...]
    expenses: tuple[ExpenseComponentInput, ...]
    source_reference: str
    is_verified_official_pumsem: bool = False


@dataclass(frozen=True, slots=True)
class CompositeUnitPriceBreakdown:
    """Computed material/labor/expense breakdown for 1 unit of remodeling work."""

    recipe_id: str
    work_item_name: str
    unit_name: str
    material_unit_cost_krw: Decimal
    labor_unit_cost_krw: Decimal
    expense_unit_cost_krw: Decimal
    total_unit_cost_krw: Decimal
    is_verified_official_pumsem: bool
    source_reference: str


@dataclass(frozen=True, slots=True)
class RemodelingProjectLine:
    """Single quantity takeoff line for a hotel room or common-area remodeling scope."""

    line_id: str
    zone_label: str
    recipe: CompositeRateRecipe
    quantity: Decimal


@dataclass(frozen=True, slots=True)
class RemodelingLineEstimate:
    """Computed totals for one remodeling scope line."""

    line_id: str
    zone_label: str
    work_item_name: str
    unit_name: str
    quantity: Decimal
    unit_breakdown: CompositeUnitPriceBreakdown
    material_subtotal_krw: Decimal
    labor_subtotal_krw: Decimal
    expense_subtotal_krw: Decimal
    line_direct_subtotal_krw: Decimal


@dataclass(frozen=True, slots=True)
class RemodelingCostSummary:
    """Full hotel remodeling cost breakdown following 2026 PPS building cost-rate rules."""

    project_id: str
    project_title: str
    overhead_policy_id: str
    direct_material_krw: Decimal
    direct_labor_krw: Decimal
    direct_expense_krw: Decimal
    indirect_labor_krw: Decimal
    total_labor_krw: Decimal
    health_insurance_krw: Decimal
    national_pension_krw: Decimal
    long_term_care_krw: Decimal
    industrial_safety_krw: Decimal
    other_expense_krw: Decimal
    total_expense_krw: Decimal
    net_construction_cost_krw: Decimal
    general_admin_krw: Decimal
    profit_krw: Decimal
    supply_amount_before_tax_krw: Decimal
    value_added_tax_krw: Decimal
    construction_grand_total_krw: Decimal
    room_closure_opportunity_cost_krw: Decimal
    total_economic_impact_krw: Decimal
    line_estimates: tuple[RemodelingLineEstimate, ...]
    requires_human_approval: bool
    approval_reasons: tuple[str, ...]
    calculation_hash_sha256: str


def compute_composite_unit_price(
    recipe: CompositeRateRecipe,
    labor_rates: Mapping[str, PublicLaborRateEntry] | None = None,
) -> CompositeUnitPriceBreakdown:
    """Compute 1-unit composite cost (material + labor + direct expense) in exact Decimal."""
    active_rates = labor_rates or KOREA_CAK_2026_H2_LABOR_RATES

    material_unit = _ZERO
    for material_item in recipe.materials:
        effective_qty = material_item.quantity_per_work_unit * (_ONE + (material_item.loss_rate_percent / _HUNDRED))
        material_unit += effective_qty * material_item.unit_price_krw
    material_unit = _round_won(material_unit)

    labor_unit = _ZERO
    for labor_item in recipe.labors:
        if labor_item.trade_code not in active_rates:
            raise KeyError(f"Unknown trade_code in labor rates: {labor_item.trade_code}")
        daily_wage = active_rates[labor_item.trade_code].daily_wage_krw
        surcharge_factor = _ONE + (labor_item.field_surcharge_percent / _HUNDRED)
        labor_unit += labor_item.worker_days_per_work_unit * daily_wage * surcharge_factor
    labor_unit = _round_won(labor_unit)

    expense_unit = _ZERO
    for expense_item in recipe.expenses:
        expense_unit += expense_item.fixed_cost_per_work_unit_krw
        if expense_item.labor_cost_ratio_percent > _ZERO:
            expense_unit += labor_unit * (expense_item.labor_cost_ratio_percent / _HUNDRED)
    expense_unit = _round_won(expense_unit)

    return CompositeUnitPriceBreakdown(
        recipe_id=recipe.recipe_id,
        work_item_name=recipe.work_item_name,
        unit_name=recipe.unit_name,
        material_unit_cost_krw=material_unit,
        labor_unit_cost_krw=labor_unit,
        expense_unit_cost_krw=expense_unit,
        total_unit_cost_krw=material_unit + labor_unit + expense_unit,
        is_verified_official_pumsem=recipe.is_verified_official_pumsem,
        source_reference=recipe.source_reference,
    )


def compute_remodeling_estimate(
    project_id: str,
    project_title: str,
    project_lines: Sequence[RemodelingProjectLine],
    overhead_policy: PpsConstructionOverheadPolicy,
    *,
    labor_rates: Mapping[str, PublicLaborRateEntry] | None = None,
    closed_room_count: int = 0,
    average_daily_room_revenue_krw: Decimal = _ZERO,
    construction_days: int = 0,
) -> RemodelingCostSummary:
    """Compute hotel remodeling construction estimate under 2026 PPS rules plus closure impact."""
    line_estimates: list[RemodelingLineEstimate] = []
    approval_reasons: list[str] = []

    for project_line in project_lines:
        if project_line.quantity < _ZERO:
            raise ValueError(f"Negative quantity for remodeling line {project_line.line_id}")
        breakdown = compute_composite_unit_price(project_line.recipe, labor_rates=labor_rates)
        if not breakdown.is_verified_official_pumsem:
            approval_reasons.append(f"unverified_pumsem_recipe:{project_line.recipe.recipe_id}")
        mat_sub = _round_won(breakdown.material_unit_cost_krw * project_line.quantity)
        lab_sub = _round_won(breakdown.labor_unit_cost_krw * project_line.quantity)
        exp_sub = _round_won(breakdown.expense_unit_cost_krw * project_line.quantity)
        line_estimates.append(
            RemodelingLineEstimate(
                line_id=project_line.line_id,
                zone_label=project_line.zone_label,
                work_item_name=breakdown.work_item_name,
                unit_name=breakdown.unit_name,
                quantity=project_line.quantity,
                unit_breakdown=breakdown,
                material_subtotal_krw=mat_sub,
                labor_subtotal_krw=lab_sub,
                expense_subtotal_krw=exp_sub,
                line_direct_subtotal_krw=mat_sub + lab_sub + exp_sub,
            )
        )

    direct_material = sum((item.material_subtotal_krw for item in line_estimates), _ZERO)
    direct_labor = sum((item.labor_subtotal_krw for item in line_estimates), _ZERO)
    direct_expense = sum((item.expense_subtotal_krw for item in line_estimates), _ZERO)

    indirect_labor = _round_won(direct_labor * overhead_policy.indirect_labor_rate_percent / _HUNDRED)
    total_labor = direct_labor + indirect_labor

    health_insurance = _round_won(direct_labor * overhead_policy.health_insurance_rate_percent / _HUNDRED)
    national_pension = _round_won(direct_labor * overhead_policy.national_pension_rate_percent / _HUNDRED)
    long_term_care = _round_won(health_insurance * overhead_policy.long_term_care_of_health_percent / _HUNDRED)
    industrial_safety = _round_won(
        (direct_material + direct_labor) * overhead_policy.industrial_safety_rate_percent / _HUNDRED
    )
    other_expense = _round_won(
        (direct_material + total_labor) * overhead_policy.other_expense_rate_percent / _HUNDRED
    )
    total_expense = (
        direct_expense
        + health_insurance
        + national_pension
        + long_term_care
        + industrial_safety
        + other_expense
    )

    net_construction_cost = direct_material + total_labor + total_expense
    general_admin = _round_won(net_construction_cost * overhead_policy.general_admin_rate_percent / _HUNDRED)
    # PPS rule: material cost is excluded from profit base.
    profit = _round_won((total_labor + total_expense + general_admin) * overhead_policy.profit_rate_percent / _HUNDRED)
    supply_before_tax = net_construction_cost + general_admin + profit
    vat_amount = _round_won(supply_before_tax * overhead_policy.value_added_tax_rate_percent / _HUNDRED)
    grand_total = _floor_to_unit(supply_before_tax + vat_amount, overhead_policy.rounding_unit_decimal)

    closure_opportunity_cost = _round_won(
        Decimal(closed_room_count) * average_daily_room_revenue_krw * Decimal(construction_days)
    )
    total_economic_impact = grand_total + closure_opportunity_cost

    hash_payload = {
        "project_id": project_id,
        "policy_id": overhead_policy.policy_id,
        "grand_total": str(grand_total),
        "lines": [(item.line_id, str(item.quantity), str(item.line_direct_subtotal_krw)) for item in line_estimates],
    }
    calc_hash = hashlib.sha256(json.dumps(hash_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()

    return RemodelingCostSummary(
        project_id=project_id,
        project_title=project_title,
        overhead_policy_id=overhead_policy.policy_id,
        direct_material_krw=direct_material,
        direct_labor_krw=direct_labor,
        direct_expense_krw=direct_expense,
        indirect_labor_krw=indirect_labor,
        total_labor_krw=total_labor,
        health_insurance_krw=health_insurance,
        national_pension_krw=national_pension,
        long_term_care_krw=long_term_care,
        industrial_safety_krw=industrial_safety,
        other_expense_krw=other_expense,
        total_expense_krw=total_expense,
        net_construction_cost_krw=net_construction_cost,
        general_admin_krw=general_admin,
        profit_krw=profit,
        supply_amount_before_tax_krw=supply_before_tax,
        value_added_tax_krw=vat_amount,
        construction_grand_total_krw=grand_total,
        room_closure_opportunity_cost_krw=closure_opportunity_cost,
        total_economic_impact_krw=total_economic_impact,
        line_estimates=tuple(line_estimates),
        requires_human_approval=bool(approval_reasons),
        approval_reasons=tuple(approval_reasons),
        calculation_hash_sha256=calc_hash,
    )


def remodeling_summary_to_procurement_option(
    summary: RemodelingCostSummary,
    *,
    option_id: str,
    option_label: str,
    value_multiplier: Decimal = _ONE,
    include_closure_opportunity_cost: bool = False,
) -> ProcurementOption:
    """Convert a hotel remodeling estimate into an option for the budget knapsack optimizer."""
    cost_krw = (
        summary.total_economic_impact_krw
        if include_closure_opportunity_cost
        else summary.construction_grand_total_krw
    )
    return ProcurementOption(
        option_id=option_id,
        option_label=option_label,
        total_cost_krw=cost_krw,
        value_multiplier=value_multiplier,
        is_grounded=not summary.requires_human_approval,
        estimate_hash_sha256=summary.calculation_hash_sha256,
        option_notes=(
            f"공사비 {summary.construction_grand_total_krw:,.0f}원 / "
            f"휴업기회비용 {summary.room_closure_opportunity_cost_krw:,.0f}원"
        ),
    )
