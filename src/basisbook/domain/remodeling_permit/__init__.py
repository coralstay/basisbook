# ---
# title: basisbook.domain.remodeling_permit
# description: '신축 10단계·리모델링 5분기 인허가·3단 총사업비(UC-20·46), 지자체 조례 팩·위반건축/생숙 실사(UC-21), 면허 예외·2025 산안비·건설 산재 감사(UC-45) 순수 도메인 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 신축·리모델링 직접 공사비 외에 인허가·부담금·공기이자·휴업 공헌이익 손실, 지자체 조례 편차,
#   경미한 공사 면허 예외 및 2025 산안비·건설 산재 제비율을 결정론적으로 통합 계산한다.
# [동작] permitting 및 ordinance_and_audit 모듈의 모델과 엔진 함수를 공개한다.
# [확인] tests/unit/test_stage2_field_domains.py.
# [한계] 인허가 실시설계·구조계산·행정대행 확정은 건축사·기술사·행정사 검토 영역이다.

"""Pure stdlib permitting, 3-tier total project cost, municipal ordinances, and construction license/OSHA audit."""

from basisbook.domain.remodeling_permit.ordinance_and_audit import (
    ConstructionLicenseAuditInput,
    ConstructionLicenseAuditReport,
    RegionalOrdinanceInput,
    RegionalOrdinanceReport,
    audit_construction_overhead_and_license,
    evaluate_regional_ordinance_and_site_risks,
)
from basisbook.domain.remodeling_permit.permitting import (
    ProjectDeliveryTrack,
    RemodelingBranchInput,
    RemodelingBranchKind,
    RemodelingBranchReport,
    TotalProjectCostInput,
    TotalProjectCostReport,
    classify_remodeling_permit_branch,
    estimate_permitting_and_total_project_cost,
)

__all__ = [
    "ConstructionLicenseAuditInput",
    "ConstructionLicenseAuditReport",
    "ProjectDeliveryTrack",
    "RegionalOrdinanceInput",
    "RegionalOrdinanceReport",
    "RemodelingBranchInput",
    "RemodelingBranchKind",
    "RemodelingBranchReport",
    "TotalProjectCostInput",
    "TotalProjectCostReport",
    "audit_construction_overhead_and_license",
    "classify_remodeling_permit_branch",
    "estimate_permitting_and_total_project_cost",
    "evaluate_regional_ordinance_and_site_risks",
]
