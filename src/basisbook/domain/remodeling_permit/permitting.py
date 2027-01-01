# ---
# title: basisbook.domain.remodeling_permit.permitting
# description: '신축 10단계·리모델링 5분기 인허가 체크리스트·3단 총사업비(UC-20) 및 리모델링 5분기 판정(UC-46) 순수 엔진'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 직접 공사비만 보면 인허가 용역비, 법정 부담금, 6~18개월 착공 대기 브리지 대출 이자, 휴업 공헌이익 손실이
#   누락되므로 3단 총사업비와 리모델링 5분기 소급 보강 의무를 결정론적으로 산출한다.
# [동작] estimate_permitting_and_total_project_cost: 3단 총사업비(공사비 + 인허가/부담금 + 공기이자/휴업손실) 산출.
#   classify_remodeling_permit_branch: 단순마감/대수선/증축/상위군 용도변경/해체허가 5분기 판정 및 체크리스트 생성.
# [확인] tests/unit/test_stage2_field_domains.py 및 POST /api/v1/permitting/*.
# [한계] 최종 인허가 가부 및 구조·소방 보강 상세는 건축사·기술사·행정사 검토를 전제한다.

"""Pure stdlib 3-tier total project cost (UC-20) and 5-branch remodeling permit classifier (UC-46)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

_ONE_WON = Decimal("1")
_HUNDRED = Decimal("100")
_TWELVE_MONTHS = Decimal("12")

NEW_BUILD_10_STAGES: tuple[str, ...] = (
    "1. 사업부지 용도지역·지구단위·교육환경보호구역 사전검토",
    "2. 관광숙박업 사업계획승인(관광진흥법)",
    "3. 건축위원회 심의·교통영향평가·환경영향평가",
    "4. 건축허가 신청 및 소방·구조·에너지절약계획서 협의",
    "5. 착공신고 및 감리자 지정·안전관리계획 승인",
    "6. 지하 굴토·골조·내진·방화구획 시공 및 중간감리",
    "7. 기계·전기·소방·승강기 설비 시공 및 성능시험",
    "8. 사용승인(준공검사)·소방완비증명·승강기 완성검사",
    "9. 관광숙박업 등록 및 공중위생·식품접객업 영업신고",
    "10. 호텔 등급결정 신청(한국관광공사 1~5성급)",
)


class ProjectDeliveryTrack(StrEnum):
    """Top-level development path separating new construction from remodeling."""

    NEW_BUILD = "new_build"
    REMODELING = "remodeling"


class RemodelingBranchKind(StrEnum):
    """Five statutory Korean permitting branches for hotel remodeling (UC-46)."""

    MINOR_INTERIOR = "minor_interior"
    MAJOR_REPAIR_DAESUSEON = "major_repair_daesuseon"
    EXTENSION_JEUNGCHUK = "extension_jeungchuk"
    UPWARD_CHANGE_OF_USE = "upward_change_of_use"
    DEMOLITION_PERMIT = "demolition_permit"


@dataclass(frozen=True, slots=True)
class TotalProjectCostInput:
    """Inputs for 3-tier total project cost including bridge interest and closure margin loss (UC-20)."""

    project_name: str
    delivery_track: ProjectDeliveryTrack
    direct_and_indirect_construction_krw: Decimal
    design_and_supervision_fee_percent: Decimal = Decimal("7.5")
    statutory_levies_and_permits_krw: Decimal = Decimal("0")
    bridge_loan_principal_krw: Decimal = Decimal("0")
    bridge_loan_annual_interest_percent: Decimal = Decimal("6.5")
    waiting_and_construction_months: int = 12
    monthly_foregone_contribution_margin_krw: Decimal = Decimal("0")
    closure_months: int = 0


@dataclass(frozen=True, slots=True)
class TotalProjectCostReport:
    """3-tier total project cost breakdown and statutory permitting stage checklist (UC-20)."""

    project_name: str
    delivery_track: ProjectDeliveryTrack
    tier1_construction_cost_krw: Decimal
    tier2_design_permits_and_levies_krw: Decimal
    tier3_bridge_interest_krw: Decimal
    tier3_closure_margin_loss_krw: Decimal
    grand_total_project_cost_krw: Decimal
    permitting_checklist: tuple[str, ...]
    deterministic_hash_sha256: str


@dataclass(frozen=True, slots=True)
class RemodelingBranchInput:
    """Scope flags determining which of the 5 Korean remodeling permitting branches applies (UC-46)."""

    project_name: str
    changes_bearing_wall_or_fire_compartment: bool = False
    increases_floor_area_or_floors: bool = False
    changes_use_upward_to_lodging: bool = False
    requires_structural_demolition_permit: bool = False
    estimated_construction_krw: Decimal = Decimal("500000000")


@dataclass(frozen=True, slots=True)
class RemodelingBranchReport:
    """Classified remodeling permit branch, mandatory retroactive upgrades, and lead-time estimate (UC-46)."""

    project_name: str
    branch_kind: RemodelingBranchKind
    branch_label_ko: str
    mandatory_retroactive_upgrades: tuple[str, ...]
    estimated_permit_lead_months: int
    estimated_permit_and_design_fee_krw: Decimal
    handoff_checklist: tuple[str, ...]
    deterministic_hash_sha256: str


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def estimate_permitting_and_total_project_cost(input_data: TotalProjectCostInput) -> TotalProjectCostReport:
    """Compute 3-tier total project cost (construction + permits/levies + bridge interest & closure loss)."""
    if input_data.direct_and_indirect_construction_krw < Decimal("0"):
        raise ValueError("Construction cost must be non-negative")

    tier1 = _round_won(input_data.direct_and_indirect_construction_krw)
    design_fee = _round_won(tier1 * input_data.design_and_supervision_fee_percent / _HUNDRED)
    tier2 = design_fee + _round_won(input_data.statutory_levies_and_permits_krw)

    annual_interest = input_data.bridge_loan_principal_krw * (input_data.bridge_loan_annual_interest_percent / _HUNDRED)
    bridge_interest = _round_won(annual_interest * (Decimal(input_data.waiting_and_construction_months) / _TWELVE_MONTHS))
    closure_loss = _round_won(input_data.monthly_foregone_contribution_margin_krw * Decimal(input_data.closure_months))
    grand_total = tier1 + tier2 + bridge_interest + closure_loss

    checklist = (
        NEW_BUILD_10_STAGES
        if input_data.delivery_track == ProjectDeliveryTrack.NEW_BUILD
        else (
            "1. 건축물대장·위반건축물·구조·소방 현황 사전 실사",
            "2. 리모델링 5분기(단순/대수선/증축/상위군 용도변경/해체) 트랙 확정",
            "3. 건축사·구조기술사·소방기술사 협의 및 허가/신고 접수",
            "4. 공사 감리·방염·스프링클러·내진 소급 보강 시공",
            "5. 사용승인·소방완비증명 및 영업 변경신고",
        )
    )
    digest_source = json.dumps(
        {
            "project_name": input_data.project_name,
            "tier1": str(tier1),
            "tier2": str(tier2),
            "grand_total": str(grand_total),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return TotalProjectCostReport(
        project_name=input_data.project_name,
        delivery_track=input_data.delivery_track,
        tier1_construction_cost_krw=tier1,
        tier2_design_permits_and_levies_krw=tier2,
        tier3_bridge_interest_krw=bridge_interest,
        tier3_closure_margin_loss_krw=closure_loss,
        grand_total_project_cost_krw=grand_total,
        permitting_checklist=checklist,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )


def classify_remodeling_permit_branch(input_data: RemodelingBranchInput) -> RemodelingBranchReport:
    """Classify remodeling work into one of the 5 statutory Korean permitting branches."""
    if input_data.requires_structural_demolition_permit:
        branch = RemodelingBranchKind.DEMOLITION_PERMIT
        label = "분기 5 · 건축물관리법 해체허가 및 해체공사감리 대상"
        upgrades = ("해체계획서 작성·건축사/기술사 검토", "상주 또는 비상주 해체감리 지정", "인접지 안전·비산먼지 대책")
        lead_months = 4
        fee_rate = Decimal("0.08")
    elif input_data.changes_use_upward_to_lodging:
        branch = RemodelingBranchKind.UPWARD_CHANGE_OF_USE
        label = "분기 4 · 상위 시설군 용도변경(업무·근생 -> 숙박시설)"
        upgrades = (
            "현행 기준 내진성능평가 및 내진 보강 소급 적용",
            "스프링클러·자동화재탐지·방화구획 현행 소방 기준 소급 적용",
            "정화조·하수도원인자부담금 및 부설주차장 추가 산정",
            "교육환경보호구역(50m 절대 / 200m 상대) 심의",
        )
        lead_months = 8
        fee_rate = Decimal("0.10")
    elif input_data.increases_floor_area_or_floors:
        branch = RemodelingBranchKind.EXTENSION_JEUNGCHUK
        label = "분기 3 · 증축(연면적·층수 증가) 건축허가 대상"
        upgrades = ("구조안전확인 및 내진 보강 검토", "제로에너지건축물(ZEB) 5등급 대상 여부 확인", "부설주차장 추가 확보")
        lead_months = 6
        fee_rate = Decimal("0.09")
    elif input_data.changes_bearing_wall_or_fire_compartment:
        branch = RemodelingBranchKind.MAJOR_REPAIR_DAESUSEON
        label = "분기 2 · 대수선(내력벽·기둥·보·방화구획 변경) 허가 대상"
        upgrades = ("방화구획·피난계단 현행 기준 적합 검토", "구조기술사 안전확인", "사용승인 및 소방 변경 협의")
        lead_months = 4
        fee_rate = Decimal("0.07")
    else:
        branch = RemodelingBranchKind.MINOR_INTERIOR
        label = "분기 1 · 단순 실내 마감 교체(비구조 인테리어)"
        upgrades = ("실내 마감재 방염 성능 확인(소방시설법)", "경미한 공사 면허 예외 및 산안비(2천만 이상) 확인")
        lead_months = 1
        fee_rate = Decimal("0.03")

    estimated_fee = _round_won(input_data.estimated_construction_krw * fee_rate)
    handoff = (
        "건축사: 허가·신고 도면 및 법규 적합성 최종 검토",
        "기술사: 구조·소방·기계·전기 보강 적정성 검토",
        "행정사: 관광숙박업·위생업 변경 등록 절차 검토",
    )
    digest_source = json.dumps(
        {
            "project_name": input_data.project_name,
            "branch": branch.value,
            "estimated_fee": str(estimated_fee),
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")

    return RemodelingBranchReport(
        project_name=input_data.project_name,
        branch_kind=branch,
        branch_label_ko=label,
        mandatory_retroactive_upgrades=upgrades,
        estimated_permit_lead_months=lead_months,
        estimated_permit_and_design_fee_krw=estimated_fee,
        handoff_checklist=handoff,
        deterministic_hash_sha256=hashlib.sha256(digest_source).hexdigest(),
    )
