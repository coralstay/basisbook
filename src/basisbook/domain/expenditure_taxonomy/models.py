# ---
# title: basisbook.domain.expenditure_taxonomy.models
# description: 'OPEX(일상 운영 4대 영역) vs CAPEX(실내건축·리모델링 10대 공종) 직교 5축 비용 분류 및 P0/P1 자동 판정 불변 모델'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 일상 운영 구매(호텔·사무/IT·주변 액티비티·금융상품)와 리모델링·신축 실내건축공사의
#   회계·결재·단가 구조를 구조적으로 분리하고, 5개 직교 축으로 유즈케이스 변경에 내성을 확보한다.
# [동작] 입력: 표준 파이썬 타입과 Decimal -> 처리: 불변 StrEnum 및 dataclass 정의 -> 출력: 타입 안전 분류 모델.
# [확인] tests/unit/test_expenditure_taxonomy.py 및 ~/githubs/bin/ruff check.
# [한계] 외부 HTTP 직렬화와 영속 저장은 외곽 어댑터 계층(src/basisbook/api/)에서 수행한다.

"""Immutable domain models for OPEX vs CAPEX multi-axis expenditure classification."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from basisbook.domain.budget_optimizer.models import MandatoryJustificationKind, PriorityTier
from basisbook.domain.estimation.models import CostCategory


class ExpenditureTrack(StrEnum):
    """Top-level separation between routine operating expenditure and capital construction projects."""

    OPEX_ROUTINE_OPERATIONS = "opex_routine_operations"
    CAPEX_INTERIOR_CONSTRUCTION = "capex_interior_construction"


class ExpenditureDomain(StrEnum):
    """Five comprehensive cost domains covering routine operations and interior construction."""

    HOTEL_OPERATIONS = "hotel_operations"
    OFFICE_AND_IT_COMPANY = "office_and_it_company"
    NEARBY_ECOSYSTEM_AND_ACTIVITY = "nearby_ecosystem_and_activity"
    FINANCIAL_AND_INSURANCE = "financial_and_insurance"
    INTERIOR_AND_CONSTRUCTION = "interior_and_construction"


class PlaceRelation(StrEnum):
    """Spatial and contractual relation between anchor property and target expenditure place."""

    INTERNAL_ZONE = "internal_zone"
    ON_SITE_TENANT = "on_site_tenant"
    NEARBY_PARTNER = "nearby_partner"
    NEARBY_MARKET = "nearby_market"
    EXTERNAL_CLOUD_OR_FINANCE = "external_cloud_or_finance"
    CONSTRUCTION_SITE = "construction_site"


class PricingMechanics(StrEnum):
    """Six-plus-two mathematical pricing models shared across all industries and places."""

    UNIT_PACK = "unit_pack"
    TIERED_VOLUME = "tiered_volume"
    TIME_OR_SHIFT = "time_or_shift"
    PER_PERSON_SLOT = "per_person_slot"
    COMMISSION_OR_VOUCHER = "commission_or_voucher"
    SUBSCRIPTION_OR_USAGE = "subscription_or_usage"
    PERCENT_RATE_OR_INTEREST = "percent_rate_or_interest"
    COMPOSITE_BOM_UNIT_PRICE = "composite_bom_unit_price"


class ApprovalLane(StrEnum):
    """Governance approval lane determined by expenditure track, domain, and amount threshold."""

    OPEX_DEPARTMENT_MANAGER = "opex_department_manager"
    OPEX_IT_FINOPS_REVIEW = "opex_it_finops_review"
    OPEX_FINANCE_TREASURY = "opex_finance_treasury"
    CAPEX_CONSTRUCTION_COMMITTEE = "capex_construction_committee"
    EXECUTIVE_CAPEX_BOARD = "executive_capex_board"


class IntakeChannelRoute(StrEnum):
    """Boundary between direct 7-format deterministic ingestion and isolated external web crawling."""

    DIRECT_STRUCTURED_7_FORMATS = "direct_structured_7_formats"
    EXTERNAL_CRAWLER_NORMALIZATION_REQUIRED = "external_crawler_normalization_required"


class PriorityAdjudicationVerdict(StrEnum):
    """Objective ruling on requester-claimed P0/P1/P2 priority."""

    CONFIRMED_P0 = "confirmed_p0"
    DOWNGRADED_UNVERIFIED_P0 = "downgraded_unverified_p0"
    CLASSIFIED_P1 = "classified_p1"
    CLASSIFIED_P2 = "classified_p2"


@dataclass(frozen=True, slots=True)
class TaxonomyItemDefinition:
    """Single canonical entry in the 36-item standard expenditure catalog."""

    taxonomy_code: str
    track: ExpenditureTrack
    domain: ExpenditureDomain
    subcategory_code: str
    korean_label: str
    standard_reference: str
    default_cost_category: CostCategory
    default_place_relation: PlaceRelation
    default_pricing_mechanics: PricingMechanics
    accounting_treatment: str
    comparison_context_keys: tuple[str, ...]
    keywords: tuple[str, ...]
    p0_evidence_requirements: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RawPurchaseRequest:
    """Unclassified purchase, procurement, finance, or construction request submitted by a requester."""

    request_id: str
    requester_department: str
    title: str
    description: str = ""
    estimated_amount_krw: Decimal = Decimal("0")
    requested_priority: PriorityTier | None = None
    mandatory_justification: MandatoryJustificationKind | None = None
    mandatory_evidence_summary: str = ""
    place_name: str = ""
    distance_meters: int | None = None
    source_url_or_path: str = ""
    is_unstructured_web_source: bool = False
    override_taxonomy_code: str = ""


@dataclass(frozen=True, slots=True)
class ClassifiedPurchaseRequest:
    """Deterministic classification, track routing, P0/P1 ruling, and crawler-boundary result."""

    request_id: str
    requester_department: str
    title: str
    estimated_amount_krw: Decimal
    track: ExpenditureTrack
    domain: ExpenditureDomain
    taxonomy_code: str
    korean_label: str
    standard_reference: str
    cost_category: CostCategory
    place_relation: PlaceRelation
    pricing_mechanics: PricingMechanics
    accounting_treatment: str
    comparison_context_keys: tuple[str, ...]
    requested_priority: PriorityTier | None
    final_priority: PriorityTier
    priority_verdict: PriorityAdjudicationVerdict
    priority_reason: str
    required_evidence_checklist: tuple[str, ...]
    approval_lane: ApprovalLane
    intake_route: IntakeChannelRoute
    matched_keywords: tuple[str, ...]
    confidence_label: str


@dataclass(frozen=True, slots=True)
class TrackSplitClassificationReport:
    """Batch classification report strictly separating OPEX routine purchases from CAPEX construction."""

    total_requests_count: int
    opex_requests: tuple[ClassifiedPurchaseRequest, ...]
    capex_requests: tuple[ClassifiedPurchaseRequest, ...]
    opex_total_krw: Decimal
    capex_total_krw: Decimal
    downgraded_p0_count: int
    external_crawler_required_count: int
    counts_by_domain: dict[str, int]
