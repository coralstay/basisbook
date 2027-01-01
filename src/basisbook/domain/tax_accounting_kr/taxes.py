# ---
# title: basisbook.domain.tax_accounting_kr.taxes
# description: '2026 한국 5대 세목 시뮬레이션(UC-25) 및 대도시 6분기 취득세·특례 일몰·최소납부세제(UC-51) 순수 엔진'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 법인세 4구간(REIT/PFV 소액구간 배제), 보유세(재산세·도시지역분 0.14%·교육세 20%·종부세 80억 기준), 부가세
#   특례(외국인 환급 2028-12-31 일몰·의제매입 6/106), 대도시 6분기 취득세·리츠 2년 추징·85% 최소납부세제를 정밀 적산한다.
# [동작] simulate_korea_five_taxes: 5대 세목 합산 및 세후 현금흐름 참고 추정.
#   evaluate_acquisition_tax_six_branches: 대도시 6분기 + 사치성 중과(13.4%) + 일몰/추징 경보 + 본세/교육세/농특세/최소납부 산출.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 POST /api/v1/tax/*.
# [한계] 참고 세무 시뮬레이션이며 실제 신고·납부 확정 및 경정 판단은 세무사·공인회계사 검토를 전제한다.

"""Pure stdlib Korean 5-tax simulator (UC-25) and 6-branch acquisition tax engine (UC-51)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

_ONE_WON = Decimal("1")
_TWO_DECIMAL = Decimal("0.01")
_HUNDRED = Decimal("100")

_CORP_BRACKET_1_LIMIT = Decimal("200000000")
_CORP_BRACKET_2_LIMIT = Decimal("20000000000")
_CORP_BRACKET_3_LIMIT = Decimal("300000000000")
_CORP_LOCAL_SURTAX_RATE = Decimal("0.10")

_PROPERTY_FAIR_MARKET_RATIO = Decimal("0.70")
_BUILDING_PROPERTY_TAX_RATE = Decimal("0.0025")
_URBAN_AREA_TAX_RATE = Decimal("0.0014")
_LOCAL_EDU_TAX_ON_PROPERTY = Decimal("0.20")
_COMPREHENSIVE_LAND_THRESHOLD = Decimal("8000000000")
_COMPREHENSIVE_LAND_RATE_LOW = Decimal("0.005")
_COMPREHENSIVE_LAND_RATE_HIGH = Decimal("0.007")
_COMPREHENSIVE_LAND_HIGH_BAND = Decimal("40000000000")
_RURAL_SPECIAL_TAX_RATE = Decimal("0.20")

_VAT_STANDARD_RATE = Decimal("0.10")
_FNB_DEEMED_INPUT_NUMERATOR = Decimal("6")
_FNB_DEEMED_INPUT_DENOMINATOR = Decimal("106")
_FOREIGN_TOURIST_VAT_SUNSET = date(2028, 12, 31)
_FOREIGN_INVEST_ACQ_SUNSET = date(2025, 12, 31)
_REIT_PFV_ACQ_SUNSET = date(2027, 12, 31)
_MINIMUM_TAX_THRESHOLD_KRW = Decimal("2000000")
_MINIMUM_TAX_MAX_REDUCTION_RATIO = Decimal("0.85")


class AcquisitionTransactionKind(StrEnum):
    """Six overcrowded-metro corporation branches plus general non-metro purchase (UC-51)."""

    OVER_METRO_PURCHASE = "over_metro_purchase"
    OVER_METRO_NEW_BUILD_NON_HQ = "over_metro_new_build_non_hq"
    OVER_METRO_NEW_BUILD_HQ = "over_metro_new_build_hq"
    OVER_METRO_MAJOR_REPAIR_NON_HQ = "over_metro_major_repair_non_hq"
    OVER_METRO_MAJOR_REPAIR_HQ = "over_metro_major_repair_hq"
    SIMPLE_INTERIOR_NON_TAXABLE = "simple_interior_non_taxable"
    GENERAL_NON_METRO_PURCHASE = "general_non_metro_purchase"


# (base_tax_percent, local_education_percent, rural_special_percent, branch_label_ko)
_ACQUISITION_BRANCH_RATES: dict[AcquisitionTransactionKind, tuple[Decimal, Decimal, Decimal, str]] = {
    AcquisitionTransactionKind.OVER_METRO_PURCHASE: (
        Decimal("8.00"),
        Decimal("0.40"),
        Decimal("1.00"),
        "과밀억제권역 5년 미만 법인 부동산 매입 중과 (총 9.40%)",
    ),
    AcquisitionTransactionKind.OVER_METRO_NEW_BUILD_NON_HQ: (
        Decimal("4.60"),
        Decimal("0.28"),
        Decimal("0.20"),
        "과밀억제권역 본점 외 신축·증축 (총 5.08%)",
    ),
    AcquisitionTransactionKind.OVER_METRO_NEW_BUILD_HQ: (
        Decimal("8.60"),
        Decimal("0.28"),
        Decimal("0.20"),
        "과밀억제권역 본점 신축·증축 중과 (총 9.08%)",
    ),
    AcquisitionTransactionKind.OVER_METRO_MAJOR_REPAIR_NON_HQ: (
        Decimal("2.00"),
        Decimal("0.20"),
        Decimal("0.00"),
        "과밀억제권역 본점 외 대수선 (총 2.20%)",
    ),
    AcquisitionTransactionKind.OVER_METRO_MAJOR_REPAIR_HQ: (
        Decimal("6.00"),
        Decimal("0.20"),
        Decimal("0.40"),
        "과밀억제권역 본점 대수선 중과 (총 6.60%)",
    ),
    AcquisitionTransactionKind.SIMPLE_INTERIOR_NON_TAXABLE: (
        Decimal("0.00"),
        Decimal("0.00"),
        Decimal("0.00"),
        "단순 실내 마감·인테리어 비과세 (총 0.00%)",
    ),
    AcquisitionTransactionKind.GENERAL_NON_METRO_PURCHASE: (
        Decimal("4.00"),
        Decimal("0.40"),
        Decimal("0.20"),
        "비과밀권역 일반 부동산 매입 (총 4.60%)",
    ),
}


@dataclass(frozen=True, slots=True)
class KoreaFiveTaxesInput:
    """Inputs for 2026 Korean 5-tax reference simulation (UC-25)."""

    entity_name: str
    reference_date: date
    annual_taxable_income_krw: Decimal
    is_reit_or_pfv: bool = False
    reit_pfv_dividend_deduction_krw: Decimal = Decimal("0")
    acquisition_price_krw: Decimal = Decimal("0")
    acquisition_effective_rate_percent: Decimal = Decimal("4.60")
    building_assessed_value_krw: Decimal = Decimal("0")
    land_assessed_value_krw: Decimal = Decimal("0")
    annual_taxable_revenue_krw: Decimal = Decimal("0")
    annual_input_vat_krw: Decimal = Decimal("0")
    foreign_tourist_vat_refund_sales_krw: Decimal = Decimal("0")
    fnb_agricultural_purchase_krw: Decimal = Decimal("0")


@dataclass(frozen=True, slots=True)
class KoreaFiveTaxesReport:
    """2026 Korean 5-tax simulation output and after-tax cash summary (UC-25)."""

    entity_name: str
    reference_date: date
    corporate_tax_national_krw: Decimal
    corporate_local_income_tax_krw: Decimal
    acquisition_tax_summary_krw: Decimal
    property_tax_and_urban_edu_krw: Decimal
    comprehensive_real_estate_tax_krw: Decimal
    net_vat_payable_krw: Decimal
    fnb_deemed_input_vat_credit_krw: Decimal
    foreign_tourist_vat_reference_refund_krw: Decimal
    is_foreign_tourist_vat_refund_active: bool
    total_five_taxes_krw: Decimal
    estimated_after_tax_income_krw: Decimal
    special_notes: tuple[str, ...]
    deterministic_hash_sha256: str


@dataclass(frozen=True, slots=True)
class AcquisitionTaxBranchInput:
    """Inputs for 6-branch overcrowded-metro acquisition tax and special exemptions (UC-51)."""

    project_name: str
    reference_date: date
    transaction_kind: AcquisitionTransactionKind
    acquisition_tax_base_krw: Decimal
    is_luxury_property: bool = False
    is_reit_or_pfv: bool = False
    claims_foreign_investment_exemption: bool = False
    has_sprinkler_retrofit_art47_6: bool = False
    claims_startup_reduction: bool = False


@dataclass(frozen=True, slots=True)
class AcquisitionTaxBranchReport:
    """6-branch acquisition tax calculation with sunset, clawback, and 85% minimum tax gate (UC-51)."""

    project_name: str
    transaction_kind: AcquisitionTransactionKind
    branch_label_ko: str
    applied_total_rate_percent: Decimal
    base_acquisition_tax_krw: Decimal
    reduction_amount_krw: Decimal
    minimum_tax_gate_applied: bool
    local_education_tax_krw: Decimal
    rural_special_tax_krw: Decimal
    total_acquisition_tax_krw: Decimal
    compliance_and_clawback_warnings: tuple[str, ...]
    deterministic_hash_sha256: str


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _round_two(amount: Decimal) -> Decimal:
    return amount.quantize(_TWO_DECIMAL, rounding=ROUND_HALF_UP)


def _compute_sha256(payload: dict[str, object]) -> str:
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _compute_corporate_tax_2026(taxable_income_krw: Decimal, *, is_reit_or_pfv: bool) -> Decimal:
    if taxable_income_krw <= Decimal("0"):
        return Decimal("0")
    remaining = taxable_income_krw
    tax = Decimal("0")
    first_rate = Decimal("0.20") if is_reit_or_pfv else Decimal("0.10")
    band1 = min(remaining, _CORP_BRACKET_1_LIMIT)
    tax += band1 * first_rate
    remaining -= band1
    if remaining > Decimal("0"):
        band2 = min(remaining, _CORP_BRACKET_2_LIMIT - _CORP_BRACKET_1_LIMIT)
        tax += band2 * Decimal("0.20")
        remaining -= band2
    if remaining > Decimal("0"):
        band3 = min(remaining, _CORP_BRACKET_3_LIMIT - _CORP_BRACKET_2_LIMIT)
        tax += band3 * Decimal("0.22")
        remaining -= band3
    if remaining > Decimal("0"):
        tax += remaining * Decimal("0.25")
    return _round_won(tax)


def _compute_holding_taxes(building_assessed_krw: Decimal, land_assessed_krw: Decimal) -> tuple[Decimal, Decimal]:
    total_assessed = building_assessed_krw + land_assessed_krw
    property_tax_base = total_assessed * _PROPERTY_FAIR_MARKET_RATIO
    base_property_tax = property_tax_base * _BUILDING_PROPERTY_TAX_RATE
    urban_area_tax = property_tax_base * _URBAN_AREA_TAX_RATE
    local_edu_tax = base_property_tax * _LOCAL_EDU_TAX_ON_PROPERTY
    total_property_tax = _round_won(base_property_tax + urban_area_tax + local_edu_tax)

    comprehensive_tax = Decimal("0")
    if land_assessed_krw > _COMPREHENSIVE_LAND_THRESHOLD:
        excess_land = land_assessed_krw - _COMPREHENSIVE_LAND_THRESHOLD
        low_slice = min(excess_land, _COMPREHENSIVE_LAND_HIGH_BAND - _COMPREHENSIVE_LAND_THRESHOLD)
        high_slice = max(Decimal("0"), excess_land - low_slice)
        national_comp = (low_slice * _COMPREHENSIVE_LAND_RATE_LOW) + (high_slice * _COMPREHENSIVE_LAND_RATE_HIGH)
        comprehensive_tax = _round_won(national_comp * (Decimal("1") + _RURAL_SPECIAL_TAX_RATE))
    return total_property_tax, comprehensive_tax


def simulate_korea_five_taxes(tax_input: KoreaFiveTaxesInput) -> KoreaFiveTaxesReport:
    """Simulate 2026 Korean corporate, acquisition, holding, VAT, and statutory special taxes (UC-25)."""
    adjusted_income = max(Decimal("0"), tax_input.annual_taxable_income_krw - tax_input.reit_pfv_dividend_deduction_krw)
    corp_national = _compute_corporate_tax_2026(adjusted_income, is_reit_or_pfv=tax_input.is_reit_or_pfv)
    corp_local = _round_won(corp_national * _CORP_LOCAL_SURTAX_RATE)
    acq_summary = _round_won(
        tax_input.acquisition_price_krw * (tax_input.acquisition_effective_rate_percent / _HUNDRED)
    )
    property_total, comprehensive_total = _compute_holding_taxes(
        tax_input.building_assessed_value_krw,
        tax_input.land_assessed_value_krw,
    )

    output_vat = _round_won(tax_input.annual_taxable_revenue_krw * _VAT_STANDARD_RATE)
    deemed_input_credit = _round_won(
        tax_input.fnb_agricultural_purchase_krw * (_FNB_DEEMED_INPUT_NUMERATOR / _FNB_DEEMED_INPUT_DENOMINATOR)
    )
    is_tourist_refund_active = tax_input.reference_date <= _FOREIGN_TOURIST_VAT_SUNSET
    tourist_reference_refund = (
        _round_won(tax_input.foreign_tourist_vat_refund_sales_krw * _VAT_STANDARD_RATE)
        if is_tourist_refund_active
        else Decimal("0")
    )
    net_vat = _round_won(output_vat - tax_input.annual_input_vat_krw - deemed_input_credit - tourist_reference_refund)

    total_five_taxes = _round_won(
        corp_national + corp_local + acq_summary + property_total + comprehensive_total + max(Decimal("0"), net_vat)
    )
    after_tax_income = _round_won(tax_input.annual_taxable_income_krw - total_five_taxes)

    notes: list[str] = [
        "재산세(0.25%)·도시지역분(0.14%)·지방교육세(20%) 및 별도합산토지 종부세 80억 기준(공정시장가액 100%) 반영.",
        "식음료 농축수산물 의제매입세액 참고 공제율(법인 6/106) 적용.",
    ]
    if tax_input.is_reit_or_pfv:
        notes.append("리츠/PFV 법인세 2억 이하 소액구간(10%) 배제 및 배당가능이익 공제 입력 반영.")
    if is_tourist_refund_active:
        notes.append("외국인 관광객 호텔 부가가치세 특례(일몰 2028-12-31) 적용 기간 내 참고 환급 추정.")
    else:
        notes.append("외국인 관광객 호텔 부가가치세 특례 일몰(2028-12-31) 경과로 환급 미적용.")

    digest = _compute_sha256({
        "entity_name": tax_input.entity_name,
        "reference_date": tax_input.reference_date.isoformat(),
        "total_five_taxes": str(total_five_taxes),
        "net_vat": str(net_vat),
    })
    return KoreaFiveTaxesReport(
        entity_name=tax_input.entity_name,
        reference_date=tax_input.reference_date,
        corporate_tax_national_krw=corp_national,
        corporate_local_income_tax_krw=corp_local,
        acquisition_tax_summary_krw=acq_summary,
        property_tax_and_urban_edu_krw=property_total,
        comprehensive_real_estate_tax_krw=comprehensive_total,
        net_vat_payable_krw=net_vat,
        fnb_deemed_input_vat_credit_krw=deemed_input_credit,
        foreign_tourist_vat_reference_refund_krw=tourist_reference_refund,
        is_foreign_tourist_vat_refund_active=is_tourist_refund_active,
        total_five_taxes_krw=total_five_taxes,
        estimated_after_tax_income_krw=after_tax_income,
        special_notes=tuple(notes),
        deterministic_hash_sha256=digest,
    )


def _compute_branch_reductions_and_warnings(
    branch_input: AcquisitionTaxBranchInput,
    raw_base_tax_krw: Decimal,
) -> tuple[Decimal, bool, tuple[str, ...]]:
    warnings: list[str] = []
    reduction_ratio = Decimal("0")
    is_over_metro = branch_input.transaction_kind.value.startswith("over_metro_")

    if branch_input.is_reit_or_pfv:
        if branch_input.reference_date <= _REIT_PFV_ACQ_SUNSET:
            warnings.append("REIT_PFV_2YR_CLAWBACK: 리츠/PFV 취득 후 2년 내 매각·용도변경 시 감면세액 추징 위험(일몰 2027-12-31).")
        else:
            warnings.append("REIT_PFV_SUNSET_EXPIRED: 리츠/PFV 취득세 특례 일몰(2027-12-31) 경과.")
    if branch_input.claims_foreign_investment_exemption:
        if branch_input.reference_date > _FOREIGN_INVEST_ACQ_SUNSET:
            warnings.append("FOREIGN_INVEST_SUNSET_EXPIRED: 외국인투자 취득세 감면 일몰(2025-12-31) 경과로 감면 배제.")
        else:
            reduction_ratio += Decimal("0.50")
    if branch_input.has_sprinkler_retrofit_art47_6:
        reduction_ratio += Decimal("0.50")
        warnings.append("SPRINKLER_ART47_6_APPLIED: 지방세특례제한법 제47조의6 스프링클러 설치 감면 시뮬레이션 반영.")
    if branch_input.claims_startup_reduction:
        if is_over_metro:
            warnings.append("STARTUP_OVER_METRO_EXCLUDED: 과밀억제권역 창업 취득세 감면 배제 적용.")
        else:
            reduction_ratio += Decimal("0.75")

    reduction_ratio = min(Decimal("1.00"), reduction_ratio)
    raw_reduction = _round_won(raw_base_tax_krw * reduction_ratio)
    min_tax_gate_applied = False
    if raw_base_tax_krw > _MINIMUM_TAX_THRESHOLD_KRW and reduction_ratio > _MINIMUM_TAX_MAX_REDUCTION_RATIO:
        raw_reduction = _round_won(raw_base_tax_krw * _MINIMUM_TAX_MAX_REDUCTION_RATIO)
        min_tax_gate_applied = True
        warnings.append("MINIMUM_TAX_85_GATE: 취득세 200만원 초과 최소납부세제(최대 감면 85%, 15% 납부) 적용.")
    return raw_reduction, min_tax_gate_applied, tuple(warnings)


def evaluate_acquisition_tax_six_branches(
    branch_input: AcquisitionTaxBranchInput,
) -> AcquisitionTaxBranchReport:
    """Evaluate 6-branch overcrowded-metro acquisition tax, luxury surcharge, and sunset gates (UC-51)."""
    if branch_input.acquisition_tax_base_krw < Decimal("0"):
        raise ValueError("acquisition_tax_base_krw must be non-negative.")

    base_pct, edu_pct, rural_pct, label_ko = _ACQUISITION_BRANCH_RATES[branch_input.transaction_kind]
    warnings: list[str] = []
    if branch_input.is_luxury_property and branch_input.transaction_kind != AcquisitionTransactionKind.SIMPLE_INTERIOR_NON_TAXABLE:
        base_pct = Decimal("12.00")
        edu_pct = Decimal("0.40")
        rural_pct = Decimal("1.00")
        label_ko = f"{label_ko} -> 사치성 재산 중과 전환 (총 13.40%)"
        warnings.append("LUXURY_PROPERTY_SURCHARGE: 고급오락장·사치성 재산 중과세율(13.40%) 적용.")

    raw_base_tax = _round_won(branch_input.acquisition_tax_base_krw * (base_pct / _HUNDRED))
    reduction_krw, min_tax_applied, branch_warnings = _compute_branch_reductions_and_warnings(branch_input, raw_base_tax)
    warnings.extend(branch_warnings)

    net_base_tax = _round_won(max(Decimal("0"), raw_base_tax - reduction_krw))
    local_edu_tax = _round_won(branch_input.acquisition_tax_base_krw * (edu_pct / _HUNDRED))
    rural_from_rate = _round_won(branch_input.acquisition_tax_base_krw * (rural_pct / _HUNDRED))
    rural_from_reduction = _round_won(reduction_krw * _RURAL_SPECIAL_TAX_RATE)
    total_rural_tax = _round_won(rural_from_rate + rural_from_reduction)
    total_tax = _round_won(net_base_tax + local_edu_tax + total_rural_tax)
    effective_rate = (
        _round_two((total_tax / branch_input.acquisition_tax_base_krw) * _HUNDRED)
        if branch_input.acquisition_tax_base_krw > Decimal("0")
        else Decimal("0.00")
    )

    digest = _compute_sha256({
        "project_name": branch_input.project_name,
        "transaction_kind": branch_input.transaction_kind.value,
        "total_acquisition_tax_krw": str(total_tax),
        "warnings": warnings,
    })
    return AcquisitionTaxBranchReport(
        project_name=branch_input.project_name,
        transaction_kind=branch_input.transaction_kind,
        branch_label_ko=label_ko,
        applied_total_rate_percent=effective_rate,
        base_acquisition_tax_krw=net_base_tax,
        reduction_amount_krw=reduction_krw,
        minimum_tax_gate_applied=min_tax_applied,
        local_education_tax_krw=local_edu_tax,
        rural_special_tax_krw=total_rural_tax,
        total_acquisition_tax_krw=total_tax,
        compliance_and_clawback_warnings=tuple(warnings),
        deterministic_hash_sha256=digest,
    )
