# ---
# title: basisbook.domain.labor_hr_kr.payroll
# description: '2026~2033 국민연금 단계 인상·통상임금 익명 노무비 추정(UC-23) 및 4조3교대·E-9·건설/연회 일용직 계산(UC-24)'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 국민연금 사업주 부담률(2026 4.75% -> 2033 6.50%), 2024.12 통상임금 판결, 4조3교대(4.75명),
#   E-9 외국인근로자, 일용직 원천징수(15만 공제·2.97%) 및 퇴직공제(8,700원/일)를 개인정보 없이 익명 집계로 산출한다.
# [동작] project_korea_payroll_2026_to_2033: 연도별 연금 요율·상한(637만->659만+) 반영 총노무비 추정.
#   audit_shift_e9_and_daily_workers: 교대 인력·야간 휴게·E-9 부대비·일용직 원천징수/4대보험/퇴직공제 산출.
# [확인] tests/unit/test_stage2_field_domains.py 및 POST /api/v1/labor/*.
# [한계] 개인별 급여대장 산정이나 법적 근로자성 판단은 수행하지 않으며 공인노무사 검토를 전제한다.

"""Pure stdlib Korean payroll 2026-2033 projection (UC-23) and shift/E-9/daily worker audit (UC-24)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

_ONE_WON = Decimal("1")
_HUNDRED = Decimal("100")
_TWELVE_MONTHS = Decimal("12")
_HEALTH_EMPLOYER_RATE = Decimal("0.03595")
_LTC_RATIO_OF_HEALTH = Decimal("0.1314")
_EMPLOYMENT_EMPLOYER_RATE = Decimal("0.0115")
_INDUSTRIAL_ACCIDENT_RATE = Decimal("0.0096")
_SEVERANCE_RATE = Decimal("0.083333")
_DAILY_NON_TAXABLE_DEDUCTION_KRW = Decimal("150000")
_DAILY_EFFECTIVE_WITHHOLDING_RATE = Decimal("0.0297")  # 6% * (1 - 55% credit) * 1.1 local tax = 2.97%
_RETIREMENT_MUTUAL_AID_DAILY_KRW = Decimal("8700")
_PRIVATE_RETIREMENT_AID_THRESHOLD_KRW = Decimal("5000000000")
_FOUR_CREW_THREE_SHIFT_RELIEF_FACTOR = Decimal("4.75")


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _pension_rate_and_cap_for_year(year: int) -> tuple[Decimal, Decimal]:
    step_years = max(0, min(year - 2026, 7))
    employer_rate = Decimal("0.0475") + (Decimal("0.0025") * Decimal(step_years))
    monthly_cap = Decimal("6370000") + (Decimal("220000") * Decimal(step_years))
    return employer_rate, monthly_cap


@dataclass(frozen=True, slots=True)
class AnonymousWageGroupInput:
    """Anonymous aggregate wage band (zero personal identifiable information)."""

    group_code: str
    headcount: int
    average_monthly_base_wage_krw: Decimal
    monthly_fixed_bonus_ordinary_wage_krw: Decimal = Decimal("0")
    monthly_overtime_hours_per_person: Decimal = Decimal("0")


@dataclass(frozen=True, slots=True)
class AnnualPayrollProjectionRow:
    """Single calendar year employer payroll projection with stepped National Pension rate."""

    calendar_year: int
    pension_employer_rate_percent: Decimal
    pension_monthly_upper_cap_krw: Decimal
    annual_base_and_overtime_krw: Decimal
    annual_employer_pension_krw: Decimal
    annual_other_social_and_severance_krw: Decimal
    total_annual_employer_labor_cost_krw: Decimal


@dataclass(frozen=True, slots=True)
class PayrollProjectionReport:
    """Multi-year 2026-2033 anonymous payroll projection with ordinary-wage impact (UC-23)."""

    start_year: int
    end_year: int
    total_headcount: int
    annual_rows: tuple[AnnualPayrollProjectionRow, ...]
    cumulative_pension_step_up_cost_krw: Decimal
    ordinary_wage_annual_overtime_impact_krw: Decimal
    deterministic_hash_sha256: str


@dataclass(frozen=True, slots=True)
class ShiftAndDailyWorkerInput:
    """Inputs for 4-crew 3-shift staffing, E-9 foreign worker overhead, and daily worker audit (UC-24)."""

    posts_requiring_24h_coverage: int
    e9_foreign_worker_count: int = 0
    e9_monthly_overhead_per_worker_krw: Decimal = Decimal("420000")
    daily_worker_count: int = 0
    daily_worker_days_per_month: int = 0
    daily_wage_krw: Decimal = Decimal("180000")
    construction_contract_amount_krw: Decimal = Decimal("0")
    is_public_construction: bool = False


@dataclass(frozen=True, slots=True)
class ShiftAndDailyWorkerReport:
    """4-crew 3-shift headcount, E-9 overhead, daily withholding (2.97%), and retirement mutual aid audit."""

    required_shift_headcount_fte: Decimal
    recommended_integer_headcount: int
    night_shift_mandatory_rest_hours: Decimal
    e9_monthly_total_overhead_krw: Decimal
    daily_worker_monthly_gross_krw: Decimal
    daily_worker_monthly_withholding_tax_krw: Decimal
    daily_worker_triggers_pension_health_insurance: bool
    retirement_mutual_aid_required: bool
    retirement_mutual_aid_monthly_krw: Decimal
    compliance_notes: tuple[str, ...]
    deterministic_hash_sha256: str


def _project_single_year(
    year: int,
    groups: Sequence[AnonymousWageGroupInput],
    social_rate_overrides: Mapping[str, Decimal] | None = None,
) -> tuple[AnnualPayrollProjectionRow, Decimal]:
    overrides = social_rate_overrides or {}
    pension_rate, pension_cap = _pension_rate_and_cap_for_year(year)
    if "national_pension_employer_rate" in overrides and year == 2027:
        pension_rate = overrides["national_pension_employer_rate"]
    health_rate = overrides.get("health_insurance_employer_rate", _HEALTH_EMPLOYER_RATE)
    ltc_ratio = overrides.get("long_term_care_ratio_of_health", _LTC_RATIO_OF_HEALTH)
    ltc_rate = (health_rate * ltc_ratio).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
    other_burden_rate = health_rate + ltc_rate + _EMPLOYMENT_EMPLOYER_RATE + _INDUSTRIAL_ACCIDENT_RATE + _SEVERANCE_RATE

    annual_wages = Decimal("0")
    annual_pension = Decimal("0")
    annual_other = Decimal("0")
    ordinary_overtime_impact = Decimal("0")

    for group in groups:
        if group.headcount < 0:
            raise ValueError(f"Negative headcount in wage group {group.group_code}")
        count_dec = Decimal(group.headcount)
        ordinary_monthly = group.average_monthly_base_wage_krw + group.monthly_fixed_bonus_ordinary_wage_krw
        hourly_ordinary = ordinary_monthly / Decimal("209")
        hourly_base_only = group.average_monthly_base_wage_krw / Decimal("209")
        overtime_monthly = _round_won(hourly_ordinary * Decimal("1.5") * group.monthly_overtime_hours_per_person)
        overtime_delta = _round_won(
            (hourly_ordinary - hourly_base_only) * Decimal("1.5") * group.monthly_overtime_hours_per_person
        )
        ordinary_overtime_impact += overtime_delta * count_dec * _TWELVE_MONTHS

        gross_monthly = ordinary_monthly + overtime_monthly
        pension_base = min(gross_monthly, pension_cap)
        annual_wages += _round_won(gross_monthly * count_dec * _TWELVE_MONTHS)
        annual_pension += _round_won(pension_base * pension_rate * count_dec * _TWELVE_MONTHS)
        annual_other += _round_won(gross_monthly * other_burden_rate * count_dec * _TWELVE_MONTHS)

    total_cost = annual_wages + annual_pension + annual_other
    row = AnnualPayrollProjectionRow(
        calendar_year=year,
        pension_employer_rate_percent=(pension_rate * _HUNDRED).quantize(Decimal("0.01")),
        pension_monthly_upper_cap_krw=pension_cap,
        annual_base_and_overtime_krw=annual_wages,
        annual_employer_pension_krw=annual_pension,
        annual_other_social_and_severance_krw=annual_other,
        total_annual_employer_labor_cost_krw=total_cost,
    )
    return row, ordinary_overtime_impact


def project_korea_payroll_2026_to_2033(
    groups: Sequence[AnonymousWageGroupInput],
    *,
    start_year: int = 2026,
    end_year: int = 2033,
    social_rate_overrides: Mapping[str, Decimal] | None = None,
) -> PayrollProjectionReport:
    """Project anonymous aggregate employer labor cost under 2026-2033 National Pension step-ups."""
    if not groups:
        raise ValueError("At least one anonymous wage group is required")
    if start_year < 2026 or end_year < start_year or end_year > 2035:
        raise ValueError("Projection year range must be within 2026..2035")

    rows: list[AnnualPayrollProjectionRow] = []
    first_year_ordinary_impact = Decimal("0")
    for idx, year in enumerate(range(start_year, end_year + 1)):
        row, ordinary_impact = _project_single_year(year, groups, social_rate_overrides=social_rate_overrides)
        rows.append(row)
        if idx == 0:
            first_year_ordinary_impact = ordinary_impact

    baseline_pension = rows[0].annual_employer_pension_krw
    cumulative_step_up = sum((row.annual_employer_pension_krw - baseline_pension for row in rows), Decimal("0"))
    total_headcount = sum(group.headcount for group in groups)

    digest_source = json.dumps(
        {
            "start_year": start_year,
            "end_year": end_year,
            "total_headcount": total_headcount,
            "final_year_total_krw": str(rows[-1].total_annual_employer_labor_cost_krw),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return PayrollProjectionReport(
        start_year=start_year,
        end_year=end_year,
        total_headcount=total_headcount,
        annual_rows=tuple(rows),
        cumulative_pension_step_up_cost_krw=cumulative_step_up,
        ordinary_wage_annual_overtime_impact_krw=first_year_ordinary_impact,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )


def audit_shift_e9_and_daily_workers(input_data: ShiftAndDailyWorkerInput) -> ShiftAndDailyWorkerReport:
    """Audit 4-crew 3-shift relief staffing (4.75 FTE), E-9 overhead, and daily worker withholding/mutual aid."""
    if input_data.posts_requiring_24h_coverage < 0:
        raise ValueError("posts_requiring_24h_coverage must be non-negative")
    required_fte = Decimal(input_data.posts_requiring_24h_coverage) * _FOUR_CREW_THREE_SHIFT_RELIEF_FACTOR
    recommended_int = int(required_fte.to_integral_value(rounding=ROUND_CEILING))
    e9_overhead = _round_won(Decimal(input_data.e9_foreign_worker_count) * input_data.e9_monthly_overhead_per_worker_krw)

    total_daily_person_days = Decimal(input_data.daily_worker_count * input_data.daily_worker_days_per_month)
    daily_gross = _round_won(total_daily_person_days * input_data.daily_wage_krw)
    taxable_daily = max(input_data.daily_wage_krw - _DAILY_NON_TAXABLE_DEDUCTION_KRW, Decimal("0"))
    daily_withholding = _round_won(taxable_daily * _DAILY_EFFECTIVE_WITHHOLDING_RATE * total_daily_person_days)
    triggers_social_insurance = input_data.daily_worker_count > 0 and input_data.daily_worker_days_per_month >= 8

    mutual_aid_required = input_data.daily_worker_count > 0 and (
        (input_data.is_public_construction and input_data.construction_contract_amount_krw >= Decimal("100000000"))
        or (not input_data.is_public_construction and input_data.construction_contract_amount_krw >= _PRIVATE_RETIREMENT_AID_THRESHOLD_KRW)
    )
    mutual_aid_monthly = _round_won(total_daily_person_days * _RETIREMENT_MUTUAL_AID_DAILY_KRW) if mutual_aid_required else Decimal("0")

    notes: list[str] = ["24시간 교대 포스트당 4조3교대 표준 예비인력 계수 4.75명 및 야간 8시간 근무 시 휴게 1시간 의무 반영"]
    if triggers_social_insurance:
        notes.append("일용근로자 월 8일 이상 근로: 국민연금·건강보험 사업장 가입 대상 분기 충족")
    if mutual_aid_required:
        notes.append("건설근로자 퇴직공제 의무 대상(민간 50억 이상/공공 1억 이상): 일 8,700원 계상")
    if input_data.e9_foreign_worker_count > 0:
        notes.append("E-9 외국인근로자: 고용허가제 쿼터·출국만기보험·기숙사 기준 사전 확인 및 공인노무사 검토 필요")

    digest_source = json.dumps(
        {
            "required_fte": str(required_fte),
            "daily_withholding": str(daily_withholding),
            "mutual_aid_monthly": str(mutual_aid_monthly),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return ShiftAndDailyWorkerReport(
        required_shift_headcount_fte=required_fte,
        recommended_integer_headcount=recommended_int,
        night_shift_mandatory_rest_hours=Decimal("1.0"),
        e9_monthly_total_overhead_krw=e9_overhead,
        daily_worker_monthly_gross_krw=daily_gross,
        daily_worker_monthly_withholding_tax_krw=daily_withholding,
        daily_worker_triggers_pension_health_insurance=triggers_social_insurance,
        retirement_mutual_aid_required=mutual_aid_required,
        retirement_mutual_aid_monthly_krw=mutual_aid_monthly,
        compliance_notes=tuple(notes),
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
