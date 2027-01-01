# ---
# title: basisbook.domain.variance_analytics
# description: '가견적 대 실제 발주·집행 실적 차이 분석(Price/Quantity Variance) 순수 도메인 패키지(UC-31)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 초기 가견적과 실제 발주·세금계산서 실적의 차이를 가격 요인과 수량 요인으로 결정론적으로 분해한다.
# [동작] engine 모듈의 불변 모델과 차이 분해 함수를 공개한다.
# [확인] tests/unit/test_stage1_ops_and_analytics.py.
# [한계] 회계 결산 분개는 외부 전사적 자원관리(ERP) 및 공인회계사 검토 영역이다.

"""Pure stdlib budget-vs-actual price and quantity variance decomposition domain package (UC-31)."""

from basisbook.domain.variance_analytics.engine import (
    VarianceAnalysisReport,
    VarianceLineInput,
    VarianceLineResult,
    analyze_budget_vs_actual_variance,
)

__all__ = [
    "VarianceAnalysisReport",
    "VarianceLineInput",
    "VarianceLineResult",
    "analyze_budget_vs_actual_variance",
]
