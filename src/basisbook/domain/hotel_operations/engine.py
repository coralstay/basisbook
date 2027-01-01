# ---
# title: basisbook.domain.hotel_operations.engine
# description: 'USALI 12판 기반 호텔 월간 운영 가견적, 2026 노무·4대보험, 린넨 PAR, 성급·레지오넬라 P0 감사 및 배낭 최적화 브리지 엔진'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 호텔 성급·객실 수·점유율·세탁 방식·설비 현황을 넣으면 보유 도서(USALI 12판·2026 관광호텔 등급평가지표·
#   질병관리청 2026 레지오넬라 지침·공정위 내용연수)와 2026 공표 노무·4대보험 기준으로 월간 운영 가견적과
#   법정·등급보류 P0 위험 항목을 결정론적으로 산출한다.
# [동작] 입력: HotelPropertyProfile ->
#   처리: 2026 사업주 4대보험 계수 -> 객실·프런트·린넨·어메니티·식음료·미배부(POM·EWW·A&G·IT·S&M)·FF&E 산출 ->
#   성급·안전·레지오넬라 P0 감사 -> USALI 12판 손익·STR KPI 집계 및 SHA-256 봉인 ->
#   출력: HotelMonthlyBudgetEstimate (및 budget_optimizer 연계 요청 목록).
# [확인] tests/unit/test_hotel_operations_engine.py 및 scripts/run_hotel_operations_demo.py.
# [한계] 실제 공급사 계약 단가가 주어지지 않은 항목은 업계 벤치마크 추정치(is_benchmark_estimated=True)로 표시하며
#   사람 승인 플래그(requires_human_approval=True)를 자동으로 활성화한다.

"""Pure deterministic hotel operations preliminary cost estimation, USALI KPI, and compliance engine."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

from basisbook.domain.budget_optimizer.models import (
    BudgetDomainScope,
    BudgetRequestItem,
    ItemValueScores,
    MandatoryJustificationKind,
    PriorityTier,
    ProcurementOption,
)
from basisbook.domain.estimation.models import CostCategory
from basisbook.domain.hotel_operations.models import (
    ComplianceGapAlert,
    ComplianceSeverity,
    EmployerPayrollBreakdown,
    HotelCostLineItem,
    HotelKpiSnapshot,
    HotelMonthlyBudgetEstimate,
    HotelPropertyProfile,
    LaundryOperatingMode,
    UsaliAccountSchedule,
)
from basisbook.domain.hotel_operations.standards_2026 import (
    EMPLOYMENT_STABILITY_RATE_BY_SIZE,
    FTC_2025_14_HOTEL_FFE_USEFUL_LIFE_YEARS,
    KOREA_2026_HOTEL_PAYROLL_RATES,
    LEGIONELLA_AND_SAFETY_2026_STANDARD,
    LINEN_PAR_AND_LIFECYCLE_STANDARD,
    USALI_12TH_EWW_CEILING_PERCENT,
    USALI_12TH_FFE_RESERVE_MAX_PERCENT,
    USALI_12TH_FFE_RESERVE_MIN_PERCENT,
    USALI_12TH_FNB_FOOD_COST_CEILING_PERCENT,
    USALI_12TH_FNB_PRIME_COST_CEILING_PERCENT,
    USALI_12TH_POMEC_CEILING_PERCENT,
    CompanySizeTier,
    StarTierOperatingStandard,
    get_star_tier_standard,
)

_HUNDRED = Decimal("100")
_ONE_WON = Decimal("1")
_TWO_DECIMALS = Decimal("0.01")
_WEEKLY_HOLIDAY_ALLOWANCE_RATIO = Decimal("0.20")
_BLENDED_LINEN_WASH_CYCLES = Decimal("135")


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _round_two(value: Decimal) -> Decimal:
    return value.quantize(_TWO_DECIMALS, rounding=ROUND_HALF_UP)


def _percent_of(numerator: Decimal, denominator: Decimal) -> Decimal:
    if denominator <= Decimal("0"):
        return Decimal("0.00")
    return _round_two((numerator / denominator) * _HUNDRED)


def calculate_employer_payroll_breakdown(
    company_size_tier: CompanySizeTier = CompanySizeTier.UNDER_150,
    include_severance_accrual: bool = True,
    payroll_rate_overrides: Mapping[str, Decimal] | None = None,
) -> EmployerPayrollBreakdown:
    """Compute exact South Korea employer statutory payroll burden multiplier (with optional SQLite pack overrides)."""
    rates = KOREA_2026_HOTEL_PAYROLL_RATES
    overrides = payroll_rate_overrides or {}
    pension_rate = overrides.get("national_pension_employer_rate", rates.employer_national_pension_rate)
    health_rate = overrides.get("health_insurance_employer_rate", rates.employer_health_insurance_rate)
    ltc_ratio = overrides.get("long_term_care_ratio_of_health", rates.long_term_care_ratio_of_health)
    long_term_care_rate = (health_rate * ltc_ratio).quantize(
        Decimal("0.000001"),
        rounding=ROUND_HALF_UP,
    )
    employment_rate = rates.employer_unemployment_insurance_rate + EMPLOYMENT_STABILITY_RATE_BY_SIZE[company_size_tier]
    severance_rate = rates.statutory_severance_accrual_rate if include_severance_accrual else Decimal("0")
    total_burden_rate = (
        pension_rate
        + health_rate
        + long_term_care_rate
        + employment_rate
        + rates.employer_industrial_accident_hospitality_rate
        + severance_rate
    )
    return EmployerPayrollBreakdown(
        company_size_tier=company_size_tier,
        national_pension_rate=pension_rate,
        health_insurance_rate=health_rate,
        long_term_care_rate=long_term_care_rate,
        employment_insurance_rate=employment_rate,
        industrial_accident_rate=rates.employer_industrial_accident_hospitality_rate,
        severance_accrual_rate=severance_rate,
        total_burden_rate=total_burden_rate,
        total_cost_multiplier=Decimal("1") + total_burden_rate,
        source_reference=rates.source_reference,
    )


def calculate_ffe_annual_depreciation_krw(
    asset_category_key: str,
    purchase_price_krw: Decimal,
) -> tuple[int, Decimal]:
    """Return FTC Notice 2025-14 useful life years and straight-line annual replacement reserve."""
    if purchase_price_krw <= Decimal("0"):
        raise ValueError("purchase_price_krw must be positive")
    useful_life_years = FTC_2025_14_HOTEL_FFE_USEFUL_LIFE_YEARS.get(
        asset_category_key,
        FTC_2025_14_HOTEL_FFE_USEFUL_LIFE_YEARS["default_general_fixture"],
    )
    annual_replacement_krw = _round_won(purchase_price_krw / Decimal(useful_life_years))
    return useful_life_years, annual_replacement_krw


def determine_target_linen_par(
    laundry_mode: LaundryOperatingMode,
    expected_occupancy_percent: Decimal,
) -> int:
    """Determine minimum mandatory linen PAR level based on laundry turnaround and occupancy."""
    linen_std = LINEN_PAR_AND_LIFECYCLE_STANDARD
    if laundry_mode is LaundryOperatingMode.OUTSOURCED_48H:
        return linen_std.outsourced_48h_min_par
    if laundry_mode is LaundryOperatingMode.OUTSOURCED_24H:
        return linen_std.outsourced_24h_min_par
    if expected_occupancy_percent >= linen_std.high_occupancy_threshold_percent:
        return linen_std.outsourced_24h_min_par
    return linen_std.in_house_min_par


def _validate_property_profile(profile: HotelPropertyProfile) -> None:
    if profile.available_rooms_count <= 0 or profile.period_days <= 0:
        raise ValueError("available_rooms_count and period_days must be positive integers")
    if not (Decimal("0") < profile.expected_occupancy_percent <= _HUNDRED):
        raise ValueError("expected_occupancy_percent must be in (0, 100]")
    if profile.average_daily_rate_krw <= Decimal("0") or profile.gross_floor_area_sqm <= Decimal("0"):
        raise ValueError("average_daily_rate_krw and gross_floor_area_sqm must be positive")
    if profile.front_desk_shifts_per_day <= 0 or profile.front_desk_agents_per_shift <= 0:
        raise ValueError("front_desk_shifts_per_day and front_desk_agents_per_shift must be positive")
    min_wage = KOREA_2026_HOTEL_PAYROLL_RATES.minimum_hourly_wage_krw
    for label, override_wage in (
        ("housekeeping_hourly_wage_krw", profile.housekeeping_hourly_wage_krw),
        ("front_desk_hourly_wage_krw", profile.front_desk_hourly_wage_krw),
    ):
        if override_wage is not None and override_wage < min_wage:
            raise ValueError(f"{label} ({override_wage} KRW) is below 2026 statutory minimum wage ({min_wage} KRW)")


def _build_housekeeping_line(
    profile: HotelPropertyProfile,
    standard: StarTierOperatingStandard,
    payroll: EmployerPayrollBreakdown,
    occupied_room_nights: Decimal,
) -> HotelCostLineItem:
    checkout_ratio = profile.checkout_share_of_occupied_percent / _HUNDRED
    stayover_ratio = Decimal("1") - checkout_ratio
    effective_room_credits = occupied_room_nights * (
        checkout_ratio + stayover_ratio * standard.housekeeping_stayover_effort_factor
    )
    required_shifts = (effective_room_credits / standard.housekeeping_rooms_per_shift).to_integral_value(
        rounding=ROUND_CEILING
    )
    is_benchmark = profile.housekeeping_hourly_wage_krw is None
    hourly_wage = profile.housekeeping_hourly_wage_krw or KOREA_2026_HOTEL_PAYROLL_RATES.minimum_hourly_wage_krw
    paid_hours_per_shift = KOREA_2026_HOTEL_PAYROLL_RATES.daily_standard_hours * (
        Decimal("1") + _WEEKLY_HOLIDAY_ALLOWANCE_RATIO
    )
    shift_total_cost_krw = _round_won(hourly_wage * paid_hours_per_shift * payroll.total_cost_multiplier)
    total_cost_krw = shift_total_cost_krw * required_shifts
    return HotelCostLineItem(
        line_id="ROOMS-HK-LABOR",
        usali_schedule=UsaliAccountSchedule.SCHEDULE_1_ROOMS,
        cost_category=CostCategory.LABOR,
        department_name="객실부문(하우스키핑)",
        item_name=f"객실 정비 인건비 ({standard.tier_label_ko} 기준 {standard.housekeeping_rooms_per_shift}실/교대)",
        quantity=required_shifts,
        unit_name="인·교대",
        unit_cost_krw=shift_total_cost_krw,
        total_cost_krw=total_cost_krw,
        priority_tier=PriorityTier.P0_MANDATORY,
        mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
        driver_formula=(
            f"환산정비객실({effective_room_credits:.1f}) / {standard.housekeeping_rooms_per_shift}실 = "
            f"{required_shifts}교대 × {hourly_wage}원 × 9.6h(주휴포함) × 사업주배수({payroll.total_cost_multiplier:.4f})"
        ),
        is_benchmark_estimated=is_benchmark,
        source_reference=payroll.source_reference,
    )


def _build_front_desk_lines(
    profile: HotelPropertyProfile,
    payroll: EmployerPayrollBreakdown,
) -> tuple[HotelCostLineItem, ...]:
    is_benchmark = profile.front_desk_hourly_wage_krw is None
    hourly_wage = profile.front_desk_hourly_wage_krw or KOREA_2026_HOTEL_PAYROLL_RATES.minimum_hourly_wage_krw
    base_hours = KOREA_2026_HOTEL_PAYROLL_RATES.daily_standard_hours
    day_paid_hours = base_hours * (Decimal("1") + _WEEKLY_HOLIDAY_ALLOWANCE_RATIO)
    night_paid_hours = day_paid_hours + (base_hours * KOREA_2026_HOTEL_PAYROLL_RATES.night_shift_premium_rate)

    has_night_shift = profile.front_desk_shifts_per_day >= 3
    day_shifts_per_day = profile.front_desk_shifts_per_day - 1 if has_night_shift else profile.front_desk_shifts_per_day
    day_total_shifts = Decimal(day_shifts_per_day * profile.front_desk_agents_per_shift * profile.period_days)
    day_unit_cost = _round_won(hourly_wage * day_paid_hours * payroll.total_cost_multiplier)

    lines: list[HotelCostLineItem] = [
        HotelCostLineItem(
            line_id="ROOMS-FD-DAY-LABOR",
            usali_schedule=UsaliAccountSchedule.SCHEDULE_1_ROOMS,
            cost_category=CostCategory.LABOR,
            department_name="객실부문(프런트)",
            item_name=f"프런트 주간·오후 교대 인건비 ({day_shifts_per_day}개 조 × {profile.front_desk_agents_per_shift}명)",
            quantity=day_total_shifts,
            unit_name="인·교대",
            unit_cost_krw=day_unit_cost,
            total_cost_krw=day_unit_cost * day_total_shifts,
            priority_tier=PriorityTier.P0_MANDATORY,
            mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
            driver_formula=(
                f"{day_total_shifts}교대 × {hourly_wage}원 × 9.6h(주휴포함) × 사업주배수({payroll.total_cost_multiplier:.4f})"
            ),
            is_benchmark_estimated=is_benchmark,
            source_reference=payroll.source_reference,
        )
    ]
    if has_night_shift:
        night_total_shifts = Decimal(profile.front_desk_agents_per_shift * profile.period_days)
        night_unit_cost = _round_won(hourly_wage * night_paid_hours * payroll.total_cost_multiplier)
        lines.append(
            HotelCostLineItem(
                line_id="ROOMS-FD-NIGHT-LABOR",
                usali_schedule=UsaliAccountSchedule.SCHEDULE_1_ROOMS,
                cost_category=CostCategory.LABOR,
                department_name="객실부문(프런트)",
                item_name=f"프런트 야간 교대 인건비 (22:00~06:00 야간 50% 가산 × {profile.front_desk_agents_per_shift}명)",
                quantity=night_total_shifts,
                unit_name="인·교대",
                unit_cost_krw=night_unit_cost,
                total_cost_krw=night_unit_cost * night_total_shifts,
                priority_tier=PriorityTier.P0_MANDATORY,
                mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
                driver_formula=(
                    f"{night_total_shifts}교대 × {hourly_wage}원 × 13.6h(주휴+야간50%가산) "
                    f"× 사업주배수({payroll.total_cost_multiplier:.4f})"
                ),
                is_benchmark_estimated=is_benchmark,
                source_reference=payroll.source_reference,
            )
        )
    return tuple(lines)


def _build_rooms_supplies_and_linen_lines(
    profile: HotelPropertyProfile,
    standard: StarTierOperatingStandard,
    occupied_room_nights: Decimal,
    target_par: int,
) -> tuple[HotelCostLineItem, ...]:
    amenity_is_benchmark = profile.actual_amenity_cpor_krw is None
    amenity_cpor = profile.actual_amenity_cpor_krw or standard.benchmark_amenity_cpor_krw
    laundry_is_benchmark = profile.actual_laundry_cpor_krw is None
    laundry_cpor = profile.actual_laundry_cpor_krw or standard.benchmark_laundry_cpor_krw
    linen_set_is_benchmark = profile.actual_room_linen_set_cost_krw is None
    linen_set_cost = profile.actual_room_linen_set_cost_krw or LINEN_PAR_AND_LIFECYCLE_STANDARD.benchmark_room_linen_set_cost_krw

    lines: list[HotelCostLineItem] = [
        HotelCostLineItem(
            line_id="ROOMS-AMENITY",
            usali_schedule=UsaliAccountSchedule.SCHEDULE_1_ROOMS,
            cost_category=CostCategory.MATERIAL,
            department_name="객실부문(어메니티)",
            item_name="객실 소모성 어메니티 및 필수 편의용품 보충",
            quantity=occupied_room_nights,
            unit_name="투숙객실·박",
            unit_cost_krw=amenity_cpor,
            total_cost_krw=_round_won(occupied_room_nights * amenity_cpor),
            priority_tier=PriorityTier.P0_MANDATORY,
            mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
            driver_formula=f"{occupied_room_nights}실·박 × {amenity_cpor}원/실·박",
            is_benchmark_estimated=amenity_is_benchmark,
            source_reference=standard.source_reference,
        ),
        HotelCostLineItem(
            line_id="ROOMS-LAUNDRY",
            usali_schedule=UsaliAccountSchedule.SCHEDULE_1_ROOMS,
            cost_category=CostCategory.EXPENSE,
            department_name="객실부문(세탁)",
            item_name=f"객실 린넨·타월 세탁비 ({profile.laundry_mode.value})",
            quantity=occupied_room_nights,
            unit_name="투숙객실·박",
            unit_cost_krw=laundry_cpor,
            total_cost_krw=_round_won(occupied_room_nights * laundry_cpor),
            priority_tier=PriorityTier.P0_MANDATORY,
            mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
            driver_formula=f"{occupied_room_nights}실·박 × {laundry_cpor}원/실·박",
            is_benchmark_estimated=laundry_is_benchmark,
            source_reference=LINEN_PAR_AND_LIFECYCLE_STANDARD.source_reference,
        ),
    ]

    wear_replacement_sets = (occupied_room_nights / _BLENDED_LINEN_WASH_CYCLES).to_integral_value(rounding=ROUND_CEILING)
    lines.append(
        HotelCostLineItem(
            line_id="ROOMS-LINEN-WEAR",
            usali_schedule=UsaliAccountSchedule.SCHEDULE_1_ROOMS,
            cost_category=CostCategory.MATERIAL,
            department_name="객실부문(린넨교체)",
            item_name="린넨·타월 세탁 마모 자연 교체분 (면 150회·타월 120회 평균 135회 수명)",
            quantity=wear_replacement_sets,
            unit_name="객실세트",
            unit_cost_krw=linen_set_cost,
            total_cost_krw=wear_replacement_sets * linen_set_cost,
            priority_tier=PriorityTier.P0_MANDATORY,
            mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
            driver_formula=f"ceil({occupied_room_nights} / 135회) = {wear_replacement_sets}세트 × {linen_set_cost}원",
            is_benchmark_estimated=linen_set_is_benchmark,
            source_reference=LINEN_PAR_AND_LIFECYCLE_STANDARD.source_reference,
        )
    )

    if profile.current_linen_par_level < Decimal(target_par):
        missing_par = Decimal(target_par) - profile.current_linen_par_level
        missing_sets = (missing_par * Decimal(profile.available_rooms_count)).to_integral_value(rounding=ROUND_CEILING)
        lines.append(
            HotelCostLineItem(
                line_id="ROOMS-LINEN-PAR-SHORTAGE",
                usali_schedule=UsaliAccountSchedule.SCHEDULE_1_ROOMS,
                cost_category=CostCategory.MATERIAL,
                department_name="객실부문(린넨PAR)",
                item_name=f"최소 필수 린넨 PAR 보충 ({profile.current_linen_par_level} -> {target_par} PAR)",
                quantity=missing_sets,
                unit_name="객실세트",
                unit_cost_krw=linen_set_cost,
                total_cost_krw=missing_sets * linen_set_cost,
                priority_tier=PriorityTier.P0_MANDATORY,
                mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
                driver_formula=f"부족 PAR({missing_par}) × {profile.available_rooms_count}실 = {missing_sets}세트 × {linen_set_cost}원",
                is_benchmark_estimated=linen_set_is_benchmark,
                source_reference=LINEN_PAR_AND_LIFECYCLE_STANDARD.source_reference,
            )
        )
    return tuple(lines)


def _build_fnb_and_undistributed_lines(
    profile: HotelPropertyProfile,
    standard: StarTierOperatingStandard,
    fnb_revenue_krw: Decimal,
    total_revenue_krw: Decimal,
) -> tuple[HotelCostLineItem, ...]:
    food_cost_is_benchmark = profile.actual_fnb_food_cost_percent is None
    food_cost_rate = profile.actual_fnb_food_cost_percent or standard.benchmark_fnb_food_cost_percent
    fnb_food_cost_krw = _round_won(fnb_revenue_krw * (food_cost_rate / _HUNDRED))
    fnb_labor_cost_krw = _round_won(fnb_revenue_krw * (standard.benchmark_fnb_labor_percent / _HUNDRED))

    eww_is_benchmark = profile.actual_eww_monthly_krw is None
    eww_cost_krw = (
        _round_won(profile.actual_eww_monthly_krw)
        if profile.actual_eww_monthly_krw is not None
        else _round_won(total_revenue_krw * (standard.benchmark_eww_percent_of_revenue / _HUNDRED))
    )
    pom_is_benchmark = profile.actual_pomec_monthly_krw is None
    if profile.actual_pomec_monthly_krw is not None:
        pom_cost_krw = max(_round_won(profile.actual_pomec_monthly_krw) - eww_cost_krw, Decimal("0"))
    else:
        pom_rate = max(standard.benchmark_pomec_percent_of_revenue - standard.benchmark_eww_percent_of_revenue, Decimal("2.0"))
        pom_cost_krw = _round_won(total_revenue_krw * (pom_rate / _HUNDRED))

    ag_it_sm_pool_krw = _round_won(total_revenue_krw * (standard.benchmark_ag_it_sm_percent_of_revenue / _HUNDRED))
    ag_cost_krw = _round_won(ag_it_sm_pool_krw * Decimal("0.50"))
    it_cost_krw = _round_won(ag_it_sm_pool_krw * Decimal("0.15"))
    sm_cost_krw = ag_it_sm_pool_krw - ag_cost_krw - it_cost_krw
    ffe_reserve_krw = _round_won(total_revenue_krw * (profile.ffe_reserve_rate_percent / _HUNDRED))

    return (
        HotelCostLineItem(
            line_id="FNB-FOOD-COGS",
            usali_schedule=UsaliAccountSchedule.SCHEDULE_2_FNB,
            cost_category=CostCategory.MATERIAL,
            department_name="식음료부문(식자재)",
            item_name=f"조식·레스토랑 식재료 매출원가 (원가율 {food_cost_rate}%)",
            quantity=Decimal("1"),
            unit_name="월",
            unit_cost_krw=fnb_food_cost_krw,
            total_cost_krw=fnb_food_cost_krw,
            priority_tier=PriorityTier.P0_MANDATORY,
            mandatory_justification=MandatoryJustificationKind.CONTRACTED_BOOKING,
            driver_formula=f"식음매출({fnb_revenue_krw:,}원) × {food_cost_rate}%",
            is_benchmark_estimated=food_cost_is_benchmark,
            source_reference="references/docs/hotel-operations/usali-12th-and-str-benchmarks.md",
        ),
        HotelCostLineItem(
            line_id="FNB-LABOR",
            usali_schedule=UsaliAccountSchedule.SCHEDULE_2_FNB,
            cost_category=CostCategory.LABOR,
            department_name="식음료부문(조리·홀)",
            item_name=f"식음료 조리·서비스 인건비 ({standard.benchmark_fnb_labor_percent}% 벤치마크)",
            quantity=Decimal("1"),
            unit_name="월",
            unit_cost_krw=fnb_labor_cost_krw,
            total_cost_krw=fnb_labor_cost_krw,
            priority_tier=PriorityTier.P0_MANDATORY,
            mandatory_justification=MandatoryJustificationKind.CONTRACTED_BOOKING,
            driver_formula=f"식음매출({fnb_revenue_krw:,}원) × {standard.benchmark_fnb_labor_percent}%",
            is_benchmark_estimated=True,
            source_reference="references/docs/hotel-operations/usali-12th-and-str-benchmarks.md",
        ),
        HotelCostLineItem(
            line_id="UNDIST-POM",
            usali_schedule=UsaliAccountSchedule.SCHEDULE_8_POM,
            cost_category=CostCategory.EXPENSE,
            department_name="시설유지관리(POM)",
            item_name="예방정비(PM)·6대 법정 안전점검·냉각탑/급탕 레지오넬라 수질관리",
            quantity=Decimal("1"),
            unit_name="월",
            unit_cost_krw=pom_cost_krw,
            total_cost_krw=pom_cost_krw,
            priority_tier=PriorityTier.P0_MANDATORY,
            mandatory_justification=MandatoryJustificationKind.SAFETY_OR_LAW,
            driver_formula=f"총매출({total_revenue_krw:,}원) 기준 USALI Schedule 8 POM 산정",
            is_benchmark_estimated=pom_is_benchmark,
            source_reference=LEGIONELLA_AND_SAFETY_2026_STANDARD.source_reference,
        ),
        HotelCostLineItem(
            line_id="UNDIST-EWW",
            usali_schedule=UsaliAccountSchedule.SCHEDULE_9_EWW,
            cost_category=CostCategory.EXPENSE,
            department_name="에너지·수자원·폐기물(EWW)",
            item_name="전기·가스·상하수도·폐기물 처리비 (USALI 12판 Schedule 9)",
            quantity=Decimal("1"),
            unit_name="월",
            unit_cost_krw=eww_cost_krw,
            total_cost_krw=eww_cost_krw,
            priority_tier=PriorityTier.P0_MANDATORY,
            mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
            driver_formula=f"총매출({total_revenue_krw:,}원) 기준 USALI Schedule 9 EWW 산정",
            is_benchmark_estimated=eww_is_benchmark,
            source_reference="references/docs/hotel-operations/usali-12th-and-str-benchmarks.md",
        ),
        HotelCostLineItem(
            line_id="UNDIST-IT-PMS",
            usali_schedule=UsaliAccountSchedule.SCHEDULE_6_IT_SYSTEMS,
            cost_category=CostCategory.EXPENSE,
            department_name="정보통신(IT·PMS)",
            item_name="호텔 자산관리시스템(PMS)·POS·객실 Wi-Fi·보안 유지비",
            quantity=Decimal("1"),
            unit_name="월",
            unit_cost_krw=it_cost_krw,
            total_cost_krw=it_cost_krw,
            priority_tier=PriorityTier.P0_MANDATORY if standard.requires_pms_mandatory else PriorityTier.P1_VALUE_ADD,
            mandatory_justification=(
                MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION if standard.requires_pms_mandatory else None
            ),
            driver_formula=f"미배부 지원비 풀({ag_it_sm_pool_krw:,}원) × 15%",
            is_benchmark_estimated=True,
            source_reference="references/docs/hotel-operations/usali-12th-and-str-benchmarks.md",
        ),
        HotelCostLineItem(
            line_id="UNDIST-AG",
            usali_schedule=UsaliAccountSchedule.SCHEDULE_5_ADMIN_GENERAL,
            cost_category=CostCategory.EXPENSE,
            department_name="일반관리(A&G)",
            item_name="경영지원·인사·회계·보안·카드수수료·종사원 법정교육",
            quantity=Decimal("1"),
            unit_name="월",
            unit_cost_krw=ag_cost_krw,
            total_cost_krw=ag_cost_krw,
            priority_tier=PriorityTier.P0_MANDATORY,
            mandatory_justification=MandatoryJustificationKind.SAFETY_OR_LAW,
            driver_formula=f"미배부 지원비 풀({ag_it_sm_pool_krw:,}원) × 50%",
            is_benchmark_estimated=True,
            source_reference="references/docs/hotel-operations/usali-12th-and-str-benchmarks.md",
        ),
        HotelCostLineItem(
            line_id="UNDIST-SM",
            usali_schedule=UsaliAccountSchedule.SCHEDULE_7_SALES_MARKETING,
            cost_category=CostCategory.EXPENSE,
            department_name="판촉·마케팅(S&M)",
            item_name="온라인 채널 판촉·디지털 광고·로열티 마케팅비",
            quantity=Decimal("1"),
            unit_name="월",
            unit_cost_krw=sm_cost_krw,
            total_cost_krw=sm_cost_krw,
            priority_tier=PriorityTier.P1_VALUE_ADD,
            mandatory_justification=None,
            driver_formula=f"미배부 지원비 풀({ag_it_sm_pool_krw:,}원) × 35%",
            is_benchmark_estimated=True,
            source_reference="references/docs/hotel-operations/usali-12th-and-str-benchmarks.md",
        ),
        HotelCostLineItem(
            line_id="CAPEX-FFE-RESERVE",
            usali_schedule=UsaliAccountSchedule.CAPITAL_FFE_RESERVE,
            cost_category=CostCategory.EXPENSE,
            department_name="자본적 적립(FF&E)",
            item_name=f"가구·집기·설비 대체적립금 (총매출의 {profile.ffe_reserve_rate_percent}%)",
            quantity=Decimal("1"),
            unit_name="월",
            unit_cost_krw=ffe_reserve_krw,
            total_cost_krw=ffe_reserve_krw,
            priority_tier=PriorityTier.P1_VALUE_ADD,
            mandatory_justification=None,
            driver_formula=f"총매출({total_revenue_krw:,}원) × {profile.ffe_reserve_rate_percent}% (USALI 표준 3~5%)",
            is_benchmark_estimated=False,
            source_reference="references/docs/hotel-operations/usali-12th-and-str-benchmarks.md",
        ),
    )


def _audit_star_rating_requirements(
    profile: HotelPropertyProfile,
    standard: StarTierOperatingStandard,
) -> list[ComplianceGapAlert]:
    alerts: list[ComplianceGapAlert] = []
    source = LEGIONELLA_AND_SAFETY_2026_STANDARD.source_reference
    if standard.requires_pms_mandatory and not profile.has_pms_installed:
        alerts.append(
            ComplianceGapAlert(
                alert_id="RATING-PMS-MISSING",
                severity=ComplianceSeverity.RATING_HOLD_RISK,
                category="프런트·전산(PMS)",
                requirement_summary=f"{standard.tier_label_ko}은 호텔 자산관리시스템(PMS) 설치·운영이 필수이며 미설치 시 등급보류 대상이다",
                observed_value="PMS 미설치",
                required_standard="3~5성급 PMS 필수 설치",
                mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
                source_reference=source,
            )
        )
    if standard.requires_foreign_language_front_desk and not profile.has_foreign_language_front_desk:
        alerts.append(
            ComplianceGapAlert(
                alert_id="RATING-FOREIGN-LANG",
                severity=ComplianceSeverity.RATING_HOLD_RISK,
                category="프런트 인력",
                requirement_summary=f"{standard.tier_label_ko} 프런트 근무자 외국어 구사 불가능 시 등급보류 대상이다",
                observed_value="외국어 가능 인력 미확보",
                required_standard="4~5성급 외국어 구사 프런트 근무자 필수",
                mandatory_justification=MandatoryJustificationKind.CONTRACTED_BOOKING,
                source_reference=source,
            )
        )
    if standard.requires_staff_training_mandatory and not profile.has_staff_training_completed:
        alerts.append(
            ComplianceGapAlert(
                alert_id="RATING-STAFF-TRAINING",
                severity=ComplianceSeverity.RATING_HOLD_RISK,
                category="종사원 법정교육",
                requirement_summary=f"{standard.tier_label_ko} 직무·소방·응급조치 필수교육 미실시 시 등급보류 대상이다",
                observed_value="필수교육 미실시",
                required_standard="3~5성급 연간 필수교육 이수 및 증빙",
                mandatory_justification=MandatoryJustificationKind.SAFETY_OR_LAW,
                source_reference=source,
            )
        )
    if profile.fnb_outlet_count < standard.minimum_fnb_outlets_mandatory or not profile.provides_breakfast_service:
        alerts.append(
            ComplianceGapAlert(
                alert_id="RATING-FNB-OUTLETS",
                severity=ComplianceSeverity.RATING_HOLD_RISK,
                category="식음료 시설",
                requirement_summary=f"{standard.tier_label_ko} 식음료업장 수 또는 조식 제공 필수 조건 미충족 시 등급보류 대상이다",
                observed_value=f"업장 {profile.fnb_outlet_count}개 / 조식={profile.provides_breakfast_service}",
                required_standard=f"업장 {standard.minimum_fnb_outlets_mandatory}개 이상 + 조식 필수",
                mandatory_justification=MandatoryJustificationKind.CONTRACTED_BOOKING,
                source_reference=source,
            )
        )
    return alerts


def _audit_banquet_security_and_legionella(
    profile: HotelPropertyProfile,
    standard: StarTierOperatingStandard,
) -> list[ComplianceGapAlert]:
    alerts: list[ComplianceGapAlert] = []
    safety = LEGIONELLA_AND_SAFETY_2026_STANDARD
    min_banquet_area = Decimal(profile.banquet_capacity_persons) * safety.banquet_area_per_person_sqm
    if standard.requires_banquet_50_pax_mandatory and (
        profile.banquet_capacity_persons < 50 or profile.banquet_area_sqm < min_banquet_area or not profile.has_ancillary_facility
    ):
        alerts.append(
            ComplianceGapAlert(
                alert_id="RATING-BANQUET-ANCILLARY",
                severity=ComplianceSeverity.RATING_HOLD_RISK,
                category="연회·부대시설",
                requirement_summary=f"{standard.tier_label_ko} 연회(50인 이상, 1.2㎡/인) 및 부대시설 미충족 시 등급보류 대상이다",
                observed_value=f"{profile.banquet_capacity_persons}인 / {profile.banquet_area_sqm}㎡ / 부대시설={profile.has_ancillary_facility}",
                required_standard="50인 이상(최소 60㎡) + 부대시설 필수",
                mandatory_justification=MandatoryJustificationKind.CONTRACTED_BOOKING,
                source_reference=safety.source_reference,
            )
        )
    if profile.cctv_retention_days < safety.cctv_min_retention_days:
        alerts.append(
            ComplianceGapAlert(
                alert_id="SAFETY-CCTV-RETENTION",
                severity=ComplianceSeverity.RATING_HOLD_RISK,
                category="보안시설(CCTV)",
                requirement_summary="주차장·공용부 CCTV 녹화자료 30일 보관 미충족 시 등급보류·보안 위반 대상이다",
                observed_value=f"{profile.cctv_retention_days}일 보관",
                required_standard=f"최소 {safety.cctv_min_retention_days}일 보관 및 170cm 사물 식별",
                mandatory_justification=MandatoryJustificationKind.SAFETY_OR_LAW,
                source_reference=safety.source_reference,
            )
        )
    if standard.requires_anti_terror_security_24h and not profile.has_anti_terror_security_24h:
        alerts.append(
            ComplianceGapAlert(
                alert_id="SAFETY-ANTI-TERROR-24H",
                severity=ComplianceSeverity.STATUTORY_RISK,
                category="대테러·24시간 보안",
                requirement_summary=f"{standard.tier_label_ko} 24시간 보안 전담관리·출입통제 미구축 시 최대 -20점 감점 대상이다",
                observed_value="24시간 보안 미구축",
                required_standard="4~5성급 24시간 감시요원·볼라드·반기 1회 대테러 훈련",
                mandatory_justification=MandatoryJustificationKind.SAFETY_OR_LAW,
                source_reference=safety.source_reference,
            )
        )
    if (
        profile.hot_water_tank_celsius < safety.hot_water_tank_min_celsius
        or profile.hot_water_tap_celsius < safety.hot_water_tap_min_celsius
        or profile.cold_water_celsius > safety.cold_water_max_celsius
    ):
        alerts.append(
            ComplianceGapAlert(
                alert_id="HYGIENE-LEGIONELLA-TEMP",
                severity=ComplianceSeverity.STATUTORY_RISK,
                category="레지오넬라 수온관리",
                requirement_summary="질병관리청 2026 레지오넬라증 관리지침 수온 안전구간 이탈(25~45℃ 증식 위험)",
                observed_value=(
                    f"온수탱크 {profile.hot_water_tank_celsius}℃ / 말단 {profile.hot_water_tap_celsius}℃ / "
                    f"냉수 {profile.cold_water_celsius}℃"
                ),
                required_standard="온수탱크 >=60℃, 말단 >=50℃, 냉수 <=20℃",
                mandatory_justification=MandatoryJustificationKind.SAFETY_OR_LAW,
                source_reference=safety.source_reference,
            )
        )
    return alerts


def audit_star_rating_and_statutory_compliance(
    profile: HotelPropertyProfile,
) -> tuple[ComplianceGapAlert, ...]:
    """Audit a hotel profile against 2026 Korean Tourism Hotel star-rating and KDCA Legionella rules."""
    standard = get_star_tier_standard(profile.star_tier)
    alerts = _audit_star_rating_requirements(profile, standard)
    alerts.extend(_audit_banquet_security_and_legionella(profile, standard))
    return tuple(alerts)


def _collect_benchmark_warnings(
    profile: HotelPropertyProfile,
    standard: StarTierOperatingStandard,
    kpi: HotelKpiSnapshot,
) -> tuple[str, ...]:
    warnings: list[str] = []
    if kpi.rooms_departmental_profit_margin_percent < standard.target_rooms_profit_min_percent:
        warnings.append(
            f"rooms_margin_below_benchmark:{kpi.rooms_departmental_profit_margin_percent}%<{standard.target_rooms_profit_min_percent}%"
        )
    if kpi.fnb_food_cost_percent > USALI_12TH_FNB_FOOD_COST_CEILING_PERCENT:
        warnings.append(f"fnb_food_cost_above_35pct:{kpi.fnb_food_cost_percent}%")
    if kpi.fnb_prime_cost_percent > USALI_12TH_FNB_PRIME_COST_CEILING_PERCENT:
        warnings.append(f"fnb_prime_cost_above_75pct:{kpi.fnb_prime_cost_percent}%")
    if kpi.pomec_percent_of_revenue > USALI_12TH_POMEC_CEILING_PERCENT:
        warnings.append(f"pomec_above_12pct_benchmark:{kpi.pomec_percent_of_revenue}%")
    if kpi.eww_percent_of_revenue > USALI_12TH_EWW_CEILING_PERCENT:
        warnings.append(f"eww_utilities_above_8pct_benchmark:{kpi.eww_percent_of_revenue}%")
    if not (USALI_12TH_FFE_RESERVE_MIN_PERCENT <= profile.ffe_reserve_rate_percent <= USALI_12TH_FFE_RESERVE_MAX_PERCENT):
        warnings.append(f"ffe_reserve_outside_3_to_5pct:{profile.ffe_reserve_rate_percent}%")
    return tuple(warnings)


def _compute_kpi_snapshot(
    profile: HotelPropertyProfile,
    cost_lines: tuple[HotelCostLineItem, ...],
    rooms_available_nights: int,
    occupied_room_nights: Decimal,
    rooms_revenue_krw: Decimal,
    fnb_revenue_krw: Decimal,
) -> HotelKpiSnapshot:
    total_revenue_krw = rooms_revenue_krw + fnb_revenue_krw
    schedule_totals: dict[UsaliAccountSchedule, Decimal] = {schedule: Decimal("0") for schedule in UsaliAccountSchedule}
    for line in cost_lines:
        schedule_totals[line.usali_schedule] += line.total_cost_krw

    rooms_direct = schedule_totals[UsaliAccountSchedule.SCHEDULE_1_ROOMS]
    fnb_direct = schedule_totals[UsaliAccountSchedule.SCHEDULE_2_FNB]
    fnb_food_cost = sum(
        (line.total_cost_krw for line in cost_lines if line.line_id == "FNB-FOOD-COGS"),
        start=Decimal("0"),
    )
    pom_total = schedule_totals[UsaliAccountSchedule.SCHEDULE_8_POM]
    eww_total = schedule_totals[UsaliAccountSchedule.SCHEDULE_9_EWW]
    pomec_total = pom_total + eww_total
    undistributed = (
        schedule_totals[UsaliAccountSchedule.SCHEDULE_5_ADMIN_GENERAL]
        + schedule_totals[UsaliAccountSchedule.SCHEDULE_6_IT_SYSTEMS]
        + schedule_totals[UsaliAccountSchedule.SCHEDULE_7_SALES_MARKETING]
        + pomec_total
    )
    rooms_profit = rooms_revenue_krw - rooms_direct
    fnb_profit = fnb_revenue_krw - fnb_direct
    estimated_gop = rooms_profit + fnb_profit - undistributed
    ffe_reserve = schedule_totals[UsaliAccountSchedule.CAPITAL_FFE_RESERVE]
    total_operating_cost = rooms_direct + fnb_direct + undistributed

    available_dec = Decimal(rooms_available_nights)
    return HotelKpiSnapshot(
        rooms_available_nights=rooms_available_nights,
        occupied_room_nights=occupied_room_nights,
        rooms_revenue_krw=rooms_revenue_krw,
        fnb_revenue_krw=fnb_revenue_krw,
        total_operating_revenue_krw=total_revenue_krw,
        revpar_krw=_round_won(rooms_revenue_krw / available_dec),
        trevpar_krw=_round_won(total_revenue_krw / available_dec),
        rooms_direct_cost_krw=rooms_direct,
        rooms_cpor_krw=_round_won(rooms_direct / occupied_room_nights),
        rooms_departmental_profit_krw=rooms_profit,
        rooms_departmental_profit_margin_percent=_percent_of(rooms_profit, rooms_revenue_krw),
        fnb_direct_cost_krw=fnb_direct,
        fnb_food_cost_percent=_percent_of(fnb_food_cost, fnb_revenue_krw),
        fnb_prime_cost_percent=_percent_of(fnb_direct, fnb_revenue_krw),
        undistributed_operating_expenses_krw=undistributed,
        pomec_total_krw=pomec_total,
        pomec_percent_of_revenue=_percent_of(pomec_total, total_revenue_krw),
        eww_total_krw=eww_total,
        eww_percent_of_revenue=_percent_of(eww_total, total_revenue_krw),
        estimated_gop_krw=estimated_gop,
        gop_margin_percent=_percent_of(estimated_gop, total_revenue_krw),
        goppar_krw=_round_won(estimated_gop / available_dec),
        ffe_reserve_krw=ffe_reserve,
        ebitda_proxy_after_ffe_krw=estimated_gop - ffe_reserve,
        total_cost_par_krw=_round_won(total_operating_cost / available_dec),
    )


def estimate_hotel_monthly_operations(
    profile: HotelPropertyProfile,
    *,
    payroll_rate_overrides: Mapping[str, Decimal] | None = None,
) -> HotelMonthlyBudgetEstimate:
    """Compute full USALI 12th monthly operating estimate, STR KPIs, and compliance audit."""
    _validate_property_profile(profile)
    standard = get_star_tier_standard(profile.star_tier)
    payroll = calculate_employer_payroll_breakdown(
        company_size_tier=profile.company_size_tier,
        include_severance_accrual=profile.include_severance_accrual,
        payroll_rate_overrides=payroll_rate_overrides,
    )
    rooms_available_nights = profile.available_rooms_count * profile.period_days
    occupied_room_nights = _round_won(Decimal(rooms_available_nights) * (profile.expected_occupancy_percent / _HUNDRED))
    occupied_room_nights = max(occupied_room_nights, Decimal("1"))
    rooms_revenue_krw = _round_won(occupied_room_nights * profile.average_daily_rate_krw)
    breakfast_covers = _round_won(occupied_room_nights * (profile.fnb_breakfast_capture_percent / _HUNDRED))
    fnb_revenue_krw = _round_won(breakfast_covers * profile.fnb_breakfast_price_krw + profile.fnb_other_revenue_krw)
    total_revenue_krw = rooms_revenue_krw + fnb_revenue_krw
    target_par = determine_target_linen_par(profile.laundry_mode, profile.expected_occupancy_percent)

    cost_lines: tuple[HotelCostLineItem, ...] = (
        _build_housekeeping_line(profile, standard, payroll, occupied_room_nights),
        *_build_front_desk_lines(profile, payroll),
        *_build_rooms_supplies_and_linen_lines(profile, standard, occupied_room_nights, target_par),
        *_build_fnb_and_undistributed_lines(profile, standard, fnb_revenue_krw, total_revenue_krw),
    )
    kpi = _compute_kpi_snapshot(
        profile, cost_lines, rooms_available_nights, occupied_room_nights, rooms_revenue_krw, fnb_revenue_krw
    )
    compliance_alerts = audit_star_rating_and_statutory_compliance(profile)
    benchmark_warnings = _collect_benchmark_warnings(profile, standard, kpi)

    operating_lines = tuple(line for line in cost_lines if line.usali_schedule is not UsaliAccountSchedule.CAPITAL_FFE_RESERVE)
    total_operating_cost = sum((line.total_cost_krw for line in operating_lines), start=Decimal("0"))
    total_p0_cost = sum(
        (line.total_cost_krw for line in cost_lines if line.priority_tier is PriorityTier.P0_MANDATORY),
        start=Decimal("0"),
    )
    total_p1_cost = sum(
        (line.total_cost_krw for line in cost_lines if line.priority_tier is not PriorityTier.P0_MANDATORY),
        start=Decimal("0"),
    )

    approval_reasons: list[str] = []
    if any(line.is_benchmark_estimated for line in cost_lines):
        approval_reasons.append("contains_benchmark_estimated_lines_requiring_actual_vendor_quotes")
    if compliance_alerts:
        approval_reasons.append(f"compliance_gaps_detected:{len(compliance_alerts)}")
    if benchmark_warnings:
        approval_reasons.append(f"usali_benchmark_warnings:{len(benchmark_warnings)}")

    hash_payload = {
        "hotel_name": profile.hotel_name,
        "star_tier": profile.star_tier.value,
        "period_days": profile.period_days,
        "lines": [(line.line_id, str(line.total_cost_krw), line.priority_tier.value) for line in cost_lines],
        "alerts": [alert.alert_id for alert in compliance_alerts],
    }
    estimate_hash = hashlib.sha256(json.dumps(hash_payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()

    return HotelMonthlyBudgetEstimate(
        hotel_name=profile.hotel_name,
        star_tier=profile.star_tier,
        period_days=profile.period_days,
        payroll_breakdown=payroll,
        cost_lines=cost_lines,
        compliance_alerts=compliance_alerts,
        benchmark_warnings=benchmark_warnings,
        kpi_snapshot=kpi,
        total_operating_cost_krw=total_operating_cost,
        total_p0_mandatory_cost_krw=total_p0_cost,
        total_p1_discretionary_cost_krw=total_p1_cost,
        target_linen_par_level=target_par,
        requires_human_approval=bool(approval_reasons),
        approval_reasons=tuple(approval_reasons),
        estimate_hash_sha256=estimate_hash,
    )


def build_budget_requests_from_hotel_estimate(
    estimate: HotelMonthlyBudgetEstimate,
) -> tuple[BudgetRequestItem, ...]:
    """Convert USALI hotel operating cost lines into BudgetRequestItem inputs for knapsack optimization."""
    requests: list[BudgetRequestItem] = []
    for line in estimate.cost_lines:
        if line.total_cost_krw <= Decimal("0"):
            continue
        option = ProcurementOption(
            option_id=f"{line.line_id}-OPT",
            option_label=line.item_name,
            total_cost_krw=line.total_cost_krw,
            is_grounded=not line.is_benchmark_estimated,
            estimate_hash_sha256=estimate.estimate_hash_sha256[:16],
            option_notes=line.driver_formula,
        )
        is_mandatory = line.priority_tier is PriorityTier.P0_MANDATORY and line.mandatory_justification is not None
        scores = ItemValueScores(
            financial_impact_score=Decimal("82") if line.usali_schedule is UsaliAccountSchedule.CAPITAL_FFE_RESERVE else Decimal("75"),
            guest_experience_score=Decimal("85") if line.usali_schedule is UsaliAccountSchedule.SCHEDULE_1_ROOMS else Decimal("70"),
            seasonal_urgency_score=Decimal("78"),
            supply_risk_score=Decimal("72"),
            scoring_rationale=f"USALI {line.usali_schedule.value} 기반 운영 가견적 항목",
        )
        requests.append(
            BudgetRequestItem(
                request_id=line.line_id,
                department=line.department_name,
                domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
                title=line.item_name,
                value_scores=scores,
                mandatory_justification=line.mandatory_justification if is_mandatory else None,
                mandatory_evidence_summary=f"{line.source_reference} ({line.driver_formula})" if is_mandatory else "",
                minimum_mandatory_option=option if is_mandatory else None,
                discretionary_options=() if is_mandatory else (option,),
                uncertainty_penalty_points=Decimal("5") if line.is_benchmark_estimated else Decimal("0"),
            )
        )
    return tuple(requests)
