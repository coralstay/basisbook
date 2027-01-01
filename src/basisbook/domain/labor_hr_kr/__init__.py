# ---
# title: basisbook.domain.labor_hr_kr
# description: '한국 고용·노무 2026~2033 연금·통상임금(UC-23), 4조3교대·E-9·일용직(UC-24), 8단계 임계치·장애인부담금(UC-41), 불법파견 점검(UC-42) 순수 도메인 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 개인식별정보 없는 익명 집계 인원표만으로 2026~2033 국민연금 단계 인상, 통상임금, 8단계 근로자 임계치,
#   장애인고용부담금, 4조3교대·E-9·일용직 원천징수 및 위장도급 위험을 결정론적으로 산출한다.
# [동작] payroll 및 workforce_audit 모듈의 모델과 계산 함수를 공개한다.
# [확인] tests/unit/test_stage2_field_domains.py.
# [한계] 법정 근로계약·취업규칙·파견 적법성 확정은 공인노무사 및 변호사 검토 영역이다.

"""Pure stdlib Korean labor, payroll projection, threshold, and contractor compliance package."""

from basisbook.domain.labor_hr_kr.payroll import (
    AnnualPayrollProjectionRow,
    AnonymousWageGroupInput,
    PayrollProjectionReport,
    ShiftAndDailyWorkerInput,
    ShiftAndDailyWorkerReport,
    audit_shift_e9_and_daily_workers,
    project_korea_payroll_2026_to_2033,
)
from basisbook.domain.labor_hr_kr.workforce_audit import (
    ContractorComplianceInput,
    ContractorComplianceReport,
    HeadcountThresholdInput,
    HeadcountThresholdReport,
    audit_outsourcing_dispatch_risk,
    evaluate_headcount_thresholds_and_levy,
)

__all__ = [
    "AnnualPayrollProjectionRow",
    "AnonymousWageGroupInput",
    "ContractorComplianceInput",
    "ContractorComplianceReport",
    "HeadcountThresholdInput",
    "HeadcountThresholdReport",
    "PayrollProjectionReport",
    "ShiftAndDailyWorkerInput",
    "ShiftAndDailyWorkerReport",
    "audit_outsourcing_dispatch_risk",
    "audit_shift_e9_and_daily_workers",
    "evaluate_headcount_thresholds_and_levy",
    "project_korea_payroll_2026_to_2033",
]
