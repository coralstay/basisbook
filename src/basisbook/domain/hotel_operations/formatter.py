# ---
# title: basisbook.domain.hotel_operations.formatter
# description: 'USALI 12판 호텔 월간 운영 가견적·STR KPI·성급·레지오넬라 P0 감사 결과를 한국어 마크다운 표로 출력하는 순수 포매터'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 호텔 총지배인과 재무·시설 담당자가 USALI 12판 손익, STR 경영지표, 부서별 산출 공식,
#   2026 등급보류·레지오넬라 P0 감사 경보를 한눈에 검토하고 근거 출처를 확인하도록 마크다운 보고서를 생성한다.
# [동작] 입력: HotelMonthlyBudgetEstimate ->
#   처리: KPI 요약표·계정별 산출표·법정/등급 경보표·벤치마크 경고 조립 -> 출력: 마크다운 문자열.
# [확인] tests/unit/test_hotel_operations_engine.py 및 scripts/run_hotel_operations_demo.py.
# [한계] 차트·CSV/JSON API 렌더링은 외곽 어댑터 계층에서 수행하며 PDF 변환은 제외한다.

"""Pure Markdown report formatter for USALI 12th hotel operations preliminary cost estimates."""

from __future__ import annotations

from decimal import Decimal

from basisbook.domain.hotel_operations.models import HotelMonthlyBudgetEstimate


def _format_krw(amount: Decimal) -> str:
    return f"{int(amount):,}원"


def format_hotel_operations_markdown(estimate: HotelMonthlyBudgetEstimate) -> str:
    """Render a hotel monthly operating estimate and compliance audit as readable Korean Markdown."""
    kpi = estimate.kpi_snapshot
    payroll = estimate.payroll_breakdown
    lines: list[str] = [
        f"# 호텔 월간 운영 가견적 보고서: {estimate.hotel_name}",
        "",
        f"- **성급**: `{estimate.star_tier.value}` · **산정 기간**: `{estimate.period_days}일` · **목표 린넨 PAR**: `{estimate.target_linen_par_level} PAR`",
        f"- **2026 사업주 노무비 배수**: `{payroll.total_cost_multiplier:.4f}x` (4대보험 + 퇴직급여 충당율 `{(payroll.total_burden_rate * Decimal('100')):.2f}%`)",
        f"- **가견적 해시 (SHA-256)**: `{estimate.estimate_hash_sha256[:16]}` · **사람 승인 필요**: `{estimate.requires_human_approval}`",
    ]
    if estimate.approval_reasons:
        lines.append(f"- **승인 사유**: `{', '.join(estimate.approval_reasons)}`")

    lines.extend(
        [
            "",
            "## 1. USALI 12판 요약 손익 및 STR 핵심 성과지표",
            "",
            "| 지표 | 산출값 | 비고 |",
            "| :--- | ---: | :--- |",
            f"| 판매가능 객실·박 / 예상 투숙 객실·박 | `{kpi.rooms_available_nights:,}` / `{int(kpi.occupied_room_nights):,}` | 점유율 기반 수요 동인 |",
            f"| 객실 매출 / 식음 매출 / 총영업매출 | `{_format_krw(kpi.rooms_revenue_krw)}` / `{_format_krw(kpi.fnb_revenue_krw)}` / **`{_format_krw(kpi.total_operating_revenue_krw)}`** | USALI Schedule 1 + 2 |",
            f"| RevPAR / TRevPAR | `{_format_krw(kpi.revpar_krw)}` / `{_format_krw(kpi.trevpar_krw)}` | 판매가능객실당 매출 |",
            f"| 객실부문 직접비 / CPOR / 객실이익률 | `{_format_krw(kpi.rooms_direct_cost_krw)}` / `{_format_krw(kpi.rooms_cpor_krw)}` / `{kpi.rooms_departmental_profit_margin_percent}%` | 판매객실당 직접원가 |",
            f"| 식음료 식자재 원가율 / 프라임 코스트율 | `{kpi.fnb_food_cost_percent}%` / `{kpi.fnb_prime_cost_percent}%` | 기준선 35% / 75% 이하 |",
            f"| 시설·에너지 합계(POMEC) / EWW 비중 | `{_format_krw(kpi.pomec_total_krw)}` (`{kpi.pomec_percent_of_revenue}%`) / `{kpi.eww_percent_of_revenue}%` | 기준선 8~12% / 5~8% |",
            f"| 예상 매출총영업이익 (GOP) / GOPPAR | **`{_format_krw(kpi.estimated_gop_krw)}`** (`{kpi.gop_margin_percent}%`) / `{_format_krw(kpi.goppar_krw)}` | 운영 효율 핵심 지표 |",
            f"| FF&E 대체적립금 / 적립 후 EBITDA 대용치 | `{_format_krw(kpi.ffe_reserve_krw)}` / `{_format_krw(kpi.ebitda_proxy_after_ffe_krw)}` | USALI 표준 3~5% 적립 |",
            f"| 총운영비용 (`P0` 필수 / `P1` 재량·적립) | `{_format_krw(estimate.total_operating_cost_krw)}` (`{_format_krw(estimate.total_p0_mandatory_cost_krw)}` / `{_format_krw(estimate.total_p1_discretionary_cost_krw)}`) | 판매가능객실당 비용 `{_format_krw(kpi.total_cost_par_krw)}` |",
            "",
            "## 2. USALI 12판 계정별 가견적 산출 내역",
            "",
            "| 코드 | USALI 계정 | 부서 | 항목 | 등급 | 추정여부 | 금액 (KRW) | 산출 공식 |",
            "| :--- | :--- | :--- | :--- | :---: | :---: | ---: | :--- |",
        ]
    )
    for item in estimate.cost_lines:
        estimate_badge = "벤치마크" if item.is_benchmark_estimated else "확정·법정"
        lines.append(
            f"| `{item.line_id}` | `{item.usali_schedule.value}` | {item.department_name} | {item.item_name} "
            f"| `{item.priority_tier.value}` | {estimate_badge} | `{_format_krw(item.total_cost_krw)}` | {item.driver_formula} |"
        )

    lines.extend(["", "## 3. 2026 관광호텔업 등급 · 레지오넬라 · 법정 안전 P0 준수 감사", ""])
    if not estimate.compliance_alerts:
        lines.append("- 결격·법정 위반 경보 `0건` (입력 조건 기준 필수 항목 충족).")
    else:
        lines.extend(
            [
                "| 경보 ID | 심각도 | 영역 | 관측값 | 필수 기준 | 내용 |",
                "| :--- | :---: | :--- | :--- | :--- | :--- |",
            ]
        )
        for alert in estimate.compliance_alerts:
            lines.append(
                f"| `{alert.alert_id}` | `{alert.severity.value}` | {alert.category} | {alert.observed_value} "
                f"| {alert.required_standard} | {alert.requirement_summary} |"
            )

    if estimate.benchmark_warnings:
        lines.extend(["", "## 4. USALI 업계 벤치마크 이탈 경고", ""])
        for warning in estimate.benchmark_warnings:
            lines.append(f"- `{warning}`")

    return "\n".join(lines) + "\n"
