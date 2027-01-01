# ---
# title: basisbook.domain.expenditure_taxonomy.classifier
# description: '구매·공사·금융·액티비티 요청을 OPEX/CAPEX 분리·36종 표준 분류·P0/P1 증빙 판정·결재선·크롤링 경계로 결정론적 라우팅하는 순수 도메인 분류기'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 현업 구매요청 당사자가 일상 운영(호텔·사무/IT·주변 액티비티·금융상품)과 실내건축·리모델링 요청을
#   혼합하거나 주관적 P0를 남발할 때, LLM 추측 없이 파이썬 규칙으로 정확히 분류·판정·분리한다.
# [동작] 입력: RawPurchaseRequest(단건/배치) ->
#   처리: 명시 코드 또는 정규화 키워드 점수 매칭 -> 장소 관계·크롤링 경계 판정 ->
#   당사자 P0 요청 증빙 검증(미증빙 시 P1 자동 강등) -> 트랙·금액별 결재선 결정 ->
#   출력: ClassifiedPurchaseRequest / TrackSplitClassificationReport / BudgetRequestItem 브리지.
# [확인] tests/unit/test_expenditure_taxonomy.py 및 POST /api/v1/procurement/classify 통합 테스트.
# [한계] 키워드 사전에 없는 신조어 요청은 FALLBACK_NEEDS_REVIEW로 표기해 담당자 코드 지정(override_taxonomy_code)을 안내한다.

"""Deterministic Python classifier for OPEX/CAPEX separation, 36-item taxonomy, and P0/P1 adjudication."""

from __future__ import annotations

from collections.abc import Sequence
from decimal import Decimal

from basisbook.domain.budget_optimizer.models import (
    BudgetDomainScope,
    BudgetRequestItem,
    ItemValueScores,
    PriorityTier,
    ProcurementOption,
)
from basisbook.domain.expenditure_taxonomy.catalog import STANDARD_EXPENDITURE_CATALOG, get_taxonomy_item
from basisbook.domain.expenditure_taxonomy.models import (
    ApprovalLane,
    ClassifiedPurchaseRequest,
    ExpenditureDomain,
    ExpenditureTrack,
    IntakeChannelRoute,
    PlaceRelation,
    PriorityAdjudicationVerdict,
    RawPurchaseRequest,
    TaxonomyItemDefinition,
    TrackSplitClassificationReport,
)

CAPEX_EXECUTIVE_THRESHOLD_KRW = Decimal("30000000")
FALLBACK_OPEX_CODE = "opex.office.stationery_and_pantry"
FALLBACK_CAPEX_CODE = "capex.const.02_carpentry_and_drywall"
_CONSTRUCTION_HINT_TOKENS = ("공사", "리모델링", "신축", "실내건축", "시공", "철거", "인테리어", "설계", "감리")
_WEB_URL_PREFIXES = ("http://", "https://")


def _normalize_search_text(raw_request: RawPurchaseRequest) -> str:
    combined = " ".join(
        (raw_request.title, raw_request.description, raw_request.requester_department, raw_request.place_name)
    )
    return " ".join(combined.lower().split())


def _match_taxonomy_item(
    raw_request: RawPurchaseRequest,
) -> tuple[TaxonomyItemDefinition, tuple[str, ...], str]:
    if raw_request.override_taxonomy_code.strip():
        explicit_item = get_taxonomy_item(raw_request.override_taxonomy_code.strip())
        return explicit_item, (explicit_item.taxonomy_code,), "EXPLICIT_CODE"

    normalized_text = _normalize_search_text(raw_request)
    has_construction_hint = any(token in normalized_text for token in _CONSTRUCTION_HINT_TOKENS)
    best_item: TaxonomyItemDefinition | None = None
    best_matches: tuple[str, ...] = ()
    best_score = 0

    for candidate in STANDARD_EXPENDITURE_CATALOG:
        matched = tuple(keyword for keyword in candidate.keywords if keyword.lower() in normalized_text)
        if not matched:
            continue
        score = sum(max(2, len(keyword)) for keyword in matched)
        if has_construction_hint and candidate.track == ExpenditureTrack.CAPEX_INTERIOR_CONSTRUCTION:
            score += 4
        if score > best_score:
            best_score = score
            best_item = candidate
            best_matches = matched

    if best_item is not None:
        confidence = "HIGH" if best_score >= 6 or len(best_matches) >= 2 else "MEDIUM"
        return best_item, best_matches, confidence

    fallback_code = FALLBACK_CAPEX_CODE if has_construction_hint else FALLBACK_OPEX_CODE
    return get_taxonomy_item(fallback_code), (), "FALLBACK_NEEDS_REVIEW"


def _resolve_place_relation(raw_request: RawPurchaseRequest, item: TaxonomyItemDefinition) -> PlaceRelation:
    if raw_request.distance_meters is not None and raw_request.distance_meters > 0:
        if item.domain == ExpenditureDomain.NEARBY_ECOSYSTEM_AND_ACTIVITY:
            return item.default_place_relation
        return PlaceRelation.NEARBY_PARTNER
    return item.default_place_relation


def _resolve_intake_route(raw_request: RawPurchaseRequest) -> IntakeChannelRoute:
    source_lower = raw_request.source_url_or_path.strip().lower()
    if raw_request.is_unstructured_web_source or source_lower.startswith(_WEB_URL_PREFIXES):
        return IntakeChannelRoute.EXTERNAL_CRAWLER_NORMALIZATION_REQUIRED
    return IntakeChannelRoute.DIRECT_STRUCTURED_7_FORMATS


def _adjudicate_priority(
    raw_request: RawPurchaseRequest,
    item: TaxonomyItemDefinition,
) -> tuple[PriorityTier, PriorityAdjudicationVerdict, str]:
    requested = raw_request.requested_priority
    mandatory_justification = raw_request.mandatory_justification
    has_valid_evidence = (
        mandatory_justification is not None
        and len(raw_request.mandatory_evidence_summary.strip()) >= 8
    )
    if requested == PriorityTier.P0_MANDATORY:
        if mandatory_justification is not None and has_valid_evidence:
            return (
                PriorityTier.P0_MANDATORY,
                PriorityAdjudicationVerdict.CONFIRMED_P0,
                f"필수 사유({mandatory_justification.value}) 및 증빙 확인으로 P0 확정",
            )
        return (
            PriorityTier.P1_VALUE_ADD,
            PriorityAdjudicationVerdict.DOWNGRADED_UNVERIFIED_P0,
            "당사자 P0 요청이나 법정·안전·판매중단·계약 사유 또는 구체 증빙(8자 이상)이 누락되어 P1로 자동 강등",
        )
    if requested == PriorityTier.P2_DEFERRABLE:
        return (
            PriorityTier.P2_DEFERRABLE,
            PriorityAdjudicationVerdict.CLASSIFIED_P2,
            "당사자 요청에 따라 차기 이월 가능(P2) 항목으로 분류",
        )
    if mandatory_justification is not None and has_valid_evidence:
        return (
            PriorityTier.P0_MANDATORY,
            PriorityAdjudicationVerdict.CONFIRMED_P0,
            f"명시적 필수 사유({mandatory_justification.value})와 증빙이 제출되어 P0로 자동 승격",
        )
    return (
        PriorityTier.P1_VALUE_ADD,
        PriorityAdjudicationVerdict.CLASSIFIED_P1,
        f"표준 항목({item.taxonomy_code}) 기준 일반 우선순위(P1)로 분류 (배낭 최적화 대상)",
    )


def _resolve_approval_lane(
    item: TaxonomyItemDefinition,
    estimated_amount_krw: Decimal,
) -> ApprovalLane:
    if item.track == ExpenditureTrack.CAPEX_INTERIOR_CONSTRUCTION:
        if estimated_amount_krw >= CAPEX_EXECUTIVE_THRESHOLD_KRW:
            return ApprovalLane.EXECUTIVE_CAPEX_BOARD
        return ApprovalLane.CAPEX_CONSTRUCTION_COMMITTEE
    if item.domain == ExpenditureDomain.FINANCIAL_AND_INSURANCE:
        return ApprovalLane.OPEX_FINANCE_TREASURY
    if item.domain == ExpenditureDomain.OFFICE_AND_IT_COMPANY and item.taxonomy_code.startswith("opex.it."):
        return ApprovalLane.OPEX_IT_FINOPS_REVIEW
    return ApprovalLane.OPEX_DEPARTMENT_MANAGER


def classify_purchase_request(raw_request: RawPurchaseRequest) -> ClassifiedPurchaseRequest:
    """Deterministically classify a purchase, finance, activity, or construction request."""
    if not raw_request.request_id.strip() or not raw_request.title.strip():
        raise ValueError("request_id and title must be non-empty")
    if raw_request.estimated_amount_krw < Decimal("0"):
        raise ValueError("estimated_amount_krw must be non-negative")

    taxonomy_item, matched_keywords, confidence_label = _match_taxonomy_item(raw_request)
    place_relation = _resolve_place_relation(raw_request, taxonomy_item)
    intake_route = _resolve_intake_route(raw_request)
    final_priority, priority_verdict, priority_reason = _adjudicate_priority(raw_request, taxonomy_item)
    approval_lane = _resolve_approval_lane(taxonomy_item, raw_request.estimated_amount_krw)

    return ClassifiedPurchaseRequest(
        request_id=raw_request.request_id.strip(),
        requester_department=raw_request.requester_department.strip() or "미지정",
        title=raw_request.title.strip(),
        estimated_amount_krw=raw_request.estimated_amount_krw,
        track=taxonomy_item.track,
        domain=taxonomy_item.domain,
        taxonomy_code=taxonomy_item.taxonomy_code,
        korean_label=taxonomy_item.korean_label,
        standard_reference=taxonomy_item.standard_reference,
        cost_category=taxonomy_item.default_cost_category,
        place_relation=place_relation,
        pricing_mechanics=taxonomy_item.default_pricing_mechanics,
        accounting_treatment=taxonomy_item.accounting_treatment,
        comparison_context_keys=taxonomy_item.comparison_context_keys,
        requested_priority=raw_request.requested_priority,
        final_priority=final_priority,
        priority_verdict=priority_verdict,
        priority_reason=priority_reason,
        required_evidence_checklist=taxonomy_item.p0_evidence_requirements,
        approval_lane=approval_lane,
        intake_route=intake_route,
        matched_keywords=matched_keywords,
        confidence_label=confidence_label,
    )


def classify_and_split_requests(raw_requests: Sequence[RawPurchaseRequest]) -> TrackSplitClassificationReport:
    """Classify a mixed batch of requests and strictly split OPEX routine from CAPEX construction."""
    classified_all = [classify_purchase_request(request) for request in raw_requests]
    opex_items = tuple(item for item in classified_all if item.track == ExpenditureTrack.OPEX_ROUTINE_OPERATIONS)
    capex_items = tuple(item for item in classified_all if item.track == ExpenditureTrack.CAPEX_INTERIOR_CONSTRUCTION)

    counts_by_domain: dict[str, int] = {}
    for item in classified_all:
        counts_by_domain[item.domain.value] = counts_by_domain.get(item.domain.value, 0) + 1

    return TrackSplitClassificationReport(
        total_requests_count=len(classified_all),
        opex_requests=opex_items,
        capex_requests=capex_items,
        opex_total_krw=sum((item.estimated_amount_krw for item in opex_items), Decimal("0")),
        capex_total_krw=sum((item.estimated_amount_krw for item in capex_items), Decimal("0")),
        downgraded_p0_count=sum(
            1 for item in classified_all if item.priority_verdict == PriorityAdjudicationVerdict.DOWNGRADED_UNVERIFIED_P0
        ),
        external_crawler_required_count=sum(
            1 for item in classified_all if item.intake_route == IntakeChannelRoute.EXTERNAL_CRAWLER_NORMALIZATION_REQUIRED
        ),
        counts_by_domain=counts_by_domain,
    )


def classified_request_to_budget_item(
    classified: ClassifiedPurchaseRequest,
    raw_request: RawPurchaseRequest,
    value_scores: ItemValueScores,
    *,
    is_grounded: bool = True,
) -> BudgetRequestItem:
    """Bridge a classified request directly into the P0/P1 Multiple-Choice Knapsack budget optimizer."""
    if classified.estimated_amount_krw <= Decimal("0"):
        raise ValueError("estimated_amount_krw must be positive to create a BudgetRequestItem")

    domain_scope = (
        BudgetDomainScope.HOTEL_REMODELING
        if classified.track == ExpenditureTrack.CAPEX_INTERIOR_CONSTRUCTION
        else BudgetDomainScope.GUEST_PARTNER_PACKAGE
        if classified.domain == ExpenditureDomain.NEARBY_ECOSYSTEM_AND_ACTIVITY
        else BudgetDomainScope.HOTEL_OPERATIONS
    )
    primary_option = ProcurementOption(
        option_id=f"{classified.request_id}-OPT-1",
        option_label=f"{classified.korean_label} ({classified.taxonomy_code})",
        total_cost_krw=classified.estimated_amount_krw,
        is_grounded=is_grounded,
    )
    is_confirmed_p0 = classified.final_priority == PriorityTier.P0_MANDATORY
    return BudgetRequestItem(
        request_id=classified.request_id,
        department=classified.requester_department,
        domain_scope=domain_scope,
        title=classified.title,
        value_scores=value_scores,
        mandatory_justification=raw_request.mandatory_justification if is_confirmed_p0 else None,
        mandatory_evidence_summary=raw_request.mandatory_evidence_summary if is_confirmed_p0 else "",
        minimum_mandatory_option=primary_option if is_confirmed_p0 else None,
        discretionary_options=() if is_confirmed_p0 else (primary_option,),
    )
