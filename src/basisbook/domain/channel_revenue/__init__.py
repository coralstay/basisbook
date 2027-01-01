# ---
# title: basisbook.domain.channel_revenue
# description: 'OTA 수수료·마케팅 채널 원가 및 순기여 객실수익(Net ADR · Net RevPAR) 비교 순수 도메인 패키지(UC-36)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 직판·글로벌 온라인 여행사(OTA)·기업체 채널 간 판매 수수료와 마케팅비를 차감한 순기여 수익을 비교한다.
# [동작] engine 모듈의 채널 비교 모델과 순기여 객실수익 산출 함수를 공개한다.
# [확인] tests/unit/test_stage1_ops_and_analytics.py.
# [한계] 실시간 동적 가격 책정(RMS) 연동은 외곽 채널 매니저 어댑터 영역이다.

"""Pure stdlib hotel distribution channel Net ADR and Net RevPAR comparison package (UC-36)."""

from basisbook.domain.channel_revenue.engine import (
    ChannelComparisonReport,
    ChannelInputMetrics,
    ChannelPerformanceResult,
    compare_distribution_channels,
)

__all__ = [
    "ChannelComparisonReport",
    "ChannelInputMetrics",
    "ChannelPerformanceResult",
    "compare_distribution_channels",
]
