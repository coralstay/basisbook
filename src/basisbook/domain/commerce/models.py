# ---
# title: basisbook.domain.commerce.models
# description: '전 품목 커머스(CM-01~10, 반려동물·웰니스 포함), 연계 장소(VN-01~08), 4대 직교 속성, K-IFRS 1115 수익 인식 및 규제 차단 불변 모델'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] Alloy 정형명세(formal/alloy/CommerceAndVenueModel.als)에 선언한 상품 8군, 장소 8군, 4대 직교 속성,
#   회계 수익 인식, Fail-Closed 규제 차단 코드를 파이썬 불변 값 객체와 1:1 대응시킨다.
# [동작] 열거형 10종과 불변 dataclass 8종을 정의한다.
# [확인] tests/unit/test_commerce_and_venue_engine.py 및 tests/unit/test_domain_policies.py(외부 의존성 0개 AST 검사).
# [한계] 다중 통화 환전 변환은 입력 단계에서 원화(KRW) 기준 Decimal로 정규화된 금액을 전제한다.

"""Immutable value objects and enums mirroring formal/alloy/CommerceAndVenueModel.als."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


class CommerceTrack(StrEnum):
    """Accounting separation preventing OPEX consumption from colliding with customer sales."""

    OPEX_INTERNAL = "opex_internal"
    RETAIL_MERCHANDISE = "retail_merchandise"
    PARTNER_VENUE_BUNDLE = "partner_venue_bundle"


class CommerceProductCategory(StrEnum):
    """Ten omnichannel retail and merchandise categories (CM-01..CM-10, incl. Pet & Wellness)."""

    CM01_BEAUTY_BATH = "CM-01"
    CM02_APPAREL_FASHION = "CM-02"
    CM03_LINEN_HOME_GOODS = "CM-03"
    CM04_BEVERAGE_CAFE = "CM-04"
    CM05_ALCOHOL_WINE = "CM-05"
    CM06_BAKERY_CONFECTIONERY = "CM-06"
    CM07_LIFESTYLE_KIDS_TRAVEL = "CM-07"
    CM08_VOUCHER_SUBSCRIPTION = "CM-08"
    CM09_PET_FOOD_CARE_GOODS = "CM-09"
    CM10_WELLNESS_SUPPLEMENT_RECOVERY = "CM-10"


class VenueCategory(StrEnum):
    """Eight linkable partner or owned venue categories (VN-01..VN-08)."""

    VN01_DINING_NIGHTLIFE = "VN-01"
    VN02_OUTDOOR_MARINE_SPORTS = "VN-02"
    VN03_WELLNESS_SPA_BEAUTY = "VN-03"
    VN04_CULTURE_ARTS_KIDS = "VN-04"
    VN05_RETAIL_BOUTIQUE_POPUP = "VN-05"
    VN06_SPACE_WORKATION_EVENT = "VN-06"
    VN07_MOBILITY_TOURS_TRANSFER = "VN-07"
    VN08_CONVENIENCE_CARE_PET = "VN-08"


class VenueOwnership(StrEnum):
    """Orthogonal Attribute 1: Operational ownership boundary of a linked venue."""

    OWNED = "owned"
    TENANT = "tenant"
    EXTERNAL_PARTNER = "external_partner"
    BENCHMARK_ONLY = "benchmark_only"


class SettlementAccountingModel(StrEnum):
    """Orthogonal Attribute 2: K-IFRS 1115 principal vs agent commercial settlement model."""

    PRINCIPAL_RESALE = "principal_resale"
    AGENT_COMMISSION = "agent_commission"
    PREPAID_VOUCHER = "prepaid_voucher"
    FREE_REFERRAL = "free_referral"


class SpatialChannel(StrEnum):
    """Orthogonal Attribute 3a: Physical proximity or online delivery channel."""

    WALKING_UNDER_1KM = "walking_under_1km"
    VEHICLE_1_TO_15KM = "vehicle_1_to_15km"
    REGIONAL_OVER_15KM = "regional_over_15km"
    ONLINE_DELIVERY = "online_delivery"


class WeatherExposure(StrEnum):
    """Orthogonal Attribute 3b: Indoor all-weather vs outdoor weather-dependent venue."""

    INDOOR_ALL_WEATHER = "indoor_all_weather"
    OUTDOOR_WEATHER_DEPENDENT = "outdoor_weather_dependent"


class TargetAudience(StrEnum):
    """Orthogonal Attribute 4: Intended customer group (explicitly includes general B2C buyers)."""

    GENERAL_CONSUMER = "general_consumer"
    GUEST_BUNDLE = "guest_bundle"
    CORPORATE_MICE = "corporate_mice"
    SPECIAL_SEGMENT = "special_segment"


class RevenueRecognitionBasis(StrEnum):
    """Accounting recognition basis aligned with K-IFRS 1115."""

    GROSS_PRINCIPAL = "gross_principal"
    NET_COMMISSION = "net_commission"
    DEFERRED_LIABILITY = "deferred_liability"
    NON_REVENUE_BENCHMARK = "non_revenue_benchmark"


class ComplianceBlockCode(StrEnum):
    """Fail-Closed regulatory and accounting block codes verified in Alloy."""

    OPEX_NOT_CUSTOMER_SELLABLE = "OPEX_NOT_CUSTOMER_SELLABLE"
    ALCOHOL_ONLINE_BLOCKED = "ALCOHOL_ONLINE_BLOCKED"
    MEDICAL_BOUNDARY_BLOCKED = "MEDICAL_BOUNDARY_BLOCKED"
    OUTDOOR_FALLBACK_REQUIRED = "OUTDOOR_FALLBACK_REQUIRED"
    BENCHMARK_NON_TRANSACTABLE = "BENCHMARK_NON_TRANSACTABLE"
    PET_MEDICAL_DRUG_BLOCKED = "PET_MEDICAL_DRUG_BLOCKED"
    WELLNESS_MEDICAL_CLAIM_BLOCKED = "WELLNESS_MEDICAL_CLAIM_BLOCKED"


@dataclass(frozen=True, slots=True)
class CommerceProductDefinition:
    """Catalog metadata for one CM-01..CM-08 merchandise category."""

    category: CommerceProductCategory
    korean_label: str
    example_items: tuple[str, ...]
    regulatory_references: tuple[str, ...]
    default_wastage_rate_percent: Decimal
    default_return_loss_rate_percent: Decimal
    default_target_margin_percent: Decimal
    default_vat_rate_percent: Decimal


@dataclass(frozen=True, slots=True)
class VenueCategoryDefinition:
    """Catalog metadata for one VN-01..VN-08 linked venue category."""

    category: VenueCategory
    korean_label: str
    example_venues: tuple[str, ...]
    default_pricing_unit: str
    regulatory_references: tuple[str, ...]
    typical_weather_exposure: WeatherExposure
    recommended_indoor_fallback_categories: tuple[VenueCategory, ...]


@dataclass(frozen=True, slots=True)
class MerchandiseQuoteRequest:
    """Input for calculating landed cost, retail price, margin, and compliance for one SKU."""

    sku_code: str
    item_name: str
    track: CommerceTrack
    category: CommerceProductCategory
    settlement_model: SettlementAccountingModel
    channel: SpatialChannel
    audience: TargetAudience
    quantity: Decimal
    base_unit_cost_krw: Decimal
    packaging_unit_cost_krw: Decimal = Decimal("0")
    wastage_rate_percent: Decimal | None = None
    return_loss_rate_percent: Decimal | None = None
    target_margin_percent: Decimal | None = None
    retail_unit_price_krw: Decimal | None = None
    commission_rate_percent: Decimal = Decimal("15")
    vat_rate_percent: Decimal = Decimal("10")
    is_traditional_liquor: bool = False
    has_cosmetics_responsible_seller: bool = True
    shelf_life_days: int | None = None
    has_pet_medical_drug_claim: bool = False
    has_pet_feed_registration: bool = True
    has_wellness_medical_claim: bool = False
    has_health_functional_food_notice: bool = True


@dataclass(frozen=True, slots=True)
class MerchandiseQuoteResult:
    """Deterministic landed cost, K-IFRS 1115 revenue basis, and compliance verdict for one SKU."""

    sku_code: str
    item_name: str
    track: CommerceTrack
    category: CommerceProductCategory
    settlement_model: SettlementAccountingModel
    revenue_recognition_basis: RevenueRecognitionBasis
    channel: SpatialChannel
    audience: TargetAudience
    quantity: Decimal
    landed_unit_cost_krw: Decimal
    total_landed_cost_krw: Decimal
    retail_unit_price_excl_vat_krw: Decimal
    retail_unit_price_incl_vat_krw: Decimal
    gross_customer_billing_krw: Decimal
    recognized_revenue_krw: Decimal
    partner_payout_krw: Decimal
    estimated_gross_profit_krw: Decimal
    realized_margin_percent: Decimal
    is_sellable: bool
    compliance_blocks: tuple[ComplianceBlockCode, ...]
    advisory_warnings: tuple[str, ...]
    regulatory_references: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class VenueBundleItemRequest:
    """Input for one linked venue slot or experience inside a bundle or standalone sale."""

    venue_id: str
    venue_name: str
    venue_category: VenueCategory
    ownership: VenueOwnership
    settlement_model: SettlementAccountingModel
    channel: SpatialChannel
    weather_exposure: WeatherExposure
    audience: TargetAudience
    participant_or_slot_count: Decimal
    partner_unit_cost_krw: Decimal
    customer_unit_price_krw: Decimal
    commission_rate_percent: Decimal = Decimal("15")
    has_medical_procedure_claim: bool = False
    indoor_fallback_venue_name: str = ""
    has_weather_refund_policy: bool = False


@dataclass(frozen=True, slots=True)
class VenueBundleItemResult:
    """Deterministic evaluation result for one linked venue item."""

    venue_id: str
    venue_name: str
    venue_category: VenueCategory
    ownership: VenueOwnership
    settlement_model: SettlementAccountingModel
    revenue_recognition_basis: RevenueRecognitionBasis
    channel: SpatialChannel
    weather_exposure: WeatherExposure
    audience: TargetAudience
    participant_or_slot_count: Decimal
    total_partner_cost_krw: Decimal
    gross_customer_billing_krw: Decimal
    recognized_revenue_krw: Decimal
    partner_payout_krw: Decimal
    estimated_gross_profit_krw: Decimal
    is_sellable: bool
    compliance_blocks: tuple[ComplianceBlockCode, ...]
    advisory_warnings: tuple[str, ...]
    indoor_fallback_venue_name: str


@dataclass(frozen=True, slots=True)
class VenueBundleEstimateRequest:
    """Combined omnichannel bundle mixing any merchandise SKUs (CM-01..08) and linked venues (VN-01..08)."""

    bundle_id: str
    bundle_title: str
    audience: TargetAudience
    merchandise_items: tuple[MerchandiseQuoteRequest, ...] = ()
    venue_items: tuple[VenueBundleItemRequest, ...] = ()
    bundle_discount_percent: Decimal = Decimal("0")


@dataclass(frozen=True, slots=True)
class VenueBundleEstimateResult:
    """Aggregated K-IFRS 1115 and compliance verdict for an omnichannel product + venue bundle."""

    bundle_id: str
    bundle_title: str
    audience: TargetAudience
    merchandise_results: tuple[MerchandiseQuoteResult, ...]
    venue_results: tuple[VenueBundleItemResult, ...]
    bundle_discount_percent: Decimal
    gross_before_discount_krw: Decimal
    discount_amount_krw: Decimal
    final_customer_billing_krw: Decimal
    total_recognized_revenue_krw: Decimal
    total_deferred_liability_krw: Decimal
    total_partner_payout_krw: Decimal
    total_direct_cost_krw: Decimal
    total_gross_profit_krw: Decimal
    blended_margin_percent: Decimal
    is_sellable: bool
    all_compliance_blocks: tuple[ComplianceBlockCode, ...]
    all_advisory_warnings: tuple[str, ...]
    deterministic_hash_sha256: str
