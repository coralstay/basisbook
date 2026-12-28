# ---
# title: basisbook.domain.remodeling.korea_public_rates
# description: '대한건설협회 2026년 하반기 시중노임단가 및 조달청 2026년 건축공사 원가계산 제비율 기준 모델 정본'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 호텔 리모델링 노무비와 제경비 계산에서 공표 기관·적용 기준일이 명확한 공신력 기준을 코드에 고정하고,
#   미확인 직종이나 개정 요율을 덮어쓰기 가능하게 분리해 출처 불명 단가 혼입을 방지한다.
# [동작] 입력: 없음(불변 기준 표 및 제비율 정책 dataclass) ->
#   처리: 대한건설협회 2026 하반기 5개 주요 실내건축 직종 일당 및 조달청 2026 사회보험·제비율 정책 제공 ->
#   출력: KOREA_CAK_2026_H2_LABOR_RATES 및 PpsConstructionOverheadPolicy.
# [확인] tests/unit/test_hotel_budget_and_remodeling.py (TEST-105, TEST-106).
# [한계] 본 정본은 1일 8시간 기본급 기준의 5개 직종만 기본 내장하며, 타 직종과 공사 규모별 최신 조달청 간접노무·안전관리비율은 공고일 기준 엑셀에서 주입해야 한다.

"""Published 2026 Korean public construction labor rates and PPS overhead policy models."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class PublicLaborRateEntry:
    """Published daily construction trade wage (8-hour base wage, KRW)."""

    trade_code: str
    trade_name_ko: str
    daily_wage_krw: Decimal
    effective_from_date: date
    published_by: str
    source_reference: str


KOREA_CAK_2026_H2_LABOR_RATES: dict[str, PublicLaborRateEntry] = {
    "common_laborer": PublicLaborRateEntry(
        trade_code="common_laborer",
        trade_name_ko="보통인부",
        daily_wage_krw=Decimal("172698"),
        effective_from_date=date(2026, 9, 1),
        published_by="대한건설협회",
        source_reference="2026년 하반기 적용 건설업 임금실태조사 보고서 (2026-09-01 시행, 1일 8시간 기준)",
    ),
    "waterproofer": PublicLaborRateEntry(
        trade_code="waterproofer",
        trade_name_ko="방수공",
        daily_wage_krw=Decimal("233163"),
        effective_from_date=date(2026, 9, 1),
        published_by="대한건설협회",
        source_reference="2026년 하반기 적용 건설업 임금실태조사 보고서 (2026-09-01 시행, 1일 8시간 기준)",
    ),
    "interior_finisher": PublicLaborRateEntry(
        trade_code="interior_finisher",
        trade_name_ko="내장공",
        daily_wage_krw=Decimal("258904"),
        effective_from_date=date(2026, 9, 1),
        published_by="대한건설협회",
        source_reference="2026년 하반기 적용 건설업 임금실태조사 보고서 (2026-09-01 시행, 1일 8시간 기준)",
    ),
    "painter": PublicLaborRateEntry(
        trade_code="painter",
        trade_name_ko="도장공",
        daily_wage_krw=Decimal("268225"),
        effective_from_date=date(2026, 9, 1),
        published_by="대한건설협회",
        source_reference="2026년 하반기 적용 건설업 임금실태조사 보고서 (2026-09-01 시행, 1일 8시간 기준)",
    ),
    "tiler": PublicLaborRateEntry(
        trade_code="tiler",
        trade_name_ko="타일공",
        daily_wage_krw=Decimal("294379"),
        effective_from_date=date(2026, 9, 1),
        published_by="대한건설협회",
        source_reference="2026년 하반기 적용 건설업 임금실태조사 보고서 (2026-09-01 시행, 1일 8시간 기준)",
    ),
}


@dataclass(frozen=True, slots=True)
class PpsConstructionOverheadPolicy:
    """Public Procurement Service (조달청) 2026 building remodeling cost-rate parameters."""

    policy_id: str
    policy_label: str
    effective_date: date
    indirect_labor_rate_percent: Decimal = Decimal("14.0")
    health_insurance_rate_percent: Decimal = Decimal("3.595")
    national_pension_rate_percent: Decimal = Decimal("4.75")
    long_term_care_of_health_percent: Decimal = Decimal("13.14")
    industrial_safety_rate_percent: Decimal = Decimal("2.93")
    other_expense_rate_percent: Decimal = Decimal("5.5")
    general_admin_rate_percent: Decimal = Decimal("6.0")
    profit_rate_percent: Decimal = Decimal("12.0")
    value_added_tax_rate_percent: Decimal = Decimal("10.0")
    rounding_unit_decimal: Decimal = Decimal("1000")
    source_reference: str = "조달청 2026년 건축공사 원가계산 제비율 적용기준 (건강 3.595% · 국민연금 4.75% · 장기요양 건강보험의 13.14%)"
