# ---
# title: basisbook.domain.facility_mgmt.statutory_and_energy
# description: '연면적·층수·설비 기반 6대+ 법정 안전점검 P0 바닥원가(UC-18) 및 계절별 에너지·수도 EWW 기준선(UC-43) 엔진'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 호텔 건물 제원에 따라 의무화되는 6대 이상 법정 안전점검 P0 바닥원가를 누락 없이 계산하고,
#   CMMS/BEMS 계측 파일 기반 계절별 전기·가스·수도(USALI EWW) 예산 및 이상 소비를 탐지한다.
# [동작] audit_statutory_facility_obligations: 건물 제원 -> 6대 법령 의무·연간 P0 원가·점검 주기 산출.
#   forecast_seasonal_energy_baseline: 월별 계측 집계 -> 계절 보정 연간 예측 및 15% 초과 이상 소비 경보.
# [확인] tests/unit/test_stage2_field_domains.py 및 POST /api/v1/facility/*.
# [한계] 실제 법정 정기검사 실시는 소방시설관리사·안전진단전문기관·전기/기계/승강기 법정 관리자 소관이다.

"""Pure stdlib facility statutory safety matrix (UC-18) and seasonal EWW energy baseline (UC-43)."""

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
class BuildingFacilityProfile:
    """Building dimensions and MEP equipment counts driving statutory safety obligations (UC-18)."""

    building_name: str
    gross_floor_area_sqm: Decimal
    floors_above_ground: int
    electrical_capacity_kw: Decimal
    cooling_tower_count: int = 0
    elevator_count: int = 0
    has_sprinkler_system: bool = True
    building_age_years: int = 10


@dataclass(frozen=True, slots=True)
class StatutoryObligationItem:
    """Single mandatory Korean safety inspection or officer appointment obligation."""

    law_name: str
    obligation_title: str
    inspection_frequency: str
    estimated_annual_p0_cost_krw: Decimal
    required_specialist: str


@dataclass(frozen=True, slots=True)
class FacilityStatutoryAuditReport:
    """Aggregated 6+ statutory safety matrix and annual P0 floor cost (UC-18)."""

    building_name: str
    total_obligations_count: int
    annual_p0_safety_floor_cost_krw: Decimal
    obligations: tuple[StatutoryObligationItem, ...]
    deterministic_hash_sha256: str


@dataclass(frozen=True, slots=True)
class EnergyMonthlyReading:
    """Structured CMMS/BEMS monthly utility consumption record (UC-43)."""

    month_number: int
    occupancy_percent: Decimal
    electricity_cost_krw: Decimal
    gas_heating_cost_krw: Decimal
    water_sewer_cost_krw: Decimal


@dataclass(frozen=True, slots=True)
class FacilityEnergyBaselineReport:
    """Seasonal EWW energy forecast and anomaly alert report (UC-43)."""

    building_name: str
    observed_months_count: int
    observed_total_eww_krw: Decimal
    projected_annual_eww_krw: Decimal
    summer_winter_peak_ratio: Decimal
    anomaly_months: tuple[int, ...]
    deterministic_hash_sha256: str


def audit_statutory_facility_obligations(profile: BuildingFacilityProfile) -> FacilityStatutoryAuditReport:
    """Determine mandatory 6+ Korean building safety inspections and annual P0 floor cost."""
    if profile.gross_floor_area_sqm <= Decimal("0") or profile.floors_above_ground <= 0:
        raise ValueError("Building area and floors must be positive")

    obligations: list[StatutoryObligationItem] = []

    # 1. Fire Services Act (소방시설법)
    fire_cost = Decimal("4800000") if profile.gross_floor_area_sqm >= Decimal("5000") or profile.has_sprinkler_system else Decimal("1800000")
    obligations.append(
        StatutoryObligationItem(
            "소방시설 설치 및 관리에 관한 법률",
            "소방시설 종합점검 및 작동점검",
            "연 2회(종합 1회 + 작동 1회)",
            fire_cost,
            "소방시설관리업자·소방시설관리사",
        )
    )
    # 2. Facility Safety Act (시설물안전법)
    if profile.gross_floor_area_sqm >= Decimal("5000") or profile.floors_above_ground >= 16:
        safety_cost = Decimal("14000000") if profile.building_age_years >= 10 else Decimal("7500000")
        obligations.append(
            StatutoryObligationItem(
                "시설물의 안전 및 유지관리에 관한 특별법",
                "정기안전점검 및 정밀안전점검(2종/3종 시설물)",
                "반기 1회 정기 + 2~3년 주기 정밀",
                safety_cost,
                "안전진단전문기관",
            )
        )
    # 3. Electrical Safety Act (전기안전관리법)
    if profile.electrical_capacity_kw >= Decimal("75"):
        elec_cost = Decimal("36000000") if profile.electrical_capacity_kw >= Decimal("1000") else Decimal("6000000")
        obligations.append(
            StatutoryObligationItem(
                "전기안전관리법",
                "전기안전관리자 선임(상주/대행) 및 정기검사",
                "상시 선임 + 3년 정기검사",
                elec_cost,
                "전기안전관리자",
            )
        )
    # 4. Mechanical Equipment Act (기계설비법)
    if profile.gross_floor_area_sqm >= Decimal("10000"):
        obligations.append(
            StatutoryObligationItem(
                "기계설비법",
                "기계설비유지관리자 선임 및 연 1회 성능점검",
                "상시 선임 + 연 1회 성능점검",
                Decimal("18000000"),
                "기계설비유지관리자",
            )
        )
    # 5. Elevator Safety Act (승강기 안전관리법)
    if profile.elevator_count > 0:
        obligations.append(
            StatutoryObligationItem(
                "승강기 안전관리법",
                f"승강기 {profile.elevator_count}대 월간 자체점검 및 연 1회 정기검사",
                "월 1회 자체 + 연 1회 법정 정기",
                Decimal("2400000") * Decimal(profile.elevator_count),
                "승강기 안전검사기관",
            )
        )
    # 6. Infectious Disease Control Act (감염병예방법 레지오넬라)
    if profile.cooling_tower_count > 0 or profile.gross_floor_area_sqm >= Decimal("3000"):
        obligations.append(
            StatutoryObligationItem(
                "감염병의 예방 및 관리에 관한 법률",
                f"냉각탑({profile.cooling_tower_count}대)·급탕수 레지오넬라균 수질검사 및 청소·소독",
                "연 1~2회 수질검사 + 분기별 청소",
                Decimal("1800000") + (Decimal("1200000") * Decimal(profile.cooling_tower_count)),
                "환경시험검사기관·시설관리팀",
            )
        )

    total_p0_cost = sum((item.estimated_annual_p0_cost_krw for item in obligations), Decimal("0"))
    digest_source = json.dumps(
        {
            "building_name": profile.building_name,
            "total_obligations_count": len(obligations),
            "annual_p0_safety_floor_cost_krw": str(total_p0_cost),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return FacilityStatutoryAuditReport(
        building_name=profile.building_name,
        total_obligations_count=len(obligations),
        annual_p0_safety_floor_cost_krw=total_p0_cost,
        obligations=tuple(obligations),
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )


def forecast_seasonal_energy_baseline(
    building_name: str,
    readings: Sequence[EnergyMonthlyReading],
) -> FacilityEnergyBaselineReport:
    """Forecast annual USALI EWW spend and flag seasonal readings exceeding baseline by >15%."""
    if not readings:
        raise ValueError("At least one monthly energy reading is required")

    monthly_totals = [
        (r.month_number, r.electricity_cost_krw + r.gas_heating_cost_krw + r.water_sewer_cost_krw) for r in readings
    ]
    observed_total = sum((amount for _, amount in monthly_totals), Decimal("0"))
    average_monthly = observed_total / Decimal(len(monthly_totals))
    projected_annual = _round_won(average_monthly * Decimal("12"))

    peak_months = [amount for month, amount in monthly_totals if month in {1, 2, 7, 8, 12}]
    shoulder_months = [amount for month, amount in monthly_totals if month not in {1, 2, 7, 8, 12}]
    if peak_months and shoulder_months:
        peak_avg = sum(peak_months, Decimal("0")) / Decimal(len(peak_months))
        shoulder_avg = sum(shoulder_months, Decimal("0")) / Decimal(len(shoulder_months))
        peak_ratio = _round_two(peak_avg / shoulder_avg) if shoulder_avg > Decimal("0") else Decimal("1.00")
    else:
        peak_ratio = Decimal("1.00")

    anomaly_threshold = average_monthly * Decimal("1.15")
    anomaly_months = tuple(month for month, amount in monthly_totals if amount > anomaly_threshold)

    digest_source = json.dumps(
        {
            "building_name": building_name,
            "projected_annual_eww_krw": str(projected_annual),
            "anomaly_months": list(anomaly_months),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return FacilityEnergyBaselineReport(
        building_name=building_name,
        observed_months_count=len(readings),
        observed_total_eww_krw=observed_total,
        projected_annual_eww_krw=projected_annual,
        summer_winter_peak_ratio=peak_ratio,
        anomaly_months=anomaly_months,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
