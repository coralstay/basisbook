# ---
# title: basisbook.domain.channel_revenue.engine
# description: '직판·OTA·기업체 채널별 수수료·결제비·마케팅비 차감 Net ADR · Net RevPAR 비교 엔진(UC-36)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 총 객실 단가(Gross ADR)만 비교하면 OTA 15~22% 수수료와 광고비 때문에 실질 수익성이 왜곡되므로,
#   채널별 순기여 단가(Net ADR)와 가용 객실 기준 순수익(Net RevPAR)을 결정론적으로 비교한다.
# [동작] 입력: 가용 객실박수, 시즌 구분, 채널별 판매박수·Gross ADR·수수료율·결제수수료율·고정마케팅비 ->
#   처리: 채널별 총매출·차감비용·Net ADR·Net RevPAR·순기여율 산출 -> 순기여 기준 정렬 -> SHA-256 봉인 ->
#   출력: ChannelComparisonReport.
# [확인] tests/unit/test_stage1_ops_and_analytics.py 및 POST /api/v1/hotel/channels/net-revpar.
# [한계] 취소율·노쇼 위약금 회수는 실적 확정 후 별도 정산한다.

"""Pure stdlib hotel channel Net ADR and Net RevPAR comparison engine (UC-36)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_ONE_WON = Decimal("1")
_TWO_DECIMALS = Decimal("0.01")
_HUNDRED = Decimal("100")


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _round_two(value: Decimal) -> Decimal:
    return value.quantize(_TWO_DECIMALS, rounding=ROUND_HALF_UP)


@dataclass(frozen=True, slots=True)
class ChannelInputMetrics:
    """Distribution channel sales volume and acquisition cost inputs."""

    channel_id: str
    channel_name: str
    room_nights_sold: int
    gross_adr_krw: Decimal
    commission_rate_percent: Decimal
    payment_gateway_fee_percent: Decimal = Decimal("2.5")
    marketing_spend_krw: Decimal = Decimal("0")


@dataclass(frozen=True, slots=True)
class ChannelPerformanceResult:
    """Net ADR, Net RevPAR, and acquisition cost ratio for one sales channel."""

    channel_id: str
    channel_name: str
    room_nights_sold: int
    gross_room_revenue_krw: Decimal
    commission_cost_krw: Decimal
    payment_fee_krw: Decimal
    marketing_spend_krw: Decimal
    net_room_revenue_krw: Decimal
    gross_adr_krw: Decimal
    net_adr_krw: Decimal
    net_revpar_contribution_krw: Decimal
    acquisition_cost_percent: Decimal


@dataclass(frozen=True, slots=True)
class ChannelComparisonReport:
    """Portfolio-wide distribution channel mix and Net RevPAR comparison report."""

    season_label: str
    available_room_nights: int
    total_gross_revenue_krw: Decimal
    total_net_revenue_krw: Decimal
    blended_gross_revpar_krw: Decimal
    blended_net_revpar_krw: Decimal
    highest_net_adr_channel_id: str
    channel_results: tuple[ChannelPerformanceResult, ...]
    deterministic_hash_sha256: str


def _evaluate_channel(channel: ChannelInputMetrics, available_room_nights: int) -> ChannelPerformanceResult:
    if channel.room_nights_sold < 0:
        raise ValueError(f"Negative room nights in channel {channel.channel_id}")
    nights_decimal = Decimal(channel.room_nights_sold)
    gross_revenue = _round_won(nights_decimal * channel.gross_adr_krw)
    commission_cost = _round_won(gross_revenue * channel.commission_rate_percent / _HUNDRED)
    payment_fee = _round_won(gross_revenue * channel.payment_gateway_fee_percent / _HUNDRED)
    total_acquisition_cost = commission_cost + payment_fee + channel.marketing_spend_krw
    net_revenue = gross_revenue - total_acquisition_cost
    net_adr = _round_won(net_revenue / nights_decimal) if channel.room_nights_sold > 0 else Decimal("0")
    net_revpar = _round_won(net_revenue / Decimal(available_room_nights))
    acquisition_percent = (
        _round_two((total_acquisition_cost / gross_revenue) * _HUNDRED) if gross_revenue > Decimal("0") else Decimal("0.00")
    )
    return ChannelPerformanceResult(
        channel_id=channel.channel_id,
        channel_name=channel.channel_name,
        room_nights_sold=channel.room_nights_sold,
        gross_room_revenue_krw=gross_revenue,
        commission_cost_krw=commission_cost,
        payment_fee_krw=payment_fee,
        marketing_spend_krw=channel.marketing_spend_krw,
        net_room_revenue_krw=net_revenue,
        gross_adr_krw=channel.gross_adr_krw,
        net_adr_krw=net_adr,
        net_revpar_contribution_krw=net_revpar,
        acquisition_cost_percent=acquisition_percent,
    )


def compare_distribution_channels(
    season_label: str,
    available_room_nights: int,
    channels: Sequence[ChannelInputMetrics],
) -> ChannelComparisonReport:
    """Rank hotel sales channels by Net ADR and compute blended Net RevPAR."""
    if available_room_nights <= 0:
        raise ValueError("available_room_nights must be positive")
    if not channels:
        raise ValueError("At least one sales channel is required")

    evaluated = tuple(
        sorted(
            (_evaluate_channel(channel, available_room_nights) for channel in channels),
            key=lambda item: item.net_adr_krw,
            reverse=True,
        )
    )
    total_gross = sum((item.gross_room_revenue_krw for item in evaluated), Decimal("0"))
    total_net = sum((item.net_room_revenue_krw for item in evaluated), Decimal("0"))
    blended_gross_revpar = _round_won(total_gross / Decimal(available_room_nights))
    blended_net_revpar = _round_won(total_net / Decimal(available_room_nights))
    highest_channel_id = evaluated[0].channel_id

    digest_source = json.dumps(
        {
            "season_label": season_label,
            "available_room_nights": available_room_nights,
            "total_net_revenue_krw": str(total_net),
            "highest_net_adr_channel_id": highest_channel_id,
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return ChannelComparisonReport(
        season_label=season_label,
        available_room_nights=available_room_nights,
        total_gross_revenue_krw=total_gross,
        total_net_revenue_krw=total_net,
        blended_gross_revpar_krw=blended_gross_revpar,
        blended_net_revpar_krw=blended_net_revpar,
        highest_net_adr_channel_id=highest_channel_id,
        channel_results=evaluated,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
