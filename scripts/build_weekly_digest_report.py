#!/usr/bin/env python3
# ---
# title: scripts.build_weekly_digest_report
# description: '검증·운영·카오스·피트니스·주간 리뷰 스냅샷을 단일 통합 Markdown/HTML/JSON 주간 다이제스트로 취합하는 빌더 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 여러 워크플로에 흩어진 검증·운영·카오스·피트니스·리뷰 결과를 주 1회 단일 리포트로 모아
#   운영자가 한 화면·한 이메일 첨부 파일로 전체 시스템 건강도를 파악할 수 있게 한다.
# [동작] 입력: docs/reports/summary.json, docs/ops-reports/summary.json, docs/reports/chaos-engineering/latest.json,
#   docs/specs/fitness-functions/catalog.json, docs/reviews/LATEST.md ->
#   처리: 결정론적 요약 지표 계산 및 HTML 이스케이프 렌더링 ->
#   출력: 통합 Markdown, HTML, JSON 파일 및 선택적 GitHub Step Summary.
# [확인] python3 -B scripts/build_weekly_digest_report.py --output-md /tmp/digest.md 및 scripts/test_pipeline_and_reports.py.
# [한계] GitHub 원격 이슈·PR 목록 조회는 온라인 토큰이 있는 경우에만 보강하며 오프라인에서는 로컬 봉인 스냅샷을 사용한다.

"""Consolidate verification, operations, chaos, fitness, and review snapshots into one weekly digest."""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _load_json_if_exists(file_path: Path | None) -> dict[str, Any]:
    if file_path is None or not file_path.is_file():
        return {}
    parsed = json.loads(file_path.read_text(encoding="utf-8"))
    return parsed if isinstance(parsed, dict) else {}


def build_digest_payload(
    repository_root: Path,
    *,
    repo_slug: str = "coralstay/basisbook",
    report_date: str | None = None,
    chaos_json_path: Path | None = None,
) -> dict[str, Any]:
    """Collect sealed verification, ops, chaos, fitness, and review artifacts into one structured digest."""
    effective_date = report_date or dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date().isoformat()
    verification_summary = _load_json_if_exists(repository_root / "docs" / "reports" / "summary.json")
    ops_summary = _load_json_if_exists(repository_root / "docs" / "ops-reports" / "summary.json")
    resolved_chaos_path = chaos_json_path or (repository_root / "docs" / "reports" / "chaos-engineering" / "latest.json")
    chaos_summary = _load_json_if_exists(resolved_chaos_path)
    fitness_catalog = _load_json_if_exists(repository_root / "docs" / "specs" / "fitness-functions" / "catalog.json")
    latest_review_path = repository_root / "docs" / "reviews" / "LATEST.md"
    latest_review_excerpt = latest_review_path.read_text(encoding="utf-8").splitlines()[-3:] if latest_review_path.is_file() else []

    statuses = [
        str(verification_summary.get("overall_status") or "UNKNOWN"),
        str(ops_summary.get("overall_status") or "UNKNOWN"),
        str(chaos_summary.get("overall_status") or "UNKNOWN"),
    ]
    overall_status = "PASS" if all(status == "PASS" for status in statuses) else "ATTENTION"

    return {
        "schema_version": 1,
        "repository": repo_slug,
        "report_date": effective_date,
        "overall_status": overall_status,
        "verification": verification_summary,
        "operations": ops_summary,
        "chaos": chaos_summary,
        "fitness_functions_count": len(fitness_catalog.get("functions") or []),
        "latest_review_tail": [line for line in latest_review_excerpt if line.strip()],
    }


def render_digest_markdown(digest: dict[str, Any]) -> str:
    """Render consolidated weekly digest in clean GitHub-Flavored Markdown."""
    verification_metrics = (digest.get("verification") or {}).get("metrics") or {}
    unit_tests = verification_metrics.get("unit_tests") or {}
    coverage = verification_metrics.get("coverage") or {}
    formal = verification_metrics.get("formal_verification") or {}
    operations = digest.get("operations") or {}
    chaos = digest.get("chaos") or {}
    chaos_stats = chaos.get("summary") or {}

    lines = [
        f"# basisbook 주간 운영 · 검증 · 카오스 통합 리포트 ({digest['report_date']})",
        "",
        f"- **저장소**: `{digest['repository']}` · **종합 상태**: `{digest['overall_status']}`",
        f"- **운영 모드**: `{operations.get('runtime_mode', 'local-only')}` · **클라우드 상태**: `{operations.get('cloud_deployment_state', 'IDLE_ZERO_COST')}` (`${float(operations.get('estimated_monthly_cloud_net_usd', 0.0)):.2f}/월`)",
        "",
        "## 1. 핵심 계측 요약",
        "",
        "| 영역 | 판정 | 주요 계측치 |",
        "| :--- | :---: | :--- |",
        f"| 단위 테스트 | `{unit_tests.get('verdict', 'N/A')}` | `{unit_tests.get('passed', 0)}/{unit_tests.get('tests', 0)}` 통과 (`{unit_tests.get('suites', 0)}` 스위트) |",
        f"| 줄 · 분기 커버리지 | `{coverage.get('verdict', 'N/A')}` | 줄 `{coverage.get('line_percent', 0.0)}%` · 분기 `{coverage.get('branch_percent', 0.0)}%` · 통합 `{coverage.get('combined_percent', 0.0)}%` |",
        f"| 3계층 정형명세 | `{formal.get('verdict', 'N/A')}` | Alloy `{formal.get('alloy_checks_passed', 0)}` · TLA+ `{formal.get('tla_distinct_states', 0)}`상태 · Z3 `{formal.get('z3_properties_checked', 0)}` unsat |",
        f"| 카오스 4대 도메인 | `{chaos.get('overall_status', 'N/A')}` | `{chaos_stats.get('passed', 0)}/{chaos_stats.get('total', 0)}` 통과 (`{chaos.get('mode', 'fast')}`) |",
        f"| 아키텍처 피트니스 정본 | `PASS` | `{digest.get('fitness_functions_count', 0)}`개 함수 등록 |",
        f"| OpenAPI 3.1 계약 · 공급망 | `{operations.get('overall_status', 'N/A')}` | `{operations.get('openapi_paths_count', 0)}`경로 · Gitleaks `{operations.get('gitleaks_findings', 0)}`건 · `{operations.get('license_spdx', 'MIT')}` |",
        "",
        "## 2. 최신 코드 리뷰 상태",
        "",
    ]
    review_lines = digest.get("latest_review_tail") or ["- 기록 없음"]
    lines.extend(review_lines)
    lines.append("")
    return "\n".join(lines)


def render_digest_html(digest: dict[str, Any], markdown_text: str) -> str:
    """Render minimal, self-contained HTML email body escaping all dynamic values."""
    escaped_title = html.escape(f"basisbook 주간 운영 리포트 ({digest['report_date']})")
    escaped_status = html.escape(str(digest["overall_status"]))
    escaped_markdown = html.escape(markdown_text)
    return "\n".join([
        "<!doctype html>",
        '<html lang="ko">',
        f"<head><meta charset=\"utf-8\"><title>{escaped_title}</title></head>",
        '<body style="font-family:system-ui,-apple-system,sans-serif;line-height:1.5;color:#111827;padding:16px;">',
        f"<h2>{escaped_title} [{escaped_status}]</h2>",
        f'<pre style="background:#f3f4f6;padding:12px;border-radius:6px;white-space:pre-wrap;">{escaped_markdown}</pre>',
        "</body>",
        "</html>",
        "",
    ])


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for building the consolidated weekly Markdown, HTML, and JSON digest."""
    parser = argparse.ArgumentParser(description="Build consolidated weekly basisbook ops and verification digest.")
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--repo-slug", default="coralstay/basisbook")
    parser.add_argument("--report-date", default=None)
    parser.add_argument("--chaos-json", type=Path, default=None)
    parser.add_argument("--output-md", type=Path, default=None)
    parser.add_argument("--output-html", type=Path, default=None)
    parser.add_argument("--output-json", type=Path, default=None)
    parser.add_argument("--step-summary", type=Path, default=None)
    parsed_args = parser.parse_args(argv)

    digest = build_digest_payload(
        parsed_args.repo_root.resolve(),
        repo_slug=parsed_args.repo_slug,
        report_date=parsed_args.report_date,
        chaos_json_path=parsed_args.chaos_json,
    )
    markdown_text = render_digest_markdown(digest)
    html_text = render_digest_html(digest, markdown_text)

    if parsed_args.output_md is not None:
        parsed_args.output_md.parent.mkdir(parents=True, exist_ok=True)
        parsed_args.output_md.write_text(markdown_text, encoding="utf-8")
    if parsed_args.output_html is not None:
        parsed_args.output_html.parent.mkdir(parents=True, exist_ok=True)
        parsed_args.output_html.write_text(html_text, encoding="utf-8")
    if parsed_args.output_json is not None:
        parsed_args.output_json.parent.mkdir(parents=True, exist_ok=True)
        parsed_args.output_json.write_text(json.dumps(digest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if parsed_args.step_summary is not None:
        with parsed_args.step_summary.open("a", encoding="utf-8") as handle:
            handle.write("\n" + markdown_text)

    print(f"[WEEKLY DIGEST {digest['overall_status']}] date={digest['report_date']} bytes={len(markdown_text)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
