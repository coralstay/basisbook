# ---
# title: basisbook.domain.treasury_insurance
# description: '보험 6종 비교(UC-47), 대출·리스(K-IFRS 1116)·PG/환전 총금융비용(UC-48), 관광진흥개발기금 우대융자(UC-49) 순수 도메인 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 호텔·상업 자산 운영 시 특수건물 화재보험 의무 누락, 장비 리스(K-IFRS 1116)와 구매 간 총비용 왜곡,
#   관광진흥개발기금 우대융자(-1.25%p) 절감 효과를 결정론적 Decimal 엔진으로 비교한다.
# [동작] 입력: 보험 견적 목록, 리스·대출·결제 수수료 입력, 기금 융자 조건 ->
#   처리: 순수 표준 라이브러리 금융수리·보장 공백 판정 -> 출력: SHA-256 해시 포함 비교 보고서.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 POST /api/v1/treasury/*.
# [한계] 보험 모집·가입 권유나 금융상품 투자 자문이 아니며, 계약 체결은 등록 보험전문인·금융전문인 검토를 전제한다.

"""Pure stdlib treasury, insurance comparison, lease/PG, and tourism fund financing domain package."""

from basisbook.domain.treasury_insurance.engine import (
    FinancingLeaseAndPgInput,
    FinancingLeaseAndPgReport,
    InsuranceComparisonReport,
    InsuranceCoverageSummary,
    InsuranceCoverageType,
    InsuranceProgramQuote,
    TourismFundCompareInput,
    TourismFundCompareReport,
    TourismLoanPurpose,
    compare_financing_lease_and_pg,
    compare_insurance_programs,
    compare_tourism_fund_vs_market_loan,
)

__all__ = [
    "FinancingLeaseAndPgInput",
    "FinancingLeaseAndPgReport",
    "InsuranceComparisonReport",
    "InsuranceCoverageSummary",
    "InsuranceCoverageType",
    "InsuranceProgramQuote",
    "TourismFundCompareInput",
    "TourismFundCompareReport",
    "TourismLoanPurpose",
    "compare_financing_lease_and_pg",
    "compare_insurance_programs",
    "compare_tourism_fund_vs_market_loan",
]
