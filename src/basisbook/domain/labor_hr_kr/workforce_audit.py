# ---
# title: basisbook.domain.labor_hr_kr.workforce_audit
# description: '8단계 상시근로자 임계치(5~300인)·장애인고용부담금 5구간(UC-41) 및 외주 위장도급·불법파견 사전 점검(UC-42)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 상시근로자 수 5/10/30/50/100/150/200/300명 돌파 시 급변하는 법정 의무와 장애인고용부담금(5구간),
#   외주 하우스키핑·시설 도급의 위장도급·불법파견 리스크 및 직고용 전환 비용 영향을 사전 계량화한다.
# [동작] evaluate_headcount_thresholds_and_levy: 익명 인원 수 기준 8단계 의무 및 장애인부담금 산출.
#   audit_outsourcing_dispatch_risk: 5대 지휘·통제 지표 점수화 및 직고용 전환 연 비용 차액 산출.
# [확인] tests/unit/test_stage2_field_domains.py 및 POST /api/v1/labor/*.
# [한계] 법적 불법파견 확정 판단은 공인노무사·변호사 자문 영역이며 본 모듈은 사전 점검 참고치만 제공한다.

"""Pure stdlib 8-step headcount thresholds/disability levy (UC-41) and illegal-dispatch audit (UC-42)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal

_ONE_WON = Decimal("1")
_TWELVE_MONTHS = Decimal("12")
_DISABILITY_QUOTA_RATE = Decimal("0.031")
_LEVY_BASE_MINIMUM_WAGE_MONTHLY_KRW = Decimal("2156880")
_EIGHT_THRESHOLDS: tuple[tuple[int, str, Decimal], ...] = (
    (5, "5인 이상: 근로기준법 전면 적용(연차·가산수당·해고제한·중대재해처벌법)", Decimal("0")),
    (10, "10인 이상: 취업규칙 작성·신고 의무", Decimal("0")),
    (30, "30인 이상: 노사협의회 설치 의무(분기별 회의)", Decimal("0")),
    (50, "50인 이상: 안전관리자·보건관리자 선임 및 장애인 의무고용(3.1%)", Decimal("42000000")),
    (100, "100인 이상: 장애인고용부담금 납부 의무(미달 인원 5구간 부과)", Decimal("0")),
    (150, "150인 이상: 고용안정·직업능력개발 보험료율 상향 구간 진입", Decimal("0")),
    (200, "200인 이상: 안전·보건관리 전담 인력 보강 검토 구간", Decimal("45000000")),
    (300, "300인 이상: 대규모 사업장 안전보건·성희롱·육아지원 공시 강화", Decimal("55000000")),
)


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _disability_monthly_rate_per_person(hired_count: int, mandatory_count: int) -> Decimal:
    if mandatory_count <= 0:
        return Decimal("0")
    if hired_count == 0:
        return _LEVY_BASE_MINIMUM_WAGE_MONTHLY_KRW  # 0명 고용: 최저임금 100% (2,156,880원)
    ratio = Decimal(hired_count) / Decimal(mandatory_count)
    if ratio < Decimal("0.25"):
        return Decimal("1813000")
    if ratio < Decimal("0.50"):
        return Decimal("1554000")
    if ratio < Decimal("0.75"):
        return Decimal("1372700")
    return Decimal("1295000")


@dataclass(frozen=True, slots=True)
class HeadcountThresholdInput:
    """Anonymous headcount inputs for 8-step labor threshold and disability levy estimation (UC-41)."""

    regular_worker_count: int
    hired_disabled_worker_count: int = 0


@dataclass(frozen=True, slots=True)
class HeadcountThresholdReport:
    """Triggered statutory thresholds, 5-band disability levy, and statutory officer cost delta."""

    regular_worker_count: int
    triggered_thresholds: tuple[str, ...]
    next_threshold_headcount: int | None
    disability_mandatory_quota_count: int
    disability_shortfall_count: int
    monthly_disability_levy_krw: Decimal
    annual_disability_levy_krw: Decimal
    estimated_statutory_officer_annual_cost_krw: Decimal
    deterministic_hash_sha256: str


@dataclass(frozen=True, slots=True)
class ContractorComplianceInput:
    """Outsourced housekeeping/facility/security contract indicators for illegal-dispatch risk (UC-42)."""

    vendor_scope_name: str
    outsourced_headcount: int
    current_annual_contract_fee_krw: Decimal
    estimated_direct_hire_annual_cost_per_person_krw: Decimal
    principal_gives_direct_task_orders: bool = False
    principal_controls_shift_and_attendance: bool = False
    mixed_team_with_direct_employees: bool = False
    principal_supplies_all_tools_and_consumables: bool = False
    vendor_lacks_onsite_supervisor: bool = False


@dataclass(frozen=True, slots=True)
class ContractorComplianceReport:
    """Pre-audit illegal-dispatch risk score and direct-hire conversion financial delta (UC-42)."""

    vendor_scope_name: str
    risk_indicator_count: int
    risk_level: str
    detected_risk_factors: tuple[str, ...]
    estimated_direct_hire_annual_total_krw: Decimal
    annual_cost_delta_if_converted_krw: Decimal
    deterministic_hash_sha256: str


def evaluate_headcount_thresholds_and_levy(input_data: HeadcountThresholdInput) -> HeadcountThresholdReport:
    """Evaluate 8 Korean regular-worker thresholds (5..300) and 5-band disability employment levy."""
    if input_data.regular_worker_count < 0 or input_data.hired_disabled_worker_count < 0:
        raise ValueError("Worker counts must be non-negative")

    triggered: list[str] = []
    next_threshold: int | None = None
    officer_cost = Decimal("0")
    for threshold, description, annual_cost in _EIGHT_THRESHOLDS:
        if input_data.regular_worker_count >= threshold:
            triggered.append(description)
            officer_cost += annual_cost
        elif next_threshold is None:
            next_threshold = threshold

    mandatory_quota = (
        int((Decimal(input_data.regular_worker_count) * _DISABILITY_QUOTA_RATE).to_integral_value(rounding=ROUND_FLOOR))
        if input_data.regular_worker_count >= 50
        else 0
    )
    shortfall = max(mandatory_quota - input_data.hired_disabled_worker_count, 0)
    if input_data.regular_worker_count >= 100 and shortfall > 0:
        unit_rate = _disability_monthly_rate_per_person(input_data.hired_disabled_worker_count, mandatory_quota)
        monthly_levy = _round_won(unit_rate * Decimal(shortfall))
    else:
        monthly_levy = Decimal("0")
    annual_levy = _round_won(monthly_levy * _TWELVE_MONTHS)

    digest_source = json.dumps(
        {
            "regular_worker_count": input_data.regular_worker_count,
            "shortfall": shortfall,
            "annual_levy": str(annual_levy),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return HeadcountThresholdReport(
        regular_worker_count=input_data.regular_worker_count,
        triggered_thresholds=tuple(triggered),
        next_threshold_headcount=next_threshold,
        disability_mandatory_quota_count=mandatory_quota,
        disability_shortfall_count=shortfall,
        monthly_disability_levy_krw=monthly_levy,
        annual_disability_levy_krw=annual_levy,
        estimated_statutory_officer_annual_cost_krw=officer_cost,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )


def audit_outsourcing_dispatch_risk(input_data: ContractorComplianceInput) -> ContractorComplianceReport:
    """Assess outsourced housekeeping/facility dispatch risk and direct-hire conversion cost delta."""
    if input_data.outsourced_headcount <= 0:
        raise ValueError("outsourced_headcount must be positive")

    checks = (
        (input_data.principal_gives_direct_task_orders, "원청 관리자의 직접 업무 지시(지휘명령권 행사)"),
        (input_data.principal_controls_shift_and_attendance, "원청의 근태·휴가·교대 편성 직접 통제"),
        (input_data.mixed_team_with_direct_employees, "원청 직고용 인력과 동일 작업조 혼재 배치"),
        (input_data.principal_supplies_all_tools_and_consumables, "수급사 자체 장비·소모품 부재(원청 전량 무상 제공)"),
        (input_data.vendor_lacks_onsite_supervisor, "수급사 현장대리인·독립 관리체계 부재"),
    )
    risk_factors = tuple(label for is_flagged, label in checks if is_flagged)
    risk_count = len(risk_factors)
    if risk_count >= 3 or input_data.principal_gives_direct_task_orders:
        risk_level = "CRITICAL_ILLEGAL_DISPATCH_RISK"
    elif risk_count >= 1:
        risk_level = "ELEVATED_CONTRACT_REVIEW_NEEDED"
    else:
        risk_level = "LOW_RISK_INDEPENDENT_CONTRACT"

    direct_hire_total = _round_won(
        Decimal(input_data.outsourced_headcount) * input_data.estimated_direct_hire_annual_cost_per_person_krw
    )
    delta_krw = direct_hire_total - input_data.current_annual_contract_fee_krw

    digest_source = json.dumps(
        {
            "vendor_scope_name": input_data.vendor_scope_name,
            "risk_level": risk_level,
            "direct_hire_total": str(direct_hire_total),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return ContractorComplianceReport(
        vendor_scope_name=input_data.vendor_scope_name,
        risk_indicator_count=risk_count,
        risk_level=risk_level,
        detected_risk_factors=risk_factors,
        estimated_direct_hire_annual_total_krw=direct_hire_total,
        annual_cost_delta_if_converted_krw=delta_krw,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
