# ---
# title: basisbook.domain.estimation.expiry
# description: '거래처 단가 유효기간 만료 임박(D-14)·만료 경과 추적 및 재견적 경보 순수 도메인 엔진(UC-30)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 거래처 견적서와 기준 단가표는 유효기간 경과 시 시세 변동으로 가견적 오차를 유발하므로,
#   발주 전 기준일 대비 만료 임박(D-14)·만료 경과·유효기간 누락 후보를 결정론적으로 식별한다.
# [동작] 입력: QuoteExpiryCandidate 목록, 기준일(reference_date), 경보 창(warning_window_days=14) ->
#   처리: 일수 차이 계산 -> ACTIVE/EXPIRING_SOON/EXPIRED/MISSING_VALIDITY 분류 -> 재견적 체크리스트·SHA-256 생성 ->
#   출력: QuoteExpiryAuditReport.
# [확인] tests/unit/test_stage1_ops_and_analytics.py 및 POST /api/v1/estimates/expiry-audit.
# [한계] 거래처 자동 이메일 발송은 외곽 알림 어댑터 영역이며 본 엔진은 만료 판정과 체크리스트만 산출한다.

"""Deterministic vendor quote expiry tracking and re-quote alert engine (UC-30)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum


class QuoteExpiryStatus(StrEnum):
    """Validity classification for a vendor quote candidate relative to a reference date."""

    ACTIVE = "active"
    EXPIRING_SOON = "expiring_soon"
    EXPIRED = "expired"
    MISSING_VALIDITY_DATE = "missing_validity_date"


@dataclass(frozen=True, slots=True)
class QuoteExpiryCandidate:
    """Single vendor quote entry submitted for expiry auditing."""

    candidate_id: str
    vendor_name: str
    item_name: str
    unit_price_krw: Decimal
    unit_name: str
    quoted_on_date: date | None
    valid_until_date: date | None


@dataclass(frozen=True, slots=True)
class QuoteExpiryItemResult:
    """Audited validity status and re-quote requirement for one candidate."""

    candidate_id: str
    vendor_name: str
    item_name: str
    status: QuoteExpiryStatus
    days_remaining: int | None
    requires_requote: bool
    action_note: str


@dataclass(frozen=True, slots=True)
class QuoteExpiryAuditReport:
    """Aggregated expiry audit report and re-quote checklist with SHA-256 digest."""

    reference_date: date
    warning_window_days: int
    total_candidates: int
    active_count: int
    expiring_soon_count: int
    expired_count: int
    missing_validity_count: int
    items: tuple[QuoteExpiryItemResult, ...]
    requote_checklist: tuple[str, ...]
    deterministic_hash_sha256: str


def _classify_single_quote(
    candidate: QuoteExpiryCandidate,
    reference_date: date,
    warning_window_days: int,
) -> QuoteExpiryItemResult:
    if candidate.valid_until_date is None:
        return QuoteExpiryItemResult(
            candidate_id=candidate.candidate_id,
            vendor_name=candidate.vendor_name,
            item_name=candidate.item_name,
            status=QuoteExpiryStatus.MISSING_VALIDITY_DATE,
            days_remaining=None,
            requires_requote=True,
            action_note="유효기간 미기재 견적: 거래처 서면 유효기간 확인 또는 재견적 필요",
        )
    days_remaining = (candidate.valid_until_date - reference_date).days
    if days_remaining < 0:
        return QuoteExpiryItemResult(
            candidate_id=candidate.candidate_id,
            vendor_name=candidate.vendor_name,
            item_name=candidate.item_name,
            status=QuoteExpiryStatus.EXPIRED,
            days_remaining=days_remaining,
            requires_requote=True,
            action_note=f"유효기간 {abs(days_remaining)}일 경과: 발주 전 필수 재견적 요청",
        )
    if days_remaining <= warning_window_days:
        return QuoteExpiryItemResult(
            candidate_id=candidate.candidate_id,
            vendor_name=candidate.vendor_name,
            item_name=candidate.item_name,
            status=QuoteExpiryStatus.EXPIRING_SOON,
            days_remaining=days_remaining,
            requires_requote=True,
            action_note=f"유효기간 D-{days_remaining} 임박: 갱신 견적 사전 확보 권장",
        )
    return QuoteExpiryItemResult(
        candidate_id=candidate.candidate_id,
        vendor_name=candidate.vendor_name,
        item_name=candidate.item_name,
        status=QuoteExpiryStatus.ACTIVE,
        days_remaining=days_remaining,
        requires_requote=False,
        action_note=f"유효 견적 (잔여 {days_remaining}일)",
    )


def audit_candidate_quote_expiry(
    candidates: Sequence[QuoteExpiryCandidate],
    reference_date: date,
    *,
    warning_window_days: int = 14,
) -> QuoteExpiryAuditReport:
    """Audit quote validity windows and emit deterministic re-quote alerts."""
    if warning_window_days < 0:
        raise ValueError("warning_window_days must be non-negative")

    evaluated = tuple(
        _classify_single_quote(candidate, reference_date, warning_window_days) for candidate in candidates
    )
    active_count = sum(1 for item in evaluated if item.status == QuoteExpiryStatus.ACTIVE)
    expiring_soon_count = sum(1 for item in evaluated if item.status == QuoteExpiryStatus.EXPIRING_SOON)
    expired_count = sum(1 for item in evaluated if item.status == QuoteExpiryStatus.EXPIRED)
    missing_count = sum(1 for item in evaluated if item.status == QuoteExpiryStatus.MISSING_VALIDITY_DATE)

    checklist = tuple(
        f"[{item.status.value}] {item.vendor_name} / {item.item_name} ({item.candidate_id}): {item.action_note}"
        for item in evaluated
        if item.requires_requote
    )
    digest_source = json.dumps(
        {
            "reference_date": reference_date.isoformat(),
            "warning_window_days": warning_window_days,
            "items": [
                {
                    "candidate_id": item.candidate_id,
                    "status": item.status.value,
                    "days_remaining": item.days_remaining,
                }
                for item in evaluated
            ],
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")
    digest_hex = hashlib.sha256(digest_source).hexdigest()

    return QuoteExpiryAuditReport(
        reference_date=reference_date,
        warning_window_days=warning_window_days,
        total_candidates=len(evaluated),
        active_count=active_count,
        expiring_soon_count=expiring_soon_count,
        expired_count=expired_count,
        missing_validity_count=missing_count,
        items=evaluated,
        requote_checklist=checklist,
        deterministic_hash_sha256=digest_hex,
    )
