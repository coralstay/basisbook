#!/usr/bin/env python3
# ---
# title: scripts.run_hotel_operations_demo
# description: 'USALI 12판·2026 관광호텔업 등급지표·2026 최저임금/4대보험·레지오넬라 기준 150실 4성급 호텔 월간 운영 가견적 데모'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 150실 4성급 호텔이 객실 수·점유율·세탁 방식·설비 현황만 입력했을 때 USALI 12판 손익,
#   2026 노무·4대보험·야간 가산, 린넨 PAR 부족분 P0 분리, 2026 등급·레지오넬라 준수 감사 결과를
#   터미널에서 즉시 검증할 수 있도록 실행 가능한 데모를 제공한다.
# [동작] 입력: 150실 4성급 호텔 샘플 HotelPropertyProfile ->
#   처리: estimate_hotel_monthly_operations 및 format_hotel_operations_markdown 실행 ->
#   출력: 한국어 마크다운 월간 운영 가견적 보고서.
# [확인] PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/run_hotel_operations_demo.py.
# [한계] 샘플 수치는 시연용이며 실제 호텔에서는 공급사 계약 단가와 실제 점유율·식음 매출을 주입한다.

"""Runnable CLI demonstration of the USALI 12th hotel operations preliminary cost estimator."""

from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPOSITORY_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from basisbook.domain.hotel_operations import (  # noqa: E402
    HotelPropertyProfile,
    HotelStarTier,
    LaundryOperatingMode,
    estimate_hotel_monthly_operations,
    format_hotel_operations_markdown,
)


def main() -> int:
    """Run a realistic 150-room 4-star Korean hotel monthly operating estimate and compliance demo."""
    sample_profile = HotelPropertyProfile(
        hotel_name="코럴스테이 서울 150실 4성급 호텔 (2026 성수기 월간 가견적)",
        star_tier=HotelStarTier.FOUR_STAR,
        available_rooms_count=150,
        period_days=30,
        expected_occupancy_percent=Decimal("82"),
        average_daily_rate_krw=Decimal("185000"),
        gross_floor_area_sqm=Decimal("9200"),
        laundry_mode=LaundryOperatingMode.OUTSOURCED_24H,
        current_linen_par_level=Decimal("3.5"),
        front_desk_shifts_per_day=3,
        front_desk_agents_per_shift=2,
        fnb_breakfast_capture_percent=Decimal("55"),
        fnb_breakfast_price_krw=Decimal("28000"),
        fnb_other_revenue_krw=Decimal("45000000"),
        has_pms_installed=True,
        has_foreign_language_front_desk=True,
        has_staff_training_completed=True,
        fnb_outlet_count=2,
        provides_breakfast_service=True,
        banquet_capacity_persons=80,
        banquet_area_sqm=Decimal("120"),
        has_ancillary_facility=True,
        cctv_retention_days=21,  # 30일 미달 -> 등급보류 위험 자동 탐지 시연
        has_anti_terror_security_24h=True,
        hot_water_tank_celsius=Decimal("58"),  # 60℃ 미달 -> 레지오넬라 수온 경보 자동 탐지 시연
        hot_water_tap_celsius=Decimal("52"),
        cold_water_celsius=Decimal("18"),
        cooling_tower_count=1,
    )
    estimate = estimate_hotel_monthly_operations(sample_profile)
    print(format_hotel_operations_markdown(estimate))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
