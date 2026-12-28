# ---
# title: basisbook.domain.hotel_operations.standards_2026
# description: 'USALI 12판, 2026 관광호텔업 등급평가지표, 2026 최저임금·4대보험, 질병관리청 레지오넬라, 공정위 내용연수, 하우스키핑·린넨 PAR 기준 상수 정본'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 호텔 운영 가견적 엔진의 모든 성급별 생산성·원가율·법정 요율·등급보류 필수 기준·내용연수를
#   보유 도서 및 2026년 공표 기준 스냅샷(references/docs/hotel-operations/)과 1:1 매핑된 불변 상수로 고정한다.
# [동작] 입력: 성급(HotelStarTier) 또는 사업장 규모 ->
#   처리: 공표 기준 데이터클래스 조회 -> 출력: 기준일·출처가 포함된 불변 운영 표준 객체.
# [확인] tests/unit/test_hotel_operations_engine.py 및 references/sync_references.py --check.
# [한계] 시중 벤치마크 단가(어메니티·세탁·식음 원가율 등)는 실제 공급 계약 단가가 입력되면 즉시 대체되며,
#   계약 단가 미입력 시에만 참고 가견적(is_benchmark_estimated=True)으로 표시한다.

"""Verified 2026 hotel operations standards, statutory payroll rates, star-rating rules, and FF&E useful lives."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


class HotelStarTier(StrEnum):
    """Korean Tourism Promotion Act 1-to-5 star hotel classification."""

    ONE_STAR = "1_star"
    TWO_STAR = "2_star"
    THREE_STAR = "3_star"
    FOUR_STAR = "4_star"
    FIVE_STAR = "5_star"


class CompanySizeTier(StrEnum):
    """Company headcount tiers governing employer employment-stability insurance rates in Korea."""

    UNDER_150 = "under_150"
    PRIORITY_SUPPORT_150_PLUS = "priority_support_150_plus"
    STANDARD_150_TO_999 = "standard_150_to_999"
    OVER_1000 = "over_1000"


@dataclass(frozen=True, slots=True)
class StarTierOperatingStandard:
    """Operating, staffing, cost benchmark, and 2026 Korean star-rating mandatory criteria per tier."""

    star_tier: HotelStarTier
    tier_label_ko: str
    rating_pass_threshold_percent: Decimal
    requires_pms_mandatory: bool
    requires_foreign_language_front_desk: bool
    requires_staff_training_mandatory: bool
    minimum_fnb_outlets_mandatory: int
    requires_breakfast_service: bool
    requires_banquet_50_pax_mandatory: bool
    requires_ancillary_facility_mandatory: bool
    requires_anti_terror_security_24h: bool
    housekeeping_rooms_per_shift: Decimal
    housekeeping_stayover_effort_factor: Decimal
    benchmark_amenity_cpor_krw: Decimal
    benchmark_laundry_cpor_krw: Decimal
    target_rooms_profit_min_percent: Decimal
    target_rooms_profit_max_percent: Decimal
    benchmark_fnb_food_cost_percent: Decimal
    benchmark_fnb_labor_percent: Decimal
    benchmark_pomec_percent_of_revenue: Decimal
    benchmark_eww_percent_of_revenue: Decimal
    benchmark_ag_it_sm_percent_of_revenue: Decimal
    source_reference: str


@dataclass(frozen=True, slots=True)
class Korea2026PayrollRateTable:
    """Statutory 2026 South Korea minimum wage, overtime/night premiums, and employer social insurance rates."""

    effective_date: str
    minimum_hourly_wage_krw: Decimal
    daily_standard_hours: Decimal
    monthly_paid_hours_full_time: Decimal
    overtime_premium_rate: Decimal
    night_shift_premium_rate: Decimal
    holiday_over_8h_premium_rate: Decimal
    employer_national_pension_rate: Decimal
    employer_health_insurance_rate: Decimal
    long_term_care_ratio_of_health: Decimal
    employer_unemployment_insurance_rate: Decimal
    employer_industrial_accident_hospitality_rate: Decimal
    statutory_severance_accrual_rate: Decimal
    source_reference: str


@dataclass(frozen=True, slots=True)
class LinenParAndLifecycleStandard:
    """Industry linen PAR inventory targets and wash-cycle durability standards."""

    in_house_min_par: int
    high_occupancy_threshold_percent: Decimal
    outsourced_24h_min_par: int
    outsourced_48h_min_par: int
    sheet_and_duvet_wash_life_cycles: int
    towel_wash_life_cycles: int
    benchmark_room_linen_set_cost_krw: Decimal
    source_reference: str


@dataclass(frozen=True, slots=True)
class LegionellaAndSafetyStandard:
    """KDCA 2026 Legionella water control thresholds and Tourism Hotel mandatory safety standards."""

    hot_water_tank_min_celsius: Decimal
    hot_water_tap_min_celsius: Decimal
    cold_water_max_celsius: Decimal
    legionella_action_threshold_cfu_per_liter: int
    cctv_min_retention_days: int
    cctv_identification_height_cm: int
    facility_safety_diagnosis_area_threshold_sqm: Decimal
    banquet_area_per_person_sqm: Decimal
    standard_guestroom_area_baseline_sqm: Decimal
    source_reference: str


KOREA_2026_HOTEL_PAYROLL_RATES = Korea2026PayrollRateTable(
    effective_date="2026-01-01",
    minimum_hourly_wage_krw=Decimal("10320"),
    daily_standard_hours=Decimal("8"),
    monthly_paid_hours_full_time=Decimal("209"),
    overtime_premium_rate=Decimal("0.50"),
    night_shift_premium_rate=Decimal("0.50"),
    holiday_over_8h_premium_rate=Decimal("1.00"),
    employer_national_pension_rate=Decimal("0.0475"),
    employer_health_insurance_rate=Decimal("0.03595"),
    long_term_care_ratio_of_health=Decimal("0.1314"),
    employer_unemployment_insurance_rate=Decimal("0.009"),
    employer_industrial_accident_hospitality_rate=Decimal("0.0086"),
    statutory_severance_accrual_rate=Decimal("0.0833333333"),
    source_reference=(
        "2026 최저임금 고시(10,320원), 근로기준법 제55·56조, "
        "2026 4대보험 요율 및 고용노동부고시 제2025-91호(숙박·음식점업 산재 8.6‰)"
    ),
)

EMPLOYMENT_STABILITY_RATE_BY_SIZE: dict[CompanySizeTier, Decimal] = {
    CompanySizeTier.UNDER_150: Decimal("0.0025"),
    CompanySizeTier.PRIORITY_SUPPORT_150_PLUS: Decimal("0.0045"),
    CompanySizeTier.STANDARD_150_TO_999: Decimal("0.0065"),
    CompanySizeTier.OVER_1000: Decimal("0.0085"),
}

LINEN_PAR_AND_LIFECYCLE_STANDARD = LinenParAndLifecycleStandard(
    in_house_min_par=3,
    high_occupancy_threshold_percent=Decimal("80"),
    outsourced_24h_min_par=4,
    outsourced_48h_min_par=5,
    sheet_and_duvet_wash_life_cycles=150,
    towel_wash_life_cycles=120,
    benchmark_room_linen_set_cost_krw=Decimal("220000"),
    source_reference="references/docs/hotel-operations/korea-2026-payroll-and-housekeeping-standards.md",
)

LEGIONELLA_AND_SAFETY_2026_STANDARD = LegionellaAndSafetyStandard(
    hot_water_tank_min_celsius=Decimal("60"),
    hot_water_tap_min_celsius=Decimal("50"),
    cold_water_max_celsius=Decimal("20"),
    legionella_action_threshold_cfu_per_liter=1000,
    cctv_min_retention_days=30,
    cctv_identification_height_cm=170,
    facility_safety_diagnosis_area_threshold_sqm=Decimal("5000"),
    banquet_area_per_person_sqm=Decimal("1.2"),
    standard_guestroom_area_baseline_sqm=Decimal("19.0"),
    source_reference=(
        "질병관리청 2026 레지오넬라증 관리지침(42~55쪽) 및 "
        "한국관광공사 2026 관광호텔업 1~5성급 등급평가지표"
    ),
)

USALI_12TH_FFE_RESERVE_STANDARD_PERCENT = Decimal("4.0")
USALI_12TH_FFE_RESERVE_MIN_PERCENT = Decimal("3.0")
USALI_12TH_FFE_RESERVE_MAX_PERCENT = Decimal("5.0")
USALI_12TH_FNB_PRIME_COST_CEILING_PERCENT = Decimal("75.0")
USALI_12TH_FNB_FOOD_COST_CEILING_PERCENT = Decimal("35.0")
USALI_12TH_POMEC_CEILING_PERCENT = Decimal("12.0")
USALI_12TH_EWW_CEILING_PERCENT = Decimal("8.0")
USALI_12TH_WATER_LITERS_PER_OCCUPIED_ROOM_MAX = Decimal("600")

# 공정거래위원회고시 제2025-14호(2025-12-18 시행) 소비자분쟁해결기준 [별표 3·4]
FTC_2025_14_HOTEL_FFE_USEFUL_LIFE_YEARS: dict[str, int] = {
    "tv": 9,
    "minibar_refrigerator": 9,
    "air_conditioner": 8,
    "boiler": 8,
    "washer_dryer": 7,
    "vacuum_cleaner": 7,
    "air_purifier": 7,
    "water_purifier": 7,
    "bidet": 6,
    "electric_oven": 6,
    "water_heater": 6,
    "hairdryer": 3,
    "electric_kettle": 3,
    "default_general_fixture": 5,
}

# 한국관광공사 2026 관광호텔업 1~5성급 등급평가지표 객실 필수 편의용품 체크리스트(L425)
MANDATORY_GUESTROOM_AMENITY_CHECKLIST_2026: tuple[str, ...] = (
    "실내복 2벌",
    "커피포트",
    "슬리퍼 2개",
    "옷걸이 7개",
    "미니바 또는 냉장설비",
    "메모지와 펜",
    "얼음물통(Ice Bucket)",
    "유리컵 2개",
    "거울",
    "커피잔 2개",
    "쓰레기통",
    "티슈",
)

# 6대 법정 안전점검 항목(한국관광공사 2026 관광호텔업 등급결정 필수 제출)
MANDATORY_STATUTORY_SAFETY_INSPECTIONS_2026: tuple[str, ...] = (
    "시설물 안전점검 및 정밀안전진단(연면적 5,000㎡ 이상)",
    "소방시설 자체점검 합격증(소방시설법)",
    "승강기 정기 안전검사 확인서(승강기안전관리법)",
    "가스사용시설 정기 안전검사(도시가스·보일러)",
    "에너지·보일러 안전점검",
    "전기안전공사 정기 검사증(전기안전관리법)",
)

STAR_TIER_OPERATING_STANDARDS: dict[HotelStarTier, StarTierOperatingStandard] = {
    HotelStarTier.ONE_STAR: StarTierOperatingStandard(
        star_tier=HotelStarTier.ONE_STAR,
        tier_label_ko="1성급 관광호텔",
        rating_pass_threshold_percent=Decimal("40"),
        requires_pms_mandatory=False,
        requires_foreign_language_front_desk=False,
        requires_staff_training_mandatory=False,
        minimum_fnb_outlets_mandatory=0,
        requires_breakfast_service=True,
        requires_banquet_50_pax_mandatory=False,
        requires_ancillary_facility_mandatory=False,
        requires_anti_terror_security_24h=False,
        housekeeping_rooms_per_shift=Decimal("18"),
        housekeeping_stayover_effort_factor=Decimal("0.50"),
        benchmark_amenity_cpor_krw=Decimal("1500"),
        benchmark_laundry_cpor_krw=Decimal("3000"),
        target_rooms_profit_min_percent=Decimal("78"),
        target_rooms_profit_max_percent=Decimal("85"),
        benchmark_fnb_food_cost_percent=Decimal("32"),
        benchmark_fnb_labor_percent=Decimal("35"),
        benchmark_pomec_percent_of_revenue=Decimal("8.5"),
        benchmark_eww_percent_of_revenue=Decimal("5.5"),
        benchmark_ag_it_sm_percent_of_revenue=Decimal("12.0"),
        source_reference="한국관광공사 2026 등급평가지표 · USALI 12판 · 업계 하우스키핑 표준",
    ),
    HotelStarTier.TWO_STAR: StarTierOperatingStandard(
        star_tier=HotelStarTier.TWO_STAR,
        tier_label_ko="2성급 관광호텔",
        rating_pass_threshold_percent=Decimal("50"),
        requires_pms_mandatory=False,
        requires_foreign_language_front_desk=False,
        requires_staff_training_mandatory=False,
        minimum_fnb_outlets_mandatory=0,
        requires_breakfast_service=True,
        requires_banquet_50_pax_mandatory=False,
        requires_ancillary_facility_mandatory=False,
        requires_anti_terror_security_24h=False,
        housekeeping_rooms_per_shift=Decimal("18"),
        housekeeping_stayover_effort_factor=Decimal("0.50"),
        benchmark_amenity_cpor_krw=Decimal("1800"),
        benchmark_laundry_cpor_krw=Decimal("3400"),
        target_rooms_profit_min_percent=Decimal("78"),
        target_rooms_profit_max_percent=Decimal("85"),
        benchmark_fnb_food_cost_percent=Decimal("32"),
        benchmark_fnb_labor_percent=Decimal("36"),
        benchmark_pomec_percent_of_revenue=Decimal("9.0"),
        benchmark_eww_percent_of_revenue=Decimal("5.8"),
        benchmark_ag_it_sm_percent_of_revenue=Decimal("13.0"),
        source_reference="한국관광공사 2026 등급평가지표 · USALI 12판 · 업계 하우스키핑 표준",
    ),
    HotelStarTier.THREE_STAR: StarTierOperatingStandard(
        star_tier=HotelStarTier.THREE_STAR,
        tier_label_ko="3성급 관광호텔",
        rating_pass_threshold_percent=Decimal("65"),
        requires_pms_mandatory=True,
        requires_foreign_language_front_desk=False,
        requires_staff_training_mandatory=True,
        minimum_fnb_outlets_mandatory=1,
        requires_breakfast_service=True,
        requires_banquet_50_pax_mandatory=False,
        requires_ancillary_facility_mandatory=False,
        requires_anti_terror_security_24h=False,
        housekeeping_rooms_per_shift=Decimal("16"),
        housekeeping_stayover_effort_factor=Decimal("0.50"),
        benchmark_amenity_cpor_krw=Decimal("2500"),
        benchmark_laundry_cpor_krw=Decimal("4200"),
        target_rooms_profit_min_percent=Decimal("78"),
        target_rooms_profit_max_percent=Decimal("85"),
        benchmark_fnb_food_cost_percent=Decimal("31"),
        benchmark_fnb_labor_percent=Decimal("40"),
        benchmark_pomec_percent_of_revenue=Decimal("9.5"),
        benchmark_eww_percent_of_revenue=Decimal("6.0"),
        benchmark_ag_it_sm_percent_of_revenue=Decimal("15.0"),
        source_reference="한국관광공사 2026 등급평가지표 · USALI 12판 · 업계 하우스키핑 표준",
    ),
    HotelStarTier.FOUR_STAR: StarTierOperatingStandard(
        star_tier=HotelStarTier.FOUR_STAR,
        tier_label_ko="4성급 관광호텔",
        rating_pass_threshold_percent=Decimal("80"),
        requires_pms_mandatory=True,
        requires_foreign_language_front_desk=True,
        requires_staff_training_mandatory=True,
        minimum_fnb_outlets_mandatory=2,
        requires_breakfast_service=True,
        requires_banquet_50_pax_mandatory=True,
        requires_ancillary_facility_mandatory=True,
        requires_anti_terror_security_24h=True,
        housekeeping_rooms_per_shift=Decimal("14"),
        housekeeping_stayover_effort_factor=Decimal("0.50"),
        benchmark_amenity_cpor_krw=Decimal("4500"),
        benchmark_laundry_cpor_krw=Decimal("6500"),
        target_rooms_profit_min_percent=Decimal("70"),
        target_rooms_profit_max_percent=Decimal("78"),
        benchmark_fnb_food_cost_percent=Decimal("30"),
        benchmark_fnb_labor_percent=Decimal("42"),
        benchmark_pomec_percent_of_revenue=Decimal("10.0"),
        benchmark_eww_percent_of_revenue=Decimal("6.2"),
        benchmark_ag_it_sm_percent_of_revenue=Decimal("17.0"),
        source_reference="한국관광공사 2026 등급평가지표 · USALI 12판 · 업계 하우스키핑 표준",
    ),
    HotelStarTier.FIVE_STAR: StarTierOperatingStandard(
        star_tier=HotelStarTier.FIVE_STAR,
        tier_label_ko="5성급 관광호텔",
        rating_pass_threshold_percent=Decimal("90"),
        requires_pms_mandatory=True,
        requires_foreign_language_front_desk=True,
        requires_staff_training_mandatory=True,
        minimum_fnb_outlets_mandatory=3,
        requires_breakfast_service=True,
        requires_banquet_50_pax_mandatory=True,
        requires_ancillary_facility_mandatory=True,
        requires_anti_terror_security_24h=True,
        housekeeping_rooms_per_shift=Decimal("10"),
        housekeeping_stayover_effort_factor=Decimal("0.50"),
        benchmark_amenity_cpor_krw=Decimal("9000"),
        benchmark_laundry_cpor_krw=Decimal("9500"),
        target_rooms_profit_min_percent=Decimal("70"),
        target_rooms_profit_max_percent=Decimal("78"),
        benchmark_fnb_food_cost_percent=Decimal("29"),
        benchmark_fnb_labor_percent=Decimal("45"),
        benchmark_pomec_percent_of_revenue=Decimal("10.5"),
        benchmark_eww_percent_of_revenue=Decimal("6.5"),
        benchmark_ag_it_sm_percent_of_revenue=Decimal("19.0"),
        source_reference="한국관광공사 2026 등급평가지표 · USALI 12판 · 업계 하우스키핑 표준",
    ),
}


def get_star_tier_standard(star_tier: HotelStarTier) -> StarTierOperatingStandard:
    """Return the verified operating standard record for a given hotel star tier."""
    return STAR_TIER_OPERATING_STANDARDS[star_tier]
