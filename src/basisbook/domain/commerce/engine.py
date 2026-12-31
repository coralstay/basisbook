# ---
# title: basisbook.domain.commerce.engine
# description: '전 품목 상품(CM-01~10, 반려동물·웰니스 포함) 및 연계 장소 번들(VN-01~08 × 4속성)의 Decimal 원가·마진·K-IFRS 1115·규제 판정 순수 엔진'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] formal/alloy/CommerceAndVenueModel.als와 Z3 산술 보존식을 실제 실행 파이썬 코드에 1:1 고정해,
#   일반 소비자·방문객·기업 대상 상품 판매 및 연계 장소 번들 가견적에서 법규 위반·이중 계상·총액 오인식을 차단한다.
# [동작] 입력: MerchandiseQuoteRequest 또는 VenueBundleEstimateRequest ->
#   처리: Decimal 착지원가·판매가·마진·K-IFRS 1115 수익 인식·Fail-Closed 규제 차단 판정 ->
#   출력: MerchandiseQuoteResult / VenueBundleEstimateResult 및 감사 추적 마크다운 보고서.
# [확인] tests/unit/test_commerce_and_venue_engine.py(4,096조합 전수 검증) 및 scripts/verify_formal_specs.py.
# [한계] 개별 세법 감면·관세·복합 면세 안분은 참고 시뮬레이션 범위이며 최종 세무 처리는 세무사 검토를 거친다.

"""Pure stdlib Decimal pricing, K-IFRS 1115 revenue basis, and compliance engine for commerce & venues."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from basisbook.domain.commerce.catalog import (
    get_commerce_category_definition,
    get_venue_category_definition,
)
from basisbook.domain.commerce.models import (
    CommerceProductCategory,
    CommerceTrack,
    ComplianceBlockCode,
    MerchandiseQuoteRequest,
    MerchandiseQuoteResult,
    RevenueRecognitionBasis,
    SettlementAccountingModel,
    SpatialChannel,
    VenueBundleEstimateRequest,
    VenueBundleEstimateResult,
    VenueBundleItemRequest,
    VenueBundleItemResult,
    VenueCategory,
    VenueOwnership,
    WeatherExposure,
)

_ZERO = Decimal("0")
_ONE = Decimal("1")
_HUNDRED = Decimal("100")
_KRW_QUANTUM = Decimal("1")
_PCT_QUANTUM = Decimal("0.01")


def _round_krw(amount: Decimal) -> Decimal:
    return amount.quantize(_KRW_QUANTUM, rounding=ROUND_HALF_UP)


def _round_pct(value: Decimal) -> Decimal:
    return value.quantize(_PCT_QUANTUM, rounding=ROUND_HALF_UP)


def _validate_non_negative(value: Decimal, field_name: str) -> None:
    if value < _ZERO:
        raise ValueError(f"{field_name} must be >= 0, got {value}")


def _resolve_merchandise_revenue_basis(
    track: CommerceTrack,
    category: CommerceProductCategory,
    settlement_model: SettlementAccountingModel,
) -> RevenueRecognitionBasis:
    """Mirror Alloy MerchandisePolicy K-IFRS 1115 revenue recognition rules exactly."""
    if track == CommerceTrack.OPEX_INTERNAL:
        return RevenueRecognitionBasis.NON_REVENUE_BENCHMARK
    if category == CommerceProductCategory.CM08_VOUCHER_SUBSCRIPTION:
        return RevenueRecognitionBasis.DEFERRED_LIABILITY
    if settlement_model == SettlementAccountingModel.AGENT_COMMISSION:
        return RevenueRecognitionBasis.NET_COMMISSION
    if settlement_model in (SettlementAccountingModel.PRINCIPAL_RESALE, SettlementAccountingModel.PREPAID_VOUCHER):
        return RevenueRecognitionBasis.GROSS_PRINCIPAL
    return RevenueRecognitionBasis.NON_REVENUE_BENCHMARK


def _collect_merchandise_advisory_warnings(quote_request: MerchandiseQuoteRequest) -> tuple[str, ...]:
    """Collect statutory registration and shelf-life warnings for retail categories."""
    warnings: list[str] = []
    if (
        quote_request.category == CommerceProductCategory.CM01_BEAUTY_BATH
        and not quote_request.has_cosmetics_responsible_seller
    ):
        warnings.append("화장품법상 화장품책임판매업 등록 및 전성분·사용기한 표시 확인이 필요합니다.")
    if (
        quote_request.category == CommerceProductCategory.CM06_BAKERY_CONFECTIONERY
        and (quote_request.shelf_life_days is None or quote_request.shelf_life_days <= 0)
    ):
        warnings.append("케이크·베이커리·제과 품목은 소비기한(일) 및 콜드체인 배송 조건을 명시해야 합니다.")
    if (
        quote_request.category == CommerceProductCategory.CM09_PET_FOOD_CARE_GOODS
        and not quote_request.has_pet_feed_registration
    ):
        warnings.append("사료관리법상 단미·보조사료 성분 등록 및 유통기한·원료 표시 확인이 필요합니다.")
    if (
        quote_request.category == CommerceProductCategory.CM10_WELLNESS_SUPPLEMENT_RECOVERY
        and not quote_request.has_health_functional_food_notice
    ):
        warnings.append("건강기능식품에 관한 법률상 일반판매업 신고 및 표시·광고 사전심의 확인이 필요합니다.")
    return tuple(warnings)


def _collect_merchandise_compliance(
    quote_request: MerchandiseQuoteRequest,
) -> tuple[tuple[ComplianceBlockCode, ...], tuple[str, ...]]:
    """Evaluate Fail-Closed compliance blocks (mirroring Alloy 9 assertions) and advisory warnings."""
    blocks: list[ComplianceBlockCode] = []

    if quote_request.track == CommerceTrack.OPEX_INTERNAL:
        blocks.append(ComplianceBlockCode.OPEX_NOT_CUSTOMER_SELLABLE)
    if (
        quote_request.track == CommerceTrack.RETAIL_MERCHANDISE
        and quote_request.category == CommerceProductCategory.CM05_ALCOHOL_WINE
        and quote_request.channel == SpatialChannel.ONLINE_DELIVERY
        and not quote_request.is_traditional_liquor
    ):
        blocks.append(ComplianceBlockCode.ALCOHOL_ONLINE_BLOCKED)
    if (
        quote_request.track == CommerceTrack.RETAIL_MERCHANDISE
        and quote_request.category == CommerceProductCategory.CM09_PET_FOOD_CARE_GOODS
        and quote_request.has_pet_medical_drug_claim
    ):
        blocks.append(ComplianceBlockCode.PET_MEDICAL_DRUG_BLOCKED)
    if (
        quote_request.track == CommerceTrack.RETAIL_MERCHANDISE
        and quote_request.category == CommerceProductCategory.CM10_WELLNESS_SUPPLEMENT_RECOVERY
        and quote_request.has_wellness_medical_claim
    ):
        blocks.append(ComplianceBlockCode.WELLNESS_MEDICAL_CLAIM_BLOCKED)

    return tuple(blocks), _collect_merchandise_advisory_warnings(quote_request)


def _compute_merchandise_pricing_and_revenue(
    quote_request: MerchandiseQuoteRequest,
    landed_unit_cost: Decimal,
    target_margin_percent: Decimal,
    vat_rate_percent: Decimal,
    revenue_basis: RevenueRecognitionBasis,
) -> tuple[Decimal, Decimal, Decimal, Decimal, Decimal, Decimal]:
    """Compute retail unit price, customer billing, recognized revenue, partner payout, and profit."""
    if quote_request.retail_unit_price_krw is not None:
        retail_incl_vat = _round_krw(quote_request.retail_unit_price_krw)
        retail_excl_vat = _round_krw(retail_incl_vat / (_ONE + vat_rate_percent / _HUNDRED))
    elif quote_request.track == CommerceTrack.OPEX_INTERNAL:
        retail_excl_vat = _ZERO
        retail_incl_vat = _ZERO
    else:
        margin_divisor = _ONE - (target_margin_percent / _HUNDRED)
        if margin_divisor <= _ZERO:
            raise ValueError("target_margin_percent must be strictly less than 100")
        retail_excl_vat = _round_krw(landed_unit_cost / margin_divisor)
        retail_incl_vat = _round_krw(retail_excl_vat * (_ONE + vat_rate_percent / _HUNDRED))

    total_landed_cost = _round_krw(landed_unit_cost * quote_request.quantity)
    gross_billing = _round_krw(retail_incl_vat * quote_request.quantity)
    if revenue_basis == RevenueRecognitionBasis.NET_COMMISSION:
        recognized_revenue = _round_krw(gross_billing * (quote_request.commission_rate_percent / _HUNDRED))
        partner_payout = gross_billing - recognized_revenue
        gross_profit = recognized_revenue - _round_krw(quote_request.packaging_unit_cost_krw * quote_request.quantity)
    elif revenue_basis == RevenueRecognitionBasis.GROSS_PRINCIPAL:
        recognized_revenue = _round_krw(retail_excl_vat * quote_request.quantity)
        partner_payout = _ZERO
        gross_profit = recognized_revenue - total_landed_cost
    else:
        recognized_revenue = _ZERO
        partner_payout = _ZERO
        gross_profit = _ZERO
    return retail_excl_vat, retail_incl_vat, gross_billing, recognized_revenue, partner_payout, gross_profit


def evaluate_merchandise_quote(quote_request: MerchandiseQuoteRequest) -> MerchandiseQuoteResult:
    """Evaluate landed cost, retail pricing, K-IFRS 1115 revenue, and compliance for one SKU."""
    if quote_request.track == CommerceTrack.PARTNER_VENUE_BUNDLE:
        raise ValueError("MerchandiseQuoteRequest track must be opex_internal or retail_merchandise")
    if quote_request.quantity <= _ZERO:
        raise ValueError(f"quantity must be > 0, got {quote_request.quantity}")
    _validate_non_negative(quote_request.base_unit_cost_krw, "base_unit_cost_krw")
    _validate_non_negative(quote_request.packaging_unit_cost_krw, "packaging_unit_cost_krw")
    if quote_request.commission_rate_percent < _ZERO or quote_request.commission_rate_percent > _HUNDRED:
        raise ValueError("commission_rate_percent must be between 0 and 100")

    definition = get_commerce_category_definition(quote_request.category)
    wastage_pct = (
        quote_request.wastage_rate_percent
        if quote_request.wastage_rate_percent is not None
        else definition.default_wastage_rate_percent
    )
    return_loss_pct = (
        quote_request.return_loss_rate_percent
        if quote_request.return_loss_rate_percent is not None
        else definition.default_return_loss_rate_percent
    )
    target_margin_pct = (
        quote_request.target_margin_percent
        if quote_request.target_margin_percent is not None
        else definition.default_target_margin_percent
    )
    vat_pct = (
        definition.default_vat_rate_percent
        if quote_request.category == CommerceProductCategory.CM08_VOUCHER_SUBSCRIPTION
        else quote_request.vat_rate_percent
    )

    combined_loss_factor = _ONE + ((wastage_pct + return_loss_pct) / _HUNDRED)
    landed_unit_cost = _round_krw(
        (quote_request.base_unit_cost_krw + quote_request.packaging_unit_cost_krw) * combined_loss_factor
    )
    total_landed_cost = _round_krw(landed_unit_cost * quote_request.quantity)
    revenue_basis = _resolve_merchandise_revenue_basis(
        quote_request.track, quote_request.category, quote_request.settlement_model
    )
    (
        retail_excl_vat,
        retail_incl_vat,
        gross_billing,
        recognized_revenue,
        partner_payout,
        gross_profit,
    ) = _compute_merchandise_pricing_and_revenue(
        quote_request, landed_unit_cost, target_margin_pct, vat_pct, revenue_basis
    )
    blocks, warnings = _collect_merchandise_compliance(quote_request)
    is_sellable = quote_request.track == CommerceTrack.RETAIL_MERCHANDISE and len(blocks) == 0
    margin_base = recognized_revenue if recognized_revenue > _ZERO else gross_billing
    realized_margin = _round_pct((gross_profit / margin_base) * _HUNDRED) if margin_base > _ZERO else _ZERO

    return MerchandiseQuoteResult(
        sku_code=quote_request.sku_code,
        item_name=quote_request.item_name,
        track=quote_request.track,
        category=quote_request.category,
        settlement_model=quote_request.settlement_model,
        revenue_recognition_basis=revenue_basis,
        channel=quote_request.channel,
        audience=quote_request.audience,
        quantity=quote_request.quantity,
        landed_unit_cost_krw=landed_unit_cost,
        total_landed_cost_krw=total_landed_cost,
        retail_unit_price_excl_vat_krw=retail_excl_vat,
        retail_unit_price_incl_vat_krw=retail_incl_vat,
        gross_customer_billing_krw=gross_billing,
        recognized_revenue_krw=recognized_revenue,
        partner_payout_krw=partner_payout,
        estimated_gross_profit_krw=gross_profit,
        realized_margin_percent=realized_margin,
        is_sellable=is_sellable,
        compliance_blocks=blocks,
        advisory_warnings=warnings,
        regulatory_references=definition.regulatory_references,
    )


def _resolve_venue_revenue_basis(
    ownership: VenueOwnership,
    settlement_model: SettlementAccountingModel,
) -> RevenueRecognitionBasis:
    """Mirror Alloy VenuePolicy K-IFRS 1115 revenue recognition rules exactly."""
    if ownership == VenueOwnership.BENCHMARK_ONLY:
        return RevenueRecognitionBasis.NON_REVENUE_BENCHMARK
    if settlement_model == SettlementAccountingModel.AGENT_COMMISSION:
        return RevenueRecognitionBasis.NET_COMMISSION
    if settlement_model in (SettlementAccountingModel.PRINCIPAL_RESALE, SettlementAccountingModel.PREPAID_VOUCHER):
        return RevenueRecognitionBasis.GROSS_PRINCIPAL
    return RevenueRecognitionBasis.NON_REVENUE_BENCHMARK


def _evaluate_single_venue_item(venue_request: VenueBundleItemRequest) -> VenueBundleItemResult:
    """Evaluate pricing, K-IFRS 1115 revenue, and Alloy compliance invariants for one linked venue."""
    if venue_request.participant_or_slot_count <= _ZERO:
        raise ValueError("participant_or_slot_count must be > 0")
    _validate_non_negative(venue_request.partner_unit_cost_krw, "partner_unit_cost_krw")
    _validate_non_negative(venue_request.customer_unit_price_krw, "customer_unit_price_krw")
    if venue_request.commission_rate_percent < _ZERO or venue_request.commission_rate_percent > _HUNDRED:
        raise ValueError("commission_rate_percent must be between 0 and 100")

    definition = get_venue_category_definition(venue_request.venue_category)
    blocks: list[ComplianceBlockCode] = []
    warnings: list[str] = []
    fallback_name = venue_request.indoor_fallback_venue_name.strip()

    if venue_request.ownership == VenueOwnership.BENCHMARK_ONLY:
        blocks.append(ComplianceBlockCode.BENCHMARK_NON_TRANSACTABLE)
    if (
        venue_request.venue_category == VenueCategory.VN03_WELLNESS_SPA_BEAUTY
        and venue_request.has_medical_procedure_claim
    ):
        blocks.append(ComplianceBlockCode.MEDICAL_BOUNDARY_BLOCKED)
    if (
        venue_request.weather_exposure == WeatherExposure.OUTDOOR_WEATHER_DEPENDENT
        and not fallback_name
        and not venue_request.has_weather_refund_policy
    ):
        blocks.append(ComplianceBlockCode.OUTDOOR_FALLBACK_REQUIRED)
        fallback_codes = ", ".join(cat.value for cat in definition.recommended_indoor_fallback_categories)
        warnings.append(f"실외 기상 의존 장소는 실내 대체 후보({fallback_codes}) 또는 우천 환불 정책이 필수입니다.")

    revenue_basis = _resolve_venue_revenue_basis(venue_request.ownership, venue_request.settlement_model)
    total_partner_cost = _round_krw(venue_request.partner_unit_cost_krw * venue_request.participant_or_slot_count)
    gross_billing = _round_krw(venue_request.customer_unit_price_krw * venue_request.participant_or_slot_count)

    if revenue_basis == RevenueRecognitionBasis.NET_COMMISSION:
        recognized_revenue = _round_krw(gross_billing * (venue_request.commission_rate_percent / _HUNDRED))
        partner_payout = gross_billing - recognized_revenue
        gross_profit = recognized_revenue
    elif revenue_basis == RevenueRecognitionBasis.GROSS_PRINCIPAL:
        recognized_revenue = gross_billing
        partner_payout = total_partner_cost
        gross_profit = recognized_revenue - total_partner_cost
    else:
        recognized_revenue = _ZERO
        partner_payout = _ZERO
        gross_profit = _ZERO

    return VenueBundleItemResult(
        venue_id=venue_request.venue_id,
        venue_name=venue_request.venue_name,
        venue_category=venue_request.venue_category,
        ownership=venue_request.ownership,
        settlement_model=venue_request.settlement_model,
        revenue_recognition_basis=revenue_basis,
        channel=venue_request.channel,
        weather_exposure=venue_request.weather_exposure,
        audience=venue_request.audience,
        participant_or_slot_count=venue_request.participant_or_slot_count,
        total_partner_cost_krw=total_partner_cost,
        gross_customer_billing_krw=gross_billing,
        recognized_revenue_krw=recognized_revenue,
        partner_payout_krw=partner_payout,
        estimated_gross_profit_krw=gross_profit,
        is_sellable=len(blocks) == 0,
        compliance_blocks=tuple(blocks),
        advisory_warnings=tuple(warnings),
        indoor_fallback_venue_name=fallback_name,
    )


def _json_default(value: Any) -> str:
    if isinstance(value, Decimal):
        return str(value)
    return str(value)


def evaluate_venue_bundle_estimate(bundle_request: VenueBundleEstimateRequest) -> VenueBundleEstimateResult:
    """Evaluate a combined merchandise (CM-01..08) and linked-venue (VN-01..08) customer bundle."""
    if not bundle_request.merchandise_items and not bundle_request.venue_items:
        raise ValueError("Bundle must include at least one merchandise or venue item")
    if bundle_request.bundle_discount_percent < _ZERO or bundle_request.bundle_discount_percent >= _HUNDRED:
        raise ValueError("bundle_discount_percent must be in [0, 100)")

    merchandise_results = tuple(evaluate_merchandise_quote(item) for item in bundle_request.merchandise_items)
    venue_results = tuple(_evaluate_single_venue_item(item) for item in bundle_request.venue_items)

    gross_before_discount = sum(
        (item.gross_customer_billing_krw for item in merchandise_results), _ZERO
    ) + sum((item.gross_customer_billing_krw for item in venue_results), _ZERO)
    discount_amount = _round_krw(gross_before_discount * (bundle_request.bundle_discount_percent / _HUNDRED))
    final_billing = gross_before_discount - discount_amount

    total_recognized_revenue = sum((item.recognized_revenue_krw for item in merchandise_results), _ZERO) + sum(
        (item.recognized_revenue_krw for item in venue_results), _ZERO
    ) - discount_amount
    if total_recognized_revenue < _ZERO:
        total_recognized_revenue = _ZERO

    total_deferred_liability = sum(
        (
            item.gross_customer_billing_krw
            for item in merchandise_results
            if item.revenue_recognition_basis == RevenueRecognitionBasis.DEFERRED_LIABILITY
        ),
        _ZERO,
    )
    total_partner_payout = sum((item.partner_payout_krw for item in merchandise_results), _ZERO) + sum(
        (item.partner_payout_krw for item in venue_results), _ZERO
    )
    total_direct_cost = sum(
        (
            item.total_landed_cost_krw
            for item in merchandise_results
            if item.revenue_recognition_basis == RevenueRecognitionBasis.GROSS_PRINCIPAL
        ),
        _ZERO,
    ) + sum(
        (
            item.total_partner_cost_krw
            for item in venue_results
            if item.revenue_recognition_basis == RevenueRecognitionBasis.GROSS_PRINCIPAL
        ),
        _ZERO,
    )
    total_gross_profit = (
        sum((item.estimated_gross_profit_krw for item in merchandise_results), _ZERO)
        + sum((item.estimated_gross_profit_krw for item in venue_results), _ZERO)
        - discount_amount
    )
    margin_base = total_recognized_revenue if total_recognized_revenue > _ZERO else final_billing
    blended_margin = _round_pct((total_gross_profit / margin_base) * _HUNDRED) if margin_base > _ZERO else _ZERO

    all_blocks = tuple(
        dict.fromkeys(
            [code for item in merchandise_results for code in item.compliance_blocks]
            + [code for item in venue_results for code in item.compliance_blocks]
        )
    )
    all_warnings = tuple(
        dict.fromkeys(
            [msg for item in merchandise_results for msg in item.advisory_warnings]
            + [msg for item in venue_results for msg in item.advisory_warnings]
        )
    )
    is_sellable = all(item.is_sellable for item in merchandise_results) and all(
        item.is_sellable for item in venue_results
    )

    fingerprint_payload = {
        "bundle_id": bundle_request.bundle_id,
        "audience": bundle_request.audience.value,
        "merchandise": [asdict(item) for item in merchandise_results],
        "venues": [asdict(item) for item in venue_results],
        "final_customer_billing_krw": str(final_billing),
        "total_recognized_revenue_krw": str(total_recognized_revenue),
        "is_sellable": is_sellable,
    }
    deterministic_hash = hashlib.sha256(
        json.dumps(fingerprint_payload, ensure_ascii=False, sort_keys=True, default=_json_default).encode("utf-8")
    ).hexdigest()

    return VenueBundleEstimateResult(
        bundle_id=bundle_request.bundle_id,
        bundle_title=bundle_request.bundle_title,
        audience=bundle_request.audience,
        merchandise_results=merchandise_results,
        venue_results=venue_results,
        bundle_discount_percent=bundle_request.bundle_discount_percent,
        gross_before_discount_krw=gross_before_discount,
        discount_amount_krw=discount_amount,
        final_customer_billing_krw=final_billing,
        total_recognized_revenue_krw=total_recognized_revenue,
        total_deferred_liability_krw=total_deferred_liability,
        total_partner_payout_krw=total_partner_payout,
        total_direct_cost_krw=total_direct_cost,
        total_gross_profit_krw=total_gross_profit,
        blended_margin_percent=blended_margin,
        is_sellable=is_sellable,
        all_compliance_blocks=all_blocks,
        all_advisory_warnings=all_warnings,
        deterministic_hash_sha256=deterministic_hash,
    )


def render_commerce_bundle_markdown(result: VenueBundleEstimateResult) -> str:
    """Render deterministic Markdown summary for a commerce and linked-venue bundle estimate."""
    verdict = "판매 가능 (PASS)" if result.is_sellable else "판매 차단 (FAIL-CLOSED)"
    lines = [
        f"## {result.bundle_title} (`{result.bundle_id}`)",
        "",
        f"- **판정**: `{verdict}` · **대상 고객군**: `{result.audience.value}`",
        f"- **고객 최종 결제액**: `{result.final_customer_billing_krw:,}원` (할인 `{result.discount_amount_krw:,}원`)",
        f"- **K-IFRS 1115 인식 매출**: `{result.total_recognized_revenue_krw:,}원` · **선수금 부채(상품권 등)**: `{result.total_deferred_liability_krw:,}원`",
        f"- **파트너 정산 지급액**: `{result.total_partner_payout_krw:,}원` · **추정 매출총이익**: `{result.total_gross_profit_krw:,}원` (`{result.blended_margin_percent}%`)",
        f"- **결정론적 감사 해시**: `{result.deterministic_hash_sha256[:16]}`",
    ]
    if result.all_compliance_blocks:
        blocks_str = ", ".join(code.value for code in result.all_compliance_blocks)
        lines.append(f"- **차단 사유**: `{blocks_str}`")
    if result.all_advisory_warnings:
        for warning in result.all_advisory_warnings:
            lines.append(f"- **주의**: {warning}")
    return "\n".join(lines) + "\n"
