# ---
# title: basisbook.domain.it_finops.engine
# description: '클라우드·AI 토큰·SaaS 유휴 절감 감사(UC-38) 및 ISMS-P·도메인·SSL·법정 필수교육 P0 유지 원가 캘린더(UC-40)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 부서별 클라우드·AI API 토큰·SaaS 중복·유휴 좌석 비용을 정량 절감하고, 도메인·SSL·ISMS-P·법정 필수교육의
#   만기 누락으로 인한 서비스 중단·과태료를 연간 P0 바닥원가 캘린더로 차단한다.
# [동작] audit_it_subscriptions: 좌석 사용률·중복 플래그 기반 월/연 절감액 및 P0/P1 분리.
#   evaluate_security_and_training_baseline: 만기일 기준 ACTIVE/EXPIRING_SOON/EXPIRED 경보 및 연간 P0 바닥원가 합산.
# [확인] tests/unit/test_stage1_ops_and_analytics.py 및 POST /api/v1/finops/*.
# [한계] 실시간 클라우드 빌링 API 수집은 외곽 수집 어댑터에서 7종 계약 파일로 변환 후 투입한다.

"""Pure stdlib IT FinOps subscription audit (UC-38) and security/training P0 baseline engine (UC-40)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

_ONE_WON = Decimal("1")
_TWO_DECIMALS = Decimal("0.01")
_HUNDRED = Decimal("100")
_TWELVE_MONTHS = Decimal("12")


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _round_two(value: Decimal) -> Decimal:
    return value.quantize(_TWO_DECIMALS, rounding=ROUND_HALF_UP)


@dataclass(frozen=True, slots=True)
class SubscriptionLineInput:
    """Single cloud, AI API token, SaaS, or ERP subscription entry."""

    subscription_id: str
    service_name: str
    category: str
    is_p0_essential_infra: bool
    licensed_seats: int
    active_seats: int
    monthly_cost_krw: Decimal
    is_duplicate_capability: bool = False


@dataclass(frozen=True, slots=True)
class SubscriptionLineResult:
    """Utilization, waste savings, and priority classification for one IT subscription."""

    subscription_id: str
    service_name: str
    priority_tier: str
    utilization_percent: Decimal
    monthly_cost_krw: Decimal
    annual_cost_krw: Decimal
    estimated_monthly_savings_krw: Decimal
    estimated_annual_savings_krw: Decimal
    optimization_action: str


@dataclass(frozen=True, slots=True)
class FinopsSubscriptionAuditReport:
    """Aggregated IT/Cloud/AI FinOps spend, P0/P1 split, and savings report (UC-38)."""

    total_monthly_cost_krw: Decimal
    total_annual_cost_krw: Decimal
    p0_essential_annual_krw: Decimal
    p1_discretionary_annual_krw: Decimal
    total_annual_savings_krw: Decimal
    items: tuple[SubscriptionLineResult, ...]
    deterministic_hash_sha256: str


@dataclass(frozen=True, slots=True)
class SecurityBaselineItem:
    """Single ISMS-P, domain, SSL certificate, or statutory mandatory training obligation."""

    item_id: str
    obligation_name: str
    category: str
    annual_cost_krw: Decimal
    renewal_due_date: date
    statutory_cycle_months: int = 12


@dataclass(frozen=True, slots=True)
class SecurityBaselineStatusEntry:
    """Evaluated expiry alert for one P0 security or statutory training item."""

    item_id: str
    obligation_name: str
    category: str
    annual_cost_krw: Decimal
    renewal_due_date: date
    days_until_due: int
    alert_status: str


@dataclass(frozen=True, slots=True)
class SecurityBaselineReport:
    """Annual P0 floor cost and expiry calendar for security and mandatory trainings (UC-40)."""

    reference_date: date
    warning_window_days: int
    annual_p0_floor_cost_krw: Decimal
    expired_item_ids: tuple[str, ...]
    expiring_soon_item_ids: tuple[str, ...]
    entries: tuple[SecurityBaselineStatusEntry, ...]
    deterministic_hash_sha256: str


def _evaluate_subscription(item: SubscriptionLineInput) -> SubscriptionLineResult:
    if item.licensed_seats < 0 or item.active_seats < 0:
        raise ValueError(f"Negative seat count in subscription {item.subscription_id}")
    if item.monthly_cost_krw < Decimal("0"):
        raise ValueError(f"Negative cost in subscription {item.subscription_id}")

    utilization = (
        _round_two((Decimal(min(item.active_seats, item.licensed_seats)) / Decimal(item.licensed_seats)) * _HUNDRED)
        if item.licensed_seats > 0
        else Decimal("100.00")
    )
    annual_cost = _round_won(item.monthly_cost_krw * _TWELVE_MONTHS)
    priority_tier = "P0_mandatory" if item.is_p0_essential_infra else "P1_value_add"

    if item.is_duplicate_capability and not item.is_p0_essential_infra:
        monthly_savings = item.monthly_cost_krw
        action = "DUPLICATE_SUBSCRIPTION_CONSOLIDATE"
    elif item.licensed_seats > 0 and item.active_seats < item.licensed_seats:
        idle_ratio = Decimal(item.licensed_seats - item.active_seats) / Decimal(item.licensed_seats)
        monthly_savings = _round_won(item.monthly_cost_krw * idle_ratio)
        action = f"RECLAIM_{item.licensed_seats - item.active_seats}_IDLE_SEATS"
    else:
        monthly_savings = Decimal("0")
        action = "RETAIN_OPTIMAL"

    return SubscriptionLineResult(
        subscription_id=item.subscription_id,
        service_name=item.service_name,
        priority_tier=priority_tier,
        utilization_percent=utilization,
        monthly_cost_krw=item.monthly_cost_krw,
        annual_cost_krw=annual_cost,
        estimated_monthly_savings_krw=monthly_savings,
        estimated_annual_savings_krw=_round_won(monthly_savings * _TWELVE_MONTHS),
        optimization_action=action,
    )


def audit_it_subscriptions(
    items: Sequence[SubscriptionLineInput],
) -> FinopsSubscriptionAuditReport:
    """Audit cloud, AI API token, and SaaS subscriptions for idle seats and P0/P1 priority."""
    if not items:
        raise ValueError("At least one subscription item is required")

    results = tuple(_evaluate_subscription(item) for item in items)
    total_monthly = sum((entry.monthly_cost_krw for entry in results), Decimal("0"))
    total_annual = sum((entry.annual_cost_krw for entry in results), Decimal("0"))
    p0_annual = sum((entry.annual_cost_krw for entry in results if entry.priority_tier == "P0_mandatory"), Decimal("0"))
    p1_annual = total_annual - p0_annual
    total_savings = sum((entry.estimated_annual_savings_krw for entry in results), Decimal("0"))

    digest_source = json.dumps(
        {
            "total_annual_cost_krw": str(total_annual),
            "p0_essential_annual_krw": str(p0_annual),
            "total_annual_savings_krw": str(total_savings),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return FinopsSubscriptionAuditReport(
        total_monthly_cost_krw=total_monthly,
        total_annual_cost_krw=total_annual,
        p0_essential_annual_krw=p0_annual,
        p1_discretionary_annual_krw=p1_annual,
        total_annual_savings_krw=total_savings,
        items=results,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )


def evaluate_security_and_training_baseline(
    items: Sequence[SecurityBaselineItem],
    reference_date: date,
    *,
    warning_window_days: int = 30,
) -> SecurityBaselineReport:
    """Compute annual P0 floor cost and expiry alerts for ISMS-P, domains, SSL, and mandatory trainings."""
    if not items:
        raise ValueError("At least one security baseline item is required")

    entries: list[SecurityBaselineStatusEntry] = []
    expired_ids: list[str] = []
    expiring_ids: list[str] = []

    for item in items:
        days_until_due = (item.renewal_due_date - reference_date).days
        if days_until_due < 0:
            alert_status = "EXPIRED_P0_BREACH"
            expired_ids.append(item.item_id)
        elif days_until_due <= warning_window_days:
            alert_status = "EXPIRING_SOON"
            expiring_ids.append(item.item_id)
        else:
            alert_status = "ACTIVE_COMPLIANT"
        entries.append(
            SecurityBaselineStatusEntry(
                item_id=item.item_id,
                obligation_name=item.obligation_name,
                category=item.category,
                annual_cost_krw=item.annual_cost_krw,
                renewal_due_date=item.renewal_due_date,
                days_until_due=days_until_due,
                alert_status=alert_status,
            )
        )

    annual_floor = sum((item.annual_cost_krw for item in items), Decimal("0"))
    digest_source = json.dumps(
        {
            "reference_date": reference_date.isoformat(),
            "annual_p0_floor_cost_krw": str(annual_floor),
            "expired_item_ids": expired_ids,
            "expiring_soon_item_ids": expiring_ids,
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return SecurityBaselineReport(
        reference_date=reference_date,
        warning_window_days=warning_window_days,
        annual_p0_floor_cost_krw=annual_floor,
        expired_item_ids=tuple(expired_ids),
        expiring_soon_item_ids=tuple(expiring_ids),
        entries=tuple(entries),
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
