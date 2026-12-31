#!/usr/bin/env python3
# ---
# title: scripts.run_hotel_budget_demo
# description: '호텔 운영 조달(P0/P1 분리)과 호텔 객실 리모델링 일위대가(2026 공표 노임·조달청 제비율)를 단일 예산 안에서 다중 선택 배낭 최적화하는 데모 CLI'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 호텔 월 예산 상한(예: 4,000만 원) 안에서 필수 P0(안전·객실 가동) 선배정, 무증빙 P0 강등,
#   최소 수량 분리, 호텔 객실 리모델링 일위대가 적산, 잔여 예산 배낭 최적화가 어떻게 결합되는지 즉시 확인한다.
# [동작] 입력: [--budget-krw 40000000] ->
#   처리: 호텔 객실 리모델링 2개 등급 일위대가 산출 + 호텔 운영 구매 요청 5건 조합 -> optimize_budget_allocation 실행 ->
#   출력: 마크다운 예산 배분안 표준출력 및 종료 코드 0.
# [확인] make demo-hotel-budget-knapsack 또는 PYTHONPATH=src python3 -B scripts/run_hotel_budget_demo.py.
# [한계] 리모델링 투입 품(worker_days)은 예시 수치이며 공식 표준품셈 정형(CSV/TSV/JSON/YAML) 단가표 적재 전까지 승인 대기로 표시된다.

"""Runnable hotel operations + remodeling budget optimization CLI demonstration."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = REPOSITORY_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from basisbook.domain.budget_optimizer.models import (  # noqa: E402
    BudgetDomainScope,
    BudgetRequestItem,
    ItemValueScores,
    MandatoryJustificationKind,
    ProcurementOption,
)
from basisbook.domain.budget_optimizer.optimizer import (  # noqa: E402
    optimize_budget_allocation,
    render_budget_plan_markdown,
)
from basisbook.domain.remodeling.composite_unit_price import (  # noqa: E402
    CompositeRateRecipe,
    ExpenseComponentInput,
    LaborComponentInput,
    MaterialComponentInput,
    RemodelingProjectLine,
    compute_remodeling_estimate,
    remodeling_summary_to_procurement_option,
)
from basisbook.domain.remodeling.korea_public_rates import PpsConstructionOverheadPolicy  # noqa: E402


def _build_remodeling_options() -> tuple[ProcurementOption, ProcurementOption]:
    pps_policy = PpsConstructionOverheadPolicy(
        policy_id="pps-2026-h2",
        policy_label="조달청 2026 건축공사 제비율",
        effective_date=date(2026, 9, 1),
    )
    wall_paint_recipe = CompositeRateRecipe(
        recipe_id="DEMO-WALL-PAINT",
        work_item_name="객실 벽체 바탕처리 및 친환경 수성도장 (예시 품셈)",
        work_category="도장공사",
        unit_name="m2",
        materials=(MaterialComponentInput("친환경 수성페인트·퍼티", Decimal("1.0"), Decimal("8500"), Decimal("5")),),
        labors=(LaborComponentInput("painter", Decimal("0.045"), Decimal("10")),),
        expenses=(ExpenseComponentInput("보양·공구손료", Decimal("1500"), Decimal("2")),),
        source_reference="대한건설협회 2026 하반기 도장공 268,225원 + 예시 품셈",
        is_verified_official_pumsem=False,
    )
    bath_tile_recipe = CompositeRateRecipe(
        recipe_id="DEMO-BATH-TILE",
        work_item_name="객실 욕실 방수 및 자기질 타일 시공 (예시 품셈)",
        work_category="방수·타일공사",
        unit_name="m2",
        materials=(MaterialComponentInput("자기질 타일·방수재", Decimal("1.0"), Decimal("46000"), Decimal("5")),),
        labors=(
            LaborComponentInput("waterproofer", Decimal("0.06"), Decimal("0")),
            LaborComponentInput("tiler", Decimal("0.15"), Decimal("10")),
            LaborComponentInput("common_laborer", Decimal("0.08"), Decimal("0")),
        ),
        expenses=(ExpenseComponentInput("폐기물 반출·공구손료", Decimal("4000"), Decimal("3")),),
        source_reference="대한건설협회 2026 하반기 타일공 294,379원 · 방수공 233,163원 + 예시 품셈",
        is_verified_official_pumsem=False,
    )
    partial_refresh = compute_remodeling_estimate(
        "RM-PARTIAL-5F",
        "5층 6실 도장 부분 리프레시",
        (RemodelingProjectLine("RM-1", "5층 6실 벽체", wall_paint_recipe, Decimal("320")),),
        pps_policy,
        closed_room_count=6,
        average_daily_room_revenue_krw=Decimal("160000"),
        construction_days=3,
    )
    full_bath_and_wall = compute_remodeling_estimate(
        "RM-FULL-5F",
        "5층 6실 도장 + 욕실 타일·방수 리모델링",
        (
            RemodelingProjectLine("RM-1", "5층 6실 벽체", wall_paint_recipe, Decimal("320")),
            RemodelingProjectLine("RM-2", "5층 6실 욕실", bath_tile_recipe, Decimal("110")),
        ),
        pps_policy,
        closed_room_count=6,
        average_daily_room_revenue_krw=Decimal("160000"),
        construction_days=7,
    )
    return (
        remodeling_summary_to_procurement_option(
            partial_refresh,
            option_id="rm-5f-partial",
            option_label="부분 리프레시 (벽체 도장)",
            value_multiplier=Decimal("0.82"),
        ),
        remodeling_summary_to_procurement_option(
            full_bath_and_wall,
            option_id="rm-5f-full",
            option_label="전체 리모델링 (도장+욕실 방수/타일)",
            value_multiplier=Decimal("1.00"),
        ),
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Run hotel operational procurement + remodeling budget optimization demo."""
    parser = argparse.ArgumentParser(description="Run hotel operations and remodeling budget optimization demo.")
    parser.add_argument("--budget-krw", default="40000000", help="Available total budget in KRW")
    parsed_args = parser.parse_args(argv)

    rm_partial_opt, rm_full_opt = _build_remodeling_options()
    requests = (
        BudgetRequestItem(
            request_id="OPS-01",
            department="객실팀",
            domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
            title="객실 린넨·어메니티 월간 보충 (최소 필수분 + 성수기 여유분)",
            value_scores=ItemValueScores(Decimal("70"), Decimal("90"), Decimal("85"), Decimal("95")),
            mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
            mandatory_evidence_summary="익월 예약 점유율 88% 기준 안전재고 미달 200실분 즉시 필요",
            minimum_mandatory_option=ProcurementOption("ops-01-min", "최소 필수 안전재고분", Decimal("8000000")),
            discretionary_options=(ProcurementOption("ops-01-buf", "성수기 예비 여유분 추가", Decimal("4000000"), Decimal("0.75")),),
        ),
        BudgetRequestItem(
            request_id="OPS-02",
            department="시설팀",
            domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
            title="소방 감지기 및 비상유도등 법정 교체",
            value_scores=ItemValueScores(Decimal("60"), Decimal("80"), Decimal("100"), Decimal("90")),
            mandatory_justification=MandatoryJustificationKind.SAFETY_OR_LAW,
            mandatory_evidence_summary="소방시설 자체점검 지적서 #2026-12 시정기한 14일 이내",
            minimum_mandatory_option=ProcurementOption("ops-02-law", "법정 시정 필수분", Decimal("5500000")),
        ),
        BudgetRequestItem(
            request_id="OPS-03",
            department="인사·객실팀",
            domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
            title="연말 성수기 하우스키핑 외주 인력 추가 투입",
            value_scores=ItemValueScores(Decimal("85"), Decimal("92"), Decimal("98"), Decimal("80")),
            mandatory_justification=MandatoryJustificationKind.CONTRACTED_BOOKING,
            mandatory_evidence_summary="확정 예약 객실 95% 구간 체크인 회전 시간 충족 인력 18인·일",
            minimum_mandatory_option=ProcurementOption("ops-03-staff", "성수기 필수 인력", Decimal("4500000")),
        ),
        BudgetRequestItem(
            request_id="RM-01",
            department="시설·리모델링",
            domain_scope=BudgetDomainScope.HOTEL_REMODELING,
            title="5층 디럭스 6실 리모델링 (2026 대한건설협회 노임·조달청 제비율 적용)",
            value_scores=ItemValueScores(Decimal("90"), Decimal("95"), Decimal("70"), Decimal("50")),
            discretionary_options=(rm_partial_opt, rm_full_opt),
            uncertainty_penalty_points=Decimal("5"),
            target_guest_segment="family_and_couple",
        ),
        BudgetRequestItem(
            request_id="OPS-04",
            department="식음팀",
            domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
            title="조식 뷔페 커피머신 증설 (증빙 없이 P0 신청 -> 자동 P1 강등 시연)",
            value_scores=ItemValueScores(Decimal("75"), Decimal("85"), Decimal("75"), Decimal("45")),
            mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
            mandatory_evidence_summary="",
            minimum_mandatory_option=ProcurementOption("ops-04-coffee", "업소용 에스프레소 머신", Decimal("9000000")),
        ),
        BudgetRequestItem(
            request_id="OPS-05",
            department="시설팀",
            domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
            title="객실 공용부 LED 절전 센서 교체 (월 광열비 절감)",
            value_scores=ItemValueScores(Decimal("92"), Decimal("55"), Decimal("60"), Decimal("40")),
            discretionary_options=(ProcurementOption("ops-05-led", "LED 절전 교체", Decimal("6000000")),),
        ),
    )
    plan = optimize_budget_allocation(
        "HOTEL-2026-Q1",
        "호텔 월간 조달·인력·리모델링 통합 예산 배분",
        Decimal(parsed_args.budget_krw),
        requests,
        budget_bucket_krw=Decimal("100000"),
    )
    print(render_budget_plan_markdown(plan))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
