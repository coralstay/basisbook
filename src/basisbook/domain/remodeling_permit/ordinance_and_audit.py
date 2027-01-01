# ---
# title: basisbook.domain.remodeling_permit.ordinance_and_audit
# description: '지자체 연도 고시 조례 팩(Fail-Closed 미등록 차단)·위반건축/생숙/환산보증금(UC-21) 및 면허 예외·2025 산안비·건설 산재 감사(UC-45)'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 서울·부산·제주·강원·경기 지자체별 하수도원인자부담금·주차 기준 편차와 미등록 시·군 Fail-Closed 차단,
#   건설업 면허 예외(5,000만/1,500만·6대 안전공종·분할발주 합산) 및 2025 산안비·건설 산재를 결정론적으로 검증한다.
# [동작] evaluate_regional_ordinance_and_site_risks: 5대 등록 지자체 조례 계산 + 미등록 Fail-Closed 차단.
#   audit_construction_overhead_and_license: 면허 의무·분할발주 탐지 + 2025 산안비 3구간 + 건설 산재(3.56%) 산출.
# [확인] tests/unit/test_stage2_field_domains.py 및 POST /api/v1/permitting/regional-ordinance, /api/v1/remodeling/overhead-and-license-audit.
# [한계] 개별 시·군 고시 최신 단가와 법률 쟁점은 관할 지자체 확인 및 건축사·변호사 검토를 거쳐야 한다.

"""Pure stdlib municipal ordinance Fail-Closed evaluator (UC-21) and license/2025 OSHA audit (UC-45)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

_ONE_WON = Decimal("1")
_CONSTRUCTION_WORKERS_COMP_RATE = Decimal("0.0356")
_OSHA_THRESHOLD_KRW = Decimal("20000000")
_SAFETY_RESERVED_TRADES: frozenset[str] = frozenset({
    "gas",
    "steel_structure",
    "cableway",
    "elevator",
    "railway",
    "heating_boiler",
})

_MUNICIPAL_ORDINANCE_PACKS: dict[str, dict[str, Decimal | str]] = {
    "SEOUL": {
        "name_ko": "서울특별시 (2026 고시 팩)",
        "sewerage_krw_per_ton": Decimal("1820000"),
        "parking_sqm_per_slot": Decimal("134"),
        "converted_deposit_protection_cap_krw": Decimal("900000000"),
    },
    "BUSAN": {
        "name_ko": "부산광역시 (2026 고시 팩)",
        "sewerage_krw_per_ton": Decimal("2150000"),
        "parking_sqm_per_slot": Decimal("150"),
        "converted_deposit_protection_cap_krw": Decimal("540000000"),
    },
    "JEJU": {
        "name_ko": "제주특별자치도 (2026 고시 팩)",
        "sewerage_krw_per_ton": Decimal("4850000"),
        "parking_sqm_per_slot": Decimal("100"),
        "converted_deposit_protection_cap_krw": Decimal("370000000"),
    },
    "GANGWON": {
        "name_ko": "강원특별자치도 (2026 고시 팩)",
        "sewerage_krw_per_ton": Decimal("2600000"),
        "parking_sqm_per_slot": Decimal("134"),
        "converted_deposit_protection_cap_krw": Decimal("370000000"),
    },
    "GYEONGGI": {
        "name_ko": "경기도 (2026 고시 팩)",
        "sewerage_krw_per_ton": Decimal("2450000"),
        "parking_sqm_per_slot": Decimal("134"),
        "converted_deposit_protection_cap_krw": Decimal("690000000"),
    },
}


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


@dataclass(frozen=True, slots=True)
class RegionalOrdinanceInput:
    """Site parameters evaluated against registered municipal ordinance packs (UC-21)."""

    municipality_code: str
    gross_floor_area_sqm: Decimal
    estimated_daily_sewage_tons: Decimal
    distance_to_nearest_school_meters: int
    is_new_build_or_extension: bool = True
    has_illegal_building_violation: bool = False
    is_residence_lodging_facility: bool = False
    lease_deposit_krw: Decimal = Decimal("0")
    monthly_rent_krw: Decimal = Decimal("0")


@dataclass(frozen=True, slots=True)
class RegionalOrdinanceReport:
    """Municipal levy, parking, school-zone, ZEB Grade 5, and site-risk verdict (UC-21)."""

    municipality_code: str
    is_verified_municipality: bool
    municipality_label_ko: str
    estimated_sewerage_levy_krw: Decimal
    required_parking_slots: int
    school_zone_status: str
    zeb_grade_5_required: bool
    converted_lease_deposit_krw: Decimal
    within_commercial_lease_protection_cap: bool
    blocking_or_risk_flags: tuple[str, ...]
    deterministic_hash_sha256: str


@dataclass(frozen=True, slots=True)
class ConstructionLicenseAuditInput:
    """Construction contract inputs auditing minor-works license exemptions and 2025 OSHA/workers-comp (UC-45)."""

    contract_name: str
    is_general_construction: bool
    material_and_direct_labor_base_krw: Decimal
    direct_labor_cost_krw: Decimal
    linked_split_contracts_total_krw: Decimal = Decimal("0")
    trade_code: str = "interior_finish"


@dataclass(frozen=True, slots=True)
class ConstructionLicenseAuditReport:
    """License exemption ruling, split-order detection, 2025 OSHA safety cost, and workers' comp (UC-45)."""

    contract_name: str
    aggregated_contract_amount_krw: Decimal
    license_required: bool
    license_ruling_reason: str
    split_order_violation_suspected: bool
    osha_safety_cost_applicable: bool
    osha_safety_cost_krw: Decimal
    construction_workers_comp_krw: Decimal
    deterministic_hash_sha256: str


def _classify_school_zone(distance_meters: int) -> str:
    if distance_meters <= 50:
        return "ABSOLUTE_PROHIBITION_ZONE_UNDER_50M"
    if distance_meters <= 200:
        return "RELATIVE_PROTECTION_ZONE_DELIBERATION_REQUIRED"
    return "OUTSIDE_SCHOOL_PROTECTION_ZONE"


def _compute_2025_osha_safety_cost(material_and_labor_base_krw: Decimal) -> tuple[bool, Decimal]:
    if material_and_labor_base_krw < _OSHA_THRESHOLD_KRW:
        return False, Decimal("0")
    if material_and_labor_base_krw < Decimal("500000000"):
        return True, _round_won(material_and_labor_base_krw * Decimal("0.0311"))
    if material_and_labor_base_krw < Decimal("5000000000"):
        return True, _round_won((material_and_labor_base_krw * Decimal("0.0228")) + Decimal("4325000"))
    return True, _round_won(material_and_labor_base_krw * Decimal("0.0237"))


def evaluate_regional_ordinance_and_site_risks(
    input_data: RegionalOrdinanceInput,
    *,
    custom_ordinance_packs: Mapping[str, Mapping[str, Decimal | str]] | None = None,
) -> RegionalOrdinanceReport:
    """Apply registered municipal ordinance pack (including SQLite overrides) or fail closed."""
    normalized_code = input_data.municipality_code.strip().upper()
    merged_packs: dict[str, Mapping[str, Decimal | str]] = dict(_MUNICIPAL_ORDINANCE_PACKS)
    if custom_ordinance_packs:
        for custom_code, custom_pack in custom_ordinance_packs.items():
            merged_packs[custom_code.strip().upper()] = custom_pack
    pack = merged_packs.get(normalized_code)
    converted_deposit = _round_won(input_data.lease_deposit_krw + (input_data.monthly_rent_krw * Decimal("100")))
    school_status = _classify_school_zone(input_data.distance_to_nearest_school_meters)
    zeb_required = input_data.is_new_build_or_extension and input_data.gross_floor_area_sqm >= Decimal("1000")

    risk_flags: list[str] = []
    if school_status == "ABSOLUTE_PROHIBITION_ZONE_UNDER_50M":
        risk_flags.append("SCHOOL_ABSOLUTE_ZONE_HOTEL_PROHIBITED")
    elif school_status == "RELATIVE_PROTECTION_ZONE_DELIBERATION_REQUIRED":
        risk_flags.append("SCHOOL_RELATIVE_ZONE_COMMITTEE_REVIEW_REQUIRED")
    if input_data.has_illegal_building_violation:
        risk_flags.append("ILLEGAL_BUILDING_ENFORCEMENT_PENALTY_RISK")
    if input_data.is_residence_lodging_facility:
        risk_flags.append("RESIDENCE_LODGING_REGISTRATION_OR_OFFICETEL_CONVERSION_CHECK")

    if pack is None:
        risk_flags.insert(0, "UNREGISTERED_MUNICIPALITY_FAIL_CLOSED")
        digest = hashlib.sha256(f"UNREGISTERED:{normalized_code}".encode()).hexdigest()
        return RegionalOrdinanceReport(
            municipality_code=normalized_code,
            is_verified_municipality=False,
            municipality_label_ko="미등록 지자체(타 지역 단가 대체 차단 — 관할 조례 팩 등록 필요)",
            estimated_sewerage_levy_krw=Decimal("0"),
            required_parking_slots=0,
            school_zone_status=school_status,
            zeb_grade_5_required=zeb_required,
            converted_lease_deposit_krw=converted_deposit,
            within_commercial_lease_protection_cap=False,
            blocking_or_risk_flags=tuple(risk_flags),
            deterministic_hash_sha256=digest,
        )

    sewerage_rate = Decimal(str(pack["sewerage_krw_per_ton"]))
    parking_unit = Decimal(str(pack["parking_sqm_per_slot"]))
    lease_cap = Decimal(str(pack["converted_deposit_protection_cap_krw"]))

    sewerage_levy = _round_won(input_data.estimated_daily_sewage_tons * sewerage_rate)
    parking_slots = int((input_data.gross_floor_area_sqm / parking_unit).to_integral_value(rounding=ROUND_CEILING))
    within_lease_cap = converted_deposit <= lease_cap

    digest_source = json.dumps(
        {
            "municipality_code": normalized_code,
            "sewerage_levy": str(sewerage_levy),
            "parking_slots": parking_slots,
            "risk_flags": risk_flags,
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return RegionalOrdinanceReport(
        municipality_code=normalized_code,
        is_verified_municipality=True,
        municipality_label_ko=str(pack["name_ko"]),
        estimated_sewerage_levy_krw=sewerage_levy,
        required_parking_slots=parking_slots,
        school_zone_status=school_status,
        zeb_grade_5_required=zeb_required,
        converted_lease_deposit_krw=converted_deposit,
        within_commercial_lease_protection_cap=within_lease_cap,
        blocking_or_risk_flags=tuple(risk_flags),
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )


def audit_construction_overhead_and_license(
    input_data: ConstructionLicenseAuditInput,
) -> ConstructionLicenseAuditReport:
    """Verify Korean minor-works license exemptions, split-order aggregation, 2025 OSHA, and 3.56% workers' comp."""
    aggregated = input_data.material_and_direct_labor_base_krw + input_data.linked_split_contracts_total_krw
    threshold = Decimal("50000000") if input_data.is_general_construction else Decimal("15000000")
    normalized_trade = input_data.trade_code.strip().lower()
    is_safety_trade = normalized_trade in _SAFETY_RESERVED_TRADES

    split_suspected = (
        input_data.linked_split_contracts_total_krw > Decimal("0")
        and input_data.material_and_direct_labor_base_krw < threshold
        and aggregated >= threshold
    )

    if is_safety_trade:
        license_required = True
        ruling_reason = f"6대 안전공종({normalized_trade})은 경미한 공사 금액 예외 불가 — 등록 전문건설업 면허 필수"
    elif aggregated >= threshold:
        license_required = True
        ruling_reason = f"합산 공사금액({aggregated}원)이 면허 기준({threshold}원) 이상 — 건설업 등록 면허 필수"
    else:
        license_required = False
        ruling_reason = f"합산 공사금액({aggregated}원)이 경미한 공사 기준({threshold}원) 미만 — 면허 예외 대상"

    osha_applicable, osha_cost = _compute_2025_osha_safety_cost(aggregated)
    workers_comp = _round_won(input_data.direct_labor_cost_krw * _CONSTRUCTION_WORKERS_COMP_RATE)

    digest_source = json.dumps(
        {
            "contract_name": input_data.contract_name,
            "aggregated": str(aggregated),
            "license_required": license_required,
            "osha_cost": str(osha_cost),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return ConstructionLicenseAuditReport(
        contract_name=input_data.contract_name,
        aggregated_contract_amount_krw=aggregated,
        license_required=license_required,
        license_ruling_reason=ruling_reason,
        split_order_violation_suspected=split_suspected,
        osha_safety_cost_applicable=osha_applicable,
        osha_safety_cost_krw=osha_cost,
        construction_workers_comp_krw=workers_comp,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
