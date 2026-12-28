# ---
# title: basisbook.domain.hotel_operations
# description: 'USALI 12판·2026 한국 관광호텔업 등급평가지표·2026 노무/4대보험·질병관리청 레지오넬라 기반 호텔 운영 가견적 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 호텔 운영 도메인 표준 상수, 불변 모델, USALI 가견적·준수 감사 엔진, 마크다운 포매터의 공개 진입점을 제공한다.
# [동작] 하위 모듈의 핵심 클래스와 순수 함수를 재노출한다.
# [확인] tests/unit/test_hotel_operations_engine.py.
# [한계] 외부 패키지 의존성은 0개이며 표준 라이브러리와 도메인 내부 모듈만 사용한다.

"""Pure functional hotel operations preliminary cost estimation and compliance engine package."""

from basisbook.domain.hotel_operations.engine import (
    audit_star_rating_and_statutory_compliance,
    build_budget_requests_from_hotel_estimate,
    calculate_employer_payroll_breakdown,
    calculate_ffe_annual_depreciation_krw,
    determine_target_linen_par,
    estimate_hotel_monthly_operations,
)
from basisbook.domain.hotel_operations.formatter import format_hotel_operations_markdown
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
    FTC_2025_14_HOTEL_FFE_USEFUL_LIFE_YEARS,
    KOREA_2026_HOTEL_PAYROLL_RATES,
    LEGIONELLA_AND_SAFETY_2026_STANDARD,
    LINEN_PAR_AND_LIFECYCLE_STANDARD,
    MANDATORY_GUESTROOM_AMENITY_CHECKLIST_2026,
    MANDATORY_STATUTORY_SAFETY_INSPECTIONS_2026,
    CompanySizeTier,
    HotelStarTier,
    StarTierOperatingStandard,
    get_star_tier_standard,
)

__all__ = [
    "CompanySizeTier",
    "ComplianceGapAlert",
    "ComplianceSeverity",
    "EmployerPayrollBreakdown",
    "FTC_2025_14_HOTEL_FFE_USEFUL_LIFE_YEARS",
    "HotelCostLineItem",
    "HotelKpiSnapshot",
    "HotelMonthlyBudgetEstimate",
    "HotelPropertyProfile",
    "HotelStarTier",
    "KOREA_2026_HOTEL_PAYROLL_RATES",
    "LEGIONELLA_AND_SAFETY_2026_STANDARD",
    "LINEN_PAR_AND_LIFECYCLE_STANDARD",
    "LaundryOperatingMode",
    "MANDATORY_GUESTROOM_AMENITY_CHECKLIST_2026",
    "MANDATORY_STATUTORY_SAFETY_INSPECTIONS_2026",
    "StarTierOperatingStandard",
    "UsaliAccountSchedule",
    "audit_star_rating_and_statutory_compliance",
    "build_budget_requests_from_hotel_estimate",
    "calculate_employer_payroll_breakdown",
    "calculate_ffe_annual_depreciation_krw",
    "determine_target_linen_par",
    "estimate_hotel_monthly_operations",
    "format_hotel_operations_markdown",
    "get_star_tier_standard",
]
