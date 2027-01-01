# ---
# title: basisbook.domain.hotel_operations.stabilized_noi
# description: 'USALI 12판 Schedule 10·11·1-1·15·16 완전 반영 및 일회성 손익 제거 기반 안정화 연간 NOI 변환 어댑터(UC-34)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 월간 운영 GOP에서 위탁경영수수료(Schedule 10), 비운영 세금·보험·임차료(Schedule 11), FF&E Reserve,
#   일회성 손익(is_non_recurring)을 차감·정규화하지 않고 가치평가로 넘기면 순영업소득(NOI)이 과대 계상된다.
# [동작] 입력: UsaliAnnualNoiInput (운영 수익·비용, Schedule 10/11, 일회성 항목 목록, FF&E 적립률) ->
#   처리: GOP -> 위탁경영수수료 차감 -> 비운영 수익·비용 차감(EBITDA) -> FF&E Reserve 차감 -> 일회성 항목 정규화 ->
#   출력: StabilizedAnnualNoiResult (단방향 안정화 연간 NOI + SHA-256 해시).
# [확인] tests/unit/test_stage1_ops_and_analytics.py 및 POST /api/v1/hotel/operations/stabilized-noi.
# [한계] 가치평가·세무 모델로 단방향 전달만 수행하며 역방향 순환참조를 허용하지 않는다.

"""USALI 12th Schedule 10/11/1-1/15/16 annual stabilized NOI adapter (UC-34)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_ONE_WON = Decimal("1")
_TWO_DECIMALS = Decimal("0.01")
_HUNDRED = Decimal("100")


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _round_two(value: Decimal) -> Decimal:
    return value.quantize(_TWO_DECIMALS, rounding=ROUND_HALF_UP)


@dataclass(frozen=True, slots=True)
class NonRecurringAdjustmentItem:
    """Line item flagged as non-recurring (e.g., insurance settlement, one-off repair) to strip from stabilized NOI."""

    adjustment_id: str
    description: str
    amount_krw: Decimal
    is_non_recurring: bool = True


@dataclass(frozen=True, slots=True)
class UsaliAnnualNoiInput:
    """Annual USALI 12th full-schedule income and deduction inputs for stabilized NOI conversion."""

    property_name: str
    fiscal_year: int
    annual_rooms_revenue_krw: Decimal
    annual_fnb_revenue_krw: Decimal
    annual_other_operated_revenue_krw: Decimal
    annual_departmental_expenses_krw: Decimal
    annual_undistributed_expenses_krw: Decimal
    schedule_10_base_management_fee_percent: Decimal = Decimal("3.0")
    schedule_10_incentive_fee_percent_of_gop: Decimal = Decimal("8.0")
    schedule_11_property_tax_krw: Decimal = Decimal("0")
    schedule_11_insurance_krw: Decimal = Decimal("0")
    schedule_11_ground_or_building_rent_krw: Decimal = Decimal("0")
    schedule_11_other_non_operating_net_expense_krw: Decimal = Decimal("0")
    ffe_reserve_rate_percent: Decimal = Decimal("4.0")
    schedule_1_1_segment_mix_disclosed: bool = True
    schedule_15_16_labor_and_utilities_disclosed: bool = True
    adjustments: tuple[NonRecurringAdjustmentItem, ...] = ()


@dataclass(frozen=True, slots=True)
class StabilizedAnnualNoiResult:
    """Unidirectional stabilized annual NOI snapshot compliant with USALI 12th Schedules 10 and 11."""

    property_name: str
    fiscal_year: int
    total_operating_revenue_krw: Decimal
    gross_operating_profit_krw: Decimal
    gop_margin_percent: Decimal
    schedule_10_management_fees_krw: Decimal
    income_before_non_operating_krw: Decimal
    schedule_11_non_operating_expenses_krw: Decimal
    ebitda_before_ffe_krw: Decimal
    ffe_reserve_deduction_krw: Decimal
    reported_noi_krw: Decimal
    stripped_non_recurring_net_krw: Decimal
    stabilized_annual_noi_krw: Decimal
    stabilized_noi_margin_percent: Decimal
    disclosure_warnings: tuple[str, ...]
    deterministic_hash_sha256: str


def compute_annual_stabilized_noi(input_data: UsaliAnnualNoiInput) -> StabilizedAnnualNoiResult:
    """Convert annual USALI 12th operations into unidirectional stabilized NOI after Schedules 10/11 and FF&E."""
    total_revenue = (
        input_data.annual_rooms_revenue_krw
        + input_data.annual_fnb_revenue_krw
        + input_data.annual_other_operated_revenue_krw
    )
    if total_revenue <= Decimal("0"):
        raise ValueError("Total annual operating revenue must be positive")

    gop = total_revenue - input_data.annual_departmental_expenses_krw - input_data.annual_undistributed_expenses_krw
    base_mgmt_fee = _round_won(total_revenue * input_data.schedule_10_base_management_fee_percent / _HUNDRED)
    incentive_mgmt_fee = (
        _round_won(gop * input_data.schedule_10_incentive_fee_percent_of_gop / _HUNDRED)
        if gop > Decimal("0")
        else Decimal("0")
    )
    total_mgmt_fees = base_mgmt_fee + incentive_mgmt_fee
    income_before_non_operating = gop - total_mgmt_fees

    non_operating_total = (
        input_data.schedule_11_property_tax_krw
        + input_data.schedule_11_insurance_krw
        + input_data.schedule_11_ground_or_building_rent_krw
        + input_data.schedule_11_other_non_operating_net_expense_krw
    )
    ebitda_before_ffe = income_before_non_operating - non_operating_total
    ffe_reserve = _round_won(total_revenue * input_data.ffe_reserve_rate_percent / _HUNDRED)
    reported_noi = ebitda_before_ffe - ffe_reserve

    # Strip non-recurring gains/losses (positive amount = one-off gain removed; negative = one-off loss added back)
    stripped_non_recurring = sum(
        (item.amount_krw for item in input_data.adjustments if item.is_non_recurring),
        Decimal("0"),
    )
    stabilized_noi = reported_noi - stripped_non_recurring

    warnings: list[str] = []
    if not input_data.schedule_1_1_segment_mix_disclosed:
        warnings.append("USALI 12판 Schedule 1-1(객실 세그먼트별 수익·비용) 공시 확인이 필요합니다.")
    if not input_data.schedule_15_16_labor_and_utilities_disclosed:
        warnings.append("USALI 12판 Schedule 15·16(부서별 인건비·에너지·수도 세부 명세) 보완이 필요합니다.")
    if input_data.ffe_reserve_rate_percent < Decimal("4.0"):
        warnings.append("FF&E Reserve 적립률이 표준 권장 하한(4.0%) 미만입니다.")

    gop_margin = _round_two((gop / total_revenue) * _HUNDRED)
    noi_margin = _round_two((stabilized_noi / total_revenue) * _HUNDRED)
    digest_source = json.dumps(
        {
            "property_name": input_data.property_name,
            "fiscal_year": input_data.fiscal_year,
            "total_revenue": str(total_revenue),
            "gop": str(gop),
            "stabilized_noi": str(stabilized_noi),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return StabilizedAnnualNoiResult(
        property_name=input_data.property_name,
        fiscal_year=input_data.fiscal_year,
        total_operating_revenue_krw=total_revenue,
        gross_operating_profit_krw=gop,
        gop_margin_percent=gop_margin,
        schedule_10_management_fees_krw=total_mgmt_fees,
        income_before_non_operating_krw=income_before_non_operating,
        schedule_11_non_operating_expenses_krw=non_operating_total,
        ebitda_before_ffe_krw=ebitda_before_ffe,
        ffe_reserve_deduction_krw=ffe_reserve,
        reported_noi_krw=reported_noi,
        stripped_non_recurring_net_krw=stripped_non_recurring,
        stabilized_annual_noi_krw=stabilized_noi,
        stabilized_noi_margin_percent=noi_margin,
        disclosure_warnings=tuple(warnings),
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
