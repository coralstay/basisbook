# ---
# title: basisbook.domain.partner_packages.engine
# description: '거리·시즌·우천 대체 조건별 제휴 공급자 마진·수수료 정산 비교 엔진(UC-37)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 주변 상점·식당·액티비티·셔틀 제휴 공급자를 거리·시즌 할증·우천 실내 가능 여부·수수료율 기준으로 비교해
#   최적 주 공급자와 우천 대체 공급자를 객관적으로 선정한다.
# [동작] 입력: 패키지명, 우천 조건 여부, 수요 인원, PartnerSupplierOption 목록 ->
#   처리: 시즌 할증 반영 공급원가·고객가·수수료 정산·순마진 계산 -> 우천 시 실외 전용 후보 제외 ->
#   주 공급자 및 실내 대체 공급자 선정 -> SHA-256 봉인 -> 출력: PartnerSupplierComparisonReport.
# [확인] tests/unit/test_stage1_ops_and_analytics.py 및 POST /api/v1/partners/supplier-compare.
# [한계] 비정형 웹 수집 원가는 7종 계약 파일 정제 이후에만 입력할 수 있다.

"""Pure stdlib partner supplier comparison engine for distance, season, and weather fallback (UC-37)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_ONE_WON = Decimal("1")
_TWO_DECIMALS = Decimal("0.01")
_HUNDRED = Decimal("100")


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _round_two(value: Decimal) -> Decimal:
    return value.quantize(_TWO_DECIMALS, rounding=ROUND_HALF_UP)


@dataclass(frozen=True, slots=True)
class PartnerSupplierOption:
    """Single nearby partner supplier candidate with distance, weather, and fee parameters."""

    supplier_id: str
    supplier_name: str
    category_label: str
    distance_meters: int
    is_indoor_all_weather: bool
    customer_unit_price_krw: Decimal
    supply_unit_cost_krw: Decimal
    season_surcharge_percent: Decimal = Decimal("0")
    commission_rate_percent: Decimal = Decimal("15")


@dataclass(frozen=True, slots=True)
class PartnerSupplierQuoteResult:
    """Evaluated margin, partner payout, and weather eligibility for one supplier."""

    supplier_id: str
    supplier_name: str
    distance_meters: int
    is_indoor_all_weather: bool
    is_eligible_under_weather: bool
    total_customer_billing_krw: Decimal
    effective_supply_cost_krw: Decimal
    commission_revenue_krw: Decimal
    partner_payout_krw: Decimal
    net_margin_krw: Decimal
    net_margin_percent: Decimal


@dataclass(frozen=True, slots=True)
class PartnerSupplierComparisonReport:
    """Comparison matrix selecting primary supplier and indoor rain-fallback supplier."""

    package_title: str
    is_rain_or_adverse_weather: bool
    participant_count: int
    recommended_primary_supplier_id: str | None
    recommended_indoor_fallback_id: str | None
    options: tuple[PartnerSupplierQuoteResult, ...]
    advisory_warnings: tuple[str, ...]
    deterministic_hash_sha256: str


def _evaluate_supplier(
    option: PartnerSupplierOption,
    participant_count: int,
    is_rain_or_adverse_weather: bool,
) -> PartnerSupplierQuoteResult:
    count_decimal = Decimal(participant_count)
    total_billing = _round_won(option.customer_unit_price_krw * count_decimal)
    surcharge_multiplier = Decimal("1") + (option.season_surcharge_percent / _HUNDRED)
    effective_supply_cost = _round_won(option.supply_unit_cost_krw * surcharge_multiplier * count_decimal)
    commission_revenue = _round_won(total_billing * option.commission_rate_percent / _HUNDRED)
    partner_payout = total_billing - commission_revenue
    net_margin = total_billing - effective_supply_cost
    margin_percent = _round_two((net_margin / total_billing) * _HUNDRED) if total_billing > Decimal("0") else Decimal("0.00")
    is_eligible = option.is_indoor_all_weather or not is_rain_or_adverse_weather
    return PartnerSupplierQuoteResult(
        supplier_id=option.supplier_id,
        supplier_name=option.supplier_name,
        distance_meters=option.distance_meters,
        is_indoor_all_weather=option.is_indoor_all_weather,
        is_eligible_under_weather=is_eligible,
        total_customer_billing_krw=total_billing,
        effective_supply_cost_krw=effective_supply_cost,
        commission_revenue_krw=commission_revenue,
        partner_payout_krw=partner_payout,
        net_margin_krw=net_margin,
        net_margin_percent=margin_percent,
    )


def compare_partner_suppliers(
    package_title: str,
    participant_count: int,
    options: Sequence[PartnerSupplierOption],
    *,
    is_rain_or_adverse_weather: bool = False,
) -> PartnerSupplierComparisonReport:
    """Compare partner suppliers by net margin, distance, season surcharge, and rain fallback."""
    if participant_count <= 0:
        raise ValueError("participant_count must be positive")
    if not options:
        raise ValueError("At least one partner supplier option is required")

    evaluated = tuple(
        sorted(
            (_evaluate_supplier(option, participant_count, is_rain_or_adverse_weather) for option in options),
            key=lambda item: (item.is_eligible_under_weather, item.net_margin_krw, -item.distance_meters),
            reverse=True,
        )
    )
    eligible = [item for item in evaluated if item.is_eligible_under_weather]
    indoor_options = [item for item in evaluated if item.is_indoor_all_weather]

    primary_id = eligible[0].supplier_id if eligible else None
    indoor_fallback_id = indoor_options[0].supplier_id if indoor_options else None

    warnings: list[str] = []
    if not indoor_options:
        warnings.append("실내 전천후 대체 공급자가 없어 우천 시 환불 정책 약정이 필수입니다.")
    if is_rain_or_adverse_weather and not eligible:
        warnings.append("기상 악화 조건에서 실행 가능한 실내 대체 제휴 공급자가 없습니다.")

    digest_source = json.dumps(
        {
            "package_title": package_title,
            "is_rain_or_adverse_weather": is_rain_or_adverse_weather,
            "recommended_primary_supplier_id": primary_id,
            "recommended_indoor_fallback_id": indoor_fallback_id,
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return PartnerSupplierComparisonReport(
        package_title=package_title,
        is_rain_or_adverse_weather=is_rain_or_adverse_weather,
        participant_count=participant_count,
        recommended_primary_supplier_id=primary_id,
        recommended_indoor_fallback_id=indoor_fallback_id,
        options=evaluated,
        advisory_warnings=tuple(warnings),
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
