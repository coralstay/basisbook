# ---
# title: basisbook.domain.estimation.formatter
# description: '산출된 가견적과 시나리오 비교 결과 및 원본 출처 부록을 마크다운 보고서로 결정론적 렌더링하는 순수 포매터'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 웹·명령줄 인터페이스·내보내기 문서가 동일한 원가 표·3구간 합계·시나리오 차액·출처 좌표를
#   오차 없이 표시하도록 단일 순수 마크다운 렌더러를 제공한다.
# [동작] 입력: EstimateSummaryResult 및 선택적 EstimateComparisonDiff ->
#   처리: 원가 요약표, 항목별 상세표, 시나리오 비교표, 원본 문서 좌표 부록 조립 ->
#   출력: UTF-8 마크다운 문자열.
# [확인] tests/unit/test_estimation_engine.py의 TEST-008 마크다운 내보내기 일치 테스트.
# [한계] CSV·JSON 내보내기 및 웹 렌더링은 외곽 어댑터에서 본 모델 필드를 그대로 직렬화해 구현한다(PDF 제외).

"""Deterministic Markdown report formatter for preliminary cost estimates."""

from __future__ import annotations

from decimal import Decimal

from basisbook.domain.estimation.models import (
    CostCategory,
    EstimateComparisonDiff,
    EstimateSummaryResult,
)

_CATEGORY_LABELS: dict[CostCategory, str] = {
    CostCategory.MATERIAL: "재료비",
    CostCategory.LABOR: "노무비",
    CostCategory.EXPENSE: "경비",
}


def _format_money(amount: Decimal, currency_code: str) -> str:
    return f"{amount:,.0f} {currency_code}"


def _render_comparison_section(comparison: EstimateComparisonDiff, currency_code: str) -> list[str]:
    delta_percent_text = (
        f"{comparison.grand_total_delta_percent:+}%"
        if comparison.grand_total_delta_percent is not None
        else "N/A"
    )
    lines = [
        "## 3. 가격 결정 기준 비교 시뮬레이션",
        "",
        f"- **기준안**: {comparison.baseline_policy_name} (`{_format_money(comparison.baseline_grand_total, currency_code)}`)",
        f"- **비교안**: {comparison.alternative_policy_name} (`{_format_money(comparison.alternative_grand_total, currency_code)}`)",
        f"- **총액 차액**: `{comparison.grand_total_delta:+,.0f} {currency_code}` (`{delta_percent_text}`)",
        "",
        "| 항목 | 구분 | 기준 단가 | 비교 단가 | 기준 소계 | 비교 소계 | 차액 | 증감률 |",
        "| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for diff in comparison.line_diffs:
        pct_text = f"{diff.subtotal_delta_percent:+}%" if diff.subtotal_delta_percent is not None else "N/A"
        lines.append(
            f"| {diff.item_name} | {_CATEGORY_LABELS[diff.category]} "
            f"| {diff.baseline_unit_price:,.2f} | {diff.alternative_unit_price:,.2f} "
            f"| {diff.baseline_subtotal:,.0f} | {diff.alternative_subtotal:,.0f} "
            f"| {diff.subtotal_delta:+,.0f} | {pct_text} |"
        )
    lines.append("")
    return lines


def render_estimate_markdown(
    estimate: EstimateSummaryResult,
    comparison: EstimateComparisonDiff | None = None,
) -> str:
    """Render a deterministic Markdown preliminary cost estimate with source citations."""
    currency = estimate.currency_code
    approval_label = "승인 대기 필요 (WAITING_FOR_APPROVAL)" if estimate.requires_human_approval else "근거 검증 통과"
    lines = [
        f"# 가견적서: {estimate.estimate_title}",
        "",
        f"- **견적 식별자**: `{estimate.estimate_id}` · **적용 정책**: `{estimate.policy_name}` (`{estimate.price_selection_strategy.value}`)",
        f"- **검증 상태**: `{approval_label}` · **계산 해시 (SHA-256)**: `{estimate.calculation_hash_sha256[:16]}`",
        f"- **3구간 가견적**: 하한 `{_format_money(estimate.lower_bound_grand_total, currency)}` / **기준 `{_format_money(estimate.grand_total_amount, currency)}`** / 상한 `{_format_money(estimate.upper_bound_grand_total, currency)}`",
        "",
    ]
    if estimate.approval_reasons:
        lines.append(f"- **승인 필요 사유**: `{', '.join(estimate.approval_reasons)}`")
        lines.append("")

    lines.extend([
        "## 1. 원가 구성 요약",
        "",
        "| 원가 항목 | 금액 |",
        "| :--- | ---: |",
        f"| 직접 재료비 | {_format_money(estimate.material_subtotal, currency)} |",
        f"| 직접 노무비 | {_format_money(estimate.labor_subtotal, currency)} |",
        f"| 직접 경비 | {_format_money(estimate.expense_subtotal, currency)} |",
        f"| **직접원가 소계** | **{_format_money(estimate.direct_cost_subtotal, currency)}** |",
        f"| 간접 노무비 | {_format_money(estimate.indirect_labor_amount, currency)} |",
        f"| 일반 관리비 | {_format_money(estimate.overhead_amount, currency)} |",
        f"| 이윤 | {_format_money(estimate.profit_amount, currency)} |",
        f"| 예비비 | {_format_money(estimate.contingency_amount, currency)} |",
        f"| 공급가액 (부가가치세 별도) | {_format_money(estimate.supply_amount_before_tax, currency)} |",
        f"| 부가가치세 | {_format_money(estimate.value_added_tax_amount, currency)} |",
        f"| **최종 가견적 총액 (절사 반영)** | **{_format_money(estimate.grand_total_amount, currency)}** |",
        "",
        "## 2. 항목별 재료 · 노무 · 경비 상세 내역",
        "",
        "| 코드 | 구분 | 품목 / 작업 | 규격 | 적용 수량 | 단위 | 채택 단가 | 소계 | 근거 상태 |",
        "| :--- | :---: | :--- | :--- | ---: | :---: | ---: | ---: | :---: |",
    ])
    for line_item in estimate.line_results:
        status_text = "확정 근거" if line_item.is_grounded else "미검증(추정)"
        lines.append(
            f"| `{line_item.line_id}` | {_CATEGORY_LABELS[line_item.category]} | {line_item.item_name} "
            f"| {line_item.specification} | {line_item.effective_quantity:g} | {line_item.unit_name} "
            f"| {line_item.selected_unit_price:,.2f} | {line_item.line_subtotal:,.0f} | {status_text} |"
        )
    lines.append("")

    if comparison is not None:
        lines.extend(_render_comparison_section(comparison, currency))

    lines.extend([
        "## 4. 항목별 원본 출처 좌표 부록",
        "",
        "| 코드 | 채택 후보 | 문서 ID · 해시 | 위치 (페이지 / 시트 / 셀) | 인용 원문 |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ])
    for line_item in estimate.line_results:
        for candidate_id, source_loc in zip(
            line_item.selected_candidate_ids,
            line_item.selected_source_locations,
            strict=False,
        ):
            location_parts = []
            if source_loc.page_number is not None:
                location_parts.append(f"p.{source_loc.page_number}")
            if source_loc.sheet_name:
                location_parts.append(f"sheet:{source_loc.sheet_name}")
            if source_loc.row_label or source_loc.column_label:
                location_parts.append(f"{source_loc.row_label or ''}/{source_loc.column_label or ''}")
            location_text = " · ".join(location_parts) or "document_root"
            lines.append(
                f"| `{line_item.line_id}` | `{candidate_id}` | `{source_loc.document_id}` (`{source_loc.document_sha256_hex[:8]}`) "
                f"| {location_text} | {source_loc.exact_quote_text} |"
            )
    lines.append("")
    return "\n".join(lines)
