# ---
# title: basisbook.domain.budget_optimizer.models
# description: '호텔 운영·리모델링 구매 요청, 증빙 사유, 4축 가치 점수, 대체 옵션, 배낭 최적화 계획 불변 모델'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 주관적 P0 라벨 남발을 막기 위한 필수 증빙 구조, 최소 필수 수량 대 여유/업그레이드 옵션 분리,
#   4축 객관 가치 점수(재무·고객·성수기·공급위험), 보류 사유를 불변 모델로 정의한다.
# [동작] 입력: 표준 파이썬 타입과 Decimal -> 처리: 불변 dataclass 및 StrEnum 생성 -> 출력: 예산 최적화 도메인 모델.
# [확인] tests/unit/test_hotel_budget_and_remodeling.py.
# [한계] 웹·Excel 입력 파싱은 외곽 어댑터 계층에서 수행한다.

"""Immutable domain models for budget-constrained procurement and remodeling optimization."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


class PriorityTier(StrEnum):
    """Objective priority tiers after evidence verification."""

    P0_MANDATORY = "P0_mandatory"
    P1_VALUE_ADD = "P1_value_add"
    P2_DEFERRABLE = "P2_deferrable"


class MandatoryJustificationKind(StrEnum):
    """Objective non-negotiable justifications eligible for P0 status when backed by evidence."""

    SAFETY_OR_LAW = "safety_or_law"
    ROOM_OUTAGE_PREVENTION = "room_outage_prevention"
    CONTRACTED_BOOKING = "contracted_booking"


class BudgetDomainScope(StrEnum):
    """Bounded contexts sharing the budget optimizer."""

    HOTEL_OPERATIONS = "hotel_operations"
    HOTEL_REMODELING = "hotel_remodeling"
    GUEST_PARTNER_PACKAGE = "guest_partner_package"


@dataclass(frozen=True, slots=True)
class ValueScoreWeights:
    """Normalized four-axis weights summing to 1.00 for P1/P2 scoring."""

    financial_impact_weight: Decimal = Decimal("0.35")
    guest_experience_weight: Decimal = Decimal("0.30")
    seasonal_urgency_weight: Decimal = Decimal("0.20")
    supply_risk_weight: Decimal = Decimal("0.15")


@dataclass(frozen=True, slots=True)
class ItemValueScores:
    """Four-axis objective scores (0..100 each) for a discretionary purchase or remodeling request."""

    financial_impact_score: Decimal
    guest_experience_score: Decimal
    seasonal_urgency_score: Decimal
    supply_risk_score: Decimal
    scoring_rationale: str = ""


@dataclass(frozen=True, slots=True)
class ProcurementOption:
    """Single vendor, quantity, or remodeling-grade option for a request."""

    option_id: str
    option_label: str
    total_cost_krw: Decimal
    value_multiplier: Decimal = Decimal("1.00")
    is_grounded: bool = True
    estimate_hash_sha256: str = ""
    option_notes: str = ""


@dataclass(frozen=True, slots=True)
class BudgetRequestItem:
    """Single procurement or remodeling request with optional P0 minimum and P1/P2 options."""

    request_id: str
    department: str
    domain_scope: BudgetDomainScope
    title: str
    value_scores: ItemValueScores
    mandatory_justification: MandatoryJustificationKind | None = None
    mandatory_evidence_summary: str = ""
    minimum_mandatory_option: ProcurementOption | None = None
    discretionary_options: tuple[ProcurementOption, ...] = ()
    uncertainty_penalty_points: Decimal = Decimal("0")
    target_guest_segment: str = "all_guests"


@dataclass(frozen=True, slots=True)
class SelectedBudgetAllocation:
    """Approved candidate allocation inside the optimized budget plan."""

    request_id: str
    title: str
    department: str
    domain_scope: BudgetDomainScope
    assigned_tier: PriorityTier
    selected_option: ProcurementOption
    computed_value_score: Decimal
    allocation_notes: str = ""


@dataclass(frozen=True, slots=True)
class DeferredBudgetRequest:
    """Discretionary request not selected under the current budget cap."""

    request_id: str
    title: str
    department: str
    lowest_option_cost_krw: Decimal
    computed_value_score: Decimal
    deferral_reason: str
    additional_budget_needed_krw: Decimal


@dataclass(frozen=True, slots=True)
class BudgetOptimizationPlan:
    """Complete deterministic output of P0 protection + Multiple-Choice Knapsack optimization."""

    plan_id: str
    plan_title: str
    total_budget_krw: Decimal
    mandatory_allocated_krw: Decimal
    discretionary_allocated_krw: Decimal
    remaining_budget_krw: Decimal
    is_mandatory_budget_deficit: bool
    mandatory_deficit_krw: Decimal
    total_discretionary_value_score: Decimal
    selected_mandatory: tuple[SelectedBudgetAllocation, ...]
    selected_discretionary: tuple[SelectedBudgetAllocation, ...]
    deferred_requests: tuple[DeferredBudgetRequest, ...]
    warnings: tuple[str, ...]
    requires_human_approval: bool
    approval_reasons: tuple[str, ...]
    plan_hash_sha256: str
