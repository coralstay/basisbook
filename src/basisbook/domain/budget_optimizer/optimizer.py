# ---
# title: basisbook.domain.budget_optimizer.optimizer
# description: '객관 증빙 기반 P0 최소 필수분 선배정 및 잔여 예산 다중 선택 배낭 동적 계획법(MCKP) 순수 최적화 엔진'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 주관적 P0 남발을 증빙 강제 규칙으로 차단하고, 잔여 예산에서 대체 거래처·여유 수량·리모델링 등급
#   옵션 중 총 가치 점수가 정확히 최대가 되는 조합을 결정론적 동적 계획법으로 산출한다.
# [동작] 입력: total_budget_krw, request_items, value_weights, budget_bucket_krw ->
#   처리: 가중치 검증 -> P0 증빙 검증 및 최소 수량 분리 -> P0 적자 판정 -> 다중 선택 배낭 DP -> 보류 사유 및 해시 생성 ->
#   출력: BudgetOptimizationPlan 및 마크다운 요약 보고서(render_budget_plan_markdown).
# [확인] tests/unit/test_hotel_budget_and_remodeling.py (TEST-101~TEST-104, TEST-108 전수 대조 및 성능 테스트).
# [한계] 동적 계획법은 budget_bucket_krw 단위 정수 버킷으로 실행하므로 10,000원 미만 단수는 올림해 예산 초과를 0원으로 보수 차단한다.

"""Pure evidence-based P0 partitioning and Multiple-Choice Knapsack DP budget optimizer."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

from basisbook.domain.budget_optimizer.models import (
    BudgetDomainScope,
    BudgetOptimizationPlan,
    BudgetRequestItem,
    DeferredBudgetRequest,
    ItemValueScores,
    PriorityTier,
    ProcurementOption,
    SelectedBudgetAllocation,
    ValueScoreWeights,
)

_ZERO = Decimal("0")
_ONE = Decimal("1")
_HUNDRED = Decimal("100")
_SCORE_QUANT = Decimal("0.01")
MAX_KNAPSACK_BUCKETS = 50_000


def validate_value_weights(value_weights: ValueScoreWeights) -> None:
    """Ensure all four weights are non-negative and sum to 1.00."""
    weight_values = (
        value_weights.financial_impact_weight,
        value_weights.guest_experience_weight,
        value_weights.seasonal_urgency_weight,
        value_weights.supply_risk_weight,
    )
    if any(weight < _ZERO or weight > _ONE for weight in weight_values):
        raise ValueError("All value weights must lie within [0, 1]")
    weight_sum = sum(weight_values, _ZERO)
    if abs(weight_sum - _ONE) > Decimal("0.0001"):
        raise ValueError(f"Value weights must sum to 1.00, got {weight_sum}")


def compute_option_value_score(
    item_scores: ItemValueScores,
    value_weights: ValueScoreWeights,
    uncertainty_penalty_points: Decimal,
    value_multiplier: Decimal,
) -> Decimal:
    """Compute weighted four-axis score minus uncertainty penalty, scaled by option multiplier."""
    for axis_value in (
        item_scores.financial_impact_score,
        item_scores.guest_experience_score,
        item_scores.seasonal_urgency_score,
        item_scores.supply_risk_score,
    ):
        if axis_value < _ZERO or axis_value > _HUNDRED:
            raise ValueError(f"Item value score out of bounds [0, 100]: {axis_value}")
    base_weighted = (
        item_scores.financial_impact_score * value_weights.financial_impact_weight
        + item_scores.guest_experience_score * value_weights.guest_experience_weight
        + item_scores.seasonal_urgency_score * value_weights.seasonal_urgency_weight
        + item_scores.supply_risk_score * value_weights.supply_risk_weight
    )
    net_score = max(_ZERO, (base_weighted - uncertainty_penalty_points) * value_multiplier)
    return net_score.quantize(_SCORE_QUANT, rounding=ROUND_HALF_UP)


def _partition_requests(
    request_items: Sequence[BudgetRequestItem],
    value_weights: ValueScoreWeights,
) -> tuple[
    list[SelectedBudgetAllocation],
    list[tuple[BudgetRequestItem, tuple[tuple[ProcurementOption, Decimal], ...]]],
    list[str],
]:
    mandatory_allocations: list[SelectedBudgetAllocation] = []
    discretionary_groups: list[tuple[BudgetRequestItem, tuple[tuple[ProcurementOption, Decimal], ...]]] = []
    warnings: list[str] = []

    for request_item in request_items:
        has_valid_evidence = bool(request_item.mandatory_evidence_summary.strip())
        candidate_discretionary: list[ProcurementOption] = list(request_item.discretionary_options)

        if request_item.mandatory_justification is not None and request_item.minimum_mandatory_option is not None:
            if has_valid_evidence:
                mandatory_option = request_item.minimum_mandatory_option
                mandatory_score = compute_option_value_score(
                    request_item.value_scores,
                    value_weights,
                    request_item.uncertainty_penalty_points,
                    mandatory_option.value_multiplier,
                )
                mandatory_allocations.append(
                    SelectedBudgetAllocation(
                        request_id=request_item.request_id,
                        title=request_item.title,
                        department=request_item.department,
                        domain_scope=request_item.domain_scope,
                        assigned_tier=PriorityTier.P0_MANDATORY,
                        selected_option=mandatory_option,
                        computed_value_score=mandatory_score,
                        allocation_notes=f"P0({request_item.mandatory_justification.value}): {request_item.mandatory_evidence_summary}",
                    )
                )
            else:
                warnings.append(f"unverified_p0_demoted:{request_item.request_id}")
                candidate_discretionary.insert(0, request_item.minimum_mandatory_option)
        elif request_item.mandatory_justification is not None and not has_valid_evidence:
            warnings.append(f"unverified_p0_demoted:{request_item.request_id}")

        if candidate_discretionary:
            scored_options = tuple(
                (
                    option,
                    compute_option_value_score(
                        request_item.value_scores,
                        value_weights,
                        request_item.uncertainty_penalty_points,
                        option.value_multiplier,
                    ),
                )
                for option in candidate_discretionary
            )
            discretionary_groups.append((request_item, scored_options))

    return mandatory_allocations, discretionary_groups, warnings


def _to_cost_buckets(cost_krw: Decimal, bucket_krw: Decimal) -> int:
    if cost_krw <= _ZERO:
        return 0
    return int((cost_krw / bucket_krw).to_integral_value(rounding=ROUND_CEILING))


def _relax_knapsack_option(
    *,
    group_index: int,
    option_index: int,
    option: ProcurementOption,
    score_decimal: Decimal,
    remaining_budget_krw: Decimal,
    capacity_buckets: int,
    bucket_krw: Decimal,
    dp_scores: list[int],
    dp_costs: list[Decimal],
    dp_choices: list[tuple[tuple[int, int], ...]],
    next_scores: list[int],
    next_costs: list[Decimal],
    next_choices: list[tuple[tuple[int, int], ...]],
) -> None:
    option_buckets = _to_cost_buckets(option.total_cost_krw, bucket_krw)
    if option_buckets > capacity_buckets:
        return
    option_score_int = int((score_decimal * _HUNDRED).to_integral_value(rounding=ROUND_HALF_UP))
    for current_bucket in range(capacity_buckets - option_buckets + 1):
        if dp_scores[current_bucket] < 0:
            continue
        candidate_cost = dp_costs[current_bucket] + option.total_cost_krw
        if candidate_cost > remaining_budget_krw:
            continue
        target_bucket = current_bucket + option_buckets
        candidate_score = dp_scores[current_bucket] + option_score_int
        is_better = candidate_score > next_scores[target_bucket] or (
            candidate_score == next_scores[target_bucket] and candidate_cost < next_costs[target_bucket]
        )
        if is_better:
            next_scores[target_bucket] = candidate_score
            next_costs[target_bucket] = candidate_cost
            next_choices[target_bucket] = (*dp_choices[current_bucket], (group_index, option_index))


def _solve_multiple_choice_knapsack(
    remaining_budget_krw: Decimal,
    discretionary_groups: Sequence[tuple[BudgetRequestItem, tuple[tuple[ProcurementOption, Decimal], ...]]],
    bucket_krw: Decimal,
) -> dict[str, tuple[ProcurementOption, Decimal]]:
    """Exact Multiple-Choice Knapsack DP maximizing total value score within budget."""
    capacity_buckets = int((remaining_budget_krw / bucket_krw).to_integral_value(rounding=ROUND_CEILING))
    if remaining_budget_krw < bucket_krw * Decimal(capacity_buckets):
        capacity_buckets = max(0, capacity_buckets - 1)
    if capacity_buckets > MAX_KNAPSACK_BUCKETS:
        raise ValueError(
            f"Knapsack bucket count {capacity_buckets} exceeds safety limit {MAX_KNAPSACK_BUCKETS}; "
            "increase budget_bucket_krw"
        )

    dp_scores: list[int] = [-1] * (capacity_buckets + 1)
    dp_costs: list[Decimal] = [Decimal("0")] * (capacity_buckets + 1)
    dp_choices: list[tuple[tuple[int, int], ...]] = [() for _ in range(capacity_buckets + 1)]
    dp_scores[0] = 0

    for group_index, (_item, scored_options) in enumerate(discretionary_groups):
        next_scores = list(dp_scores)
        next_costs = list(dp_costs)
        next_choices = list(dp_choices)
        for option_index, (option, score_decimal) in enumerate(scored_options):
            _relax_knapsack_option(
                group_index=group_index,
                option_index=option_index,
                option=option,
                score_decimal=score_decimal,
                remaining_budget_krw=remaining_budget_krw,
                capacity_buckets=capacity_buckets,
                bucket_krw=bucket_krw,
                dp_scores=dp_scores,
                dp_costs=dp_costs,
                dp_choices=dp_choices,
                next_scores=next_scores,
                next_costs=next_costs,
                next_choices=next_choices,
            )
        dp_scores = next_scores
        dp_costs = next_costs
        dp_choices = next_choices

    best_bucket = max(
        range(capacity_buckets + 1),
        key=lambda bucket_index: (dp_scores[bucket_index], -dp_costs[bucket_index]),
    )
    return {
        discretionary_groups[group_index][0].request_id: discretionary_groups[group_index][1][option_index]
        for group_index, option_index in dp_choices[best_bucket]
    }


def _build_plan_hash(
    plan_id: str,
    total_budget_krw: Decimal,
    selected_mandatory: Sequence[SelectedBudgetAllocation],
    selected_discretionary: Sequence[SelectedBudgetAllocation],
) -> str:
    payload = {
        "plan_id": plan_id,
        "total_budget_krw": str(total_budget_krw),
        "mandatory": [(item.request_id, item.selected_option.option_id, str(item.selected_option.total_cost_krw)) for item in selected_mandatory],
        "discretionary": [(item.request_id, item.selected_option.option_id, str(item.selected_option.total_cost_krw)) for item in selected_discretionary],
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _collect_plan_approval_reasons(
    mandatory_deficit_krw: Decimal,
    warnings: Sequence[str],
    allocations: Sequence[SelectedBudgetAllocation],
) -> tuple[str, ...]:
    reasons: list[str] = []
    if mandatory_deficit_krw > _ZERO:
        reasons.append(f"mandatory_budget_deficit:{mandatory_deficit_krw}")
    for warning_code in warnings:
        if warning_code.startswith("unverified_p0_demoted:"):
            reasons.append(warning_code)
    for allocation in allocations:
        if not allocation.selected_option.is_grounded:
            reasons.append(f"ungrounded_option:{allocation.request_id}:{allocation.selected_option.option_id}")
    return tuple(reasons)


def optimize_budget_allocation(
    plan_id: str,
    plan_title: str,
    total_budget_krw: Decimal,
    request_items: Sequence[BudgetRequestItem],
    value_weights: ValueScoreWeights | None = None,
    budget_bucket_krw: Decimal = Decimal("10000"),
) -> BudgetOptimizationPlan:
    """Allocate verified P0 minimums first, then solve Multiple-Choice Knapsack on remaining budget."""
    if total_budget_krw < _ZERO:
        raise ValueError("total_budget_krw must be non-negative")
    if budget_bucket_krw <= _ZERO:
        raise ValueError("budget_bucket_krw must be positive")
    active_weights = value_weights or ValueScoreWeights()
    validate_value_weights(active_weights)

    mandatory_allocations, discretionary_groups, warnings = _partition_requests(request_items, active_weights)
    mandatory_total_krw = sum((item.selected_option.total_cost_krw for item in mandatory_allocations), _ZERO)

    if mandatory_total_krw > total_budget_krw:
        deficit_krw = mandatory_total_krw - total_budget_krw
        deferred_all = tuple(
            DeferredBudgetRequest(
                request_id=request_item.request_id,
                title=request_item.title,
                department=request_item.department,
                lowest_option_cost_krw=min(opt.total_cost_krw for opt, _score in scored_options),
                computed_value_score=max(score for _opt, score in scored_options),
                deferral_reason="mandatory_budget_deficit_blocked",
                additional_budget_needed_krw=deficit_krw + min(opt.total_cost_krw for opt, _score in scored_options),
            )
            for request_item, scored_options in discretionary_groups
        )
        approval_reasons = _collect_plan_approval_reasons(deficit_krw, warnings, mandatory_allocations)
        plan_hash = _build_plan_hash(plan_id, total_budget_krw, mandatory_allocations, ())
        return BudgetOptimizationPlan(
            plan_id=plan_id,
            plan_title=plan_title,
            total_budget_krw=total_budget_krw,
            mandatory_allocated_krw=mandatory_total_krw,
            discretionary_allocated_krw=_ZERO,
            remaining_budget_krw=_ZERO,
            is_mandatory_budget_deficit=True,
            mandatory_deficit_krw=deficit_krw,
            total_discretionary_value_score=_ZERO,
            selected_mandatory=tuple(mandatory_allocations),
            selected_discretionary=(),
            deferred_requests=deferred_all,
            warnings=tuple(warnings),
            requires_human_approval=True,
            approval_reasons=approval_reasons,
            plan_hash_sha256=plan_hash,
        )

    remaining_for_discretionary = total_budget_krw - mandatory_total_krw
    chosen_discretionary_map = _solve_multiple_choice_knapsack(
        remaining_for_discretionary,
        discretionary_groups,
        budget_bucket_krw,
    )

    selected_discretionary: list[SelectedBudgetAllocation] = []
    for request_item, _scored_options in discretionary_groups:
        chosen_pair = chosen_discretionary_map.get(request_item.request_id)
        if chosen_pair is None:
            continue
        chosen_option, chosen_score = chosen_pair
        selected_discretionary.append(
            SelectedBudgetAllocation(
                request_id=request_item.request_id,
                title=request_item.title,
                department=request_item.department,
                domain_scope=request_item.domain_scope,
                assigned_tier=PriorityTier.P1_VALUE_ADD if chosen_score >= Decimal("50") else PriorityTier.P2_DEFERRABLE,
                selected_option=chosen_option,
                computed_value_score=chosen_score,
                allocation_notes=chosen_option.option_notes,
            )
        )

    discretionary_total_krw = sum((item.selected_option.total_cost_krw for item in selected_discretionary), _ZERO)
    final_remaining_krw = total_budget_krw - mandatory_total_krw - discretionary_total_krw
    total_value_score = sum((item.computed_value_score for item in selected_discretionary), _ZERO)

    deferred_list: list[DeferredBudgetRequest] = []
    for request_item, scored_options in discretionary_groups:
        if request_item.request_id in chosen_discretionary_map:
            continue
        cheapest_cost = min(option.total_cost_krw for option, _score in scored_options)
        best_score = max(score for _option, score in scored_options)
        shortfall = max(_ZERO, cheapest_cost - final_remaining_krw)
        reason = (
            f"exceeds_remaining_budget_by_{shortfall}_krw"
            if cheapest_cost > final_remaining_krw
            else "outperformed_by_higher_value_combination"
        )
        deferred_list.append(
            DeferredBudgetRequest(
                request_id=request_item.request_id,
                title=request_item.title,
                department=request_item.department,
                lowest_option_cost_krw=cheapest_cost,
                computed_value_score=best_score,
                deferral_reason=reason,
                additional_budget_needed_krw=shortfall,
            )
        )

    all_selected = [*mandatory_allocations, *selected_discretionary]
    approval_reasons = _collect_plan_approval_reasons(_ZERO, warnings, all_selected)
    plan_hash = _build_plan_hash(plan_id, total_budget_krw, mandatory_allocations, selected_discretionary)
    return BudgetOptimizationPlan(
        plan_id=plan_id,
        plan_title=plan_title,
        total_budget_krw=total_budget_krw,
        mandatory_allocated_krw=mandatory_total_krw,
        discretionary_allocated_krw=discretionary_total_krw,
        remaining_budget_krw=final_remaining_krw,
        is_mandatory_budget_deficit=False,
        mandatory_deficit_krw=_ZERO,
        total_discretionary_value_score=total_value_score,
        selected_mandatory=tuple(mandatory_allocations),
        selected_discretionary=tuple(selected_discretionary),
        deferred_requests=tuple(deferred_list),
        warnings=tuple(warnings),
        requires_human_approval=bool(approval_reasons),
        approval_reasons=approval_reasons,
        plan_hash_sha256=plan_hash,
    )


def render_budget_plan_markdown(plan: BudgetOptimizationPlan) -> str:
    """Render deterministic executive Markdown report for budget allocation approval."""
    scope_labels = {
        BudgetDomainScope.HOTEL_OPERATIONS: "호텔 운영",
        BudgetDomainScope.HOTEL_REMODELING: "호텔 리모델링",
        BudgetDomainScope.GUEST_PARTNER_PACKAGE: "제휴 패키지",
    }
    lines = [
        f"# 예산 최적화 구매·리모델링 배분안: {plan.plan_title}",
        "",
        f"- **계획 ID**: `{plan.plan_id}` · **해시 (SHA-256)**: `{plan.plan_hash_sha256[:16]}`",
        f"- **가용 예산**: `{plan.total_budget_krw:,.0f} KRW` | **P0 필수 배정**: `{plan.mandatory_allocated_krw:,.0f} KRW` | **P1/P2 최적 배정**: `{plan.discretionary_allocated_krw:,.0f} KRW` | **잔여 예산**: `{plan.remaining_budget_krw:,.0f} KRW`",
        f"- **선택 조합 총 가치 점수**: `{plan.total_discretionary_value_score:,.2f}` · **사람 승인 필요**: `{plan.requires_human_approval}`",
        "",
    ]
    if plan.approval_reasons:
        lines.append(f"- **승인·경고 사유**: `{', '.join(plan.approval_reasons)}`")
        lines.append("")

    lines.extend([
        "## 1. P0 필수 선배정 (객관 증빙 검증 완료)",
        "",
        "| ID | 영역 | 부서 | 항목 | 선택 옵션 | 금액 (KRW) | 필수 근거 |",
        "| :--- | :---: | :---: | :--- | :--- | ---: | :--- |",
    ])
    for item in plan.selected_mandatory:
        lines.append(
            f"| `{item.request_id}` | {scope_labels[item.domain_scope]} | {item.department} | {item.title} "
            f"| {item.selected_option.option_label} | {item.selected_option.total_cost_krw:,.0f} | {item.allocation_notes} |"
        )
    lines.extend([
        "",
        "## 2. 잔여 예산 P1/P2 최적 조합 (다중 선택 배낭 최적화)",
        "",
        "| ID | 등급 | 영역 | 항목 | 채택 옵션 | 금액 (KRW) | 가치 점수 |",
        "| :--- | :---: | :---: | :--- | :--- | ---: | ---: |",
    ])
    for item in plan.selected_discretionary:
        lines.append(
            f"| `{item.request_id}` | `{item.assigned_tier.value}` | {scope_labels[item.domain_scope]} | {item.title} "
            f"| {item.selected_option.option_label} | {item.selected_option.total_cost_krw:,.0f} | {item.computed_value_score:,.2f} |"
        )
    lines.extend([
        "",
        "## 3. 예산 제약으로 보류된 항목",
        "",
        "| ID | 부서 | 항목 | 최소 옵션 금액 (KRW) | 최고 가치 점수 | 보류 사유 | 추가 필요 예산 (KRW) |",
        "| :--- | :---: | :--- | ---: | ---: | :--- | ---: |",
    ])
    for deferred in plan.deferred_requests:
        lines.append(
            f"| `{deferred.request_id}` | {deferred.department} | {deferred.title} "
            f"| {deferred.lowest_option_cost_krw:,.0f} | {deferred.computed_value_score:,.2f} "
            f"| `{deferred.deferral_reason}` | {deferred.additional_budget_needed_krw:,.0f} |"
        )
    lines.append("")
    return "\n".join(lines)
