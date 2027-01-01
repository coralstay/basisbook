# ---
# title: basisbook.domain.fnb_banquet.engine
# description: 'USALI Schedule 2 식음료 원가율·연회 행사 공헌이익·단기 도우미 노무비·면세농산물 의제매입(6/106) 산출 엔진(UC-35)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 조식 뷔페·레스토랑·연회 행사별로 식자재·음료 원가율, 단기 연회 도우미 노무비,
#   면세농산물 의제매입세액공제(법인 음식점업 6/106 기준)를 일관된 Decimal 수식으로 계산한다.
# [동작] 입력: FnbBanquetEstimateRequest ->
#   처리: 식음 매출·원가율·연회 단기 인건비·행사 기타직접비·의제매입세액공제 추정치·공헌이익 산출 -> SHA-256 봉인 ->
#   출력: FnbBanquetEstimateResult.
# [확인] tests/unit/test_stage1_ops_and_analytics.py 및 POST /api/v1/hotel/fnb/estimate.
# [한계] 의제매입세액공제 한도(법인 과세표준 40% 등) 최종 신고는 세무사 검토를 전제한다.

"""Pure stdlib F&B cost ratio, banquet contribution margin, and agricultural deemed VAT engine (UC-35)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_ONE_WON = Decimal("1")
_TWO_DECIMALS = Decimal("0.01")
_HUNDRED = Decimal("100")
_DEEMED_VAT_NUMERATOR = Decimal("6")
_DEEMED_VAT_DENOMINATOR = Decimal("106")
_FOOD_COST_WARNING_THRESHOLD = Decimal("35.0")


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _round_two(value: Decimal) -> Decimal:
    return value.quantize(_TWO_DECIMALS, rounding=ROUND_HALF_UP)


@dataclass(frozen=True, slots=True)
class FnbBanquetEstimateRequest:
    """Inputs for one F&B outlet period or banquet event preliminary estimate."""

    event_or_outlet_name: str
    guest_count: int
    food_revenue_per_guest_krw: Decimal
    beverage_revenue_per_guest_krw: Decimal
    venue_rental_revenue_krw: Decimal = Decimal("0")
    food_cost_rate_percent: Decimal = Decimal("30.0")
    beverage_cost_rate_percent: Decimal = Decimal("22.0")
    tax_exempt_agricultural_share_percent: Decimal = Decimal("45.0")
    banquet_casual_staff_count: int = 0
    banquet_staff_hours_per_person: Decimal = Decimal("6")
    banquet_staff_hourly_wage_krw: Decimal = Decimal("14000")
    other_direct_event_cost_krw: Decimal = Decimal("0")


@dataclass(frozen=True, slots=True)
class FnbBanquetEstimateResult:
    """USALI Schedule 2 F&B & banquet cost ratios, contribution margin, and deemed VAT export."""

    event_or_outlet_name: str
    guest_count: int
    food_revenue_krw: Decimal
    beverage_revenue_krw: Decimal
    total_fnb_revenue_krw: Decimal
    food_cost_krw: Decimal
    beverage_cost_krw: Decimal
    blended_fnb_cost_percent: Decimal
    casual_labor_cost_krw: Decimal
    prime_cost_percent: Decimal
    tax_exempt_agricultural_purchase_krw: Decimal
    estimated_deemed_input_vat_credit_krw: Decimal
    contribution_margin_krw: Decimal
    contribution_margin_percent: Decimal
    advisory_warnings: tuple[str, ...]
    deterministic_hash_sha256: str


def evaluate_fnb_and_banquet_estimate(request: FnbBanquetEstimateRequest) -> FnbBanquetEstimateResult:
    """Calculate USALI Schedule 2 F&B cost ratio, banquet contribution margin, and 6/106 deemed VAT credit."""
    if request.guest_count <= 0:
        raise ValueError("guest_count must be positive")
    guest_decimal = Decimal(request.guest_count)
    food_revenue = _round_won(guest_decimal * request.food_revenue_per_guest_krw)
    beverage_revenue = _round_won(guest_decimal * request.beverage_revenue_per_guest_krw)
    total_revenue = food_revenue + beverage_revenue + request.venue_rental_revenue_krw
    if total_revenue <= Decimal("0"):
        raise ValueError("Total F&B revenue must be positive")

    food_cost = _round_won(food_revenue * request.food_cost_rate_percent / _HUNDRED)
    beverage_cost = _round_won(beverage_revenue * request.beverage_cost_rate_percent / _HUNDRED)
    total_material_cost = food_cost + beverage_cost

    casual_labor_cost = _round_won(
        Decimal(request.banquet_casual_staff_count)
        * request.banquet_staff_hours_per_person
        * request.banquet_staff_hourly_wage_krw
    )
    tax_exempt_agri_purchase = _round_won(food_cost * request.tax_exempt_agricultural_share_percent / _HUNDRED)
    deemed_vat_credit = _round_won(tax_exempt_agri_purchase * _DEEMED_VAT_NUMERATOR / _DEEMED_VAT_DENOMINATOR)

    net_direct_cost = total_material_cost + casual_labor_cost + request.other_direct_event_cost_krw - deemed_vat_credit
    contribution_margin = total_revenue - net_direct_cost
    blended_cost_percent = _round_two((total_material_cost / total_revenue) * _HUNDRED)
    prime_cost_percent = _round_two(((total_material_cost + casual_labor_cost) / total_revenue) * _HUNDRED)
    contribution_margin_percent = _round_two((contribution_margin / total_revenue) * _HUNDRED)

    warnings: list[str] = []
    if request.food_cost_rate_percent > _FOOD_COST_WARNING_THRESHOLD:
        warnings.append("식자재 원가율이 USALI 12판 권장 상한(35%)을 초과합니다.")
    if prime_cost_percent > Decimal("65.0"):
        warnings.append("식음 원가+단기 인건비 합계(Prime Cost)가 65%를 초과합니다.")
    if request.banquet_staff_hourly_wage_krw < Decimal("10320") and request.banquet_casual_staff_count > 0:
        warnings.append("연회 단기 인력 시급이 2026년 최저임금(10,320원) 미만입니다.")

    digest_source = json.dumps(
        {
            "event_or_outlet_name": request.event_or_outlet_name,
            "total_fnb_revenue_krw": str(total_revenue),
            "contribution_margin_krw": str(contribution_margin),
            "deemed_vat_credit_krw": str(deemed_vat_credit),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return FnbBanquetEstimateResult(
        event_or_outlet_name=request.event_or_outlet_name,
        guest_count=request.guest_count,
        food_revenue_krw=food_revenue,
        beverage_revenue_krw=beverage_revenue,
        total_fnb_revenue_krw=total_revenue,
        food_cost_krw=food_cost,
        beverage_cost_krw=beverage_cost,
        blended_fnb_cost_percent=blended_cost_percent,
        casual_labor_cost_krw=casual_labor_cost,
        prime_cost_percent=prime_cost_percent,
        tax_exempt_agricultural_purchase_krw=tax_exempt_agri_purchase,
        estimated_deemed_input_vat_credit_krw=deemed_vat_credit,
        contribution_margin_krw=contribution_margin,
        contribution_margin_percent=contribution_margin_percent,
        advisory_warnings=tuple(warnings),
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
