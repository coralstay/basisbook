#!/usr/bin/env python3
# ---
# title: tests.unit.test_commerce_and_venue_engine
# description: '전 품목 상품 10군(CM-01~10, 반려동물·웰니스 포함) 및 연계 장소 8군(VN-01~08) × 4속성(4,096조합) Alloy·Z3 불변식 전수 반증 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] formal/alloy/CommerceAndVenueModel.als와 Z3 산술 보존식에 선언된 모든 불변식이
#   실제 파이썬 도메인 엔진(src/basisbook/domain/commerce/)에서 단 1건의 반례도 없이 지켜지는지 전수 검증한다.
# [동작] 입력: 8대 상품군, 8×4×4×4×2×4=4,096 연계 장소 조합, 혼합 번들, 규제 위반 픽스처 ->
#   처리: evaluate_merchandise_quote 및 evaluate_venue_bundle_estimate 전수 실행 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v.
# [한계] 실시간 외부 결제 대행(PG)·재고(POS) 통신은 범위 외이며 도메인 계산·회계·규제 불변식만 검증한다.

"""Exhaustive combinatorial falsification tests mirroring Alloy & Z3 formal specifications."""

from __future__ import annotations

import itertools
import sys
import unittest
from decimal import Decimal
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[2] / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from basisbook.domain.commerce import (  # noqa: E402
    COMMERCE_PRODUCT_CATALOG,
    LINKED_VENUE_CATALOG,
    CommerceProductCategory,
    CommerceTrack,
    ComplianceBlockCode,
    MerchandiseQuoteRequest,
    RevenueRecognitionBasis,
    SettlementAccountingModel,
    SpatialChannel,
    TargetAudience,
    VenueBundleEstimateRequest,
    VenueBundleItemRequest,
    VenueCategory,
    VenueOwnership,
    WeatherExposure,
    evaluate_merchandise_quote,
    evaluate_venue_bundle_estimate,
    render_commerce_bundle_markdown,
)


class TestCommerceAndVenueEngine(unittest.TestCase):
    """Verify all Alloy, TLA+, and Z3 commerce & linked-venue invariants in Python."""

    def test_catalog_registers_all_10_commerce_and_8_venue_categories(self) -> None:
        self.assertEqual(len(COMMERCE_PRODUCT_CATALOG), 10)
        self.assertEqual(len(LINKED_VENUE_CATALOG), 8)
        self.assertEqual({item.category for item in COMMERCE_PRODUCT_CATALOG}, set(CommerceProductCategory))
        self.assertEqual({item.category for item in LINKED_VENUE_CATALOG}, set(VenueCategory))

    def test_opex_internal_and_retail_merchandise_are_strictly_separated_for_same_sku(self) -> None:
        for category in CommerceProductCategory:
            with self.subTest(category=category.value):
                opex_result = evaluate_merchandise_quote(
                    MerchandiseQuoteRequest(
                        sku_code=f"SKU-{category.value}",
                        item_name="시그니처 샴푸·리넨·제과 샘플",
                        track=CommerceTrack.OPEX_INTERNAL,
                        category=category,
                        settlement_model=SettlementAccountingModel.PRINCIPAL_RESALE,
                        channel=SpatialChannel.WALKING_UNDER_1KM,
                        audience=TargetAudience.GENERAL_CONSUMER,
                        quantity=Decimal("10"),
                        base_unit_cost_krw=Decimal("12000"),
                    )
                )
                self.assertFalse(opex_result.is_sellable)
                self.assertIn(ComplianceBlockCode.OPEX_NOT_CUSTOMER_SELLABLE, opex_result.compliance_blocks)
                self.assertEqual(opex_result.revenue_recognition_basis, RevenueRecognitionBasis.NON_REVENUE_BENCHMARK)

                retail_result = evaluate_merchandise_quote(
                    MerchandiseQuoteRequest(
                        sku_code=f"SKU-{category.value}",
                        item_name="시그니처 샴푸·리넨·제과 샘플",
                        track=CommerceTrack.RETAIL_MERCHANDISE,
                        category=category,
                        settlement_model=SettlementAccountingModel.PRINCIPAL_RESALE,
                        channel=SpatialChannel.WALKING_UNDER_1KM,
                        audience=TargetAudience.GENERAL_CONSUMER,
                        quantity=Decimal("10"),
                        base_unit_cost_krw=Decimal("12000"),
                        packaging_unit_cost_krw=Decimal("1000"),
                    )
                )
                self.assertTrue(retail_result.is_sellable)
                if category == CommerceProductCategory.CM08_VOUCHER_SUBSCRIPTION:
                    self.assertEqual(retail_result.revenue_recognition_basis, RevenueRecognitionBasis.DEFERRED_LIABILITY)
                else:
                    self.assertEqual(retail_result.revenue_recognition_basis, RevenueRecognitionBasis.GROSS_PRINCIPAL)
                    self.assertGreater(retail_result.landed_unit_cost_krw, Decimal("12000"))

    def test_alcohol_online_delivery_blocks_non_traditional_but_allows_traditional_liquor(self) -> None:
        blocked_wine = evaluate_merchandise_quote(
            MerchandiseQuoteRequest(
                sku_code="WINE-001",
                item_name="하우스 레드 와인 750ml",
                track=CommerceTrack.RETAIL_MERCHANDISE,
                category=CommerceProductCategory.CM05_ALCOHOL_WINE,
                settlement_model=SettlementAccountingModel.PRINCIPAL_RESALE,
                channel=SpatialChannel.ONLINE_DELIVERY,
                audience=TargetAudience.GENERAL_CONSUMER,
                quantity=Decimal("2"),
                base_unit_cost_krw=Decimal("22000"),
                is_traditional_liquor=False,
            )
        )
        self.assertFalse(blocked_wine.is_sellable)
        self.assertIn(ComplianceBlockCode.ALCOHOL_ONLINE_BLOCKED, blocked_wine.compliance_blocks)

        allowed_traditional = evaluate_merchandise_quote(
            MerchandiseQuoteRequest(
                sku_code="TRAD-001",
                item_name="지역 양조장 전통주 선물세트",
                track=CommerceTrack.RETAIL_MERCHANDISE,
                category=CommerceProductCategory.CM05_ALCOHOL_WINE,
                settlement_model=SettlementAccountingModel.PRINCIPAL_RESALE,
                channel=SpatialChannel.ONLINE_DELIVERY,
                audience=TargetAudience.GENERAL_CONSUMER,
                quantity=Decimal("2"),
                base_unit_cost_krw=Decimal("25000"),
                is_traditional_liquor=True,
            )
        )
        self.assertTrue(allowed_traditional.is_sellable)
        self.assertEqual(allowed_traditional.compliance_blocks, ())

    def test_exhaustive_4096_linked_venue_combinations_satisfy_all_alloy_and_kifrs1115_invariants(self) -> None:
        """Exhaustively test all 8 x 4 x 4 x 4 x 2 x 4 = 4,096 venue attribute combinations."""
        checked_combinations = 0
        for venue_cat, ownership, settlement, channel, weather, audience in itertools.product(
            VenueCategory,
            VenueOwnership,
            SettlementAccountingModel,
            SpatialChannel,
            WeatherExposure,
            TargetAudience,
        ):
            checked_combinations += 1
            bundle = evaluate_venue_bundle_estimate(
                VenueBundleEstimateRequest(
                    bundle_id=f"MAT-{checked_combinations}",
                    bundle_title="전수 조합 불변식 검증",
                    audience=audience,
                    venue_items=(
                        VenueBundleItemRequest(
                            venue_id=f"V-{checked_combinations}",
                            venue_name="테스트 연계 장소",
                            venue_category=venue_cat,
                            ownership=ownership,
                            settlement_model=settlement,
                            channel=channel,
                            weather_exposure=weather,
                            audience=audience,
                            participant_or_slot_count=Decimal("2"),
                            partner_unit_cost_krw=Decimal("40000"),
                            customer_unit_price_krw=Decimal("60000"),
                            commission_rate_percent=Decimal("20"),
                            has_medical_procedure_claim=False,
                            indoor_fallback_venue_name="",
                            has_weather_refund_policy=False,
                        ),
                    ),
                )
            )
            venue_res = bundle.venue_results[0]

            # Alloy Assert: BenchmarkOnly never sellable & non-revenue
            if ownership == VenueOwnership.BENCHMARK_ONLY:
                self.assertFalse(venue_res.is_sellable)
                self.assertIn(ComplianceBlockCode.BENCHMARK_NON_TRANSACTABLE, venue_res.compliance_blocks)
                self.assertEqual(venue_res.revenue_recognition_basis, RevenueRecognitionBasis.NON_REVENUE_BENCHMARK)

            # Alloy Assert: Outdoor without fallback or refund policy always blocked
            if weather == WeatherExposure.OUTDOOR_WEATHER_DEPENDENT:
                self.assertFalse(venue_res.is_sellable)
                self.assertIn(ComplianceBlockCode.OUTDOOR_FALLBACK_REQUIRED, venue_res.compliance_blocks)

            # Alloy Assert & Z3 Conservation: AgentCommission recognizes net commission only & sums to gross
            if ownership != VenueOwnership.BENCHMARK_ONLY and settlement == SettlementAccountingModel.AGENT_COMMISSION:
                self.assertEqual(venue_res.revenue_recognition_basis, RevenueRecognitionBasis.NET_COMMISSION)
                self.assertEqual(
                    venue_res.recognized_revenue_krw + venue_res.partner_payout_krw,
                    venue_res.gross_customer_billing_krw,
                )
                self.assertEqual(venue_res.recognized_revenue_krw, Decimal("24000"))

        self.assertEqual(checked_combinations, 4096)

    def test_wellness_medical_claim_blocked_and_general_consumer_goods_plus_outdoor_fallback_passes(self) -> None:
        blocked_medical = evaluate_venue_bundle_estimate(
            VenueBundleEstimateRequest(
                bundle_id="BND-MED-BLOCK",
                bundle_title="의료행위 표방 차단 테스트",
                audience=TargetAudience.GENERAL_CONSUMER,
                venue_items=(
                    VenueBundleItemRequest(
                        venue_id="V-SPA-1",
                        venue_name="스파 클리닉",
                        venue_category=VenueCategory.VN03_WELLNESS_SPA_BEAUTY,
                        ownership=VenueOwnership.EXTERNAL_PARTNER,
                        settlement_model=SettlementAccountingModel.AGENT_COMMISSION,
                        channel=SpatialChannel.WALKING_UNDER_1KM,
                        weather_exposure=WeatherExposure.INDOOR_ALL_WEATHER,
                        audience=TargetAudience.GENERAL_CONSUMER,
                        participant_or_slot_count=Decimal("1"),
                        partner_unit_cost_krw=Decimal("80000"),
                        customer_unit_price_krw=Decimal("100000"),
                        has_medical_procedure_claim=True,
                    ),
                ),
            )
        )
        self.assertFalse(blocked_medical.is_sellable)
        self.assertIn(ComplianceBlockCode.MEDICAL_BOUNDARY_BLOCKED, blocked_medical.all_compliance_blocks)

        valid_bundle = evaluate_venue_bundle_estimate(
            VenueBundleEstimateRequest(
                bundle_id="BND-B2C-001",
                bundle_title="일반 고객 화장품·케이크 + 서핑(우천 실내 스파 대체) 패키지",
                audience=TargetAudience.GENERAL_CONSUMER,
                merchandise_items=(
                    MerchandiseQuoteRequest(
                        sku_code="COS-01",
                        item_name="시그니처 바쓰·샴푸 트래블 키트",
                        track=CommerceTrack.RETAIL_MERCHANDISE,
                        category=CommerceProductCategory.CM01_BEAUTY_BATH,
                        settlement_model=SettlementAccountingModel.PRINCIPAL_RESALE,
                        channel=SpatialChannel.ONLINE_DELIVERY,
                        audience=TargetAudience.GENERAL_CONSUMER,
                        quantity=Decimal("2"),
                        base_unit_cost_krw=Decimal("14000"),
                        packaging_unit_cost_krw=Decimal("1500"),
                        retail_unit_price_krw=Decimal("44000"),
                    ),
                    MerchandiseQuoteRequest(
                        sku_code="CAKE-01",
                        item_name="시그니처 홀케이크",
                        track=CommerceTrack.RETAIL_MERCHANDISE,
                        category=CommerceProductCategory.CM06_BAKERY_CONFECTIONERY,
                        settlement_model=SettlementAccountingModel.PRINCIPAL_RESALE,
                        channel=SpatialChannel.WALKING_UNDER_1KM,
                        audience=TargetAudience.GENERAL_CONSUMER,
                        quantity=Decimal("1"),
                        base_unit_cost_krw=Decimal("22000"),
                        packaging_unit_cost_krw=Decimal("2000"),
                        retail_unit_price_krw=Decimal("55000"),
                        shelf_life_days=3,
                    ),
                ),
                venue_items=(
                    VenueBundleItemRequest(
                        venue_id="SURF-01",
                        venue_name="해변 서핑 2시간 클래스",
                        venue_category=VenueCategory.VN02_OUTDOOR_MARINE_SPORTS,
                        ownership=VenueOwnership.EXTERNAL_PARTNER,
                        settlement_model=SettlementAccountingModel.AGENT_COMMISSION,
                        channel=SpatialChannel.VEHICLE_1_TO_15KM,
                        weather_exposure=WeatherExposure.OUTDOOR_WEATHER_DEPENDENT,
                        audience=TargetAudience.GENERAL_CONSUMER,
                        participant_or_slot_count=Decimal("2"),
                        partner_unit_cost_krw=Decimal("50000"),
                        customer_unit_price_krw=Decimal("70000"),
                        commission_rate_percent=Decimal("20"),
                        indoor_fallback_venue_name="제휴 실내 아로마 스파(VN-03)",
                    ),
                ),
                bundle_discount_percent=Decimal("5"),
            )
        )
        self.assertTrue(valid_bundle.is_sellable)
        self.assertEqual(valid_bundle.all_compliance_blocks, ())
        self.assertEqual(valid_bundle.gross_before_discount_krw, Decimal("283000"))
        self.assertEqual(len(valid_bundle.deterministic_hash_sha256), 64)
        markdown = render_commerce_bundle_markdown(valid_bundle)
        self.assertIn("판매 가능 (PASS)", markdown)
        self.assertIn("K-IFRS 1115", markdown)

    def test_pet_cm09_and_wellness_cm10_medical_blocks_and_valid_customer_bundles(self) -> None:
        blocked_pet_drug = evaluate_merchandise_quote(
            MerchandiseQuoteRequest(
                sku_code="PET-DRUG-1",
                item_name="반려견 피부질환 치료 연고",
                track=CommerceTrack.RETAIL_MERCHANDISE,
                category=CommerceProductCategory.CM09_PET_FOOD_CARE_GOODS,
                settlement_model=SettlementAccountingModel.PRINCIPAL_RESALE,
                channel=SpatialChannel.ONLINE_DELIVERY,
                audience=TargetAudience.SPECIAL_SEGMENT,
                quantity=Decimal("1"),
                base_unit_cost_krw=Decimal("15000"),
                has_pet_medical_drug_claim=True,
            )
        )
        self.assertFalse(blocked_pet_drug.is_sellable)
        self.assertIn(ComplianceBlockCode.PET_MEDICAL_DRUG_BLOCKED, blocked_pet_drug.compliance_blocks)

        blocked_wellness_med = evaluate_merchandise_quote(
            MerchandiseQuoteRequest(
                sku_code="WELL-MED-1",
                item_name="관절염 치료 전기자극기",
                track=CommerceTrack.RETAIL_MERCHANDISE,
                category=CommerceProductCategory.CM10_WELLNESS_SUPPLEMENT_RECOVERY,
                settlement_model=SettlementAccountingModel.PRINCIPAL_RESALE,
                channel=SpatialChannel.ONLINE_DELIVERY,
                audience=TargetAudience.GENERAL_CONSUMER,
                quantity=Decimal("1"),
                base_unit_cost_krw=Decimal("40000"),
                has_wellness_medical_claim=True,
            )
        )
        self.assertFalse(blocked_wellness_med.is_sellable)
        self.assertIn(ComplianceBlockCode.WELLNESS_MEDICAL_CLAIM_BLOCKED, blocked_wellness_med.compliance_blocks)

        pet_bundle = evaluate_venue_bundle_estimate(
            VenueBundleEstimateRequest(
                bundle_id="BND-PET-001",
                bundle_title="반려동물 수제간식·펫샴푸 + 펫 데이케어·동반카페 번들",
                audience=TargetAudience.SPECIAL_SEGMENT,
                merchandise_items=(
                    MerchandiseQuoteRequest(
                        sku_code="PET-SNACK-01",
                        item_name="유기농 반려견 수제 간식·저자극 펫 샴푸 세트",
                        track=CommerceTrack.RETAIL_MERCHANDISE,
                        category=CommerceProductCategory.CM09_PET_FOOD_CARE_GOODS,
                        settlement_model=SettlementAccountingModel.PRINCIPAL_RESALE,
                        channel=SpatialChannel.ONLINE_DELIVERY,
                        audience=TargetAudience.SPECIAL_SEGMENT,
                        quantity=Decimal("1"),
                        base_unit_cost_krw=Decimal("18000"),
                        packaging_unit_cost_krw=Decimal("1500"),
                        retail_unit_price_krw=Decimal("42000"),
                        has_pet_feed_registration=False,
                    ),
                ),
                venue_items=(
                    VenueBundleItemRequest(
                        venue_id="PET-CARE-01",
                        venue_name="제휴 반려동물 유치원·동반 카페(VN-08)",
                        venue_category=VenueCategory.VN08_CONVENIENCE_CARE_PET,
                        ownership=VenueOwnership.EXTERNAL_PARTNER,
                        settlement_model=SettlementAccountingModel.AGENT_COMMISSION,
                        channel=SpatialChannel.WALKING_UNDER_1KM,
                        weather_exposure=WeatherExposure.INDOOR_ALL_WEATHER,
                        audience=TargetAudience.SPECIAL_SEGMENT,
                        participant_or_slot_count=Decimal("1"),
                        partner_unit_cost_krw=Decimal("35000"),
                        customer_unit_price_krw=Decimal("50000"),
                        commission_rate_percent=Decimal("20"),
                    ),
                ),
            )
        )
        self.assertTrue(pet_bundle.is_sellable)
        self.assertTrue(any("사료관리법" in warning for warning in pet_bundle.all_advisory_warnings))

        wellness_bundle = evaluate_venue_bundle_estimate(
            VenueBundleEstimateRequest(
                bundle_id="BND-WELL-001",
                bundle_title="웰니스 아로마 수면키트·허브티 + 실내 스파·요가 리커버리 번들",
                audience=TargetAudience.GENERAL_CONSUMER,
                merchandise_items=(
                    MerchandiseQuoteRequest(
                        sku_code="WELL-KIT-01",
                        item_name="아로마 수면·명상 키트 및 이너뷰티 허브티",
                        track=CommerceTrack.RETAIL_MERCHANDISE,
                        category=CommerceProductCategory.CM10_WELLNESS_SUPPLEMENT_RECOVERY,
                        settlement_model=SettlementAccountingModel.PRINCIPAL_RESALE,
                        channel=SpatialChannel.WALKING_UNDER_1KM,
                        audience=TargetAudience.GENERAL_CONSUMER,
                        quantity=Decimal("1"),
                        base_unit_cost_krw=Decimal("24000"),
                        packaging_unit_cost_krw=Decimal("2000"),
                        retail_unit_price_krw=Decimal("62000"),
                        has_health_functional_food_notice=False,
                    ),
                ),
                venue_items=(
                    VenueBundleItemRequest(
                        venue_id="WELL-SPA-01",
                        venue_name="실내 아로마 스파·요가 90분 세션(VN-03)",
                        venue_category=VenueCategory.VN03_WELLNESS_SPA_BEAUTY,
                        ownership=VenueOwnership.TENANT,
                        settlement_model=SettlementAccountingModel.AGENT_COMMISSION,
                        channel=SpatialChannel.WALKING_UNDER_1KM,
                        weather_exposure=WeatherExposure.INDOOR_ALL_WEATHER,
                        audience=TargetAudience.GENERAL_CONSUMER,
                        participant_or_slot_count=Decimal("1"),
                        partner_unit_cost_krw=Decimal("70000"),
                        customer_unit_price_krw=Decimal("100000"),
                        commission_rate_percent=Decimal("25"),
                    ),
                ),
            )
        )
        self.assertTrue(wellness_bundle.is_sellable)
        self.assertTrue(any("건강기능식품" in warning for warning in wellness_bundle.all_advisory_warnings))


if __name__ == "__main__":
    unittest.main()
