# ---
# title: basisbook.domain.facility_mgmt
# description: '6대+ 법정 안전점검 P0 바닥원가(UC-18), ISO 55001 15~30년 LCC(UC-19), 에너지 EWW(UC-43), 다년 CAPEX 순위(UC-44) 순수 도메인 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 시설 법정 안전점검 P0 바닥원가, 15~30년 설비 생애주기비용(LCC), 계절 에너지 예측,
#   다년 CAPEX 투자 순위를 단기 1년 배낭 최적화와 분리해 결정론적으로 산출한다.
# [동작] statutory_and_energy 및 lcc_and_capex 모듈의 모델과 엔진 함수를 공개한다.
# [확인] tests/unit/test_stage2_field_domains.py.
# [한계] 실제 안전진단·설계 확정은 안전진단전문기관·기술사·소방시설관리사 영역이다.

"""Pure stdlib facility statutory safety audit, ISO 55001 LCC, energy baseline, and multi-year CAPEX ranking."""

from basisbook.domain.facility_mgmt.lcc_and_capex import (
    CapexCandidateProject,
    CapexProjectScore,
    CapexRankingReport,
    EquipmentLccComparisonReport,
    EquipmentLccInput,
    compare_equipment_lifecycle_cost,
    rank_multiyear_capex_projects,
)
from basisbook.domain.facility_mgmt.statutory_and_energy import (
    BuildingFacilityProfile,
    EnergyMonthlyReading,
    FacilityEnergyBaselineReport,
    FacilityStatutoryAuditReport,
    StatutoryObligationItem,
    audit_statutory_facility_obligations,
    forecast_seasonal_energy_baseline,
)

__all__ = [
    "BuildingFacilityProfile",
    "CapexCandidateProject",
    "CapexProjectScore",
    "CapexRankingReport",
    "EnergyMonthlyReading",
    "EquipmentLccComparisonReport",
    "EquipmentLccInput",
    "FacilityEnergyBaselineReport",
    "FacilityStatutoryAuditReport",
    "StatutoryObligationItem",
    "audit_statutory_facility_obligations",
    "compare_equipment_lifecycle_cost",
    "forecast_seasonal_energy_baseline",
    "rank_multiyear_capex_projects",
]
