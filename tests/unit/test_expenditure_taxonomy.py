# ---
# title: tests.unit.test_expenditure_taxonomy
# description: 'OPEX 4대 영역(호텔·사무/IT·주변 액티비티·금융상품) 대 CAPEX 실내건축 10대 공종 분리, 36종 사전, P0/P1 판정, 크롤링 경계 라우팅 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 일상 운영 지출과 실내건축·리모델링 공사가 혼재되지 않고, 5대 도메인 36종 표준 분류·
#   당사자 P0 요청 증빙 검증·비정형 웹 크롤링 분리 라우팅이 결정론적으로 동작함을 증명한다.
# [동작] 36종 사전 무결성, 5대 도메인 단건/배치 분류, 미증빙 P0 강등, 크롤링 라우팅, 배낭 최적화 연계를 검증한다.
# [확인] PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py -v.
# [한계] 실제 HTTP API 통합 스모크는 컨테이너 통합 테스트에서 별도로 확인한다.

"""Unit tests for OPEX vs CAPEX expenditure taxonomy and deterministic P0/P1 classification."""

from __future__ import annotations

import unittest
from decimal import Decimal

from basisbook.domain.budget_optimizer.models import ItemValueScores, MandatoryJustificationKind, PriorityTier
from basisbook.domain.budget_optimizer.optimizer import optimize_budget_allocation
from basisbook.domain.expenditure_taxonomy import (
    STANDARD_EXPENDITURE_CATALOG,
    ApprovalLane,
    ExpenditureDomain,
    ExpenditureTrack,
    IntakeChannelRoute,
    PlaceRelation,
    PricingMechanics,
    PriorityAdjudicationVerdict,
    RawPurchaseRequest,
    classified_request_to_budget_item,
    classify_and_split_requests,
    classify_purchase_request,
    list_taxonomy_by_domain,
    list_taxonomy_by_track,
    render_classification_report_markdown,
)


class TestExpenditureTaxonomy(unittest.TestCase):
    """Verify full OPEX/CAPEX separation, 36-item standard catalog, P0/P1 adjudication, and crawl routing."""

    def test_016_catalog_covers_all_five_domains_and_ten_interior_construction_trades(self) -> None:
        self.assertEqual(len(STANDARD_EXPENDITURE_CATALOG), 36)
        unique_codes = {item.taxonomy_code for item in STANDARD_EXPENDITURE_CATALOG}
        self.assertEqual(len(unique_codes), 36)

        opex_items = list_taxonomy_by_track(ExpenditureTrack.OPEX_ROUTINE_OPERATIONS)
        capex_items = list_taxonomy_by_track(ExpenditureTrack.CAPEX_INTERIOR_CONSTRUCTION)
        self.assertEqual(len(opex_items), 26)
        self.assertEqual(len(capex_items), 10)

        self.assertEqual(len(list_taxonomy_by_domain(ExpenditureDomain.HOTEL_OPERATIONS)), 8)
        self.assertEqual(len(list_taxonomy_by_domain(ExpenditureDomain.OFFICE_AND_IT_COMPANY)), 7)
        self.assertEqual(len(list_taxonomy_by_domain(ExpenditureDomain.NEARBY_ECOSYSTEM_AND_ACTIVITY)), 5)
        self.assertEqual(len(list_taxonomy_by_domain(ExpenditureDomain.FINANCIAL_AND_INSURANCE)), 6)
        self.assertEqual(len(list_taxonomy_by_domain(ExpenditureDomain.INTERIOR_AND_CONSTRUCTION)), 10)

    def test_017_classifies_all_five_domains_and_strictly_splits_opex_from_capex(self) -> None:
        mixed_requests = (
            RawPurchaseRequest(
                request_id="REQ-HOTEL-01",
                requester_department="객실팀",
                title="4성급 객실 600g 면 타월·린넨 400장 보충",
                description="현재 2.8 PAR로 성수기 예약 객실 판매 중단 위험",
                estimated_amount_krw=Decimal("3200000"),
                requested_priority=PriorityTier.P0_MANDATORY,
                mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
                mandatory_evidence_summary="객실 린넨 재고 실사표 2.8 PAR, 1월 예약 점유율 89%",
            ),
            RawPurchaseRequest(
                request_id="REQ-IT-01",
                requester_department="플랫폼개발팀",
                title="신규 엔지니어 맥북 프로 노트북 3대 구매",
                description="업무용 전산장비 및 모니터 지급",
                estimated_amount_krw=Decimal("9600000"),
                requested_priority=PriorityTier.P1_VALUE_ADD,
            ),
            RawPurchaseRequest(
                request_id="REQ-OFFICE-01",
                requester_department="경영지원팀",
                title="A4 복사용지 20박스 및 프린터 토너 사무용품 구매",
                estimated_amount_krw=Decimal("850000"),
                requested_priority=PriorityTier.P0_MANDATORY,
                mandatory_justification=None,
                mandatory_evidence_summary="급함",
            ),
            RawPurchaseRequest(
                request_id="REQ-NEARBY-01",
                requester_department="컨시어지팀",
                title="해변 제휴 서핑 액티비티 2시간 강습 체험권 120매",
                description="주변 해양 레저 제휴 상품",
                estimated_amount_krw=Decimal("5400000"),
                place_name="송정 해변 서핑스쿨",
                distance_meters=900,
                source_url_or_path="https://example-surf-partner.kr/rates",
                is_unstructured_web_source=True,
            ),
            RawPurchaseRequest(
                request_id="REQ-FIN-01",
                requester_department="재무팀",
                title="호텔 화재보험 및 재난배상책임보험 연간 갱신",
                description="의무가입 법정 책임보험 갱신",
                estimated_amount_krw=Decimal("14500000"),
                requested_priority=PriorityTier.P0_MANDATORY,
                mandatory_justification=MandatoryJustificationKind.SAFETY_OR_LAW,
                mandatory_evidence_summary="재난안전법 의무가입 화재·배상보험 2027-01-10 만기 통지서",
            ),
            RawPurchaseRequest(
                request_id="REQ-CONST-01",
                requester_department="시설리모델링팀",
                title="3층 객실 욕실 방수 및 포세린 타일 전면 리모델링 공사",
                description="하부층 누수 방수 재시공 및 타일 교체",
                estimated_amount_krw=Decimal("42000000"),
                requested_priority=PriorityTier.P0_MANDATORY,
                mandatory_justification=MandatoryJustificationKind.ROOM_OUTAGE_PREVENTION,
                mandatory_evidence_summary="301~306호 하부층 누수 실측 및 판매 중단 보고서",
            ),
            RawPurchaseRequest(
                request_id="REQ-CONST-02",
                requester_department="시설리모델링팀",
                title="로비 스프링클러 헤드 12개 교체 및 소방 방염필증 공사",
                estimated_amount_krw=Decimal("18000000"),
                requested_priority=PriorityTier.P0_MANDATORY,
                mandatory_justification=MandatoryJustificationKind.SAFETY_OR_LAW,
                mandatory_evidence_summary="관할 소방서 2027-01-15 기한 시정명령 공문 제2026-412호",
            ),
        )

        report = classify_and_split_requests(mixed_requests)
        self.assertEqual(report.total_requests_count, 7)
        self.assertEqual(len(report.opex_requests), 5)
        self.assertEqual(len(report.capex_requests), 2)
        self.assertEqual(report.opex_total_krw, Decimal("33550000"))
        self.assertEqual(report.capex_total_krw, Decimal("60000000"))
        self.assertEqual(report.downgraded_p0_count, 1)
        self.assertEqual(report.external_crawler_required_count, 1)

        by_id = {item.request_id: item for item in (*report.opex_requests, *report.capex_requests)}
        self.assertEqual(by_id["REQ-HOTEL-01"].taxonomy_code, "opex.hotel.rooms.linen_and_amenity")
        self.assertEqual(by_id["REQ-HOTEL-01"].priority_verdict, PriorityAdjudicationVerdict.CONFIRMED_P0)

        self.assertEqual(by_id["REQ-IT-01"].taxonomy_code, "opex.it.hardware_and_endpoint")
        self.assertEqual(by_id["REQ-IT-01"].approval_lane, ApprovalLane.OPEX_IT_FINOPS_REVIEW)

        self.assertEqual(by_id["REQ-OFFICE-01"].taxonomy_code, "opex.office.stationery_and_pantry")
        self.assertEqual(by_id["REQ-OFFICE-01"].final_priority, PriorityTier.P1_VALUE_ADD)
        self.assertEqual(by_id["REQ-OFFICE-01"].priority_verdict, PriorityAdjudicationVerdict.DOWNGRADED_UNVERIFIED_P0)

        self.assertEqual(by_id["REQ-NEARBY-01"].taxonomy_code, "opex.nearby.activity_marine_outdoor")
        self.assertEqual(by_id["REQ-NEARBY-01"].place_relation, PlaceRelation.NEARBY_PARTNER)
        self.assertEqual(by_id["REQ-NEARBY-01"].pricing_mechanics, PricingMechanics.PER_PERSON_SLOT)
        self.assertEqual(
            by_id["REQ-NEARBY-01"].intake_route,
            IntakeChannelRoute.EXTERNAL_CRAWLER_NORMALIZATION_REQUIRED,
        )

        self.assertEqual(by_id["REQ-FIN-01"].taxonomy_code, "opex.finance.insurance_property_and_liability")
        self.assertEqual(by_id["REQ-FIN-01"].approval_lane, ApprovalLane.OPEX_FINANCE_TREASURY)
        self.assertEqual(by_id["REQ-FIN-01"].final_priority, PriorityTier.P0_MANDATORY)

        self.assertEqual(by_id["REQ-CONST-01"].taxonomy_code, "capex.const.03_wet_waterproof_tile_stone")
        self.assertEqual(by_id["REQ-CONST-01"].approval_lane, ApprovalLane.EXECUTIVE_CAPEX_BOARD)

        self.assertEqual(by_id["REQ-CONST-02"].taxonomy_code, "capex.const.08_fire_safety_design_permits")
        self.assertEqual(by_id["REQ-CONST-02"].approval_lane, ApprovalLane.CAPEX_CONSTRUCTION_COMMITTEE)

        markdown = render_classification_report_markdown(report)
        self.assertIn("트랙 A: 일상 운영 구매·비용 지출", markdown)
        self.assertIn("트랙 B: 리모델링·신축·실내건축공사", markdown)
        self.assertIn("downgraded_unverified_p0", markdown)

    def test_018_explicit_override_and_bridge_into_knapsack_budget_optimizer(self) -> None:
        raw_cloud = RawPurchaseRequest(
            request_id="REQ-CLOUD-01",
            requester_department="인프라팀",
            title="프로덕션 GCP Cloud Run 및 Gemini API 사용료",
            estimated_amount_krw=Decimal("2000000"),
            override_taxonomy_code="opex.it.cloud_and_ai_api_usage",
        )
        classified_cloud = classify_purchase_request(raw_cloud)
        self.assertEqual(classified_cloud.confidence_label, "EXPLICIT_CODE")
        self.assertEqual(classified_cloud.approval_lane, ApprovalLane.OPEX_IT_FINOPS_REVIEW)

        budget_item = classified_request_to_budget_item(
            classified_cloud,
            raw_cloud,
            ItemValueScores(
                financial_impact_score=Decimal("85"),
                guest_experience_score=Decimal("70"),
                seasonal_urgency_score=Decimal("80"),
                supply_risk_score=Decimal("90"),
            ),
        )
        plan = optimize_budget_allocation(
            plan_id="PLAN-OPEX-IT",
            plan_title="OPEX IT·운영 예산 배분",
            total_budget_krw=Decimal("3000000"),
            request_items=(budget_item,),
        )
        self.assertEqual(len(plan.selected_discretionary), 1)
        self.assertEqual(plan.discretionary_allocated_krw, Decimal("2000000"))
        self.assertEqual(plan.remaining_budget_krw, Decimal("1000000"))


if __name__ == "__main__":
    unittest.main()
