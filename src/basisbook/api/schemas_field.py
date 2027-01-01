# ---
# title: basisbook.api.schemas_field
# description: '2단계 고용·노무(labor_hr_kr)·시설관리(facility_mgmt)·인허가/조례(remodeling_permit) 12개 엔드포인트용 Pydantic 2 엄격 스키마'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 2단계 12종 엔드포인트 입력을 extra=forbid 및 Decimal 정밀도로 엄격 검증해 익명 노무·설비·인허가 계산의 안전 경계를 고정한다.
# [동작] 입력: HTTP JSON 본문 -> 처리: Pydantic 2 검증 -> 출력: 2단계 도메인 엔진용 타입 안전 요청 모델.
# [확인] tests/unit/test_stage2_field_domains.py 및 OpenAPI 스키마 생성.
# [한계] 개인식별정보 차단은 앞단 privacy_guard 미들웨어가 HTTP 422로 선행 처리한다.

"""Strict Pydantic 2 schemas for Stage 2 labor, facility management, and permitting endpoints."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from basisbook.domain.remodeling_permit.permitting import ProjectDeliveryTrack


class AnonymousWageGroupApiSchema(BaseModel):
    """Anonymous aggregate wage band (UC-23)."""

    model_config = ConfigDict(extra="forbid")
    group_code: str = Field(..., min_length=1, max_length=64)
    headcount: int = Field(..., ge=0, le=50_000)
    average_monthly_base_wage_krw: Decimal = Field(..., ge=Decimal("0"))
    monthly_fixed_bonus_ordinary_wage_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    monthly_overtime_hours_per_person: Decimal = Field(default=Decimal("0"), ge=Decimal("0"), le=Decimal("200"))


class PayrollProjectionApiRequest(BaseModel):
    """2026-2033 National Pension & ordinary wage projection request (UC-23)."""

    model_config = ConfigDict(extra="forbid")
    start_year: int = Field(default=2026, ge=2026, le=2035)
    end_year: int = Field(default=2033, ge=2026, le=2035)
    groups: list[AnonymousWageGroupApiSchema] = Field(..., min_length=1, max_length=50)


class ShiftAndDailyWorkerApiRequest(BaseModel):
    """4-crew 3-shift, E-9 foreign worker, and daily worker audit request (UC-24)."""

    model_config = ConfigDict(extra="forbid")
    posts_requiring_24h_coverage: int = Field(..., ge=0, le=500)
    e9_foreign_worker_count: int = Field(default=0, ge=0, le=1000)
    e9_monthly_overhead_per_worker_krw: Decimal = Field(default=Decimal("420000"), ge=Decimal("0"))
    daily_worker_count: int = Field(default=0, ge=0, le=5000)
    daily_worker_days_per_month: int = Field(default=0, ge=0, le=31)
    daily_wage_krw: Decimal = Field(default=Decimal("180000"), ge=Decimal("0"))
    construction_contract_amount_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    is_public_construction: bool = False


class HeadcountThresholdApiRequest(BaseModel):
    """8-step headcount thresholds and 5-band disability levy request (UC-41)."""

    model_config = ConfigDict(extra="forbid")
    regular_worker_count: int = Field(..., ge=0, le=100_000)
    hired_disabled_worker_count: int = Field(default=0, ge=0, le=10_000)


class ContractorComplianceApiRequest(BaseModel):
    """Outsourced housekeeping/facility illegal-dispatch pre-audit request (UC-42)."""

    model_config = ConfigDict(extra="forbid")
    vendor_scope_name: str = Field(..., min_length=1, max_length=160)
    outsourced_headcount: int = Field(..., ge=1, le=10_000)
    current_annual_contract_fee_krw: Decimal = Field(..., ge=Decimal("0"))
    estimated_direct_hire_annual_cost_per_person_krw: Decimal = Field(..., ge=Decimal("0"))
    principal_gives_direct_task_orders: bool = False
    principal_controls_shift_and_attendance: bool = False
    mixed_team_with_direct_employees: bool = False
    principal_supplies_all_tools_and_consumables: bool = False
    vendor_lacks_onsite_supervisor: bool = False


class FacilityStatutoryAuditApiRequest(BaseModel):
    """Building profile for 6+ statutory safety inspections and annual P0 floor cost (UC-18)."""

    model_config = ConfigDict(extra="forbid")
    building_name: str = Field(..., min_length=1, max_length=160)
    gross_floor_area_sqm: Decimal = Field(..., gt=Decimal("0"))
    floors_above_ground: int = Field(..., ge=1, le=200)
    electrical_capacity_kw: Decimal = Field(..., ge=Decimal("0"))
    cooling_tower_count: int = Field(default=0, ge=0, le=50)
    elevator_count: int = Field(default=0, ge=0, le=100)
    has_sprinkler_system: bool = True
    building_age_years: int = Field(default=10, ge=0, le=150)


class EquipmentLccApiRequest(BaseModel):
    """ISO 15686-5 15-30 year repair-vs-replace equipment LCC request (UC-19)."""

    model_config = ConfigDict(extra="forbid")
    equipment_name: str = Field(..., min_length=1, max_length=160)
    horizon_years: int = Field(default=15, ge=1, le=40)
    discount_rate_percent: Decimal = Field(default=Decimal("6.0"), ge=Decimal("0"), le=Decimal("30"))
    keep_annual_energy_cost_krw: Decimal = Field(..., ge=Decimal("0"))
    keep_annual_maintenance_krw: Decimal = Field(..., ge=Decimal("0"))
    keep_major_overhaul_cost_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    keep_major_overhaul_year: int = Field(default=5, ge=0, le=40)
    replace_initial_capex_krw: Decimal = Field(..., gt=Decimal("0"))
    replace_annual_energy_cost_krw: Decimal = Field(..., ge=Decimal("0"))
    replace_annual_maintenance_krw: Decimal = Field(..., ge=Decimal("0"))
    replace_salvage_value_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))


class EnergyReadingApiSchema(BaseModel):
    """Single CMMS/BEMS monthly utility reading (UC-43)."""

    model_config = ConfigDict(extra="forbid")
    month_number: int = Field(..., ge=1, le=12)
    occupancy_percent: Decimal = Field(..., ge=Decimal("0"), le=Decimal("100"))
    electricity_cost_krw: Decimal = Field(..., ge=Decimal("0"))
    gas_heating_cost_krw: Decimal = Field(..., ge=Decimal("0"))
    water_sewer_cost_krw: Decimal = Field(..., ge=Decimal("0"))


class FacilityEnergyBaselineApiRequest(BaseModel):
    """Seasonal USALI EWW energy baseline and anomaly forecast request (UC-43)."""

    model_config = ConfigDict(extra="forbid")
    building_name: str = Field(..., min_length=1, max_length=160)
    readings: list[EnergyReadingApiSchema] = Field(..., min_length=1, max_length=36)


class CapexProjectApiSchema(BaseModel):
    """Single multi-year CAPEX project candidate (UC-44)."""

    model_config = ConfigDict(extra="forbid")
    project_id: str = Field(..., min_length=1, max_length=64)
    project_name: str = Field(..., min_length=1, max_length=160)
    initial_capex_krw: Decimal = Field(..., gt=Decimal("0"))
    annual_net_cash_inflows_krw: list[Decimal] = Field(..., min_length=1, max_length=30)


class CapexRankingApiRequest(BaseModel):
    """Multi-year CAPEX NPV/IRR/Yield-on-Cost ranking request (UC-44)."""

    model_config = ConfigDict(extra="forbid")
    discount_rate_percent: Decimal = Field(default=Decimal("7.0"), ge=Decimal("0"), le=Decimal("30"))
    projects: list[CapexProjectApiSchema] = Field(..., min_length=1, max_length=50)


class TotalProjectCostApiRequest(BaseModel):
    """3-tier total project cost and permitting checklist request (UC-20)."""

    model_config = ConfigDict(extra="forbid")
    project_name: str = Field(..., min_length=1, max_length=160)
    delivery_track: ProjectDeliveryTrack = ProjectDeliveryTrack.REMODELING
    direct_and_indirect_construction_krw: Decimal = Field(..., ge=Decimal("0"))
    design_and_supervision_fee_percent: Decimal = Field(default=Decimal("7.5"), ge=Decimal("0"), le=Decimal("25"))
    statutory_levies_and_permits_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    bridge_loan_principal_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    bridge_loan_annual_interest_percent: Decimal = Field(default=Decimal("6.5"), ge=Decimal("0"), le=Decimal("30"))
    waiting_and_construction_months: int = Field(default=12, ge=0, le=60)
    monthly_foregone_contribution_margin_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    closure_months: int = Field(default=0, ge=0, le=60)


class RegionalOrdinanceApiRequest(BaseModel):
    """Municipal ordinance pack and site-risk audit request (UC-21)."""

    model_config = ConfigDict(extra="forbid")
    municipality_code: str = Field(..., min_length=1, max_length=40)
    gross_floor_area_sqm: Decimal = Field(..., gt=Decimal("0"))
    estimated_daily_sewage_tons: Decimal = Field(..., ge=Decimal("0"))
    distance_to_nearest_school_meters: int = Field(..., ge=0, le=50_000)
    is_new_build_or_extension: bool = True
    has_illegal_building_violation: bool = False
    is_residence_lodging_facility: bool = False
    lease_deposit_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    monthly_rent_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))


class ConstructionLicenseAuditApiRequest(BaseModel):
    """Minor-works license exemption, split-order, 2025 OSHA, and workers' comp audit request (UC-45)."""

    model_config = ConfigDict(extra="forbid")
    contract_name: str = Field(..., min_length=1, max_length=160)
    is_general_construction: bool = False
    material_and_direct_labor_base_krw: Decimal = Field(..., ge=Decimal("0"))
    direct_labor_cost_krw: Decimal = Field(..., ge=Decimal("0"))
    linked_split_contracts_total_krw: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    trade_code: str = Field(default="interior_finish", min_length=1, max_length=64)


class RemodelingBranchApiRequest(BaseModel):
    """5-branch remodeling permitting classification request (UC-46)."""

    model_config = ConfigDict(extra="forbid")
    project_name: str = Field(..., min_length=1, max_length=160)
    changes_bearing_wall_or_fire_compartment: bool = False
    increases_floor_area_or_floors: bool = False
    changes_use_upward_to_lodging: bool = False
    requires_structural_demolition_permit: bool = False
    estimated_construction_krw: Decimal = Field(default=Decimal("500000000"), ge=Decimal("0"))
