# ---
# title: basisbook.api.schemas_analytics
# description: '1단계 운영 분석·단가 만료·실적 차이·안정화 NOI·식음연회·채널 Net RevPAR·제휴 비교·IT FinOps용 Pydantic 2 엄격 스키마'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 1단계 신규 분석·운영 엔드포인트 8종의 HTTP JSON 입력을 extra=forbid 및 Decimal 정밀도 보존 계약으로 엄격 검증한다.
# [동작] 입력: HTTP JSON 본문 -> 처리: Pydantic 2 검증 -> 출력: 순수 도메인 엔진 호출용 타입 안전 스키마.
# [확인] tests/unit/test_stage1_ops_and_analytics.py 및 OpenAPI 계약 생성.
# [한계] 비즈니스 불변식은 src/basisbook/domain/* 순수 코어가 최종 판정한다.

"""Strict Pydantic 2 schemas for Stage 1 analytics, F&B, channel, partner, and IT FinOps APIs."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class QuoteExpiryCandidateSchema(BaseModel):
    """Single vendor quote candidate for expiry auditing (UC-30)."""

    model_config = ConfigDict(extra="forbid")
    candidate_id: str = Field(..., min_length=1, max_length=64)
    vendor_name: str = Field(..., min_length=1, max_length=120)
    item_name: str = Field(..., min_length=1, max_length=160)
    unit_price_krw: Decimal = Field(..., ge=Decimal("0"))
    unit_name: str = Field(default="EA", min_length=1, max_length=32)
    quoted_on_date: date | None = None
    valid_until_date: date | None = None


class QuoteExpiryAuditApiRequest(BaseModel):
    """Batch request auditing quote expiry windows (UC-30)."""

    model_config = ConfigDict(extra="forbid")
    reference_date: date = Field(default_factory=date.today)
    warning_window_days: int = Field(default=14, ge=0, le=365)
    candidates: list[QuoteExpiryCandidateSchema] = Field(..., min_length=1, max_length=200)


class VarianceLineApiSchema(BaseModel):
    """Single line comparing preliminary estimate against actual invoice (UC-31)."""

    model_config = ConfigDict(extra="forbid")
    line_id: str = Field(..., min_length=1, max_length=64)
    item_name: str = Field(..., min_length=1, max_length=160)
    unit_name: str = Field(default="EA", min_length=1, max_length=32)
    estimated_quantity: Decimal = Field(..., ge=Decimal("0"))
    estimated_unit_price_krw: Decimal = Field(..., ge=Decimal("0"))
    actual_quantity: Decimal = Field(..., ge=Decimal("0"))
    actual_unit_price_krw: Decimal = Field(..., ge=Decimal("0"))
    tolerance_percent: Decimal = Field(default=Decimal("5.0"), ge=Decimal("0"), le=Decimal("100"))


class VarianceAnalysisApiRequest(BaseModel):
    """Budget-vs-actual price and quantity variance request (UC-31)."""

    model_config = ConfigDict(extra="forbid")
    analysis_id: str = Field(default="VAR-API-001", min_length=1, max_length=64)
    lines: list[VarianceLineApiSchema] = Field(..., min_length=1, max_length=200)


class NonRecurringAdjustmentApiSchema(BaseModel):
    """One-off gain or loss flagged for stripping in stabilized NOI (UC-34)."""

    model_config = ConfigDict(extra="forbid")
    adjustment_id: str = Field(..., min_length=1, max_length=64)
    description: str = Field(..., min_length=1, max_length=200)
    amount_krw: Decimal
    is_non_recurring: bool = True


class StabilizedNoiApiRequest(BaseModel):
    """Annual USALI 12th Schedule 10/11 stabilized NOI conversion request (UC-34)."""

    model_config = ConfigDict(extra="forbid")
    property_name: str = Field(..., min_length=1, max_length=120)
    fiscal_year: int = Field(default=2026, ge=2020, le=2050)
    annual_rooms_revenue_krw: Decimal = Field(..., ge=Decimal("0"))
    annual_fnb_revenue_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    annual_other_operated_revenue_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    annual_departmental_expenses_krw: Decimal = Field(..., ge=Decimal("0"))
    annual_undistributed_expenses_krw: Decimal = Field(..., ge=Decimal("0"))
    schedule_10_base_management_fee_percent: Decimal = Field(default=Decimal("3.0"), ge=Decimal("0"), le=Decimal("20"))
    schedule_10_incentive_fee_percent_of_gop: Decimal = Field(default=Decimal("8.0"), ge=Decimal("0"), le=Decimal("30"))
    schedule_11_property_tax_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    schedule_11_insurance_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    schedule_11_ground_or_building_rent_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    schedule_11_other_non_operating_net_expense_krw: Decimal = Field(default=Decimal("0"))
    ffe_reserve_rate_percent: Decimal = Field(default=Decimal("4.0"), ge=Decimal("0"), le=Decimal("20"))
    schedule_1_1_segment_mix_disclosed: bool = True
    schedule_15_16_labor_and_utilities_disclosed: bool = True
    adjustments: list[NonRecurringAdjustmentApiSchema] = Field(default_factory=list, max_length=50)


class FnbBanquetApiRequest(BaseModel):
    """F&B cost ratio, banquet contribution margin, and deemed VAT input credit request (UC-35)."""

    model_config = ConfigDict(extra="forbid")
    event_or_outlet_name: str = Field(..., min_length=1, max_length=160)
    guest_count: int = Field(..., ge=1, le=50_000)
    food_revenue_per_guest_krw: Decimal = Field(..., ge=Decimal("0"))
    beverage_revenue_per_guest_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    venue_rental_revenue_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    food_cost_rate_percent: Decimal = Field(default=Decimal("30.0"), ge=Decimal("0"), le=Decimal("100"))
    beverage_cost_rate_percent: Decimal = Field(default=Decimal("22.0"), ge=Decimal("0"), le=Decimal("100"))
    tax_exempt_agricultural_share_percent: Decimal = Field(default=Decimal("45.0"), ge=Decimal("0"), le=Decimal("100"))
    banquet_casual_staff_count: int = Field(default=0, ge=0, le=500)
    banquet_staff_hours_per_person: Decimal = Field(default=Decimal("6"), ge=Decimal("0"), le=Decimal("24"))
    banquet_staff_hourly_wage_krw: Decimal = Field(default=Decimal("14000"), ge=Decimal("0"))
    other_direct_event_cost_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))


class ChannelMetricsApiSchema(BaseModel):
    """Single sales channel metrics for Net RevPAR comparison (UC-36)."""

    model_config = ConfigDict(extra="forbid")
    channel_id: str = Field(..., min_length=1, max_length=64)
    channel_name: str = Field(..., min_length=1, max_length=120)
    room_nights_sold: int = Field(..., ge=0, le=1_000_000)
    gross_adr_krw: Decimal = Field(..., ge=Decimal("0"))
    commission_rate_percent: Decimal = Field(..., ge=Decimal("0"), le=Decimal("60"))
    payment_gateway_fee_percent: Decimal = Field(default=Decimal("2.5"), ge=Decimal("0"), le=Decimal("15"))
    marketing_spend_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))


class ChannelComparisonApiRequest(BaseModel):
    """Portfolio channel Net ADR and Net RevPAR comparison request (UC-36)."""

    model_config = ConfigDict(extra="forbid")
    season_label: str = Field(default="성수기", min_length=1, max_length=64)
    available_room_nights: int = Field(..., ge=1, le=2_000_000)
    channels: list[ChannelMetricsApiSchema] = Field(..., min_length=1, max_length=30)


class PartnerSupplierApiSchema(BaseModel):
    """Single partner supplier candidate (UC-37)."""

    model_config = ConfigDict(extra="forbid")
    supplier_id: str = Field(..., min_length=1, max_length=64)
    supplier_name: str = Field(..., min_length=1, max_length=160)
    category_label: str = Field(default="액티비티", min_length=1, max_length=80)
    distance_meters: int = Field(..., ge=0, le=200_000)
    is_indoor_all_weather: bool = True
    customer_unit_price_krw: Decimal = Field(..., ge=Decimal("0"))
    supply_unit_cost_krw: Decimal = Field(..., ge=Decimal("0"))
    season_surcharge_percent: Decimal = Field(default=Decimal("0"), ge=Decimal("0"), le=Decimal("100"))
    commission_rate_percent: Decimal = Field(default=Decimal("15"), ge=Decimal("0"), le=Decimal("100"))


class PartnerSupplierCompareApiRequest(BaseModel):
    """Partner supplier margin and weather-fallback comparison request (UC-37)."""

    model_config = ConfigDict(extra="forbid")
    package_title: str = Field(..., min_length=1, max_length=160)
    participant_count: int = Field(..., ge=1, le=5_000)
    is_rain_or_adverse_weather: bool = False
    options: list[PartnerSupplierApiSchema] = Field(..., min_length=1, max_length=50)


class SubscriptionLineApiSchema(BaseModel):
    """Single cloud/AI/SaaS subscription for FinOps audit (UC-38)."""

    model_config = ConfigDict(extra="forbid")
    subscription_id: str = Field(..., min_length=1, max_length=64)
    service_name: str = Field(..., min_length=1, max_length=160)
    category: str = Field(default="SaaS", min_length=1, max_length=64)
    is_p0_essential_infra: bool = False
    licensed_seats: int = Field(..., ge=0, le=100_000)
    active_seats: int = Field(..., ge=0, le=100_000)
    monthly_cost_krw: Decimal = Field(..., ge=Decimal("0"))
    is_duplicate_capability: bool = False


class FinopsSubscriptionAuditApiRequest(BaseModel):
    """Batch request auditing IT/Cloud/AI subscriptions (UC-38)."""

    model_config = ConfigDict(extra="forbid")
    items: list[SubscriptionLineApiSchema] = Field(..., min_length=1, max_length=200)


class SecurityBaselineItemApiSchema(BaseModel):
    """Single ISMS-P/domain/SSL/mandatory training obligation (UC-40)."""

    model_config = ConfigDict(extra="forbid")
    item_id: str = Field(..., min_length=1, max_length=64)
    obligation_name: str = Field(..., min_length=1, max_length=160)
    category: str = Field(default="SECURITY", min_length=1, max_length=64)
    annual_cost_krw: Decimal = Field(..., ge=Decimal("0"))
    renewal_due_date: date
    statutory_cycle_months: int = Field(default=12, ge=1, le=60)


class SecurityBaselineApiRequest(BaseModel):
    """Security and statutory training P0 floor cost & expiry calendar request (UC-40)."""

    model_config = ConfigDict(extra="forbid")
    reference_date: date = Field(default_factory=date.today)
    warning_window_days: int = Field(default=30, ge=0, le=365)
    items: list[SecurityBaselineItemApiSchema] = Field(..., min_length=1, max_length=100)
