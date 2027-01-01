# ---
# title: basisbook.domain.treasury_insurance.engine
# description: '화재·배상·사이버·D&O 보험 비교(UC-47), 리스(K-IFRS 1116)·대출·PG 총금융비용(UC-48), 관광기금 우대융자(UC-49) 엔진'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 보험 약관 누락과 과다 보험료, K-IFRS 1116 리스부채 현재가치와 PG/환전 수수료, 관광진흥개발기금 한도별
#   이자 절감액을 한눈에 대조할 수 있는 결정론적 재무 참고 도구가 필요하다.
# [동작] compare_insurance_programs: 6종 보험 견적 최저가·편차 및 특수건물(2,000m2+) 의무 공백 판정.
#   compare_financing_lease_and_pg: K-IFRS 1116 리스부채 현재가치, 구매 대 리스, 원리금균등 대출 이자, PG/FX 수수료 합산.
#   compare_tourism_fund_vs_market_loan: 신축(150억/300억)·개보수(80억)·운영(30억) 한도와 -1.25%p 우대 이자 절감 산출.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 POST /api/v1/treasury/*.
# [한계] 실제 보험 인수 심사·약관 확정 및 금융 대출 승인은 등록 보험전문인·금융기관 심사를 통해 확정한다.

"""Pure stdlib insurance comparison (UC-47), financing/lease/PG (UC-48), and tourism fund engine (UC-49)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

_ONE_WON = Decimal("1")
_TWO_DECIMAL = Decimal("0.01")
_HUNDRED = Decimal("100")
_TWELVE_MONTHS = Decimal("12")
_ONE_MILLION = Decimal("1000000")
_SPECIAL_BUILDING_AREA_SQM = Decimal("2000")
_MINIMUM_FUND_RATE_PERCENT = Decimal("0.50")

_TOURISM_FUND_CAP_REGULAR_NEW_BUILD_KRW = Decimal("15000000000")
_TOURISM_FUND_CAP_FLAGSHIP_NEW_BUILD_KRW = Decimal("30000000000")
_TOURISM_FUND_CAP_RENOVATION_KRW = Decimal("8000000000")
_TOURISM_FUND_CAP_OPERATING_KRW = Decimal("3000000000")

SOLICITATION_BOUNDARY_NOTICE = (
    "본 비교표는 보험모집·가입권유 또는 금융상품 중개가 아닌 견적 수치 대조용 참고 시뮬레이션이며, "
    "실제 약관 적격성 및 계약 체결은 등록 보험전문인 및 금융전문인 검토를 전제한다."
)


class InsuranceCoverageType(StrEnum):
    """Six standard corporate hospitality and commercial insurance lines (UC-47)."""

    FIRE_SPECIAL_BUILDING = "fire_special_building"
    PROPERTY_ALL_RISKS = "property_all_risks"
    COMMERCIAL_GENERAL_LIABILITY = "commercial_general_liability"
    CYBER_AND_PRIVACY = "cyber_and_privacy"
    DIRECTORS_AND_OFFICERS = "directors_and_officers"
    PERFORMANCE_SURETY = "performance_surety"


class TourismLoanPurpose(StrEnum):
    """Tourism Promotion and Development Fund loan purpose caps (UC-49)."""

    NEW_CONSTRUCTION = "new_construction"
    RENOVATION_REMODELING = "renovation_remodeling"
    OPERATING_CAPITAL = "operating_capital"


@dataclass(frozen=True, slots=True)
class InsuranceProgramQuote:
    """Single insurer quote line for one coverage type (UC-47)."""

    quote_id: str
    insurer_alias: str
    coverage_type: InsuranceCoverageType
    annual_premium_krw: Decimal
    coverage_limit_krw: Decimal
    deductible_krw: Decimal = Decimal("0")
    includes_mandatory_fire_rider: bool = False
    includes_privacy_breach_rider: bool = False


@dataclass(frozen=True, slots=True)
class InsuranceCoverageSummary:
    """Best-quote comparison summary for one coverage category (UC-47)."""

    coverage_type: InsuranceCoverageType
    quote_count: int
    lowest_quote_id: str
    lowest_insurer_alias: str
    lowest_annual_premium_krw: Decimal
    highest_annual_premium_krw: Decimal
    premium_spread_krw: Decimal
    lowest_cost_per_million_limit_krw: Decimal


@dataclass(frozen=True, slots=True)
class InsuranceComparisonReport:
    """Multi-insurer comparison report with mandatory statutory coverage gap alerts (UC-47)."""

    property_name: str
    gross_floor_area_sqm: Decimal
    requires_special_building_fire_insurance: bool
    coverage_summaries: tuple[InsuranceCoverageSummary, ...]
    lowest_combined_annual_premium_krw: Decimal
    highest_combined_annual_premium_krw: Decimal
    total_spread_savings_potential_krw: Decimal
    mandatory_gap_alerts: tuple[str, ...]
    solicitation_boundary_notice: str
    deterministic_hash_sha256: str


@dataclass(frozen=True, slots=True)
class FinancingLeaseAndPgInput:
    """Inputs comparing asset purchase vs K-IFRS 1116 lease, term loan, and PG/card/FX fees (UC-48)."""

    scenario_name: str
    asset_purchase_price_krw: Decimal
    asset_salvage_value_krw: Decimal = Decimal("0")
    lease_term_months: int = 36
    monthly_lease_payment_krw: Decimal = Decimal("0")
    incremental_borrowing_rate_percent: Decimal = Decimal("5.50")
    loan_principal_krw: Decimal = Decimal("0")
    loan_annual_interest_percent: Decimal = Decimal("5.80")
    loan_term_months: int = 60
    annual_domestic_card_volume_krw: Decimal = Decimal("0")
    domestic_card_fee_percent: Decimal = Decimal("2.10")
    annual_foreign_card_volume_krw: Decimal = Decimal("0")
    foreign_card_and_fx_spread_percent: Decimal = Decimal("3.40")
    annual_pg_fixed_fee_krw: Decimal = Decimal("0")


@dataclass(frozen=True, slots=True)
class FinancingLeaseAndPgReport:
    """Deterministic K-IFRS 1116 lease PV, loan interest, and PG/card/FX total burden report (UC-48)."""

    scenario_name: str
    kifrs_1116_lease_liability_pv_krw: Decimal
    total_undiscounted_lease_payments_krw: Decimal
    imputed_lease_interest_krw: Decimal
    net_asset_purchase_cost_krw: Decimal
    lease_vs_purchase_difference_krw: Decimal
    recommended_acquisition_mode: str
    loan_monthly_payment_krw: Decimal
    loan_total_interest_krw: Decimal
    annual_domestic_card_fee_krw: Decimal
    annual_foreign_card_and_fx_fee_krw: Decimal
    annual_total_payment_processing_cost_krw: Decimal
    blended_payment_fee_percent: Decimal
    annualized_total_financing_and_pg_cost_krw: Decimal
    deterministic_hash_sha256: str


@dataclass(frozen=True, slots=True)
class TourismFundCompareInput:
    """Inputs comparing Tourism Promotion and Development Fund loan vs market bridge/facility loan (UC-49)."""

    project_name: str
    loan_purpose: TourismLoanPurpose
    requested_principal_krw: Decimal
    is_large_flagship_project: bool = False
    base_reference_rate_percent: Decimal = Decimal("4.25")
    tourism_fund_discount_percent_points: Decimal = Decimal("1.25")
    market_loan_annual_rate_percent: Decimal = Decimal("6.50")
    grace_period_years: int = 3
    repayment_years: int = 5


@dataclass(frozen=True, slots=True)
class TourismFundCompareReport:
    """Tourism fund cap split and total interest savings comparison against market loan (UC-49)."""

    project_name: str
    loan_purpose: TourismLoanPurpose
    statutory_fund_cap_krw: Decimal
    eligible_fund_principal_krw: Decimal
    overflow_market_principal_krw: Decimal
    tourism_fund_effective_rate_percent: Decimal
    market_loan_annual_rate_percent: Decimal
    total_loan_years: int
    total_interest_market_only_krw: Decimal
    total_interest_blended_fund_krw: Decimal
    total_interest_savings_krw: Decimal
    savings_rate_percent: Decimal
    eligibility_notes: tuple[str, ...]
    deterministic_hash_sha256: str


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _round_two(amount: Decimal) -> Decimal:
    return amount.quantize(_TWO_DECIMAL, rounding=ROUND_HALF_UP)


def _compute_sha256(payload: dict[str, object]) -> str:
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _detect_mandatory_insurance_gaps(
    gross_floor_area_sqm: Decimal,
    quotes: tuple[InsuranceProgramQuote, ...],
) -> tuple[str, ...]:
    alerts: list[str] = []
    present_types = {quote.coverage_type for quote in quotes}
    has_fire_rider = any(
        quote.coverage_type == InsuranceCoverageType.FIRE_SPECIAL_BUILDING or quote.includes_mandatory_fire_rider
        for quote in quotes
    )
    if gross_floor_area_sqm >= _SPECIAL_BUILDING_AREA_SQM and not has_fire_rider:
        alerts.append("P0_MANDATORY_FIRE_COVERAGE_GAP: 연면적 2,000m2 이상 특수건물 의무 화재보험 특약 누락")
    if InsuranceCoverageType.COMMERCIAL_GENERAL_LIABILITY not in present_types:
        alerts.append("MISSING_GENERAL_LIABILITY_COVERAGE: 영업배상책임보험 견적 미포함")
    if InsuranceCoverageType.CYBER_AND_PRIVACY not in present_types:
        alerts.append("MISSING_CYBER_PRIVACY_COVERAGE: 사이버·개인정보 배상책임보험 견적 미포함")
    return tuple(alerts)


def compare_insurance_programs(
    property_name: str,
    gross_floor_area_sqm: Decimal,
    quotes: tuple[InsuranceProgramQuote, ...],
) -> InsuranceComparisonReport:
    """Compare multi-insurer quotes across 6 lines and flag mandatory fire/liability gaps (UC-47)."""
    if not quotes:
        raise ValueError("At least one insurance quote is required.")
    if gross_floor_area_sqm <= Decimal("0"):
        raise ValueError("gross_floor_area_sqm must be positive.")

    grouped: dict[InsuranceCoverageType, list[InsuranceProgramQuote]] = {}
    for quote in quotes:
        if quote.annual_premium_krw < Decimal("0") or quote.coverage_limit_krw <= Decimal("0"):
            raise ValueError(f"Invalid premium or limit in quote {quote.quote_id}.")
        grouped.setdefault(quote.coverage_type, []).append(quote)

    summaries: list[InsuranceCoverageSummary] = []
    lowest_total = Decimal("0")
    highest_total = Decimal("0")
    for coverage_type in sorted(grouped.keys(), key=lambda member: member.value):
        items = grouped[coverage_type]
        lowest_quote = min(items, key=lambda item: (item.annual_premium_krw, item.deductible_krw, item.quote_id))
        highest_quote = max(items, key=lambda item: item.annual_premium_krw)
        cost_per_million = _round_two(
            (lowest_quote.annual_premium_krw * _ONE_MILLION) / lowest_quote.coverage_limit_krw
        )
        summaries.append(
            InsuranceCoverageSummary(
                coverage_type=coverage_type,
                quote_count=len(items),
                lowest_quote_id=lowest_quote.quote_id,
                lowest_insurer_alias=lowest_quote.insurer_alias,
                lowest_annual_premium_krw=_round_won(lowest_quote.annual_premium_krw),
                highest_annual_premium_krw=_round_won(highest_quote.annual_premium_krw),
                premium_spread_krw=_round_won(highest_quote.annual_premium_krw - lowest_quote.annual_premium_krw),
                lowest_cost_per_million_limit_krw=cost_per_million,
            )
        )
        lowest_total += lowest_quote.annual_premium_krw
        highest_total += highest_quote.annual_premium_krw

    gap_alerts = _detect_mandatory_insurance_gaps(gross_floor_area_sqm, quotes)
    lowest_rounded = _round_won(lowest_total)
    highest_rounded = _round_won(highest_total)
    spread_rounded = _round_won(highest_rounded - lowest_rounded)
    digest = _compute_sha256({
        "property_name": property_name,
        "gross_floor_area_sqm": str(gross_floor_area_sqm),
        "summaries": [asdict(item) for item in summaries],
        "gap_alerts": gap_alerts,
    })
    return InsuranceComparisonReport(
        property_name=property_name,
        gross_floor_area_sqm=gross_floor_area_sqm,
        requires_special_building_fire_insurance=gross_floor_area_sqm >= _SPECIAL_BUILDING_AREA_SQM,
        coverage_summaries=tuple(summaries),
        lowest_combined_annual_premium_krw=lowest_rounded,
        highest_combined_annual_premium_krw=highest_rounded,
        total_spread_savings_potential_krw=spread_rounded,
        mandatory_gap_alerts=gap_alerts,
        solicitation_boundary_notice=SOLICITATION_BOUNDARY_NOTICE,
        deterministic_hash_sha256=digest,
    )


def _compute_present_value_annuity(
    monthly_payment_krw: Decimal,
    annual_rate_percent: Decimal,
    total_months: int,
) -> Decimal:
    if monthly_payment_krw <= Decimal("0") or total_months <= 0:
        return Decimal("0")
    monthly_rate = (annual_rate_percent / _HUNDRED) / _TWELVE_MONTHS
    if monthly_rate == Decimal("0"):
        return _round_won(monthly_payment_krw * Decimal(total_months))
    present_value = Decimal("0")
    compound_factor = Decimal("1")
    one_plus_rate = Decimal("1") + monthly_rate
    for _month_index in range(total_months):
        compound_factor *= one_plus_rate
        present_value += monthly_payment_krw / compound_factor
    return _round_won(present_value)


def _compute_level_loan_payment_and_interest(
    principal_krw: Decimal,
    annual_rate_percent: Decimal,
    total_months: int,
) -> tuple[Decimal, Decimal]:
    if principal_krw <= Decimal("0") or total_months <= 0:
        return Decimal("0"), Decimal("0")
    monthly_rate = (annual_rate_percent / _HUNDRED) / _TWELVE_MONTHS
    if monthly_rate == Decimal("0"):
        monthly_payment = _round_won(principal_krw / Decimal(total_months))
        return monthly_payment, Decimal("0")
    compound_factor = (Decimal("1") + monthly_rate) ** total_months
    raw_payment = principal_krw * (monthly_rate * compound_factor) / (compound_factor - Decimal("1"))
    monthly_payment = _round_won(raw_payment)
    total_interest = _round_won(max(Decimal("0"), raw_payment * Decimal(total_months) - principal_krw))
    return monthly_payment, total_interest


def compare_financing_lease_and_pg(
    financing_input: FinancingLeaseAndPgInput,
) -> FinancingLeaseAndPgReport:
    """Compare purchase vs K-IFRS 1116 lease PV, term loan interest, and PG/card/FX fees (UC-48)."""
    if financing_input.lease_term_months <= 0 or financing_input.loan_term_months <= 0:
        raise ValueError("lease_term_months and loan_term_months must be positive.")

    lease_pv_krw = _compute_present_value_annuity(
        financing_input.monthly_lease_payment_krw,
        financing_input.incremental_borrowing_rate_percent,
        financing_input.lease_term_months,
    )
    total_lease_payments = _round_won(
        financing_input.monthly_lease_payment_krw * Decimal(financing_input.lease_term_months)
    )
    imputed_lease_interest = _round_won(max(Decimal("0"), total_lease_payments - lease_pv_krw))
    net_purchase_cost = _round_won(
        max(Decimal("0"), financing_input.asset_purchase_price_krw - financing_input.asset_salvage_value_krw)
    )
    lease_minus_purchase = _round_won(total_lease_payments - net_purchase_cost)
    recommended_mode = "lease" if total_lease_payments > Decimal("0") and lease_minus_purchase <= Decimal("0") else "purchase"

    loan_monthly_payment, loan_total_interest = _compute_level_loan_payment_and_interest(
        financing_input.loan_principal_krw,
        financing_input.loan_annual_interest_percent,
        financing_input.loan_term_months,
    )
    domestic_fee = _round_won(
        financing_input.annual_domestic_card_volume_krw * (financing_input.domestic_card_fee_percent / _HUNDRED)
    )
    foreign_fee = _round_won(
        financing_input.annual_foreign_card_volume_krw * (financing_input.foreign_card_and_fx_spread_percent / _HUNDRED)
    )
    total_payment_cost = _round_won(domestic_fee + foreign_fee + financing_input.annual_pg_fixed_fee_krw)
    total_card_volume = financing_input.annual_domestic_card_volume_krw + financing_input.annual_foreign_card_volume_krw
    blended_fee_percent = (
        _round_two((total_payment_cost / total_card_volume) * _HUNDRED) if total_card_volume > Decimal("0") else Decimal("0.00")
    )

    lease_years = Decimal(financing_input.lease_term_months) / _TWELVE_MONTHS
    loan_years = Decimal(financing_input.loan_term_months) / _TWELVE_MONTHS
    annualized_lease_interest = imputed_lease_interest / lease_years
    annualized_loan_interest = loan_total_interest / loan_years
    annualized_total_burden = _round_won(annualized_lease_interest + annualized_loan_interest + total_payment_cost)

    digest = _compute_sha256({
        "scenario_name": financing_input.scenario_name,
        "lease_pv_krw": str(lease_pv_krw),
        "loan_total_interest": str(loan_total_interest),
        "total_payment_cost": str(total_payment_cost),
        "annualized_total_burden": str(annualized_total_burden),
    })
    return FinancingLeaseAndPgReport(
        scenario_name=financing_input.scenario_name,
        kifrs_1116_lease_liability_pv_krw=lease_pv_krw,
        total_undiscounted_lease_payments_krw=total_lease_payments,
        imputed_lease_interest_krw=imputed_lease_interest,
        net_asset_purchase_cost_krw=net_purchase_cost,
        lease_vs_purchase_difference_krw=lease_minus_purchase,
        recommended_acquisition_mode=recommended_mode,
        loan_monthly_payment_krw=loan_monthly_payment,
        loan_total_interest_krw=loan_total_interest,
        annual_domestic_card_fee_krw=domestic_fee,
        annual_foreign_card_and_fx_fee_krw=foreign_fee,
        annual_total_payment_processing_cost_krw=total_payment_cost,
        blended_payment_fee_percent=blended_fee_percent,
        annualized_total_financing_and_pg_cost_krw=annualized_total_burden,
        deterministic_hash_sha256=digest,
    )


def _resolve_tourism_fund_cap(loan_purpose: TourismLoanPurpose, is_large_flagship_project: bool) -> Decimal:
    if loan_purpose == TourismLoanPurpose.NEW_CONSTRUCTION:
        return (
            _TOURISM_FUND_CAP_FLAGSHIP_NEW_BUILD_KRW
            if is_large_flagship_project
            else _TOURISM_FUND_CAP_REGULAR_NEW_BUILD_KRW
        )
    if loan_purpose == TourismLoanPurpose.RENOVATION_REMODELING:
        return _TOURISM_FUND_CAP_RENOVATION_KRW
    return _TOURISM_FUND_CAP_OPERATING_KRW


def _compute_grace_and_equal_principal_interest(
    principal_krw: Decimal,
    annual_rate_percent: Decimal,
    grace_years: int,
    repayment_years: int,
) -> Decimal:
    if principal_krw <= Decimal("0") or annual_rate_percent <= Decimal("0"):
        return Decimal("0")
    annual_rate = annual_rate_percent / _HUNDRED
    grace_interest = principal_krw * annual_rate * Decimal(grace_years)
    repayment_interest = Decimal("0")
    if repayment_years > 0:
        annual_principal_step = principal_krw / Decimal(repayment_years)
        remaining_balance = principal_krw
        for _year_index in range(repayment_years):
            repayment_interest += remaining_balance * annual_rate
            remaining_balance -= annual_principal_step
    return _round_won(grace_interest + repayment_interest)


def compare_tourism_fund_vs_market_loan(
    request: TourismFundCompareInput,
) -> TourismFundCompareReport:
    """Compare Tourism Promotion and Development Fund (-1.25%p) against market bridge/facility loans (UC-49)."""
    if request.requested_principal_krw <= Decimal("0"):
        raise ValueError("requested_principal_krw must be positive.")
    if request.grace_period_years < 0 or request.repayment_years <= 0:
        raise ValueError("grace_period_years must be >= 0 and repayment_years must be positive.")

    statutory_cap = _resolve_tourism_fund_cap(request.loan_purpose, request.is_large_flagship_project)
    eligible_principal = min(request.requested_principal_krw, statutory_cap)
    overflow_principal = max(Decimal("0"), request.requested_principal_krw - statutory_cap)
    fund_rate = max(
        _MINIMUM_FUND_RATE_PERCENT,
        request.base_reference_rate_percent - request.tourism_fund_discount_percent_points,
    )

    market_only_interest = _compute_grace_and_equal_principal_interest(
        request.requested_principal_krw,
        request.market_loan_annual_rate_percent,
        request.grace_period_years,
        request.repayment_years,
    )
    fund_portion_interest = _compute_grace_and_equal_principal_interest(
        eligible_principal,
        fund_rate,
        request.grace_period_years,
        request.repayment_years,
    )
    overflow_interest = _compute_grace_and_equal_principal_interest(
        overflow_principal,
        request.market_loan_annual_rate_percent,
        request.grace_period_years,
        request.repayment_years,
    )
    blended_interest = _round_won(fund_portion_interest + overflow_interest)
    interest_savings = _round_won(market_only_interest - blended_interest)
    savings_rate = (
        _round_two((interest_savings / market_only_interest) * _HUNDRED)
        if market_only_interest > Decimal("0")
        else Decimal("0.00")
    )

    notes: list[str] = [
        f"관광진흥개발기금 우대금리 {fund_rate}% 적용(기준금리 {request.base_reference_rate_percent}% - {request.tourism_fund_discount_percent_points}%p).",
        "반기별 문화체육관광부 공고 한도 및 취급은행 담보 심사 결과에 따라 실제 배정액은 변동될 수 있다.",
    ]
    if overflow_principal > Decimal("0"):
        notes.append(f"기금 한도({statutory_cap:,}원) 초과분 {overflow_principal:,}원은 시중 대출 금리로 혼합 조달 가정.")

    digest = _compute_sha256({
        "project_name": request.project_name,
        "loan_purpose": request.loan_purpose.value,
        "eligible_principal": str(eligible_principal),
        "market_only_interest": str(market_only_interest),
        "blended_interest": str(blended_interest),
    })
    return TourismFundCompareReport(
        project_name=request.project_name,
        loan_purpose=request.loan_purpose,
        statutory_fund_cap_krw=statutory_cap,
        eligible_fund_principal_krw=_round_won(eligible_principal),
        overflow_market_principal_krw=_round_won(overflow_principal),
        tourism_fund_effective_rate_percent=_round_two(fund_rate),
        market_loan_annual_rate_percent=_round_two(request.market_loan_annual_rate_percent),
        total_loan_years=request.grace_period_years + request.repayment_years,
        total_interest_market_only_krw=market_only_interest,
        total_interest_blended_fund_krw=blended_interest,
        total_interest_savings_krw=interest_savings,
        savings_rate_percent=savings_rate,
        eligibility_notes=tuple(notes),
        deterministic_hash_sha256=digest,
    )
