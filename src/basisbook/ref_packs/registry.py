# ---
# title: basisbook.ref_packs.registry
# description: '시행일(effective_from/effective_to) 버전 기준 팩 조회·만료 임박 경고·만료 시 Fail-Closed 차단 및 사람 승인 게이트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 최저임금, 4대보험, 대한건설협회 시중노임단가, 조달청 제비율, 2026 세율, 지자체 조례는 시행일마다 개정되므로
#   만료된 기준 팩이 경고 없이 계산에 재사용되는 오류를 Fail-Closed로 차단한다.
# [동작] 입력: pack_id, 기준일(reference_date), 사람 만료 승인 여부 ->
#   처리: 시행 기간(effective_from..effective_to) 비교 -> ACTIVE/EXPIRING_SOON/EXPIRED_BLOCKED/EXPIRED_APPROVED 판정 ->
#   SHA-256 봉인 -> 출력: ReferencePackLookupResult 또는 전체 감사 요약.
# [확인] tests/unit/test_stage1_ops_and_analytics.py.
# [한계] 실시간 외부 공공 API 자동 수집은 수행하지 않으며, 검증 완료된 공표 팩 스냅샷만 등록한다.

"""Effective-date versioned reference pack registry with Fail-Closed expiry enforcement."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Any


class ReferencePackStatus(StrEnum):
    """Lifecycle status of a statutory or municipal reference pack relative to a quote date."""

    NOT_YET_EFFECTIVE = "not_yet_effective"
    ACTIVE = "active"
    EXPIRING_SOON = "expiring_soon"
    EXPIRED_BLOCKED = "expired_blocked"
    EXPIRED_APPROVED = "expired_approved"


@dataclass(frozen=True, slots=True)
class ReferencePackEntry:
    """Single effective-date versioned reference pack entry."""

    pack_id: str
    domain_key: str
    version: str
    effective_from: date
    effective_to: date
    authority_name: str
    source_reference: str
    payload: Mapping[str, Any]


@dataclass(frozen=True, slots=True)
class ReferencePackLookupResult:
    """Result of resolving a reference pack on a target calculation date."""

    pack: ReferencePackEntry
    reference_date: date
    status: ReferencePackStatus
    is_usable: bool
    requires_human_approval: bool
    days_until_expiry: int
    warning_message: str
    pack_sha256_hex: str


@dataclass(frozen=True, slots=True)
class ReferencePackAuditSummary:
    """Fleet-wide freshness audit across all registered reference packs."""

    reference_date: date
    total_packs: int
    active_pack_ids: tuple[str, ...]
    expiring_soon_pack_ids: tuple[str, ...]
    expired_pack_ids: tuple[str, ...]
    not_yet_effective_pack_ids: tuple[str, ...]


DEFAULT_REFERENCE_PACKS: tuple[ReferencePackEntry, ...] = (
    ReferencePackEntry(
        pack_id="kr_min_wage_2026",
        domain_key="labor_hr_kr",
        version="2026.01",
        effective_from=date(2026, 1, 1),
        effective_to=date(2026, 12, 31),
        authority_name="고용노동부 최저임금위원회",
        source_reference="2026년 적용 최저임금 고시(시간급 10,320원)",
        payload={"hourly_minimum_wage_krw": "10320", "monthly_209h_krw": "2156880"},
    ),
    ReferencePackEntry(
        pack_id="kr_social_insurance_2026",
        domain_key="labor_hr_kr",
        version="2026.01",
        effective_from=date(2026, 1, 1),
        effective_to=date(2026, 12, 31),
        authority_name="국민연금공단·국민건강보험공단·근로복지공단",
        source_reference="2026년 사업주 4대보험 요율 및 국민연금 단계 인상(4.75%)",
        payload={
            "national_pension_employer_rate": "0.0475",
            "health_insurance_employer_rate": "0.03595",
            "long_term_care_ratio_of_health": "0.1314",
            "pension_monthly_upper_cap_krw": "6370000",
        },
    ),
    ReferencePackEntry(
        pack_id="kr_cak_construction_labor_2026_h2",
        domain_key="remodeling",
        version="2026.H2",
        effective_from=date(2026, 9, 1),
        effective_to=date(2027, 2, 28),
        authority_name="대한건설협회",
        source_reference="2026년 하반기 적용 건설업 임금실태조사 공표",
        payload={"cycle": "2026-H2", "trades_registered": 12},
    ),
    ReferencePackEntry(
        pack_id="kr_pps_building_overhead_2026",
        domain_key="remodeling_permit",
        version="2026.01",
        effective_from=date(2026, 1, 1),
        effective_to=date(2026, 12, 31),
        authority_name="조달청·고용노동부",
        source_reference="조달청 2026 건축공사 원가계산 제비율 및 2025 산안비 개정(3.11%/2.28%+432.5만/2.37%)",
        payload={"construction_industrial_accident_rate": "0.0356", "osha_threshold_krw": "20000000"},
    ),
    ReferencePackEntry(
        pack_id="kr_five_taxes_2026",
        domain_key="tax_accounting_kr",
        version="2026.01",
        effective_from=date(2026, 1, 1),
        effective_to=date(2026, 12, 31),
        authority_name="기획재정부·행정안전부·국세청",
        source_reference="2026년 시행 법인세·지방세법 취득세 6분기·부가세(외국인 환급 2028-12-31)",
        payload={"foreign_vat_refund_sunset": "2028-12-31", "fnb_deemed_vat_numerator": "6", "fnb_deemed_vat_denominator": "106"},
    ),
    ReferencePackEntry(
        pack_id="kr_municipal_ordinance_seoul_2026",
        domain_key="remodeling_permit",
        version="2026.SEOUL",
        effective_from=date(2026, 1, 1),
        effective_to=date(2027, 12, 31),
        authority_name="서울특별시",
        source_reference="서울특별시 하수도 사용 조례 및 부설주차장 설치 조례(2026 고시)",
        payload={"sewerage_unit_fee_krw_per_ton": "1820000", "parking_sqm_per_slot": "134"},
    ),
    ReferencePackEntry(
        pack_id="kr_municipal_ordinance_busan_2026",
        domain_key="remodeling_permit",
        version="2026.BUSAN",
        effective_from=date(2026, 1, 1),
        effective_to=date(2027, 12, 31),
        authority_name="부산광역시",
        source_reference="부산광역시 하수도 사용 조례 및 주차장 설치 조례(2026 고시)",
        payload={"sewerage_unit_fee_krw_per_ton": "2150000", "parking_sqm_per_slot": "150"},
    ),
    ReferencePackEntry(
        pack_id="kr_municipal_ordinance_jeju_2026",
        domain_key="remodeling_permit",
        version="2026.JEJU",
        effective_from=date(2026, 1, 1),
        effective_to=date(2027, 12, 31),
        authority_name="제주특별자치도",
        source_reference="제주특별자치도 하수도 사용 조례 및 주차장 설치 조례(2026 고시)",
        payload={"sewerage_unit_fee_krw_per_ton": "4850000", "parking_sqm_per_slot": "100"},
    ),
    ReferencePackEntry(
        pack_id="kr_min_wage_2027",
        domain_key="labor_hr_kr",
        version="2027.01-provisional",
        effective_from=date(2027, 1, 1),
        effective_to=date(2027, 12, 31),
        authority_name="고용노동부 최저임금위원회",
        source_reference="2027년 확정 고시 등록 전 임시 기준선 — POST /api/v1/ref-packs로 관보 확정 시급 갱신 필요",
        payload={
            "is_provisional_baseline": True,
            "requires_operator_gazette_sync": True,
            "baseline_hourly_minimum_wage_krw": "10320",
        },
    ),
    ReferencePackEntry(
        pack_id="kr_social_insurance_2027",
        domain_key="labor_hr_kr",
        version="2027.01",
        effective_from=date(2027, 1, 1),
        effective_to=date(2027, 12, 31),
        authority_name="국민연금공단·국민건강보험공단·근로복지공단",
        source_reference="국민연금법 개정 2027년 사업주 5.00% 단계 인상 반영(건강·장기요양 고시 변경 시 POST /api/v1/ref-packs 갱신)",
        payload={
            "national_pension_employer_rate": "0.0500",
            "health_insurance_employer_rate_provisional": "0.03595",
            "long_term_care_ratio_provisional": "0.1314",
            "requires_operator_gazette_sync": True,
        },
    ),
    ReferencePackEntry(
        pack_id="kr_pps_building_overhead_2027",
        domain_key="remodeling_permit",
        version="2027.01-provisional",
        effective_from=date(2027, 1, 1),
        effective_to=date(2027, 12, 31),
        authority_name="조달청·고용노동부",
        source_reference="2027년 조달청 건축공사 원가계산 제비율 고시 반영 전 임시 기준선 — POST /api/v1/ref-packs 갱신 필요",
        payload={
            "is_provisional_baseline": True,
            "requires_operator_gazette_sync": True,
            "osha_threshold_krw": "20000000",
        },
    ),
    ReferencePackEntry(
        pack_id="kr_five_taxes_2027",
        domain_key="tax_accounting_kr",
        version="2027.01-provisional",
        effective_from=date(2027, 1, 1),
        effective_to=date(2027, 12, 31),
        authority_name="기획재정부·행정안전부·국세청",
        source_reference="2027년 시행 세법(외국인 부가세 환급 2028-12-31 일몰·의제매입 6/106, 개정 세율 시 POST /api/v1/ref-packs 갱신)",
        payload={
            "foreign_vat_refund_sunset": "2028-12-31",
            "fnb_deemed_vat_numerator": "6",
            "fnb_deemed_vat_denominator": "106",
            "requires_operator_gazette_sync": True,
        },
    ),
)


def compute_reference_pack_sha256(pack: ReferencePackEntry) -> str:
    """Compute canonical SHA-256 digest for a versioned reference pack entry."""
    canonical = json.dumps(
        {
            "pack_id": pack.pack_id,
            "domain_key": pack.domain_key,
            "version": pack.version,
            "effective_from": pack.effective_from.isoformat(),
            "effective_to": pack.effective_to.isoformat(),
            "authority_name": pack.authority_name,
            "payload": dict(pack.payload),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _compute_pack_sha256(pack: ReferencePackEntry) -> str:
    return compute_reference_pack_sha256(pack)


def resolve_reference_pack(
    pack_id: str,
    reference_date: date,
    *,
    packs: Sequence[ReferencePackEntry] = DEFAULT_REFERENCE_PACKS,
    allow_expired_with_human_approval: bool = False,
    warning_window_days: int = 30,
) -> ReferencePackLookupResult:
    """Resolve a versioned reference pack by date and enforce Fail-Closed expiry blocking."""
    matching_pack = next((entry for entry in packs if entry.pack_id == pack_id), None)
    if matching_pack is None:
        raise KeyError(f"Unknown reference pack id: {pack_id}")

    days_until_expiry = (matching_pack.effective_to - reference_date).days
    pack_digest = _compute_pack_sha256(matching_pack)

    if reference_date < matching_pack.effective_from:
        return ReferencePackLookupResult(
            pack=matching_pack,
            reference_date=reference_date,
            status=ReferencePackStatus.NOT_YET_EFFECTIVE,
            is_usable=False,
            requires_human_approval=True,
            days_until_expiry=days_until_expiry,
            warning_message=f"기준 팩 '{pack_id}'은 {matching_pack.effective_from.isoformat()}부터 시행됩니다.",
            pack_sha256_hex=pack_digest,
        )

    if days_until_expiry < 0:
        if allow_expired_with_human_approval:
            return ReferencePackLookupResult(
                pack=matching_pack,
                reference_date=reference_date,
                status=ReferencePackStatus.EXPIRED_APPROVED,
                is_usable=True,
                requires_human_approval=True,
                days_until_expiry=days_until_expiry,
                warning_message=(
                    f"만료된 기준 팩 '{pack_id}'(만료일 {matching_pack.effective_to.isoformat()})을 "
                    "사람 승인 플래그로 임시 사용합니다."
                ),
                pack_sha256_hex=pack_digest,
            )
        return ReferencePackLookupResult(
            pack=matching_pack,
            reference_date=reference_date,
            status=ReferencePackStatus.EXPIRED_BLOCKED,
            is_usable=False,
            requires_human_approval=True,
            days_until_expiry=days_until_expiry,
            warning_message=(
                f"기준 팩 '{pack_id}'이 {matching_pack.effective_to.isoformat()}에 만료되어 Fail-Closed 차단되었습니다."
            ),
            pack_sha256_hex=pack_digest,
        )

    if days_until_expiry <= warning_window_days:
        return ReferencePackLookupResult(
            pack=matching_pack,
            reference_date=reference_date,
            status=ReferencePackStatus.EXPIRING_SOON,
            is_usable=True,
            requires_human_approval=False,
            days_until_expiry=days_until_expiry,
            warning_message=f"기준 팩 '{pack_id}' 만료까지 {days_until_expiry}일 남았습니다. 갱신 준비가 필요합니다.",
            pack_sha256_hex=pack_digest,
        )

    return ReferencePackLookupResult(
        pack=matching_pack,
        reference_date=reference_date,
        status=ReferencePackStatus.ACTIVE,
        is_usable=True,
        requires_human_approval=False,
        days_until_expiry=days_until_expiry,
        warning_message="",
        pack_sha256_hex=pack_digest,
    )


def audit_all_reference_packs(
    reference_date: date,
    *,
    packs: Sequence[ReferencePackEntry] = DEFAULT_REFERENCE_PACKS,
    warning_window_days: int = 30,
) -> ReferencePackAuditSummary:
    """Audit all registered reference packs on a target date for active, expiring, and expired states."""
    active_ids: list[str] = []
    expiring_ids: list[str] = []
    expired_ids: list[str] = []
    not_yet_ids: list[str] = []

    for entry in packs:
        lookup = resolve_reference_pack(
            entry.pack_id,
            reference_date,
            packs=packs,
            warning_window_days=warning_window_days,
        )
        if lookup.status == ReferencePackStatus.ACTIVE:
            active_ids.append(entry.pack_id)
        elif lookup.status == ReferencePackStatus.EXPIRING_SOON:
            expiring_ids.append(entry.pack_id)
        elif lookup.status == ReferencePackStatus.EXPIRED_BLOCKED:
            expired_ids.append(entry.pack_id)
        else:
            not_yet_ids.append(entry.pack_id)

    return ReferencePackAuditSummary(
        reference_date=reference_date,
        total_packs=len(packs),
        active_pack_ids=tuple(active_ids),
        expiring_soon_pack_ids=tuple(expiring_ids),
        expired_pack_ids=tuple(expired_ids),
        not_yet_effective_pack_ids=tuple(not_yet_ids),
    )
