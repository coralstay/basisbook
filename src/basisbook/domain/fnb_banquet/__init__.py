# ---
# title: basisbook.domain.fnb_banquet
# description: 'USALI Schedule 2 식자재·음료 원가율·연회 행사 가견적 및 면세농산물 의제매입(6/106) 순수 도메인 패키지(UC-35)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 조식·레스토랑·연회 행사의 식자재·음료 원가율, 단기 연회 인건비, 면세농산물 의제매입세액공제 효과를 결정론적으로 산출한다.
# [동작] engine 모듈의 불변 모델과 가견적 함수를 공개한다.
# [확인] tests/unit/test_stage1_ops_and_analytics.py.
# [한계] 최종 부가가치세 의제매입세액공제 한도 신고는 세무사 검토 영역이다.

"""Pure stdlib F&B cost ratio, banquet event estimation, and deemed VAT input credit package (UC-35)."""

from basisbook.domain.fnb_banquet.engine import (
    FnbBanquetEstimateRequest,
    FnbBanquetEstimateResult,
    evaluate_fnb_and_banquet_estimate,
)

__all__ = [
    "FnbBanquetEstimateRequest",
    "FnbBanquetEstimateResult",
    "evaluate_fnb_and_banquet_estimate",
]
