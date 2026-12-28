# ---
# title: tests.unit.test_hotel_operations_engine
# description: 'USALI 12판 호텔 운영 가견적, 2026 최저임금·4대보험·야간가산, 린넨 PAR, 2026 등급·레지오넬라 감사, 공정위 내용연수 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 호텔 운영 가견적 엔진의 2026 대한민국 법정 노무·4대보험 산식, 성급별 하우스키핑 생산성,
#   린넨 3~5 PAR 부족 P0 분리, 2026 관광호텔업 등급보류·질병관리청 레지오넬라 감사,
#   USALI 12판 KPI 및 배낭 최적화 연계를 결정론적 테스트로 검증한다.
# [동작] 입력: 성급별·위반 시나리오별 HotelPropertyProfile ->
#   처리: hotel_operations 순수 도메인 엔진 및 budget_optimizer 연계 호출 ->
#   출력: 수치 정확성·경보 코드·해시 결정론 검증.
# [확인] PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests/unit/test_hotel_operations_engine.py -v.
# [한계] 실제 PMS/POS 외부 데이터베이스 연동은 2단계 통합 테스트에서 다룬다.

"""Unit tests for the USALI 12th hotel operations preliminary cost estimation and compliance engine."""

from __future__ import annotations

import unittest
from decimal import Decimal

from basisbook.domain.budget_optimizer.models import PriorityTier
from basisbook.domain.budget_optimizer.optimizer import optimize_budget_allocation
from basisbook.domain.hotel_operations import (
    CompanySizeTier,
    ComplianceSeverity,
    HotelPropertyProfile,
    HotelStarTier,
    LaundryOperatingMode,
    audit_star_rating_and_statutory_compliance,
    build_budget_requests_from_hotel_estimate,
    calculate_employer_payroll_breakdown,
    calculate_ffe_annual_depreciation_krw,
    determine_target_linen_par,
    estimate_hotel_monthly_operations,
    format_hotel_operations_markdown,
)


def _sample_four_star_profile(**overrides: object) -> HotelPropertyProfile:
    base_kwargs: dict[str, object] = {
        "hotel_name": "코럴스테이 서울 강남 4성급",
        "star_tier": HotelStarTier.FOUR_STAR,
        "available_rooms_count": 150,
        "period_days": 30,
        "expected_occupancy_percent": Decimal("82"),
        "average_daily_rate_krw": Decimal("185000"),
        "gross_floor_area_sqm": Decimal("9200"),
        "laundry_mode": LaundryOperatingMode.OUTSOURCED_24H,
        "current_linen_par_level": Decimal("3.5"),
        "front_desk_shifts_per_day": 3,
        "front_desk_agents_per_shift": 2,
        "fnb_breakfast_capture_percent": Decimal("55"),
        "fnb_breakfast_price_krw": Decimal("28000"),
        "fnb_other_revenue_krw": Decimal("45000000"),
        "has_pms_installed": True,
        "has_foreign_language_front_desk": True,
        "has_staff_training_completed": True,
        "fnb_outlet_count": 2,
        "provides_breakfast_service": True,
        "banquet_capacity_persons": 80,
        "banquet_area_sqm": Decimal("120"),
        "has_ancillary_facility": True,
        "cctv_retention_days": 30,
        "has_anti_terror_security_24h": True,
        "hot_water_tank_celsius": Decimal("62"),
        "hot_water_tap_celsius": Decimal("52"),
        "cold_water_celsius": Decimal("18"),
        "cooling_tower_count": 1,
    }
    base_kwargs.update(overrides)
    return HotelPropertyProfile(**base_kwargs)  # type: ignore[arg-type]


class TestHotelOperationsEngine(unittest.TestCase):
    """Verify 2026 Korean hotel payroll, housekeeping, linen PAR, star-rating compliance, and USALI KPIs."""

    def test_109_2026_employer_payroll_burden_and_minimum_wage_guard(self) -> None:
        without_severance = calculate_employer_payroll_breakdown(
            company_size_tier=CompanySizeTier.UNDER_150,
            include_severance_accrual=False,
        )
        # 4.75% + 3.595% + 0.4724% (3.595% * 13.14% = 0.004724) + 1.15% + 0.86% = 0.108274
        self.assertEqual(without_severance.national_pension_rate, Decimal("0.0475"))
        self.assertEqual(without_severance.health_insurance_rate, Decimal("0.03595"))
        self.assertEqual(without_severance.long_term_care_rate, Decimal("0.004724"))
        self.assertEqual(without_severance.employment_insurance_rate, Decimal("0.0115"))
        self.assertEqual(without_severance.industrial_accident_rate, Decimal("0.0086"))
        self.assertEqual(without_severance.total_burden_rate, Decimal("0.108274"))

        with_severance = calculate_employer_payroll_breakdown(
            company_size_tier=CompanySizeTier.UNDER_150,
            include_severance_accrual=True,
        )
        self.assertGreater(with_severance.total_cost_multiplier, Decimal("1.19"))

        illegal_wage_profile = _sample_four_star_profile(housekeeping_hourly_wage_krw=Decimal("9900"))
        with self.assertRaises(ValueError):
            estimate_hotel_monthly_operations(illegal_wage_profile)

    def test_110_housekeeping_and_front_desk_night_shift_50pct_premium(self) -> None:
        three_star_estimate = estimate_hotel_monthly_operations(
            _sample_four_star_profile(star_tier=HotelStarTier.THREE_STAR, fnb_outlet_count=1)
        )
        five_star_estimate = estimate_hotel_monthly_operations(
            _sample_four_star_profile(star_tier=HotelStarTier.FIVE_STAR, fnb_outlet_count=3)
        )
        three_star_hk = next(line for line in three_star_estimate.cost_lines if line.line_id == "ROOMS-HK-LABOR")
        five_star_hk = next(line for line in five_star_estimate.cost_lines if line.line_id == "ROOMS-HK-LABOR")
        # 5-star (10 rooms/shift) requires strictly more shifts than 3-star (16 rooms/shift)
        self.assertGreater(five_star_hk.quantity, three_star_hk.quantity)

        day_fd = next(line for line in five_star_estimate.cost_lines if line.line_id == "ROOMS-FD-DAY-LABOR")
        night_fd = next(line for line in five_star_estimate.cost_lines if line.line_id == "ROOMS-FD-NIGHT-LABOR")
        # Night shift pays 13.6 paid-equivalent hours vs 9.6 for day shift (Labor Standards Act Art. 56(3) +50%)
        ratio = night_fd.unit_cost_krw / day_fd.unit_cost_krw
        self.assertAlmostEqual(float(ratio), 13.6 / 9.6, places=3)

    def test_111_linen_par_shortage_triggers_p0_and_wash_lifecycle(self) -> None:
        self.assertEqual(determine_target_linen_par(LaundryOperatingMode.IN_HOUSE_LAUNDRY, Decimal("70")), 3)
        self.assertEqual(determine_target_linen_par(LaundryOperatingMode.IN_HOUSE_LAUNDRY, Decimal("85")), 4)
        self.assertEqual(determine_target_linen_par(LaundryOperatingMode.OUTSOURCED_24H, Decimal("65")), 4)
        self.assertEqual(determine_target_linen_par(LaundryOperatingMode.OUTSOURCED_48H, Decimal("65")), 5)

        shortage_estimate = estimate_hotel_monthly_operations(
            _sample_four_star_profile(
                laundry_mode=LaundryOperatingMode.OUTSOURCED_24H,
                current_linen_par_level=Decimal("3.0"),
            )
        )
        self.assertEqual(shortage_estimate.target_linen_par_level, 4)
        shortage_line = next(
            line for line in shortage_estimate.cost_lines if line.line_id == "ROOMS-LINEN-PAR-SHORTAGE"
        )
        self.assertEqual(shortage_line.priority_tier, PriorityTier.P0_MANDATORY)
        self.assertEqual(shortage_line.quantity, Decimal("150"))

        wear_line = next(line for line in shortage_estimate.cost_lines if line.line_id == "ROOMS-LINEN-WEAR")
        self.assertGreater(wear_line.quantity, Decimal("0"))

    def test_112_star_rating_and_legionella_compliance_audit(self) -> None:
        compliant_alerts = audit_star_rating_and_statutory_compliance(_sample_four_star_profile())
        self.assertEqual(compliant_alerts, ())

        non_compliant_profile = _sample_four_star_profile(
            has_pms_installed=False,
            has_foreign_language_front_desk=False,
            fnb_outlet_count=1,
            cctv_retention_days=14,
            hot_water_tank_celsius=Decimal("54"),
            cold_water_celsius=Decimal("23"),
        )
        alerts = audit_star_rating_and_statutory_compliance(non_compliant_profile)
        alert_ids = {alert.alert_id for alert in alerts}
        self.assertIn("RATING-PMS-MISSING", alert_ids)
        self.assertIn("RATING-FOREIGN-LANG", alert_ids)
        self.assertIn("RATING-FNB-OUTLETS", alert_ids)
        self.assertIn("SAFETY-CCTV-RETENTION", alert_ids)
        self.assertIn("HYGIENE-LEGIONELLA-TEMP", alert_ids)
        self.assertTrue(any(alert.severity is ComplianceSeverity.RATING_HOLD_RISK for alert in alerts))
        self.assertTrue(any(alert.severity is ComplianceSeverity.STATUTORY_RISK for alert in alerts))

    def test_113_usali_kpi_ftc_useful_life_and_knapsack_bridge(self) -> None:
        tv_life, tv_annual = calculate_ffe_annual_depreciation_krw("tv", Decimal("900000"))
        self.assertEqual(tv_life, 9)
        self.assertEqual(tv_annual, Decimal("100000"))
        hairdryer_life, _ = calculate_ffe_annual_depreciation_krw("hairdryer", Decimal("90000"))
        self.assertEqual(hairdryer_life, 3)

        profile = _sample_four_star_profile(
            current_linen_par_level=Decimal("4.0"),
            actual_fnb_food_cost_percent=Decimal("38"),
        )
        first_estimate = estimate_hotel_monthly_operations(profile)
        second_estimate = estimate_hotel_monthly_operations(profile)
        self.assertEqual(first_estimate.estimate_hash_sha256, second_estimate.estimate_hash_sha256)
        self.assertEqual(first_estimate.kpi_snapshot.rooms_available_nights, 4500)
        self.assertGreater(first_estimate.kpi_snapshot.estimated_gop_krw, Decimal("0"))
        self.assertTrue(any("fnb_food_cost_above_35pct" in warning for warning in first_estimate.benchmark_warnings))

        markdown_report = format_hotel_operations_markdown(first_estimate)
        self.assertIn("USALI 12판 요약 손익", markdown_report)
        self.assertIn("ROOMS-FD-NIGHT-LABOR", markdown_report)

        budget_requests = build_budget_requests_from_hotel_estimate(first_estimate)
        plan = optimize_budget_allocation(
            plan_id="OPS-USALI-BRIDGE",
            plan_title="4성급 월간 운영 예산 배분",
            total_budget_krw=first_estimate.total_p0_mandatory_cost_krw + Decimal("20000000"),
            request_items=budget_requests,
            budget_bucket_krw=Decimal("100000"),
        )
        self.assertFalse(plan.is_mandatory_budget_deficit)
        self.assertGreater(len(plan.selected_mandatory), 0)
        self.assertLessEqual(
            plan.mandatory_allocated_krw + plan.discretionary_allocated_krw,
            plan.total_budget_krw,
        )


if __name__ == "__main__":
    unittest.main()
