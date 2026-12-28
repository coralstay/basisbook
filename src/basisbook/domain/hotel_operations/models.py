# ---
# title: basisbook.domain.hotel_operations.models
# description: '호텔 운영 프로필, USALI 12판 계정별 원가 항목, STR 경영지표, 성급·안전 P0 준수 경보 및 월간 운영 가견적 불변 모델'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 호텔 성급·객실 수·점유율·세탁 방식·설비 현황을 입력으로 받아 USALI 12판 손익 구조,
#   STR 성과지표(RevPAR·CPOR·GOPPAR), 법정·등급 P0 준수 경보를 불변 값 객체로 표현한다.
# [동작] 입력: 표준 파이썬 타입과 Decimal -> 처리: 불변 dataclass 및 StrEnum 생성 -> 출력: 호텔 운영 가견적 모델.
# [확인] tests/unit/test_hotel_operations_engine.py 및 ~/githubs/bin/ruff check.
# [한계] PMS/POS 실시간 실적 연계는 외곽 어댑터 계층에서 수행한다.

"""Immutable domain models for USALI 12th edition hotel operations estimation and compliance auditing."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from basisbook.domain.budget_optimizer.models import MandatoryJustificationKind, PriorityTier
from basisbook.domain.estimation.models import CostCategory
from basisbook.domain.hotel_operations.standards_2026 import CompanySizeTier, HotelStarTier


class UsaliAccountSchedule(StrEnum):
    """USALI 12th Revised Edition operating and capital account schedules."""

    SCHEDULE_1_ROOMS = "schedule_1_rooms"
    SCHEDULE_2_FNB = "schedule_2_fnb"
    SCHEDULE_3_OTHER_OPERATED = "schedule_3_other_operated"
    SCHEDULE_5_ADMIN_GENERAL = "schedule_5_admin_general"
    SCHEDULE_6_IT_SYSTEMS = "schedule_6_it_systems"
    SCHEDULE_7_SALES_MARKETING = "schedule_7_sales_marketing"
    SCHEDULE_8_POM = "schedule_8_pom"
    SCHEDULE_9_EWW = "schedule_9_eww"
    CAPITAL_FFE_RESERVE = "capital_ffe_reserve"


class LaundryOperatingMode(StrEnum):
    """Hotel linen laundry turnaround mode governing required PAR inventory."""

    IN_HOUSE_LAUNDRY = "in_house_laundry"
    OUTSOURCED_24H = "outsourced_24h"
    OUTSOURCED_48H = "outsourced_48h"


class ComplianceSeverity(StrEnum):
    """Regulatory and star-rating risk severity levels."""

    RATING_HOLD_RISK = "rating_hold_risk"
    STATUTORY_RISK = "statutory_risk"
    BENCHMARK_WARNING = "benchmark_warning"


@dataclass(frozen=True, slots=True)
class EmployerPayrollBreakdown:
    """Itemized 2026 South Korea employer statutory payroll burden rates."""

    company_size_tier: CompanySizeTier
    national_pension_rate: Decimal
    health_insurance_rate: Decimal
    long_term_care_rate: Decimal
    employment_insurance_rate: Decimal
    industrial_accident_rate: Decimal
    severance_accrual_rate: Decimal
    total_burden_rate: Decimal
    total_cost_multiplier: Decimal
    source_reference: str


@dataclass(frozen=True, slots=True)
class HotelPropertyProfile:
    """Operational profile and optional contract rate overrides for a hotel property."""

    hotel_name: str
    star_tier: HotelStarTier
    available_rooms_count: int
    period_days: int
    expected_occupancy_percent: Decimal
    average_daily_rate_krw: Decimal
    gross_floor_area_sqm: Decimal
    laundry_mode: LaundryOperatingMode = LaundryOperatingMode.OUTSOURCED_24H
    current_linen_par_level: Decimal = Decimal("3.0")
    checkout_share_of_occupied_percent: Decimal = Decimal("55")
    front_desk_shifts_per_day: int = 3
    front_desk_agents_per_shift: int = 2
    fnb_breakfast_capture_percent: Decimal = Decimal("60")
    fnb_breakfast_price_krw: Decimal = Decimal("28000")
    fnb_other_revenue_krw: Decimal = Decimal("0")
    has_pms_installed: bool = True
    has_foreign_language_front_desk: bool = True
    has_staff_training_completed: bool = True
    fnb_outlet_count: int = 2
    provides_breakfast_service: bool = True
    banquet_capacity_persons: int = 80
    banquet_area_sqm: Decimal = Decimal("100")
    has_ancillary_facility: bool = True
    cctv_retention_days: int = 30
    has_anti_terror_security_24h: bool = True
    hot_water_tank_celsius: Decimal = Decimal("62")
    hot_water_tap_celsius: Decimal = Decimal("52")
    cold_water_celsius: Decimal = Decimal("18")
    cooling_tower_count: int = 1
    company_size_tier: CompanySizeTier = CompanySizeTier.UNDER_150
    include_severance_accrual: bool = True
    ffe_reserve_rate_percent: Decimal = Decimal("4.0")
    # Optional actual contract overrides (when None, verified 2026 benchmark/statutory floors apply)
    housekeeping_hourly_wage_krw: Decimal | None = None
    front_desk_hourly_wage_krw: Decimal | None = None
    actual_amenity_cpor_krw: Decimal | None = None
    actual_laundry_cpor_krw: Decimal | None = None
    actual_room_linen_set_cost_krw: Decimal | None = None
    actual_fnb_food_cost_percent: Decimal | None = None
    actual_pomec_monthly_krw: Decimal | None = None
    actual_eww_monthly_krw: Decimal | None = None


@dataclass(frozen=True, slots=True)
class HotelCostLineItem:
    """Single USALI-classified operational cost line item with formula and grounding metadata."""

    line_id: str
    usali_schedule: UsaliAccountSchedule
    cost_category: CostCategory
    department_name: str
    item_name: str
    quantity: Decimal
    unit_name: str
    unit_cost_krw: Decimal
    total_cost_krw: Decimal
    priority_tier: PriorityTier
    mandatory_justification: MandatoryJustificationKind | None
    driver_formula: str
    is_benchmark_estimated: bool
    source_reference: str
    benchmark_note: str = ""


@dataclass(frozen=True, slots=True)
class ComplianceGapAlert:
    """Statutory or 2026 Korean Tourism Hotel star-rating compliance gap requiring P0 action."""

    alert_id: str
    severity: ComplianceSeverity
    category: str
    requirement_summary: str
    observed_value: str
    required_standard: str
    mandatory_justification: MandatoryJustificationKind
    source_reference: str


@dataclass(frozen=True, slots=True)
class HotelKpiSnapshot:
    """USALI 12th Revised Edition and STR operating KPI snapshot for the estimate period."""

    rooms_available_nights: int
    occupied_room_nights: Decimal
    rooms_revenue_krw: Decimal
    fnb_revenue_krw: Decimal
    total_operating_revenue_krw: Decimal
    revpar_krw: Decimal
    trevpar_krw: Decimal
    rooms_direct_cost_krw: Decimal
    rooms_cpor_krw: Decimal
    rooms_departmental_profit_krw: Decimal
    rooms_departmental_profit_margin_percent: Decimal
    fnb_direct_cost_krw: Decimal
    fnb_food_cost_percent: Decimal
    fnb_prime_cost_percent: Decimal
    undistributed_operating_expenses_krw: Decimal
    pomec_total_krw: Decimal
    pomec_percent_of_revenue: Decimal
    eww_total_krw: Decimal
    eww_percent_of_revenue: Decimal
    estimated_gop_krw: Decimal
    gop_margin_percent: Decimal
    goppar_krw: Decimal
    ffe_reserve_krw: Decimal
    ebitda_proxy_after_ffe_krw: Decimal
    total_cost_par_krw: Decimal


@dataclass(frozen=True, slots=True)
class HotelMonthlyBudgetEstimate:
    """Complete deterministic hotel operating cost estimate, compliance audit, and USALI summary."""

    hotel_name: str
    star_tier: HotelStarTier
    period_days: int
    payroll_breakdown: EmployerPayrollBreakdown
    cost_lines: tuple[HotelCostLineItem, ...]
    compliance_alerts: tuple[ComplianceGapAlert, ...]
    benchmark_warnings: tuple[str, ...]
    kpi_snapshot: HotelKpiSnapshot
    total_operating_cost_krw: Decimal
    total_p0_mandatory_cost_krw: Decimal
    total_p1_discretionary_cost_krw: Decimal
    target_linen_par_level: int
    requires_human_approval: bool
    approval_reasons: tuple[str, ...]
    estimate_hash_sha256: str
