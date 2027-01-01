# ---
# title: basisbook.api.schemas_finance
# description: '3단계 자금·보험(treasury_insurance)·가치평가(valuation)·세무/K-IFRS(tax_accounting_kr)·인수실사(acquisition_dd) Pydantic 2 엄격 스키마'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 3단계 자금·가치평가·세무·K-IFRS·인수실사 9개 POST 엔드포인트 입력을 extra=forbid 및 Decimal 정밀도로 엄격 검증한다.
# [동작] 입력: HTTP JSON 본문 -> 처리: Pydantic 2 검증 -> 출력: 3단계 도메인 엔진용 타입 안전 요청 모델.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 OpenAPI 스키마 생성.
# [한계] 개인식별정보 차단은 앞단 privacy_guard 미들웨어가 HTTP 422로 선행 처리한다.

"""Strict Pydantic 2 request schemas for Stage 3 treasury, valuation, tax/K-IFRS, and acquisition DD endpoints."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from basisbook.domain.tax_accounting_kr import AcquisitionTransactionKind, AssetOperatingModel
from basisbook.domain.treasury_insurance import InsuranceCoverageType, TourismLoanPurpose
from basisbook.domain.valuation import ValuationPurposeMode


class InsuranceQuoteApiSchema(BaseModel):
    """Single insurer quote row for 6-line insurance comparison (UC-47)."""

    model_config = ConfigDict(extra="forbid")
    quote_id: str = Field(..., min_length=1, max_length=64)
    insurer_alias: str = Field(..., min_length=1, max_length=80)
    coverage_type: InsuranceCoverageType
    annual_premium_krw: Decimal = Field(..., ge=Decimal("0"))
    coverage_limit_krw: Decimal = Field(..., gt=Decimal("0"))
    deductible_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    includes_mandatory_fire_rider: bool = False
    includes_privacy_breach_rider: bool = False


class InsuranceCompareApiRequest(BaseModel):
    """Multi-insurer 6-line comparison and special-building fire gap request (UC-47)."""

    model_config = ConfigDict(extra="forbid")
    property_name: str = Field(..., min_length=1, max_length=160)
    gross_floor_area_sqm: Decimal = Field(..., gt=Decimal("0"))
    quotes: list[InsuranceQuoteApiSchema] = Field(..., min_length=1, max_length=100)


class FinancingLeaseAndPgApiRequest(BaseModel):
    """Buy vs K-IFRS 1116 lease PV, term loan, and PG/card/FX comparison request (UC-48)."""

    model_config = ConfigDict(extra="forbid")
    scenario_name: str = Field(..., min_length=1, max_length=160)
    asset_purchase_price_krw: Decimal = Field(..., ge=Decimal("0"))
    asset_salvage_value_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    lease_term_months: int = Field(default=36, ge=1, le=240)
    monthly_lease_payment_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    incremental_borrowing_rate_percent: Decimal = Field(default=Decimal("5.50"), ge=Decimal("0"), le=Decimal("30"))
    loan_principal_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    loan_annual_interest_percent: Decimal = Field(default=Decimal("5.80"), ge=Decimal("0"), le=Decimal("30"))
    loan_term_months: int = Field(default=60, ge=1, le=360)
    annual_domestic_card_volume_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    domestic_card_fee_percent: Decimal = Field(default=Decimal("2.10"), ge=Decimal("0"), le=Decimal("15"))
    annual_foreign_card_volume_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    foreign_card_and_fx_spread_percent: Decimal = Field(default=Decimal("3.40"), ge=Decimal("0"), le=Decimal("15"))
    annual_pg_fixed_fee_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))


class TourismFundCompareApiRequest(BaseModel):
    """Tourism Promotion and Development Fund (-1.25%p) vs market loan request (UC-49)."""

    model_config = ConfigDict(extra="forbid")
    project_name: str = Field(..., min_length=1, max_length=160)
    loan_purpose: TourismLoanPurpose
    requested_principal_krw: Decimal = Field(..., gt=Decimal("0"))
    is_large_flagship_project: bool = False
    base_reference_rate_percent: Decimal = Field(default=Decimal("4.25"), ge=Decimal("0"), le=Decimal("25"))
    tourism_fund_discount_percent_points: Decimal = Field(default=Decimal("1.25"), ge=Decimal("0"), le=Decimal("10"))
    market_loan_annual_rate_percent: Decimal = Field(default=Decimal("6.50"), ge=Decimal("0"), le=Decimal("30"))
    grace_period_years: int = Field(default=3, ge=0, le=10)
    repayment_years: int = Field(default=5, ge=1, le=20)


class MultiMethodValuationApiRequest(BaseModel):
    """Tier 1 (5) + Tier 2 (4) multi-method valuation and Rushmore separation request (UC-22)."""

    model_config = ConfigDict(extra="forbid")
    property_name: str = Field(..., min_length=1, max_length=160)
    room_count: int = Field(..., ge=1, le=5000)
    stabilized_annual_noi_krw: Decimal = Field(..., gt=Decimal("0"))
    annual_noi_growth_percent: Decimal = Field(default=Decimal("2.50"), ge=Decimal("-10"), le=Decimal("20"))
    going_in_cap_rate_percent: Decimal = Field(default=Decimal("6.00"), gt=Decimal("0"), le=Decimal("30"))
    terminal_cap_rate_percent: Decimal = Field(default=Decimal("6.50"), gt=Decimal("0"), le=Decimal("30"))
    discount_rate_percent: Decimal = Field(default=Decimal("8.50"), gt=Decimal("0"), le=Decimal("35"))
    holding_period_years: int = Field(default=10, ge=1, le=30)
    selling_cost_percent: Decimal = Field(default=Decimal("2.00"), ge=Decimal("0"), le=Decimal("15"))
    comparable_price_per_key_krw: Decimal = Field(default=Decimal("280000000"), ge=Decimal("0"))
    land_value_krw: Decimal = Field(default=Decimal("12000000000"), ge=Decimal("0"))
    replacement_construction_cost_krw: Decimal = Field(default=Decimal("24000000000"), ge=Decimal("0"))
    physical_depreciation_percent: Decimal = Field(default=Decimal("15.00"), ge=Decimal("0"), le=Decimal("95"))
    ff_and_e_value_krw: Decimal = Field(default=Decimal("2500000000"), ge=Decimal("0"))
    annual_gross_revenue_krw: Decimal = Field(default=Decimal("9000000000"), ge=Decimal("0"))
    gross_income_multiplier: Decimal = Field(default=Decimal("4.20"), ge=Decimal("0"), le=Decimal("30"))
    management_and_brand_fee_deduction_krw: Decimal = Field(default=Decimal("350000000"), ge=Decimal("0"))
    alternative_use_floor_value_krw: Decimal = Field(default=Decimal("18000000000"), ge=Decimal("0"))
    development_total_cost_krw: Decimal = Field(default=Decimal("26000000000"), ge=Decimal("0"))


class RefinancingAndBidApiRequest(BaseModel):
    """3-mode valuation rules, refinancing triple constraint, and target-IRR bid solver request (UC-50)."""

    model_config = ConfigDict(extra="forbid")
    property_name: str = Field(..., min_length=1, max_length=160)
    valuation_mode: ValuationPurposeMode
    stabilized_annual_noi_krw: Decimal = Field(..., gt=Decimal("0"))
    reference_property_value_krw: Decimal = Field(..., gt=Decimal("0"))
    max_ltv_percent: Decimal = Field(default=Decimal("65.00"), gt=Decimal("0"), le=Decimal("95"))
    min_dscr_ratio: Decimal = Field(default=Decimal("1.30"), gt=Decimal("0"), le=Decimal("10"))
    min_debt_yield_percent: Decimal = Field(default=Decimal("8.00"), gt=Decimal("0"), le=Decimal("50"))
    debt_annual_interest_percent: Decimal = Field(default=Decimal("5.50"), ge=Decimal("0"), le=Decimal("30"))
    debt_amortization_years: int = Field(default=20, ge=0, le=40)
    target_after_tax_irr_percent: Decimal = Field(default=Decimal("12.00"), gt=Decimal("0"), le=Decimal("50"))
    annual_noi_growth_percent: Decimal = Field(default=Decimal("2.50"), ge=Decimal("-10"), le=Decimal("20"))
    holding_period_years: int = Field(default=5, ge=1, le=20)
    exit_cap_rate_percent: Decimal = Field(default=Decimal("6.50"), gt=Decimal("0"), le=Decimal("30"))
    selling_cost_percent: Decimal = Field(default=Decimal("2.00"), ge=Decimal("0"), le=Decimal("15"))
    effective_tax_rate_percent: Decimal = Field(default=Decimal("22.00"), ge=Decimal("0"), le=Decimal("50"))
    bid_ltv_percent: Decimal = Field(default=Decimal("60.00"), ge=Decimal("0"), le=Decimal("90"))


class KoreaFiveTaxesApiRequest(BaseModel):
    """2026 Korean 5-tax simulation request (UC-25)."""

    model_config = ConfigDict(extra="forbid")
    entity_name: str = Field(..., min_length=1, max_length=160)
    reference_date: date
    annual_taxable_income_krw: Decimal = Field(..., ge=Decimal("0"))
    is_reit_or_pfv: bool = False
    reit_pfv_dividend_deduction_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    acquisition_price_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    acquisition_effective_rate_percent: Decimal = Field(default=Decimal("4.60"), ge=Decimal("0"), le=Decimal("25"))
    building_assessed_value_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    land_assessed_value_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    annual_taxable_revenue_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    annual_input_vat_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    foreign_tourist_vat_refund_sales_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    fnb_agricultural_purchase_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))


class AcquisitionTaxBranchApiRequest(BaseModel):
    """6-branch overcrowded-metro acquisition tax and exemption sunset request (UC-51)."""

    model_config = ConfigDict(extra="forbid")
    project_name: str = Field(..., min_length=1, max_length=160)
    reference_date: date
    transaction_kind: AcquisitionTransactionKind
    acquisition_tax_base_krw: Decimal = Field(..., ge=Decimal("0"))
    is_luxury_property: bool = False
    is_reit_or_pfv: bool = False
    claims_foreign_investment_exemption: bool = False
    has_sprinkler_retrofit_art47_6: bool = False
    claims_startup_reduction: bool = False


class KifrsBridgeApiRequest(BaseModel):
    """K-IFRS 8-standard dual-ledger bridge and 2027 K-IFRS 1118 MPM request (UC-26)."""

    model_config = ConfigDict(extra="forbid")
    entity_name: str = Field(..., min_length=1, max_length=160)
    operating_model: AssetOperatingModel
    accounting_carrying_amount_krw: Decimal = Field(..., ge=Decimal("0"))
    tax_base_amount_krw: Decimal = Field(..., ge=Decimal("0"))
    statutory_tax_rate_percent: Decimal = Field(default=Decimal("22.00"), ge=Decimal("0"), le=Decimal("50"))
    qualifying_construction_borrowing_cost_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    fair_value_level3_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    fair_value_disposal_cost_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    value_in_use_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    lease_liability_pv_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    lease_remaining_years: int = Field(default=5, ge=0, le=50)
    usali_adjusted_noi_mpm_krw: Decimal = Field(default=Decimal("0"))
    annual_depreciation_and_amortization_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    ffe_reserve_cash_setaside_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    non_recurring_other_operating_delta_krw: Decimal = Field(default=Decimal("0"))


class AcquisitionDueDiligenceApiRequest(BaseModel):
    """Unidirectional 5-stage hotel acquisition and conversion due-diligence request (UC-52)."""

    model_config = ConfigDict(extra="forbid")
    target_property_name: str = Field(..., min_length=1, max_length=160)
    purchase_price_krw: Decimal = Field(..., gt=Decimal("0"))
    acquisition_tax_rate_percent: Decimal = Field(default=Decimal("4.60"), ge=Decimal("0"), le=Decimal("25"))
    transaction_advisory_fee_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    is_star_rating_suspended: bool = False
    has_building_code_violation: bool = False
    estimated_violation_penalty_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    mandatory_safety_remediation_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    facility_immediate_replacement_capex_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    remodeling_total_project_cost_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    closure_margin_loss_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    annual_labor_succession_delta_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    illegal_dispatch_conversion_reserve_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    stabilized_annual_noi_krw: Decimal = Field(..., ge=Decimal("0"))
    reference_cap_rate_percent: Decimal = Field(default=Decimal("6.00"), gt=Decimal("0"), le=Decimal("30"))
    target_yield_on_cost_percent: Decimal = Field(default=Decimal("7.00"), ge=Decimal("0"), le=Decimal("50"))
