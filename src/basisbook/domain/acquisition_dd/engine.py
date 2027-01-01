# ---
# title: basisbook.domain.acquisition_dd.engine
# description: '기존 호텔 인수·전환 단방향 DAG 종합 실사 엔진(UC-52: 총인수원가·순수익률·적신호·전문자격사 실사 체크리스트)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 인수 매입가만 보면 위반건축물, 소방·승강기 법정 보강, 노후 설비 교체, 불법파견·근로 승계 충당금, 대도시 취득세가
#   누락되므로 단방향 비순환 그래프(DAG) 순서로 모든 실사 원가를 통합 적산한다.
# [동작] evaluate_acquisition_due_diligence: 5단계 실사 입력(건축·설비·노무·세무·수익)을 순차 합산해
#   총인수원가(All-in Cost), 보정 안정화 NOI, 투자원가 수익률(Yield on Cost), 가치 여력, 적신호 목록을 출력한다.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 POST /api/v1/acquisition/due-diligence.
# [한계] 참고용 사전 실사 요약이며 법적 권리 보증이나 거래 종결 승인을 대체하지 않는다.

"""Pure stdlib unidirectional DAG acquisition due-diligence package builder (UC-52)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

_ONE_WON = Decimal("1")
_TWO_DECIMAL = Decimal("0.01")
_HUNDRED = Decimal("100")

EXPERT_DD_SIGNOFF_CHECKLIST: tuple[str, ...] = (
    "건축사·기술사: 건축물대장 위반건축물 현황, 내진·소방 소급 보강 및 용도변경 적법성 확인",
    "안전진단전문기관·소방시설관리사: 정밀안전점검, 스프링클러·방염·승강기·전기 설비 결격 확인",
    "공인노무사·변호사: 고용승계 범위, 통상임금 미지급분, 도급·파견 리스크 및 임차권·권리관계 실사",
    "세무사·공인회계사: 대도시 6분기 취득세·리츠 2년 추징·우발채무·K-IFRS 1016/1040 회계처리 검토",
    "감정평가사·공인중개사: 시장가치 참고 비교 검증 및 중개 대상물 확인·설명서 교차 대조",
)


class DueDiligenceDecisionBand(StrEnum):
    """Non-binding reference screening band for acquisition due diligence (UC-52)."""

    PROCEED_TO_EXPERT_DD = "proceed_to_expert_dd"
    PRICE_RENEGOTIATION_REQUIRED = "price_renegotiation_required"
    HIGH_RISK_HOLD = "high_risk_hold"


@dataclass(frozen=True, slots=True)
class AcquisitionDueDiligenceInput:
    """Unidirectional 5-stage inputs for hotel acquisition and conversion due diligence (UC-52)."""

    target_property_name: str
    purchase_price_krw: Decimal
    acquisition_tax_rate_percent: Decimal = Decimal("4.60")
    transaction_advisory_fee_krw: Decimal = Decimal("0")
    is_star_rating_suspended: bool = False
    has_building_code_violation: bool = False
    estimated_violation_penalty_krw: Decimal = Decimal("0")
    mandatory_safety_remediation_krw: Decimal = Decimal("0")
    facility_immediate_replacement_capex_krw: Decimal = Decimal("0")
    remodeling_total_project_cost_krw: Decimal = Decimal("0")
    closure_margin_loss_krw: Decimal = Decimal("0")
    annual_labor_succession_delta_krw: Decimal = Decimal("0")
    illegal_dispatch_conversion_reserve_krw: Decimal = Decimal("0")
    stabilized_annual_noi_krw: Decimal = Decimal("0")
    reference_cap_rate_percent: Decimal = Decimal("6.00")
    target_yield_on_cost_percent: Decimal = Decimal("7.00")


@dataclass(frozen=True, slots=True)
class AcquisitionDueDiligenceReport:
    """Integrated all-in acquisition cost, adjusted NOI yield, value cushion, and red flags (UC-52)."""

    target_property_name: str
    purchase_price_krw: Decimal
    estimated_acquisition_tax_krw: Decimal
    total_remediation_and_conversion_cost_krw: Decimal
    all_in_acquisition_cost_krw: Decimal
    adjusted_stabilized_noi_krw: Decimal
    stabilized_yield_on_cost_percent: Decimal
    reference_stabilized_value_krw: Decimal
    value_cushion_or_gap_krw: Decimal
    red_flag_codes: tuple[str, ...]
    screening_band: DueDiligenceDecisionBand
    expert_signoff_checklist: tuple[str, ...]
    deterministic_hash_sha256: str


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _round_two(amount: Decimal) -> Decimal:
    return amount.quantize(_TWO_DECIMAL, rounding=ROUND_HALF_UP)


def _compute_sha256(payload: dict[str, object]) -> str:
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _evaluate_red_flags_and_band(
    dd_input: AcquisitionDueDiligenceInput,
    value_cushion_krw: Decimal,
    yield_on_cost_percent: Decimal,
) -> tuple[tuple[str, ...], DueDiligenceDecisionBand]:
    flags: list[str] = []
    if dd_input.has_building_code_violation:
        flags.append("BUILDING_VIOLATION_ACTIVE: 위반건축물 등재 및 이행강제금·인허가 제한 위험")
    if dd_input.is_star_rating_suspended:
        flags.append("STAR_RATING_SUSPENDED: 호텔 등급 보류 또는 결격 상태 확인 필요")
    if dd_input.illegal_dispatch_conversion_reserve_krw > Decimal("0"):
        flags.append("LABOR_DISPATCH_EXPOSURE: 도급·파견 리스크 및 직접고용 전환 충당금 계상")
    if value_cushion_krw < Decimal("0"):
        flags.append("NEGATIVE_VALUE_CUSHION: 총인수원가가 안정화 참고 가치 상회")
    if yield_on_cost_percent < dd_input.target_yield_on_cost_percent:
        flags.append("YIELD_BELOW_TARGET: 보정 투자원가 수익률이 목표 기준 미달")

    if dd_input.has_building_code_violation and value_cushion_krw < Decimal("0"):
        band = DueDiligenceDecisionBand.HIGH_RISK_HOLD
    elif len(flags) >= 3 or value_cushion_krw < Decimal("0"):
        band = DueDiligenceDecisionBand.PRICE_RENEGOTIATION_REQUIRED
    else:
        band = DueDiligenceDecisionBand.PROCEED_TO_EXPERT_DD
    return tuple(flags), band


def evaluate_acquisition_due_diligence(
    dd_input: AcquisitionDueDiligenceInput,
) -> AcquisitionDueDiligenceReport:
    """Synthesize building, facility, labor, tax, and valuation DD inputs along a unidirectional DAG (UC-52)."""
    if dd_input.purchase_price_krw <= Decimal("0") or dd_input.reference_cap_rate_percent <= Decimal("0"):
        raise ValueError("purchase_price_krw and reference_cap_rate_percent must be positive.")

    acquisition_tax = _round_won(
        dd_input.purchase_price_krw * (dd_input.acquisition_tax_rate_percent / _HUNDRED)
    )
    remediation_and_conversion = _round_won(
        dd_input.estimated_violation_penalty_krw
        + dd_input.mandatory_safety_remediation_krw
        + dd_input.facility_immediate_replacement_capex_krw
        + dd_input.remodeling_total_project_cost_krw
        + dd_input.closure_margin_loss_krw
        + dd_input.illegal_dispatch_conversion_reserve_krw
    )
    all_in_cost = _round_won(
        dd_input.purchase_price_krw
        + acquisition_tax
        + dd_input.transaction_advisory_fee_krw
        + remediation_and_conversion
    )
    adjusted_noi = _round_won(
        max(Decimal("0"), dd_input.stabilized_annual_noi_krw - dd_input.annual_labor_succession_delta_krw)
    )
    yield_on_cost = (
        _round_two((adjusted_noi / all_in_cost) * _HUNDRED) if all_in_cost > Decimal("0") else Decimal("0.00")
    )
    reference_value = _round_won(adjusted_noi / (dd_input.reference_cap_rate_percent / _HUNDRED))
    value_cushion = _round_won(reference_value - all_in_cost)

    red_flags, band = _evaluate_red_flags_and_band(dd_input, value_cushion, yield_on_cost)
    digest = _compute_sha256({
        "target_property_name": dd_input.target_property_name,
        "all_in_cost": str(all_in_cost),
        "adjusted_noi": str(adjusted_noi),
        "reference_value": str(reference_value),
        "red_flags": red_flags,
        "band": band.value,
    })
    return AcquisitionDueDiligenceReport(
        target_property_name=dd_input.target_property_name,
        purchase_price_krw=_round_won(dd_input.purchase_price_krw),
        estimated_acquisition_tax_krw=acquisition_tax,
        total_remediation_and_conversion_cost_krw=remediation_and_conversion,
        all_in_acquisition_cost_krw=all_in_cost,
        adjusted_stabilized_noi_krw=adjusted_noi,
        stabilized_yield_on_cost_percent=yield_on_cost,
        reference_stabilized_value_krw=reference_value,
        value_cushion_or_gap_krw=value_cushion,
        red_flag_codes=red_flags,
        screening_band=band,
        expert_signoff_checklist=EXPERT_DD_SIGNOFF_CHECKLIST,
        deterministic_hash_sha256=digest,
    )
