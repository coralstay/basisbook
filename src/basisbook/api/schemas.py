# ---
# title: basisbook.api.schemas
# description: 'FastAPI 입출력 계약용 Pydantic 2 엄격 스키마(extra=forbid · Decimal 문자열 정밀도 보존)'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 외부 HTTP JSON 요청에서 알 수 없는 필드 주입(mass assignment)과 부동소수점 정밀도 손실을 막기 위해
#   Pydantic 2 ConfigDict(extra="forbid") 및 길이·범위 제약으로 API 경계를 엄격히 검증한다.
# [동작] 입력: HTTP JSON 본문 -> 처리: Pydantic 2 스키마 검증 및 Decimal 변환 -> 출력: 타입 안전 요청 모델.
# [확인] 컨테이너 통합 테스트 및 OpenAPI 계약 생성(/openapi.json).
# [한계] 도메인 불변식 검증은 순수 도메인 엔진(src/basisbook/domain/)이 최종 책임을 진다.

"""Strict Pydantic 2 HTTP request schemas for the basisbook FastAPI service."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from basisbook.domain.budget_optimizer.models import (
    BudgetDomainScope,
    MandatoryJustificationKind,
    PriorityTier,
)
from basisbook.domain.commerce.models import (
    CommerceProductCategory,
    CommerceTrack,
    SettlementAccountingModel,
    SpatialChannel,
    TargetAudience,
    VenueCategory,
    VenueOwnership,
    WeatherExposure,
)
from basisbook.domain.estimation.models import CostCategory, UnitPriceSelectionStrategy
from basisbook.domain.hotel_operations.models import LaundryOperatingMode
from basisbook.domain.hotel_operations.standards_2026 import CompanySizeTier, HotelStarTier


class FormatValidationRequest(BaseModel):
    """Validate whether a filename belongs to the strict 7-format allowlist (PDF blocked)."""

    model_config = ConfigDict(extra="forbid")
    filename: str = Field(..., min_length=1, max_length=255)


class EstimateFromFileRequest(BaseModel):
    """Parse raw CSV/TSV/JSON/JSONL/YAML/Markdown text and compute a preliminary estimate."""

    model_config = ConfigDict(extra="forbid")
    filename: str = Field(..., min_length=1, max_length=255)
    raw_text: str = Field(..., min_length=1, max_length=512_000)
    estimate_id: str = Field(default="EST-API-001", min_length=1, max_length=64)
    estimate_title: str = Field(default="파일 기반 가견적", min_length=1, max_length=120)
    line_id: str = Field(default="LINE-001", min_length=1, max_length=64)
    category: CostCategory = CostCategory.MATERIAL
    item_name: str = Field(..., min_length=1, max_length=120)
    specification: str = Field(default="표준 규격", max_length=200)
    requested_quantity: Decimal = Field(..., gt=Decimal("0"))
    unit_name: str = Field(..., min_length=1, max_length=32)
    loss_rate_percent: Decimal = Field(default=Decimal("0"), ge=Decimal("0"), le=Decimal("50"))
    minimum_order_quantity: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    price_selection_strategy: UnitPriceSelectionStrategy = UnitPriceSelectionStrategy.LOWEST_PRICE
    quote_reference_date: date = Field(default_factory=date.today)
    overhead_rate_percent: Decimal = Field(default=Decimal("6"), ge=Decimal("0"), le=Decimal("50"))
    profit_rate_percent: Decimal = Field(default=Decimal("10"), ge=Decimal("0"), le=Decimal("50"))
    value_added_tax_rate_percent: Decimal = Field(default=Decimal("10"), ge=Decimal("0"), le=Decimal("30"))
    rounding_unit_decimal: Decimal = Field(default=Decimal("1000"), gt=Decimal("0"))
    exchange_rates_to_target: dict[str, Decimal] = Field(default_factory=dict)


class HotelOperationsEstimateRequest(BaseModel):
    """Input profile for USALI 12th monthly hotel operations estimation and 2026 compliance audit."""

    model_config = ConfigDict(extra="forbid")
    hotel_name: str = Field(..., min_length=1, max_length=120)
    star_tier: HotelStarTier
    available_rooms_count: int = Field(..., ge=1, le=5000)
    period_days: int = Field(default=30, ge=1, le=366)
    expected_occupancy_percent: Decimal = Field(..., gt=Decimal("0"), le=Decimal("100"))
    average_daily_rate_krw: Decimal = Field(..., gt=Decimal("0"))
    gross_floor_area_sqm: Decimal = Field(..., gt=Decimal("0"))
    laundry_mode: LaundryOperatingMode = LaundryOperatingMode.OUTSOURCED_24H
    current_linen_par_level: Decimal = Field(default=Decimal("3.5"), ge=Decimal("0"), le=Decimal("10"))
    front_desk_shifts_per_day: int = Field(default=3, ge=1, le=4)
    front_desk_agents_per_shift: int = Field(default=2, ge=1, le=20)
    fnb_breakfast_capture_percent: Decimal = Field(default=Decimal("55"), ge=Decimal("0"), le=Decimal("100"))
    fnb_breakfast_price_krw: Decimal = Field(default=Decimal("28000"), ge=Decimal("0"))
    fnb_other_revenue_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    has_pms_installed: bool = True
    has_foreign_language_front_desk: bool = True
    has_staff_training_completed: bool = True
    fnb_outlet_count: int = Field(default=2, ge=0, le=50)
    provides_breakfast_service: bool = True
    banquet_capacity_persons: int = Field(default=80, ge=0, le=5000)
    banquet_area_sqm: Decimal = Field(default=Decimal("120"), ge=Decimal("0"))
    has_ancillary_facility: bool = True
    cctv_retention_days: int = Field(default=30, ge=0, le=365)
    has_anti_terror_security_24h: bool = True
    hot_water_tank_celsius: Decimal = Field(default=Decimal("62"))
    hot_water_tap_celsius: Decimal = Field(default=Decimal("52"))
    cold_water_celsius: Decimal = Field(default=Decimal("18"))
    cooling_tower_count: int = Field(default=1, ge=0, le=50)
    company_size_tier: CompanySizeTier = CompanySizeTier.UNDER_150
    include_severance_accrual: bool = True
    ffe_reserve_rate_percent: Decimal = Field(default=Decimal("4.0"), ge=Decimal("0"), le=Decimal("20"))
    housekeeping_hourly_wage_krw: Decimal | None = None
    front_desk_hourly_wage_krw: Decimal | None = None


class ProcurementOptionSchema(BaseModel):
    """Single vendor or grade option for budget optimization."""

    model_config = ConfigDict(extra="forbid")
    option_id: str = Field(..., min_length=1, max_length=64)
    option_label: str = Field(..., min_length=1, max_length=120)
    total_cost_krw: Decimal = Field(..., gt=Decimal("0"))
    value_multiplier: Decimal = Field(default=Decimal("1.00"), gt=Decimal("0"), le=Decimal("2.00"))
    is_grounded: bool = True


class BudgetRequestItemSchema(BaseModel):
    """Single procurement or remodeling request item for P0/P1 budget optimization."""

    model_config = ConfigDict(extra="forbid")
    request_id: str = Field(..., min_length=1, max_length=64)
    department: str = Field(..., min_length=1, max_length=64)
    domain_scope: BudgetDomainScope = BudgetDomainScope.HOTEL_OPERATIONS
    title: str = Field(..., min_length=1, max_length=160)
    financial_impact_score: Decimal = Field(..., ge=Decimal("0"), le=Decimal("100"))
    guest_experience_score: Decimal = Field(..., ge=Decimal("0"), le=Decimal("100"))
    seasonal_urgency_score: Decimal = Field(..., ge=Decimal("0"), le=Decimal("100"))
    supply_risk_score: Decimal = Field(..., ge=Decimal("0"), le=Decimal("100"))
    mandatory_justification: MandatoryJustificationKind | None = None
    mandatory_evidence_summary: str = Field(default="", max_length=400)
    minimum_mandatory_option: ProcurementOptionSchema | None = None
    discretionary_options: list[ProcurementOptionSchema] = Field(default_factory=list, max_length=10)
    uncertainty_penalty_points: Decimal = Field(default=Decimal("0"), ge=Decimal("0"), le=Decimal("50"))


class BudgetOptimizeRequest(BaseModel):
    """Request payload for evidence-gated P0/P1 split and Multiple-Choice Knapsack optimization."""

    model_config = ConfigDict(extra="forbid")
    plan_id: str = Field(default="PLAN-API-001", min_length=1, max_length=64)
    plan_title: str = Field(default="호텔 예산 배분안", min_length=1, max_length=160)
    total_budget_krw: Decimal = Field(..., ge=Decimal("0"))
    budget_bucket_krw: Decimal = Field(default=Decimal("10000"), gt=Decimal("0"))
    items: list[BudgetRequestItemSchema] = Field(..., min_length=1, max_length=50)


class PurchaseClassificationItemSchema(BaseModel):
    """Single purchase, IT, activity, finance, or construction request to auto-classify."""

    model_config = ConfigDict(extra="forbid")
    request_id: str = Field(..., min_length=1, max_length=64)
    requester_department: str = Field(default="미지정", max_length=64)
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="", max_length=600)
    estimated_amount_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    requested_priority: PriorityTier | None = None
    mandatory_justification: MandatoryJustificationKind | None = None
    mandatory_evidence_summary: str = Field(default="", max_length=400)
    place_name: str = Field(default="", max_length=120)
    distance_meters: int | None = Field(default=None, ge=0, le=500_000)
    source_url_or_path: str = Field(default="", max_length=400)
    is_unstructured_web_source: bool = False
    override_taxonomy_code: str = Field(default="", max_length=80)


class ProcurementClassifyBatchRequest(BaseModel):
    """Batch request to separate OPEX routine purchases from CAPEX construction and adjudicate P0/P1."""

    model_config = ConfigDict(extra="forbid")
    requests: list[PurchaseClassificationItemSchema] = Field(..., min_length=1, max_length=100)


class MerchandiseQuoteApiRequest(BaseModel):
    """Omnichannel retail merchandise or internal OPEX quote schema (CM-01..CM-10)."""

    model_config = ConfigDict(extra="forbid")
    sku_code: str = Field(..., min_length=1, max_length=64)
    item_name: str = Field(..., min_length=1, max_length=160)
    track: CommerceTrack = CommerceTrack.RETAIL_MERCHANDISE
    category: CommerceProductCategory
    settlement_model: SettlementAccountingModel = SettlementAccountingModel.PRINCIPAL_RESALE
    channel: SpatialChannel = SpatialChannel.WALKING_UNDER_1KM
    audience: TargetAudience = TargetAudience.GENERAL_CONSUMER
    quantity: Decimal = Field(..., gt=Decimal("0"))
    base_unit_cost_krw: Decimal = Field(..., ge=Decimal("0"))
    packaging_unit_cost_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    wastage_rate_percent: Decimal | None = Field(default=None, ge=Decimal("0"), le=Decimal("90"))
    return_loss_rate_percent: Decimal | None = Field(default=None, ge=Decimal("0"), le=Decimal("90"))
    target_margin_percent: Decimal | None = Field(default=None, ge=Decimal("0"), lt=Decimal("100"))
    retail_unit_price_krw: Decimal | None = Field(default=None, ge=Decimal("0"))
    commission_rate_percent: Decimal = Field(default=Decimal("15"), ge=Decimal("0"), le=Decimal("100"))
    vat_rate_percent: Decimal = Field(default=Decimal("10"), ge=Decimal("0"), le=Decimal("30"))
    is_traditional_liquor: bool = False
    has_cosmetics_responsible_seller: bool = True
    shelf_life_days: int | None = Field(default=None, ge=0, le=3650)
    has_pet_medical_drug_claim: bool = False
    has_pet_feed_registration: bool = True
    has_wellness_medical_claim: bool = False
    has_health_functional_food_notice: bool = True


class VenueBundleItemApiSchema(BaseModel):
    """Single linked venue item (VN-01..VN-08 x 4 orthogonal attributes)."""

    model_config = ConfigDict(extra="forbid")
    venue_id: str = Field(..., min_length=1, max_length=64)
    venue_name: str = Field(..., min_length=1, max_length=160)
    venue_category: VenueCategory
    ownership: VenueOwnership = VenueOwnership.EXTERNAL_PARTNER
    settlement_model: SettlementAccountingModel = SettlementAccountingModel.AGENT_COMMISSION
    channel: SpatialChannel = SpatialChannel.VEHICLE_1_TO_15KM
    weather_exposure: WeatherExposure = WeatherExposure.INDOOR_ALL_WEATHER
    audience: TargetAudience = TargetAudience.GENERAL_CONSUMER
    participant_or_slot_count: Decimal = Field(..., gt=Decimal("0"))
    partner_unit_cost_krw: Decimal = Field(..., ge=Decimal("0"))
    customer_unit_price_krw: Decimal = Field(..., ge=Decimal("0"))
    commission_rate_percent: Decimal = Field(default=Decimal("15"), ge=Decimal("0"), le=Decimal("100"))
    has_medical_procedure_claim: bool = False
    indoor_fallback_venue_name: str = Field(default="", max_length=160)
    has_weather_refund_policy: bool = False


class VenueBundleEstimateApiRequest(BaseModel):
    """Combined merchandise (CM-01..10) and linked-venue (VN-01..08) bundle estimate payload."""

    model_config = ConfigDict(extra="forbid")
    bundle_id: str = Field(default="BND-API-001", min_length=1, max_length=64)
    bundle_title: str = Field(default="전 품목 상품·연계 장소 번들 가견적", min_length=1, max_length=160)
    audience: TargetAudience = TargetAudience.GENERAL_CONSUMER
    merchandise_items: list[MerchandiseQuoteApiRequest] = Field(default_factory=list, max_length=50)
    venue_items: list[VenueBundleItemApiSchema] = Field(default_factory=list, max_length=50)
    bundle_discount_percent: Decimal = Field(default=Decimal("0"), ge=Decimal("0"), lt=Decimal("100"))


class ReferencePackUpsertApiRequest(BaseModel):
    """Request payload for persistently registering or updating a versioned reference pack in SQLite."""

    model_config = ConfigDict(extra="forbid")
    pack_id: str = Field(..., min_length=3, max_length=80, pattern=r"^[a-z0-9][a-z0-9_-]*$")
    domain_key: str = Field(..., min_length=2, max_length=64)
    version: str = Field(..., min_length=1, max_length=64)
    effective_from: date
    effective_to: date
    authority_name: str = Field(..., min_length=2, max_length=160)
    source_reference: str = Field(..., min_length=2, max_length=400)
    payload: dict[str, Any] = Field(default_factory=dict)


class HistoryCompareApiRequest(BaseModel):
    """Request payload comparing two saved SQLite calculation runs side-by-side."""

    model_config = ConfigDict(extra="forbid")
    baseline_run_id: str = Field(..., min_length=3, max_length=64)
    target_run_id: str = Field(..., min_length=3, max_length=64)


class MultiFileQuoteItemSchema(BaseModel):
    """Single uploaded vendor quote document (one of the 7 allowed non-PDF formats)."""

    model_config = ConfigDict(extra="forbid")
    filename: str = Field(..., min_length=1, max_length=255)
    raw_text: str = Field(..., min_length=1, max_length=512_000)


class MultiFileEstimateCompareApiRequest(BaseModel):
    """Cross-compare unit prices across multiple uploaded quote files (CSV/TSV/JSON/JSONL/YAML/MD/TXT)."""

    model_config = ConfigDict(extra="forbid")
    estimate_id: str = Field(default="EST-MULTI-001", min_length=1, max_length=64)
    estimate_title: str = Field(default="복수 견적 파일 교차 비교 가견적", min_length=1, max_length=160)
    item_name: str = Field(default="비교 대상 품목", min_length=1, max_length=160)
    requested_quantity: Decimal = Field(default=Decimal("100"), gt=Decimal("0"))
    unit_name: str = Field(default="EA", min_length=1, max_length=32)
    quote_reference_date: date = Field(default_factory=date.today)
    exchange_rates_to_target: dict[str, Decimal] = Field(
        default_factory=lambda: {"KRW": Decimal("1"), "USD": Decimal("1380")}
    )
    files: list[MultiFileQuoteItemSchema] = Field(..., min_length=2, max_length=20)


class NumericFactApiSchema(BaseModel):
    """Structured numeric fact payload for compatibility and claim-verification endpoints."""

    model_config = ConfigDict(extra="forbid")
    fact_id: str = Field(..., min_length=1, max_length=64)
    tenant_id: str = Field(default="local-workspace", min_length=1, max_length=64)
    metric_name: str = Field(..., min_length=1, max_length=120)
    entity_name: str = Field(..., min_length=1, max_length=120)
    exact_decimal_value: Decimal
    unit_name: str = Field(default="KRW", min_length=1, max_length=32)
    currency_code: str | None = Field(default="KRW", max_length=16)
    scale_multiplier: Decimal = Field(default=Decimal("1"), gt=Decimal("0"))
    period_start_date: date | None = None
    period_end_date: date | None = None
    accounting_basis: str | None = Field(default=None, max_length=64)
    document_id: str = Field(default="DOC-LOCAL", min_length=1, max_length=64)
    exact_quote_text: str = Field(default="", max_length=400)


class FactComparisonApiRequest(BaseModel):
    """Check unit/currency/period/basis comparability and detect value conflicts across facts."""

    model_config = ConfigDict(extra="forbid")
    baseline_fact: NumericFactApiSchema
    target_fact: NumericFactApiSchema
    additional_facts: list[NumericFactApiSchema] = Field(default_factory=list, max_length=50)
    explicit_currency_exchange_rate: Decimal | None = Field(default=None, gt=Decimal("0"))


class DraftClaimApiSchema(BaseModel):
    """Single numeric claim from a draft report to verify against grounded facts or calculations."""

    model_config = ConfigDict(extra="forbid")
    claim_text: str = Field(..., min_length=1, max_length=400)
    claimed_decimal_value: Decimal
    claimed_unit_name: str = Field(default="KRW", min_length=1, max_length=32)
    referenced_fact_ids: list[str] = Field(default_factory=list, max_length=20)
    referenced_calculation_id: str | None = Field(default=None, max_length=64)
    referenced_metric_key: str | None = Field(default=None, max_length=64)


class CalculationRecordApiSchema(BaseModel):
    """Deterministic calculation record supporting claim verification."""

    model_config = ConfigDict(extra="forbid")
    calculation_id: str = Field(..., min_length=1, max_length=64)
    description: str = Field(default="deterministic calculation", min_length=1, max_length=200)
    input_fact_ids: list[str] = Field(default_factory=list, max_length=50)
    output_metrics: dict[str, Decimal] = Field(default_factory=dict)


class ClaimVerificationApiRequest(BaseModel):
    """Verify draft numeric claims 1:1 against structured facts and deterministic calculation records."""

    model_config = ConfigDict(extra="forbid")
    run_id: str = Field(default="VERIFY-LOCAL-001", min_length=1, max_length=64)
    draft_claims: list[DraftClaimApiSchema] = Field(..., min_length=1, max_length=100)
    numeric_facts: list[NumericFactApiSchema] = Field(default_factory=list, max_length=100)
    calculation_records: list[CalculationRecordApiSchema] = Field(default_factory=list, max_length=50)
    decimal_tolerance: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
