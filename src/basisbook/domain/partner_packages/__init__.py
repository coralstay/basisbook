# ---
# title: basisbook.domain.partner_packages
# description: '거리·시즌·날씨 대체 조건별 주변 제휴 공급자 비교 및 수수료 정산 순수 도메인 패키지(UC-37)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 우천 시 해양 액티비티를 실내 스파·문화 바우처로 전환하거나 성수기 제휴 식당·셔틀 공급자를 비교할 때
#   거리·시즌·수수료율 차이를 반영한 마진과 대체 후보를 결정론적으로 산출한다.
# [동작] engine 모듈의 공급자 비교 모델과 비교 함수를 공개한다.
# [확인] tests/unit/test_stage1_ops_and_analytics.py.
# [한계] 실제 예약 재고 확정은 제휴사 예약 시스템에서 처리한다.

"""Pure stdlib distance/season/weather partner supplier comparison and settlement package (UC-37)."""

from basisbook.domain.partner_packages.engine import (
    PartnerSupplierComparisonReport,
    PartnerSupplierOption,
    PartnerSupplierQuoteResult,
    compare_partner_suppliers,
)

__all__ = [
    "PartnerSupplierComparisonReport",
    "PartnerSupplierOption",
    "PartnerSupplierQuoteResult",
    "compare_partner_suppliers",
]
