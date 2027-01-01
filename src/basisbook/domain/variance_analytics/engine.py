# ---
# title: basisbook.domain.variance_analytics.engine
# description: '가견적 대 실적 가격 차이(Price Variance)·수량 차이(Quantity Variance) 정확 분해 및 다음 분기 기준 단가 보정 엔진(UC-31)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 가견적과 실제 발주·집행 금액의 차이를 단가 상승 때문인지 발주 물량 증가 때문인지 정확히 분해해
#   다음 분기 기준 단가 보정 근거를 제공한다.
# [동작] 입력: VarianceLineInput 목록 ->
#   처리: Decimal로 가격 차이 = 실제수량*(실제단가-예산단가), 수량 차이 = (실제수량-예산수량)*예산단가 산출,
#   가격차이+수량차이=총차이 보존 검증, 허용 오차 초과 판정, SHA-256 봉인 ->
#   출력: VarianceAnalysisReport.
# [확인] tests/unit/test_stage1_ops_and_analytics.py 및 POST /api/v1/estimates/variance.
# [한계] 외화 환율 변동 차이는 원화 정규화 후 단가 차이에 합산되며, 별도 환차손익 회계 처리는 외곽 재무 모듈 영역이다.

"""Pure stdlib budget-vs-actual variance decomposition engine (UC-31)."""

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
class VarianceLineInput:
    """Single item comparing preliminary estimate against actual executed invoice."""

    line_id: str
    item_name: str
    unit_name: str
    estimated_quantity: Decimal
    estimated_unit_price_krw: Decimal
    actual_quantity: Decimal
    actual_unit_price_krw: Decimal
    tolerance_percent: Decimal = Decimal("5.0")


@dataclass(frozen=True, slots=True)
class VarianceLineResult:
    """Decomposed price and quantity variance result for one procurement item."""

    line_id: str
    item_name: str
    unit_name: str
    estimated_total_krw: Decimal
    actual_total_krw: Decimal
    total_variance_krw: Decimal
    price_variance_krw: Decimal
    quantity_variance_krw: Decimal
    variance_percent: Decimal
    is_over_tolerance: bool
    dominant_driver: str
    recommended_next_baseline_unit_price_krw: Decimal


@dataclass(frozen=True, slots=True)
class VarianceAnalysisReport:
    """Aggregated budget-vs-actual variance report with algebraic conservation and SHA-256 hash."""

    analysis_id: str
    total_estimated_krw: Decimal
    total_actual_krw: Decimal
    total_variance_krw: Decimal
    total_price_variance_krw: Decimal
    total_quantity_variance_krw: Decimal
    overall_variance_percent: Decimal
    over_tolerance_line_ids: tuple[str, ...]
    lines: tuple[VarianceLineResult, ...]
    deterministic_hash_sha256: str


def _evaluate_variance_line(item: VarianceLineInput) -> VarianceLineResult:
    if item.estimated_quantity < Decimal("0") or item.actual_quantity < Decimal("0"):
        raise ValueError(f"Negative quantity in variance line {item.line_id}")
    if item.estimated_unit_price_krw < Decimal("0") or item.actual_unit_price_krw < Decimal("0"):
        raise ValueError(f"Negative unit price in variance line {item.line_id}")

    estimated_total = _round_won(item.estimated_quantity * item.estimated_unit_price_krw)
    actual_total = _round_won(item.actual_quantity * item.actual_unit_price_krw)
    total_variance = actual_total - estimated_total

    raw_price_variance = _round_won(item.actual_quantity * (item.actual_unit_price_krw - item.estimated_unit_price_krw))
    # Preserve exact integer identity: price_variance + quantity_variance == total_variance
    quantity_variance = total_variance - raw_price_variance

    if estimated_total > Decimal("0"):
        variance_percent = _round_two((total_variance / estimated_total) * _HUNDRED)
    else:
        variance_percent = Decimal("0.00") if total_variance == Decimal("0") else Decimal("100.00")

    is_over_tolerance = abs(variance_percent) > item.tolerance_percent
    if abs(raw_price_variance) > abs(quantity_variance):
        dominant_driver = "UNIT_PRICE_DRIVER"
    elif abs(quantity_variance) > abs(raw_price_variance):
        dominant_driver = "QUANTITY_DRIVER"
    else:
        dominant_driver = "BALANCED_OR_ZERO"

    recommended_baseline = _round_won(
        (item.estimated_unit_price_krw * Decimal("0.30")) + (item.actual_unit_price_krw * Decimal("0.70"))
    )

    return VarianceLineResult(
        line_id=item.line_id,
        item_name=item.item_name,
        unit_name=item.unit_name,
        estimated_total_krw=estimated_total,
        actual_total_krw=actual_total,
        total_variance_krw=total_variance,
        price_variance_krw=raw_price_variance,
        quantity_variance_krw=quantity_variance,
        variance_percent=variance_percent,
        is_over_tolerance=is_over_tolerance,
        dominant_driver=dominant_driver,
        recommended_next_baseline_unit_price_krw=recommended_baseline,
    )


def analyze_budget_vs_actual_variance(
    analysis_id: str,
    line_inputs: Sequence[VarianceLineInput],
) -> VarianceAnalysisReport:
    """Decompose budget-vs-actual spend into exact price and quantity variance components."""
    if not line_inputs:
        raise ValueError("At least one variance line input is required")

    results = tuple(_evaluate_variance_line(item) for item in line_inputs)
    total_estimated = sum((line.estimated_total_krw for line in results), Decimal("0"))
    total_actual = sum((line.actual_total_krw for line in results), Decimal("0"))
    total_variance = total_actual - total_estimated
    total_price_variance = sum((line.price_variance_krw for line in results), Decimal("0"))
    total_quantity_variance = sum((line.quantity_variance_krw for line in results), Decimal("0"))
    overall_percent = (
        _round_two((total_variance / total_estimated) * _HUNDRED)
        if total_estimated > Decimal("0")
        else Decimal("0.00")
    )
    over_tolerance_ids = tuple(line.line_id for line in results if line.is_over_tolerance)

    digest_source = json.dumps(
        {
            "analysis_id": analysis_id,
            "total_estimated_krw": str(total_estimated),
            "total_actual_krw": str(total_actual),
            "total_price_variance_krw": str(total_price_variance),
            "total_quantity_variance_krw": str(total_quantity_variance),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return VarianceAnalysisReport(
        analysis_id=analysis_id,
        total_estimated_krw=total_estimated,
        total_actual_krw=total_actual,
        total_variance_krw=total_variance,
        total_price_variance_krw=total_price_variance,
        total_quantity_variance_krw=total_quantity_variance,
        overall_variance_percent=overall_percent,
        over_tolerance_line_ids=over_tolerance_ids,
        lines=results,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
