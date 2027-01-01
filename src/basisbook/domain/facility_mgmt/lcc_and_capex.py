# ---
# title: basisbook.domain.facility_mgmt.lcc_and_capex
# description: 'ISO 41001/55001/15686-5 15~30년 설비 생애주기비용(LCC: NPV·EUAC)(UC-19) 및 다년 CAPEX 투자 순위(UC-44) 엔진'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 노후 냉동기·보일러·승강기의 수리 유지 대 선제 교체 판단과 3~15년 다년 설비·리모델링 CAPEX 투자는
#   단기 1년 OPEX 배낭 최적화로 풀면 왜곡되므로, 화폐시간가치(NPV·EUAC·IRR·Yield on Cost)로 분리 평가한다.
# [동작] compare_equipment_lifecycle_cost: 수리 유지 대 교체 15~30년 NPV·EUAC·절감액 비교.
#   rank_multiyear_capex_projects: 다년 현금흐름 NPV·순수 이분법 IRR·Yield on Cost·회수기간 산출 및 순위화.
# [확인] tests/unit/test_stage2_field_domains.py 및 POST /api/v1/facility/*.
# [한계] 설비 잔존 수명 및 에너지 절감률 실측은 기술사 진단 자료를 입력 근거로 삼는다.

"""Pure stdlib ISO 15686-5 equipment LCC (UC-19) and multi-year CAPEX ranking (UC-44)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_ONE_WON = Decimal("1")
_TWO_DECIMALS = Decimal("0.01")
_HUNDRED = Decimal("100")


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _round_two(value: Decimal) -> Decimal:
    return value.quantize(_TWO_DECIMALS, rounding=ROUND_HALF_UP)


def _pv_annuity_factor(discount_rate: Decimal, years: int) -> Decimal:
    if discount_rate == Decimal("0"):
        return Decimal(years)
    one_plus_r = Decimal("1") + discount_rate
    return (Decimal("1") - (one_plus_r ** (-years))) / discount_rate


def _npv_of_cashflows(initial_outflow: Decimal, annual_cashflows: Sequence[Decimal], rate: Decimal) -> Decimal:
    total = -initial_outflow
    one_plus_r = Decimal("1") + rate
    for year_index, cashflow in enumerate(annual_cashflows, start=1):
        total += cashflow / (one_plus_r ** year_index)
    return total


def _solve_irr_percent_bisection(initial_outflow: Decimal, annual_cashflows: Sequence[Decimal]) -> Decimal:
    if initial_outflow <= Decimal("0"):
        return Decimal("0.00")
    low = Decimal("-0.50")
    high = Decimal("3.00")
    if _npv_of_cashflows(initial_outflow, annual_cashflows, low) < Decimal("0"):
        return Decimal("-50.00")
    if _npv_of_cashflows(initial_outflow, annual_cashflows, high) > Decimal("0"):
        return Decimal("300.00")
    for _ in range(50):
        mid = (low + high) / Decimal("2")
        if _npv_of_cashflows(initial_outflow, annual_cashflows, mid) > Decimal("0"):
            low = mid
        else:
            high = mid
    return _round_two(((low + high) / Decimal("2")) * _HUNDRED)


@dataclass(frozen=True, slots=True)
class EquipmentLccInput:
    """Inputs comparing keep-repairing vs replacing aging MEP equipment over 15-30 years (UC-19)."""

    equipment_name: str
    horizon_years: int
    discount_rate_percent: Decimal
    keep_annual_energy_cost_krw: Decimal
    keep_annual_maintenance_krw: Decimal
    keep_major_overhaul_cost_krw: Decimal
    keep_major_overhaul_year: int
    replace_initial_capex_krw: Decimal
    replace_annual_energy_cost_krw: Decimal
    replace_annual_maintenance_krw: Decimal
    replace_salvage_value_krw: Decimal = Decimal("0")


@dataclass(frozen=True, slots=True)
class EquipmentLccComparisonReport:
    """ISO 15686-5 LCC NPV, EUAC, and Yield on Cost comparison verdict (UC-19)."""

    equipment_name: str
    horizon_years: int
    keep_npv_cost_krw: Decimal
    replace_npv_cost_krw: Decimal
    keep_euac_krw: Decimal
    replace_euac_krw: Decimal
    net_npv_savings_from_replace_krw: Decimal
    annual_operating_savings_krw: Decimal
    yield_on_cost_percent: Decimal
    recommended_strategy: str
    deterministic_hash_sha256: str


@dataclass(frozen=True, slots=True)
class CapexCandidateProject:
    """Single multi-year facility or remodeling CAPEX project candidate (UC-44)."""

    project_id: str
    project_name: str
    initial_capex_krw: Decimal
    annual_net_cash_inflows_krw: tuple[Decimal, ...]


@dataclass(frozen=True, slots=True)
class CapexProjectScore:
    """Evaluated NPV, IRR, Yield on Cost, and payback period for one multi-year CAPEX project."""

    project_id: str
    project_name: str
    initial_capex_krw: Decimal
    npv_krw: Decimal
    irr_percent: Decimal
    first_year_yield_on_cost_percent: Decimal
    simple_payback_years: Decimal
    rank: int


@dataclass(frozen=True, slots=True)
class CapexRankingReport:
    """Ranked multi-year CAPEX investment portfolio separated from 1-year OPEX knapsack (UC-44)."""

    discount_rate_percent: Decimal
    total_capex_requested_krw: Decimal
    ranked_projects: tuple[CapexProjectScore, ...]
    deterministic_hash_sha256: str


def compare_equipment_lifecycle_cost(input_data: EquipmentLccInput) -> EquipmentLccComparisonReport:
    """Compare keep-repairing vs proactive replacement using ISO 15686-5 NPV and EUAC."""
    if input_data.horizon_years < 1 or input_data.horizon_years > 40:
        raise ValueError("horizon_years must be between 1 and 40")
    rate = input_data.discount_rate_percent / _HUNDRED
    one_plus_r = Decimal("1") + rate
    annuity_factor = _pv_annuity_factor(rate, input_data.horizon_years)

    keep_annual = input_data.keep_annual_energy_cost_krw + input_data.keep_annual_maintenance_krw
    overhaul_pv = (
        input_data.keep_major_overhaul_cost_krw / (one_plus_r ** input_data.keep_major_overhaul_year)
        if input_data.keep_major_overhaul_year > 0
        else Decimal("0")
    )
    keep_npv = _round_won((keep_annual * annuity_factor) + overhaul_pv)

    replace_annual = input_data.replace_annual_energy_cost_krw + input_data.replace_annual_maintenance_krw
    salvage_pv = input_data.replace_salvage_value_krw / (one_plus_r ** input_data.horizon_years)
    replace_npv = _round_won(input_data.replace_initial_capex_krw + (replace_annual * annuity_factor) - salvage_pv)

    keep_euac = _round_won(keep_npv / annuity_factor)
    replace_euac = _round_won(replace_npv / annuity_factor)
    net_savings = keep_npv - replace_npv
    annual_op_savings = keep_annual - replace_annual
    yield_on_cost = (
        _round_two((annual_op_savings / input_data.replace_initial_capex_krw) * _HUNDRED)
        if input_data.replace_initial_capex_krw > Decimal("0")
        else Decimal("0.00")
    )
    strategy = "REPLACE_PROACTIVELY" if replace_npv < keep_npv else "KEEP_AND_MAINTAIN"

    digest_source = json.dumps(
        {
            "equipment_name": input_data.equipment_name,
            "keep_npv_cost_krw": str(keep_npv),
            "replace_npv_cost_krw": str(replace_npv),
            "recommended_strategy": strategy,
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return EquipmentLccComparisonReport(
        equipment_name=input_data.equipment_name,
        horizon_years=input_data.horizon_years,
        keep_npv_cost_krw=keep_npv,
        replace_npv_cost_krw=replace_npv,
        keep_euac_krw=keep_euac,
        replace_euac_krw=replace_euac,
        net_npv_savings_from_replace_krw=net_savings,
        annual_operating_savings_krw=annual_op_savings,
        yield_on_cost_percent=yield_on_cost,
        recommended_strategy=strategy,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )


def rank_multiyear_capex_projects(
    projects: Sequence[CapexCandidateProject],
    *,
    discount_rate_percent: Decimal = Decimal("7.0"),
) -> CapexRankingReport:
    """Rank multi-year CAPEX projects by NPV, IRR, Yield on Cost, and simple payback."""
    if not projects:
        raise ValueError("At least one CAPEX project is required")
    rate = discount_rate_percent / _HUNDRED

    scored_raw: list[tuple[Decimal, CapexProjectScore]] = []
    for project in projects:
        if project.initial_capex_krw <= Decimal("0") or not project.annual_net_cash_inflows_krw:
            raise ValueError(f"Invalid CAPEX or cashflows for {project.project_id}")
        npv = _round_won(_npv_of_cashflows(project.initial_capex_krw, project.annual_net_cash_inflows_krw, rate))
        irr_percent = _solve_irr_percent_bisection(project.initial_capex_krw, project.annual_net_cash_inflows_krw)
        first_year_cf = project.annual_net_cash_inflows_krw[0]
        yield_on_cost = _round_two((first_year_cf / project.initial_capex_krw) * _HUNDRED)
        avg_inflow = sum(project.annual_net_cash_inflows_krw, Decimal("0")) / Decimal(len(project.annual_net_cash_inflows_krw))
        payback = _round_two(project.initial_capex_krw / avg_inflow) if avg_inflow > Decimal("0") else Decimal("99.99")
        scored_raw.append(
            (
                npv,
                CapexProjectScore(
                    project_id=project.project_id,
                    project_name=project.project_name,
                    initial_capex_krw=project.initial_capex_krw,
                    npv_krw=npv,
                    irr_percent=irr_percent,
                    first_year_yield_on_cost_percent=yield_on_cost,
                    simple_payback_years=payback,
                    rank=0,
                ),
            )
        )

    scored_raw.sort(key=lambda pair: (pair[0], pair[1].irr_percent), reverse=True)
    ranked = tuple(
        CapexProjectScore(
            project_id=entry.project_id,
            project_name=entry.project_name,
            initial_capex_krw=entry.initial_capex_krw,
            npv_krw=entry.npv_krw,
            irr_percent=entry.irr_percent,
            first_year_yield_on_cost_percent=entry.first_year_yield_on_cost_percent,
            simple_payback_years=entry.simple_payback_years,
            rank=index,
        )
        for index, (_, entry) in enumerate(scored_raw, start=1)
    )
    total_capex = sum((item.initial_capex_krw for item in ranked), Decimal("0"))
    digest_source = json.dumps(
        {
            "discount_rate_percent": str(discount_rate_percent),
            "ranked_ids": [item.project_id for item in ranked],
            "top_npv": str(ranked[0].npv_krw),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return CapexRankingReport(
        discount_rate_percent=discount_rate_percent,
        total_capex_requested_krw=total_capex,
        ranked_projects=ranked,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
