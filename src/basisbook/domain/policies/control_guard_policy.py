# ---
# title: basisbook.domain.policies.control_guard_policy
# description: '예산·반복 횟수 회로 차단기와 테넌트·소유권 기반 승인·취소 인가 순수 정책'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 무한 추론 루프 과금, Google AI Ultra 월간 크레딧 초과, 그리고 타 테넌트·타 사용자의
#   run_id에 대한 무단 승인·취소 시그널 주입을 순수 도메인 규칙으로 선제 차단한다.
# [동작] 입력: budget_limit, usage_snapshot 또는 ownership_record, actor 정보 ->
#   처리: 단계·토큰·비용·시간 임계치 비교 및 테넌트·소유자·역할 교차 검사 ->
#   출력: GuardrailAction(ALLOW 또는 BLOCK)과 결정론적 위반 사유 튜플.
# [확인] tests/unit/test_domain_policies.py의 예산 상한·타 테넌트 차단·승인자 역할 테스트.
# [한계] 실제 개인식별정보 패턴 탐지와 웹훅 서명 검증은 adapters/guardrails 계층에서 보완한다.

"""Pure budget circuit-breaker and run ownership authorization policies."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from basisbook.domain.models import (
    ExecutionBudgetLimit,
    ExecutionUsageSnapshot,
    GuardrailAction,
    RunOwnershipRecord,
)


@dataclass(frozen=True, slots=True)
class ControlGuardVerdict:
    """Result of evaluating a budget ceiling or ownership authorization check."""

    action: GuardrailAction
    violation_reasons: tuple[str, ...] = ()


def evaluate_budget_circuit_breaker(
    budget_limit: ExecutionBudgetLimit,
    usage_snapshot: ExecutionUsageSnapshot,
) -> ControlGuardVerdict:
    """Return BLOCK when any step, token, cost, or wall-clock limit has been exceeded."""
    violation_reasons: list[str] = []
    if usage_snapshot.consumed_step_count >= budget_limit.max_step_count:
        violation_reasons.append(
            f"step_limit_reached:{usage_snapshot.consumed_step_count}/{budget_limit.max_step_count}"
        )
    if usage_snapshot.consumed_total_tokens >= budget_limit.max_total_tokens:
        violation_reasons.append(
            f"token_limit_reached:{usage_snapshot.consumed_total_tokens}/{budget_limit.max_total_tokens}"
        )
    if usage_snapshot.consumed_cost_usd_micros >= budget_limit.max_cost_usd_micros:
        violation_reasons.append(
            f"cost_limit_reached:{usage_snapshot.consumed_cost_usd_micros}/{budget_limit.max_cost_usd_micros}"
        )
    if usage_snapshot.elapsed_wall_clock_seconds >= budget_limit.max_wall_clock_seconds:
        violation_reasons.append(
            f"wall_clock_limit_reached:{usage_snapshot.elapsed_wall_clock_seconds}"
            f"/{budget_limit.max_wall_clock_seconds}"
        )
    if violation_reasons:
        return ControlGuardVerdict(action=GuardrailAction.BLOCK, violation_reasons=tuple(violation_reasons))
    return ControlGuardVerdict(action=GuardrailAction.ALLOW)


def authorize_run_control_action(
    ownership_record: RunOwnershipRecord,
    actor_tenant_id: str,
    actor_user_id: str,
    actor_roles: Sequence[str],
    require_approver_role: bool,
) -> ControlGuardVerdict:
    """Authorize approval or cancellation signals strictly within tenant and ownership boundaries."""
    if actor_tenant_id != ownership_record.tenant_id:
        return ControlGuardVerdict(
            action=GuardrailAction.BLOCK,
            violation_reasons=("cross_tenant_control_denied",),
        )
    normalized_roles = set(actor_roles)
    has_approver_role = bool(normalized_roles & set(ownership_record.allowed_approver_roles))
    if require_approver_role:
        if has_approver_role:
            return ControlGuardVerdict(action=GuardrailAction.ALLOW)
        return ControlGuardVerdict(
            action=GuardrailAction.BLOCK,
            violation_reasons=("approver_role_required",),
        )
    if actor_user_id == ownership_record.owner_user_id or has_approver_role:
        return ControlGuardVerdict(action=GuardrailAction.ALLOW)
    return ControlGuardVerdict(
        action=GuardrailAction.BLOCK,
        violation_reasons=("run_owner_or_approver_required",),
    )
