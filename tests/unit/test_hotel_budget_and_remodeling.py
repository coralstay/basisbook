#!/usr/bin/env python3
# ---
# title: tests.unit.test_hotel_budget_and_remodeling
# description: '호텔 운영 P0/P1 분리·다중 선택 배낭 전수 대조·호텔 리모델링 일위대가 및 2026 조달청 제비율 단위 테스트(TEST-101~TEST-108)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] docs/requirements/hotel-ops-and-remodeling-srs.md의 기능·비기능 요구사항(FR-101~FR-106, NFR-101~NFR-102)을
#   전수 부분집합 대조, 2026 공표 노임·사회보험료 정확 계산, 20항목 성능 상한(<250ms)으로 자동 반증 검증한다.
# [동작] 입력: 호텔 운영·리모델링 합성 구매 요청 및 일위대가 레시피 ->
#   처리: optimize_budget_allocation, compute_remodeling_estimate, 브루트포스 전수 탐색 비교 실행 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_hotel_budget_and_remodeling.py -v.
# [한계] 공식 표준품셈 정형(CSV/JSON/YAML) 테이블 일괄 적재는 2단계 어댑터에서 연결하며 PDF OCR 파싱은 제외한다.

"""Unit and brute-force optimality tests mapped to TEST-101..TEST-108."""

from __future__ import annotations

import itertools
import sys
import time
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPOSITORY_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from basisbook.domain.budget_optimizer.models import (  # noqa: E402
    BudgetDomainScope,
    BudgetRequestItem,
    ItemValueScores,
    MandatoryJustificationKind,
    ProcurementOption,
    ValueScoreWeights,
)
from basisbook.domain.budget_optimizer.optimizer import (  # noqa: E402
    compute_option_value_score,
    optimize_budget_allocation,
    render_budget_plan_markdown,
)
from basisbook.domain.remodeling.composite_unit_price import (  # noqa: E402
    CompositeRateRecipe,
    ExpenseComponentInput,
    LaborComponentInput,
    MaterialComponentInput,
    RemodelingProjectLine,
    compute_composite_unit_price,
    compute_remodeling_estimate,
    remodeling_summary_to_procurement_option,
)
from basisbook.domain.remodeling.korea_public_rates import (  # noqa: E402
    KOREA_CAK_2026_H2_LABOR_RATES,
    PpsConstructionOverheadPolicy,
)


def _scores(financial: int, guest: int, seasonal: int, supply: int) -> ItemValueScores:
    return ItemValueScores(
        financial_impact_score=Decimal(str(financial)),
        guest_experience_score=Decimal(str(guest)),
        seasonal_urgency_score=Decimal(str(seasonal)),
        supply_risk_score=Decimal(str(supply)),
    )


class TestHotelBudgetAndRemodeling(unittest.TestCase):
    """Verify FR-101..FR-106 and NFR-101..NFR-102."""

    def test_101_demotes_p0_request_without_objective_evidence(self) -> None:
        unverified_p0 = BudgetRequestItem(
            request_id="REQ-NO-EVIDENCE",
            department="객실팀",
            domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
            title="로비 장식 조명 교체 (증빙 누락)",
            value_scores=_scores(40, 60, 30, 20),
            mandatory_justification=MandatoryJustificationKind.SAFETY_OR_LAW,
            mandatory_evidence_summary="   ",
            minimum_mandatory_option=ProcurementOption("opt-1", "기본 교체", Decimal("3000000")),
        )
        plan = optimize_budget_allocation(
            "PLAN-101",
            "증빙 검증 테스트",
            Decimal("10000000"),
            (unverified_p0,),
        )
        self.assertEqual(len(plan.selected_mandatory), 0)
        self.assertEqual(len(plan.selected_discretionary), 1)
        self.assertIn("unverified_p0_demoted:REQ-NO-EVIDENCE", plan.warnings)
        self.assertTrue(plan.requires_human_approval)

    def test_102_splits_minimum_mandatory_p0_from_buffer_p1(self) -> None:
        towel_request = BudgetRequestItem(
            request_id="REQ-TOWEL",
            department="객실팀",
            domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
            title="배스 타월 보충 (최소 200장 + 여유 300장)",
            value_scores=_scores(60, 85, 80, 90),
            mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
            mandatory_evidence_summary="현재 안전재고 120장 < 주말 92% 예약 기준 최소 320장 필요",
            minimum_mandatory_option=ProcurementOption("towel-200", "최소 필수 200장", Decimal("2000000")),
            discretionary_options=(ProcurementOption("towel-buf-300", "여유분 +300장", Decimal("3000000")),),
        )
        plan = optimize_budget_allocation(
            "PLAN-102",
            "최소 수량 분리 테스트",
            Decimal("3500000"),
            (towel_request,),
        )
        self.assertFalse(plan.is_mandatory_budget_deficit)
        self.assertEqual(plan.mandatory_allocated_krw, Decimal("2000000"))
        self.assertEqual(plan.discretionary_allocated_krw, Decimal("0"))
        self.assertEqual(plan.remaining_budget_krw, Decimal("1500000"))
        self.assertEqual(len(plan.deferred_requests), 1)
        self.assertEqual(plan.deferred_requests[0].additional_budget_needed_krw, Decimal("1500000"))

    def test_103_flags_mandatory_budget_deficit_and_blocks_discretionary(self) -> None:
        boiler_repair = BudgetRequestItem(
            request_id="REQ-BOILER",
            department="시설팀",
            domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
            title="온수 보일러 열교환기 긴급 교체",
            value_scores=_scores(95, 100, 100, 100),
            mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
            mandatory_evidence_summary="점검표 #2026-1228: 누수 및 4~7층 온수 중단 위험",
            minimum_mandatory_option=ProcurementOption("boiler-min", "긴급 수선", Decimal("12000000")),
        )
        amenity_upgrade = BudgetRequestItem(
            request_id="REQ-AMENITY",
            department="객실팀",
            domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
            title="프리미엄 어메니티 업그레이드",
            value_scores=_scores(70, 85, 60, 40),
            discretionary_options=(ProcurementOption("amen-1", "업그레이드", Decimal("1000000")),),
        )
        plan = optimize_budget_allocation(
            "PLAN-103",
            "필수 적자 경보 테스트",
            Decimal("10000000"),
            (boiler_repair, amenity_upgrade),
        )
        self.assertTrue(plan.is_mandatory_budget_deficit)
        self.assertEqual(plan.mandatory_deficit_krw, Decimal("2000000"))
        self.assertEqual(len(plan.selected_discretionary), 0)
        self.assertTrue(plan.requires_human_approval)
        self.assertEqual(plan.deferred_requests[0].deferral_reason, "mandatory_budget_deficit_blocked")

    def test_104_knapsack_matches_brute_force_global_optimum_with_multiple_options(self) -> None:
        weights = ValueScoreWeights()
        items = (
            BudgetRequestItem(
                request_id="R1",
                department="리모델링",
                domain_scope=BudgetDomainScope.HOTEL_REMODELING,
                title="3층 복도 도장·카펫 부분 보수",
                value_scores=_scores(80, 90, 75, 50),
                discretionary_options=(
                    ProcurementOption("R1-std", "표준 등급", Decimal("4000000"), Decimal("0.90")),
                    ProcurementOption("R1-prm", "프리미엄 등급", Decimal("7000000"), Decimal("1.00")),
                ),
            ),
            BudgetRequestItem(
                request_id="R2",
                department="객실팀",
                domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
                title="객실 스마트 TV 교체 (10실)",
                value_scores=_scores(75, 85, 70, 60),
                discretionary_options=(
                    ProcurementOption("R2-a", "A사 납품", Decimal("5000000"), Decimal("1.00")),
                ),
            ),
            BudgetRequestItem(
                request_id="R3",
                department="시설팀",
                domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
                title="LED 절전 조명 일괄 교체",
                value_scores=_scores(95, 55, 50, 40),
                discretionary_options=(
                    ProcurementOption("R3-a", "LED 교체", Decimal("3000000"), Decimal("1.00")),
                ),
            ),
            BudgetRequestItem(
                request_id="R4",
                department="리모델링",
                domain_scope=BudgetDomainScope.HOTEL_REMODELING,
                title="디럭스 욕실 실리콘·타일 보수 (5실)",
                value_scores=_scores(70, 95, 85, 70),
                discretionary_options=(
                    ProcurementOption("R4-a", "욕실 보수", Decimal("3000000"), Decimal("1.00")),
                ),
            ),
        )
        budget = Decimal("10000000")
        plan = optimize_budget_allocation("PLAN-BF", "전수 대조 검증", budget, items, weights, Decimal("100000"))

        # Brute-force oracle across all choice combinations (None or any option per item)
        best_brute_score = Decimal("0")
        for combo in itertools.product(*(
            (None, *item.discretionary_options) for item in items
        )):
            total_cost = sum((opt.total_cost_krw for opt in combo if opt is not None), Decimal("0"))
            if total_cost > budget:
                continue
            total_score = Decimal("0")
            for item, opt in zip(items, combo, strict=True):
                if opt is not None:
                    total_score += compute_option_value_score(
                        item.value_scores,
                        weights,
                        item.uncertainty_penalty_points,
                        opt.value_multiplier,
                    )
            if total_score > best_brute_score:
                best_brute_score = total_score

        self.assertEqual(plan.total_discretionary_value_score, best_brute_score)
        self.assertLessEqual(plan.discretionary_allocated_krw, budget)
        # Verify R1 chose standard (4M) instead of premium (7M) to unlock R3 (3M) + R4 (3M) = 10M!
        chosen_ids = {alloc.request_id: alloc.selected_option.option_id for alloc in plan.selected_discretionary}
        self.assertEqual(chosen_ids.get("R1"), "R1-std")
        self.assertIn("R3", chosen_ids)
        self.assertIn("R4", chosen_ids)
        self.assertIn("예산 최적화 구매·리모델링 배분안", render_budget_plan_markdown(plan))

    def test_105_and_106_remodeling_composite_rate_and_2026_pps_overhead(self) -> None:
        self.assertEqual(KOREA_CAK_2026_H2_LABOR_RATES["interior_finisher"].daily_wage_krw, Decimal("258904"))
        self.assertEqual(KOREA_CAK_2026_H2_LABOR_RATES["tiler"].daily_wage_krw, Decimal("294379"))
        self.assertEqual(KOREA_CAK_2026_H2_LABOR_RATES["common_laborer"].daily_wage_krw, Decimal("172698"))

        bathroom_tile_recipe = CompositeRateRecipe(
            recipe_id="HOTEL-BATH-TILE-EXAMPLE",
            work_item_name="객실 욕실 자기질 타일 압착붙이기 (예시 레시피)",
            work_category="타일공사",
            unit_name="m2",
            materials=(
                MaterialComponentInput("자기질 타일", Decimal("1.0"), Decimal("35000"), Decimal("5"), "자재 견적 예시"),
                MaterialComponentInput("압착 시멘트·줄눈재", Decimal("1.0"), Decimal("6000"), Decimal("0"), "부자재 예시"),
            ),
            labors=(
                LaborComponentInput("tiler", Decimal("0.15"), Decimal("10"), "영업중 층별 리모델링 할증 10% 예시"),
                LaborComponentInput("common_laborer", Decimal("0.08"), Decimal("0"), "보통인부 보조 예시"),
            ),
            expenses=(ExpenseComponentInput("공구손료", Decimal("0"), Decimal("3"), "노무비 3% 예시"),),
            source_reference="대한건설협회 2026 하반기 시중노임단가 + 예시 투입 품(추후 공식 표준품셈 원문 대치)",
            is_verified_official_pumsem=False,
        )
        breakdown = compute_composite_unit_price(bathroom_tile_recipe)
        # Material: 35,000 * 1.05 + 6,000 = 42,750
        self.assertEqual(breakdown.material_unit_cost_krw, Decimal("42750"))
        # Labor: 0.15 * 294,379 * 1.10 (=48,572.535) + 0.08 * 172,698 (=13,815.84) = 62,388.375 -> 62,388
        self.assertEqual(breakdown.labor_unit_cost_krw, Decimal("62388"))
        # Expense: 62,388 * 3% = 1,871.64 -> 1,872
        self.assertEqual(breakdown.expense_unit_cost_krw, Decimal("1872"))

        policy = PpsConstructionOverheadPolicy(
            policy_id="pps-2026-h2",
            policy_label="조달청 2026 건축 제비율",
            effective_date=date(2026, 9, 1),
        )
        summary = compute_remodeling_estimate(
            "RM-2026-01",
            "디럭스 10실 욕실 리모델링",
            (RemodelingProjectLine("L1", "3층 디럭스 10실", bathroom_tile_recipe, Decimal("180")),),
            policy,
            closed_room_count=10,
            average_daily_room_revenue_krw=Decimal("180000"),
            construction_days=7,
        )
        # Verify 2026 PPS social insurance rates and material-excluded profit base
        expected_health = (summary.direct_labor_krw * Decimal("3.595") / Decimal("100")).quantize(Decimal("1"))
        expected_pension = (summary.direct_labor_krw * Decimal("4.75") / Decimal("100")).quantize(Decimal("1"))
        expected_ltc = (summary.health_insurance_krw * Decimal("13.14") / Decimal("100")).quantize(Decimal("1"))
        self.assertEqual(summary.health_insurance_krw, expected_health)
        self.assertEqual(summary.national_pension_krw, expected_pension)
        self.assertEqual(summary.long_term_care_krw, expected_ltc)
        self.assertEqual(summary.room_closure_opportunity_cost_krw, Decimal("12600000"))
        self.assertTrue(summary.requires_human_approval)
        self.assertIn("unverified_pumsem_recipe:HOTEL-BATH-TILE-EXAMPLE", summary.approval_reasons)

        knapsack_option = remodeling_summary_to_procurement_option(
            summary,
            option_id="rm-opt-1",
            option_label="디럭스 10실 욕실 리모델링",
        )
        self.assertEqual(knapsack_option.total_cost_krw, summary.construction_grand_total_krw)
        self.assertFalse(knapsack_option.is_grounded)

    def test_108_twenty_items_three_options_under_250ms_and_deterministic(self) -> None:
        items = tuple(
            BudgetRequestItem(
                request_id=f"REQ-{index:02d}",
                department="운영팀",
                domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
                title=f"호텔 구매 항목 {index}",
                value_scores=_scores(50 + (index % 40), 60 + (index % 35), 40 + (index % 50), 30 + (index % 60)),
                discretionary_options=(
                    ProcurementOption(f"o-{index}-1", "기본", Decimal(str(1500000 + index * 100000)), Decimal("0.85")),
                    ProcurementOption(f"o-{index}-2", "표준", Decimal(str(2500000 + index * 100000)), Decimal("1.00")),
                    ProcurementOption(f"o-{index}-3", "고급", Decimal(str(3500000 + index * 100000)), Decimal("1.10")),
                ),
            )
            for index in range(20)
        )
        started_at = time.perf_counter()
        plan_first = optimize_budget_allocation("PERF-20", "20항목 성능", Decimal("50000000"), items, budget_bucket_krw=Decimal("100000"))
        elapsed_millis = (time.perf_counter() - started_at) * 1000
        plan_second = optimize_budget_allocation("PERF-20", "20항목 성능", Decimal("50000000"), items, budget_bucket_krw=Decimal("100000"))

        self.assertLess(elapsed_millis, 250.0)
        self.assertEqual(plan_first.plan_hash_sha256, plan_second.plan_hash_sha256)
        self.assertLessEqual(plan_first.discretionary_allocated_krw, Decimal("50000000"))


if __name__ == "__main__":
    unittest.main()
