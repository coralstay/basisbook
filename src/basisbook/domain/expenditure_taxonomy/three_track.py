# ---
# title: basisbook.domain.expenditure_taxonomy.three_track
# description: 'OPEX · FF&E Reserve · CAPEX 3트랙 자본화 분리 및 구조화 P0 증빙(SHA-256·만기일·계측값) 검증 엔진(UC-33)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 호텔 계약 의무 FF&E Reserve(매출 4%) 지출이 일상 OPEX나 대형 CAPEX와 섞이면 자본화 기준과 결재선이 어긋나고,
#   단순 자유 텍스트만으로 P0가 통과되면 예산 통제가 무너진다.
# [동작] 입력: ThreeTrackPurchaseInput 목록 ->
#   처리: OPEX / FF&E Reserve / CAPEX 3트랙 분류 -> 구조화 P0 증빙(64자 SHA-256, 만기일, 계측값) 검증 ->
#   미충족 P0 자동 강등(P1) -> SHA-256 봉인 -> 출력: ThreeTrackCapitalizationReport.
# [확인] tests/unit/test_stage1_ops_and_analytics.py 및 POST /api/v1/procurement/classify.
# [한계] 최종 세무상 자본적 지출·수익적 지출 확정은 공인회계사 및 세무사 검토를 거쳐야 한다.

"""Pure stdlib 3-track capitalization (OPEX / FF&E Reserve / CAPEX) and structured P0 evidence verifier (UC-33)."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum

_SHA256_HEX_PATTERN = re.compile(r"^[0-9a-fA-F]{64}$")
_FFE_KEYWORDS = ("ff&e", "객실 가구", "매트리스", "tv 교체", "카펫 교체", "집기", "비품 교체", "리저브")
_CAPEX_KEYWORDS = ("철거", "리모델링", "대수선", "증축", "구조 보강", "승강기 교체", "냉동기 교체", "실내건축")


class CapitalizationTrack(StrEnum):
    """Three-track accounting separation for hospitality and real estate spend."""

    OPEX = "opex"
    FFE_RESERVE = "ffe_reserve"
    CAPEX = "capex"


@dataclass(frozen=True, slots=True)
class StructuredP0Evidence:
    """Machine-verifiable P0 evidence replacing unverified free-text claims."""

    document_sha256_hex: str
    expiry_or_deadline_date: date | None
    measured_metric_name: str = ""
    measured_value_text: str = ""
    statutory_basis: str = ""


@dataclass(frozen=True, slots=True)
class ThreeTrackPurchaseInput:
    """Purchase line evaluated for 3-track capitalization and structured P0 qualification."""

    request_id: str
    title: str
    description: str
    estimated_amount_krw: Decimal
    useful_life_years: int = 1
    is_ffe_reserve_eligible: bool = False
    requests_p0_mandatory: bool = False
    structured_evidence: StructuredP0Evidence | None = None


@dataclass(frozen=True, slots=True)
class ThreeTrackItemDecision:
    """Per-item 3-track capitalization and P0 verification decision."""

    request_id: str
    title: str
    estimated_amount_krw: Decimal
    capitalization_track: CapitalizationTrack
    final_priority_tier: str
    is_structured_p0_verified: bool
    verification_notes: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ThreeTrackCapitalizationReport:
    """Aggregated OPEX / FF&E Reserve / CAPEX totals and structured P0 audit results."""

    opex_total_krw: Decimal
    ffe_reserve_total_krw: Decimal
    capex_total_krw: Decimal
    verified_p0_count: int
    downgraded_unstructured_p0_count: int
    decisions: tuple[ThreeTrackItemDecision, ...]
    deterministic_hash_sha256: str


def _resolve_capitalization_track(item: ThreeTrackPurchaseInput) -> CapitalizationTrack:
    combined = f"{item.title} {item.description}".lower()
    if item.is_ffe_reserve_eligible or any(token in combined for token in _FFE_KEYWORDS):
        return CapitalizationTrack.FFE_RESERVE
    if item.useful_life_years >= 3 or item.estimated_amount_krw >= Decimal("10000000") or any(
        token in combined for token in _CAPEX_KEYWORDS
    ):
        return CapitalizationTrack.CAPEX
    return CapitalizationTrack.OPEX


def _verify_structured_p0_evidence(
    evidence: StructuredP0Evidence | None,
) -> tuple[bool, tuple[str, ...]]:
    if evidence is None:
        return False, ("MISSING_STRUCTURED_P0_EVIDENCE",)
    reasons: list[str] = []
    if not _SHA256_HEX_PATTERN.match(evidence.document_sha256_hex.strip()):
        reasons.append("INVALID_EVIDENCE_SHA256_HEX")
    if evidence.expiry_or_deadline_date is None:
        reasons.append("MISSING_EVIDENCE_DEADLINE_DATE")
    if not evidence.measured_value_text.strip() and not evidence.statutory_basis.strip():
        reasons.append("MISSING_MEASURED_VALUE_OR_STATUTORY_BASIS")
    return not reasons, tuple(reasons)


def classify_three_track_and_structured_p0(
    items: Sequence[ThreeTrackPurchaseInput],
) -> ThreeTrackCapitalizationReport:
    """Separate spend into OPEX / FF&E Reserve / CAPEX and require structured SHA-256 P0 evidence."""
    decisions: list[ThreeTrackItemDecision] = []
    opex_total = Decimal("0")
    ffe_total = Decimal("0")
    capex_total = Decimal("0")
    verified_p0 = 0
    downgraded_p0 = 0

    for item in items:
        track = _resolve_capitalization_track(item)
        if track == CapitalizationTrack.OPEX:
            opex_total += item.estimated_amount_krw
        elif track == CapitalizationTrack.FFE_RESERVE:
            ffe_total += item.estimated_amount_krw
        else:
            capex_total += item.estimated_amount_krw

        if item.requests_p0_mandatory:
            is_valid, reasons = _verify_structured_p0_evidence(item.structured_evidence)
            if is_valid:
                verified_p0 += 1
                final_priority = "P0_mandatory"
                notes = ("STRUCTURED_P0_EVIDENCE_VERIFIED",)
            else:
                downgraded_p0 += 1
                final_priority = "P1_value_add"
                notes = reasons
        else:
            is_valid = False
            final_priority = "P1_value_add"
            notes = ("STANDARD_DISCRETIONARY_P1",)

        decisions.append(
            ThreeTrackItemDecision(
                request_id=item.request_id,
                title=item.title,
                estimated_amount_krw=item.estimated_amount_krw,
                capitalization_track=track,
                final_priority_tier=final_priority,
                is_structured_p0_verified=is_valid,
                verification_notes=notes,
            )
        )

    digest_source = json.dumps(
        {
            "opex_total_krw": str(opex_total),
            "ffe_reserve_total_krw": str(ffe_total),
            "capex_total_krw": str(capex_total),
            "verified_p0_count": verified_p0,
            "downgraded_unstructured_p0_count": downgraded_p0,
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return ThreeTrackCapitalizationReport(
        opex_total_krw=opex_total,
        ffe_reserve_total_krw=ffe_total,
        capex_total_krw=capex_total,
        verified_p0_count=verified_p0,
        downgraded_unstructured_p0_count=downgraded_p0,
        decisions=tuple(decisions),
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
