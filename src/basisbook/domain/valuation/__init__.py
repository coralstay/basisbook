# ---
# title: basisbook.domain.valuation
# description: '다중 가치평가 9종·러시모어 가치분리(UC-22) 및 평가 목적 3모드·리파이낸싱 3중 제약·목표 IRR 입찰가 역산(UC-50) 순수 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 단일 자본환원율 계산만으로는 호텔 영업·브랜드·FF&E 가치 분리, 리파이낸싱 LTV·DSCR·Debt Yield 3중 제약,
#   평가 목적(시장가치/K-IFRS 1113/K-IFRS 1036) 간 규칙 차이와 목표 세후 IRR 입찰가 역산을 검증할 수 없다.
# [동작] 입력: 안정화 NOI·할인율·자본환원율·비교 단가·차입 조건 ->
#   처리: Tier 1 5종 + Tier 2 4종 산출, 3모드 규칙 강제, 1차원 이분탐색 입찰가 역산 -> 출력: SHA-256 참고 가치 보고서.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 POST /api/v1/valuation/*.
# [한계] 법정 감정평가 확정 문서가 아닌 참고 시뮬레이션이며, 최종 평가는 감정평가사·공인회계사 검토를 전제한다.

"""Pure stdlib multi-method hospitality valuation (UC-22) and refinancing/IRR bid solver (UC-50)."""

from basisbook.domain.valuation.engine import (
    CapRateSensitivityRow,
    MultiMethodValuationInput,
    MultiMethodValuationReport,
    RefinancingAndBidInput,
    RefinancingAndBidReport,
    ValuationPurposeMode,
    evaluate_refinancing_and_target_irr_bid,
    simulate_multi_method_valuation,
)

__all__ = [
    "CapRateSensitivityRow",
    "MultiMethodValuationInput",
    "MultiMethodValuationReport",
    "RefinancingAndBidInput",
    "RefinancingAndBidReport",
    "ValuationPurposeMode",
    "evaluate_refinancing_and_target_irr_bid",
    "simulate_multi_method_valuation",
]
