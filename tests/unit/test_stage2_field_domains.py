#!/usr/bin/env python3
# ---
# title: tests.unit.test_stage2_field_domains
# description: '2단계 고용·노무(UC-23·24·41·42), 시설관리(UC-18·19·43·44), 인허가·조례·면허/산안비(UC-20·21·45·46) 결정론·반증 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 2단계 12개 현장 운영·시설·건축 인허가 유즈케이스의 법령 임계치, 2026~2033 연금 인상,
#   ISO 15686-5 LCC, 미등록 지자체 Fail-Closed 차단, 분할발주 면허 위반 탐지를 검증한다.
# [동작] 입력: 익명 인원·설비·에너지·공사·지자체 픽스처 -> 처리: 3개 도메인 패키지 엔진 호출 -> 출력: unittest PASS/FAIL.
# [확인] PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v.
# [한계] 실제 인허가·노무·안전진단 법적 확정은 해당 국가 전문자격사가 최종 검토한다.

"""Unit and falsification tests for Stage 2 labor_hr_kr, facility_mgmt, and remodeling_permit domains."""

from __future__ import annotations

import sys
import unittest
from decimal import Decimal
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[2] / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from basisbook.domain.facility_mgmt import (  # noqa: E402
    BuildingFacilityProfile,
    CapexCandidateProject,
    EnergyMonthlyReading,
    EquipmentLccInput,
    audit_statutory_facility_obligations,
    compare_equipment_lifecycle_cost,
    forecast_seasonal_energy_baseline,
    rank_multiyear_capex_projects,
)
from basisbook.domain.labor_hr_kr import (  # noqa: E402
    AnonymousWageGroupInput,
    ContractorComplianceInput,
    HeadcountThresholdInput,
    ShiftAndDailyWorkerInput,
    audit_outsourcing_dispatch_risk,
    audit_shift_e9_and_daily_workers,
    evaluate_headcount_thresholds_and_levy,
    project_korea_payroll_2026_to_2033,
)
from basisbook.domain.remodeling_permit import (  # noqa: E402
    ConstructionLicenseAuditInput,
    ProjectDeliveryTrack,
    RegionalOrdinanceInput,
    RemodelingBranchInput,
    RemodelingBranchKind,
    TotalProjectCostInput,
    audit_construction_overhead_and_license,
    classify_remodeling_permit_branch,
    estimate_permitting_and_total_project_cost,
    evaluate_regional_ordinance_and_site_risks,
)


class TestStage2FieldDomains(unittest.TestCase):
    """Verify Stage 2 labor, facility management, and remodeling permitting invariants."""

    def test_uc23_24_41_42_korea_labor_hr_engines(self) -> None:
        proj = project_korea_payroll_2026_to_2033(
            (AnonymousWageGroupInput("FRONT", 20, Decimal("3200000"), Decimal("300000"), Decimal("10")),)
        )
        self.assertEqual(len(proj.annual_rows), 8)
        self.assertEqual(proj.annual_rows[0].pension_employer_rate_percent, Decimal("4.75"))
        self.assertEqual(proj.annual_rows[-1].pension_employer_rate_percent, Decimal("6.50"))
        self.assertGreater(proj.cumulative_pension_step_up_cost_krw, Decimal("0"))
        self.assertGreater(proj.ordinary_wage_annual_overtime_impact_krw, Decimal("0"))

        shift = audit_shift_e9_and_daily_workers(
            ShiftAndDailyWorkerInput(
                posts_requiring_24h_coverage=2,
                e9_foreign_worker_count=4,
                daily_worker_count=10,
                daily_worker_days_per_month=10,
                daily_wage_krw=Decimal("200000"),
                construction_contract_amount_krw=Decimal("6000000000"),
            )
        )
        self.assertEqual(shift.required_shift_headcount_fte, Decimal("9.50"))
        self.assertTrue(shift.daily_worker_triggers_pension_health_insurance)
        self.assertTrue(shift.retirement_mutual_aid_required)
        self.assertEqual(shift.retirement_mutual_aid_monthly_krw, Decimal("870000"))

        thresholds = evaluate_headcount_thresholds_and_levy(HeadcountThresholdInput(120, 0))
        self.assertEqual(thresholds.disability_mandatory_quota_count, 3)
        self.assertEqual(thresholds.monthly_disability_levy_krw, Decimal("6470640"))

        dispatch = audit_outsourcing_dispatch_risk(
            ContractorComplianceInput(
                vendor_scope_name="객실 하우스키핑 외주",
                outsourced_headcount=15,
                current_annual_contract_fee_krw=Decimal("540000000"),
                estimated_direct_hire_annual_cost_per_person_krw=Decimal("42000000"),
                principal_gives_direct_task_orders=True,
                principal_controls_shift_and_attendance=True,
                mixed_team_with_direct_employees=True,
            )
        )
        self.assertEqual(dispatch.risk_level, "CRITICAL_ILLEGAL_DISPATCH_RISK")
        self.assertEqual(dispatch.annual_cost_delta_if_converted_krw, Decimal("90000000"))

    def test_uc18_19_43_44_facility_management_engines(self) -> None:
        statutory = audit_statutory_facility_obligations(
            BuildingFacilityProfile("코랄 타워", Decimal("12000"), 18, Decimal("1200"), 2, 4, True, 12)
        )
        self.assertEqual(statutory.total_obligations_count, 6)
        self.assertGreater(statutory.annual_p0_safety_floor_cost_krw, Decimal("80000000"))

        lcc = compare_equipment_lifecycle_cost(
            EquipmentLccInput(
                equipment_name="중앙 냉동기 300RT",
                horizon_years=15,
                discount_rate_percent=Decimal("6.0"),
                keep_annual_energy_cost_krw=Decimal("95000000"),
                keep_annual_maintenance_krw=Decimal("18000000"),
                keep_major_overhaul_cost_krw=Decimal("70000000"),
                keep_major_overhaul_year=3,
                replace_initial_capex_krw=Decimal("220000000"),
                replace_annual_energy_cost_krw=Decimal("58000000"),
                replace_annual_maintenance_krw=Decimal("6000000"),
            )
        )
        self.assertEqual(lcc.recommended_strategy, "REPLACE_PROACTIVELY")
        self.assertGreater(lcc.net_npv_savings_from_replace_krw, Decimal("0"))

        energy = forecast_seasonal_energy_baseline(
            "코랄 타워",
            (
                EnergyMonthlyReading(4, Decimal("70"), Decimal("18000000"), Decimal("4000000"), Decimal("3000000")),
                EnergyMonthlyReading(5, Decimal("72"), Decimal("19000000"), Decimal("3500000"), Decimal("3200000")),
                EnergyMonthlyReading(8, Decimal("88"), Decimal("35000000"), Decimal("2500000"), Decimal("4500000")),
            ),
        )
        self.assertIn(8, energy.anomaly_months)
        self.assertGreater(energy.summer_winter_peak_ratio, Decimal("1.5"))

        ranking = rank_multiyear_capex_projects(
            (
                CapexCandidateProject("CAP-LED", "전관 LED 전환", Decimal("50000000"), (Decimal("22000000"),) * 5),
                CapexCandidateProject("CAP-CHILLER", "냉동기 교체", Decimal("220000000"), (Decimal("48000000"),) * 8),
            )
        )
        self.assertEqual(len(ranking.ranked_projects), 2)
        self.assertEqual(ranking.ranked_projects[0].rank, 1)
        self.assertGreater(ranking.ranked_projects[0].irr_percent, Decimal("10.0"))

    def test_uc20_21_45_46_remodeling_permit_engines(self) -> None:
        tpc = estimate_permitting_and_total_project_cost(
            TotalProjectCostInput(
                project_name="오피스->호텔 전환",
                delivery_track=ProjectDeliveryTrack.REMODELING,
                direct_and_indirect_construction_krw=Decimal("3000000000"),
                statutory_levies_and_permits_krw=Decimal("180000000"),
                bridge_loan_principal_krw=Decimal("2000000000"),
                waiting_and_construction_months=12,
                monthly_foregone_contribution_margin_krw=Decimal("80000000"),
                closure_months=6,
            )
        )
        self.assertEqual(tpc.tier3_bridge_interest_krw, Decimal("130000000"))
        self.assertEqual(tpc.tier3_closure_margin_loss_krw, Decimal("480000000"))

        seoul = evaluate_regional_ordinance_and_site_risks(
            RegionalOrdinanceInput("SEOUL", Decimal("3000"), Decimal("50"), 250)
        )
        jeju = evaluate_regional_ordinance_and_site_risks(
            RegionalOrdinanceInput("JEJU", Decimal("3000"), Decimal("50"), 40)
        )
        unregistered = evaluate_regional_ordinance_and_site_risks(
            RegionalOrdinanceInput("UNREGISTERED_CITY", Decimal("3000"), Decimal("50"), 300)
        )
        self.assertTrue(seoul.is_verified_municipality)
        self.assertGreater(jeju.estimated_sewerage_levy_krw, seoul.estimated_sewerage_levy_krw * Decimal("2"))
        self.assertIn("SCHOOL_ABSOLUTE_ZONE_HOTEL_PROHIBITED", jeju.blocking_or_risk_flags)
        self.assertFalse(unregistered.is_verified_municipality)
        self.assertIn("UNREGISTERED_MUNICIPALITY_FAIL_CLOSED", unregistered.blocking_or_risk_flags)

        split_audit = audit_construction_overhead_and_license(
            ConstructionLicenseAuditInput(
                contract_name="분할 발주 인테리어",
                is_general_construction=False,
                material_and_direct_labor_base_krw=Decimal("12000000"),
                direct_labor_cost_krw=Decimal("5000000"),
                linked_split_contracts_total_krw=Decimal("10000000"),
            )
        )
        self.assertTrue(split_audit.license_required)
        self.assertTrue(split_audit.split_order_violation_suspected)
        self.assertTrue(split_audit.osha_safety_cost_applicable)

        gas_audit = audit_construction_overhead_and_license(
            ConstructionLicenseAuditInput("소규모 가스 배관", False, Decimal("5000000"), Decimal("2000000"), Decimal("0"), "gas")
        )
        self.assertTrue(gas_audit.license_required)

        branch = classify_remodeling_permit_branch(
            RemodelingBranchInput("오피스 용도변경", changes_use_upward_to_lodging=True)
        )
        self.assertEqual(branch.branch_kind, RemodelingBranchKind.UPWARD_CHANGE_OF_USE)


if __name__ == "__main__":
    unittest.main()
