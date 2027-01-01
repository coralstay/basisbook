# ---
# title: basisbook.domain.expenditure_taxonomy.formatter
# description: 'OPEX(일상 운영) 대 CAPEX(실내건축·리모델링) 분리 분류 및 P0/P1 판정 결과를 감사·결재용 마크다운 표로 출력하는 순수 포매터'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 구매요청 당사자·재무팀·시설위원회가 일상 운영 예산(OPEX)과 실내건축 공사 예산(CAPEX),
#   미증빙 P0 강등 내역, 외부 크롤링 선행 대상을 한눈에 검토할 수 있는 결정론적 마크다운 보고서를 제공한다.
# [동작] 입력: TrackSplitClassificationReport -> 처리: 트랙별 표·금액 합계 조립 -> 출력: 마크다운 문자열.
# [확인] tests/unit/test_expenditure_taxonomy.py.
# [한계] HTML/PDF 변환은 수행하지 않으며 순수 마크다운 문자열만 반환한다.

"""Pure Markdown formatter for OPEX/CAPEX split expenditure classification reports."""

from __future__ import annotations

from decimal import Decimal

from basisbook.domain.expenditure_taxonomy.models import (
    ClassifiedPurchaseRequest,
    TrackSplitClassificationReport,
)


def _format_krw(amount: Decimal | int) -> str:
    return f"{int(amount):,}원"


def _render_track_table(items: tuple[ClassifiedPurchaseRequest, ...]) -> list[str]:
    if not items:
        return ["- 해당 트랙 요청 없음"]
    lines = [
        "| 요청 ID | 부서 | 표준 분류 코드 | 도메인 | 최종 등급(판정) | 예상 금액 | 결재선 | 수집 경로 |",
        "| :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |",
    ]
    for item in items:
        lines.append(
            f"| `{item.request_id}` | {item.requester_department} | `{item.taxonomy_code}` | "
            f"`{item.domain.value}` | `{item.final_priority.value}` (`{item.priority_verdict.value}`) | "
            f"{_format_krw(item.estimated_amount_krw)} | `{item.approval_lane.value}` | `{item.intake_route.value}` |"
        )
    return lines


def render_classification_report_markdown(report: TrackSplitClassificationReport) -> str:
    """Render a deterministic OPEX vs CAPEX classification summary report in Markdown."""
    lines = [
        "# 지출 분류 · 트랙 분리 · P0/P1 자동 판정 보고서",
        "",
        f"- **전체 요청**: `{report.total_requests_count}`건",
        f"- **트랙 A (일상 운영 OPEX)**: `{len(report.opex_requests)}`건 · 합계 `{_format_krw(report.opex_total_krw)}`",
        f"- **트랙 B (실내건축·리모델링 CAPEX)**: `{len(report.capex_requests)}`건 · 합계 `{_format_krw(report.capex_total_krw)}`",
        f"- **미증빙 P0 -> P1 자동 강등**: `{report.downgraded_p0_count}`건",
        f"- **비정형 웹 크롤링 선행 필요**: `{report.external_crawler_required_count}`건",
        "",
        "## 트랙 A: 일상 운영 구매·비용 지출 (OPEX — 호텔·사무/IT·주변 액티비티·금융상품)",
        "",
        *_render_track_table(report.opex_requests),
        "",
        "## 트랙 B: 리모델링·신축·실내건축공사 (CAPEX — 10대 공종)",
        "",
        *_render_track_table(report.capex_requests),
    ]
    return "\n".join(lines) + "\n"
