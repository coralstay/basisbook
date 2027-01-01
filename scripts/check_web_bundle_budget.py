#!/usr/bin/env python3
# ---
# title: scripts.check_web_bundle_budget
# description: '로컬 역할별 워크스페이스(src/basisbook/web) 및 GitHub Pages 정적 허브(docs) JS·CSS·HTML gzip 크기 예산과 외부 CDN 금지 회귀 게이트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 제로 의존 정적 웹 자산이 후속 기능 추가 과정에서 비대해지거나 외부 CDN·인라인 스크립트가 유입되는
#   성능·보안 회귀를 Continuous Integration (지속적 통합) 단계에서 기계적으로 차단해야 한다.
# [동작] 입력: 저장소 루트 및 파일별 gzip(레벨 9) 크기 상한(KiB) ->
#   처리: src/basisbook/web/*과 docs/{index.html,styles.css,app.js,data.js}의 gzip 크기와 금지 외부 CDN 토큰을 감사 ->
#   출력: PASS/FAIL 판정, JSON/텍스트 요약, 선택적 GITHUB_STEP_SUMMARY 마크다운 표.
# [확인] python3 -B scripts/check_web_bundle_budget.py --json 및 scripts/test_web_bundle_budget.py.
# [한계] 정적 전송 크기와 외부 CDN 배제만 검증하며 실제 브라우저 렌더링 및 콘솔 오류 0건은 Headless Chrome E2E 스위트가 보완한다.

"""Enforce gzip size budgets and zero-CDN invariants for basisbook web workspaces and GitHub Pages assets."""

from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_ASSET_BUDGETS_KIB: tuple[tuple[str, float, str], ...] = (
    ("src/basisbook/web/workspace.js", 30.0, "workspace_js"),
    ("src/basisbook/web/styles.css", 12.0, "workspace_css"),
    ("src/basisbook/web/hub.html", 12.0, "workspace_html"),
    ("src/basisbook/web/shop.html", 12.0, "workspace_html"),
    ("src/basisbook/web/ops.html", 16.0, "workspace_html"),
    ("src/basisbook/web/partner.html", 12.0, "workspace_html"),
    ("src/basisbook/web/audit.html", 12.0, "workspace_html"),
    ("docs/app.js", 35.0, "pages_js"),
    ("docs/styles.css", 20.0, "pages_css"),
    ("docs/index.html", 24.0, "pages_html"),
    ("docs/data.js", 260.0, "pages_data"),
)

DEFAULT_TOTAL_WORKSPACE_BUDGET_KIB = 70.0
FORBIDDEN_CDN_PATTERN = re.compile(
    r"(?:https?:)?//(?:cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class AssetBudgetFinding:
    """Single static web asset budget or external-CDN violation."""

    code: str
    target: str
    detail: str


def compute_gzip_kib(file_path: Path) -> float:
    """Compute gzip level-9 compressed size of a file in KiB."""
    compressed_bytes = gzip.compress(file_path.read_bytes(), compresslevel=9)
    return round(len(compressed_bytes) / 1024.0, 2)


def audit_web_bundle_budgets(
    repository_root: Path,
    *,
    asset_budgets: Sequence[tuple[str, float, str]] = DEFAULT_ASSET_BUDGETS_KIB,
    max_total_workspace_kib: float = DEFAULT_TOTAL_WORKSPACE_BUDGET_KIB,
) -> dict[str, Any]:
    """Audit all basisbook workspace and GitHub Pages static assets against gzip budgets and CDN bans."""
    findings: list[AssetBudgetFinding] = []
    measured_assets: list[dict[str, Any]] = []
    total_workspace_kib = 0.0
    total_pages_kib = 0.0

    for relative_path, max_kib, category in asset_budgets:
        full_path = repository_root / relative_path
        if not full_path.is_file():
            findings.append(
                AssetBudgetFinding(
                    code="MISSING_WEB_ASSET",
                    target=relative_path,
                    detail="required static web asset does not exist",
                )
            )
            continue

        gzip_kib = compute_gzip_kib(full_path)
        raw_kib = round(full_path.stat().st_size / 1024.0, 2)
        if category.startswith("workspace_"):
            total_workspace_kib = round(total_workspace_kib + gzip_kib, 2)
        else:
            total_pages_kib = round(total_pages_kib + gzip_kib, 2)

        if gzip_kib > max_kib:
            findings.append(
                AssetBudgetFinding(
                    code="ASSET_GZIP_BUDGET_EXCEEDED",
                    target=relative_path,
                    detail=f"{gzip_kib:.2f} KiB > {max_kib:.2f} KiB budget",
                )
            )

        if category != "pages_data":
            source_text = full_path.read_text(encoding="utf-8", errors="ignore")
            cdn_match = FORBIDDEN_CDN_PATTERN.search(source_text)
            if cdn_match:
                findings.append(
                    AssetBudgetFinding(
                        code="FORBIDDEN_EXTERNAL_CDN",
                        target=relative_path,
                        detail=f"external CDN reference '{cdn_match.group(0)}' violates zero-dependency CSP",
                    )
                )

        measured_assets.append(
            {
                "path": relative_path,
                "category": category,
                "raw_kib": raw_kib,
                "gzip_kib": gzip_kib,
                "budget_kib": max_kib,
                "status": "PASS" if gzip_kib <= max_kib else "FAIL",
            }
        )

    if total_workspace_kib > max_total_workspace_kib:
        findings.append(
            AssetBudgetFinding(
                code="TOTAL_WORKSPACE_BUDGET_EXCEEDED",
                target="src/basisbook/web/",
                detail=f"{total_workspace_kib:.2f} KiB > {max_total_workspace_kib:.2f} KiB total budget",
            )
        )

    return {
        "verdict": "PASS" if not findings else "FAIL",
        "summary": {
            "assets_audited": len(measured_assets),
            "total_workspace_gzip_kib": total_workspace_kib,
            "max_total_workspace_kib": max_total_workspace_kib,
            "total_pages_gzip_kib": total_pages_kib,
            "findings_count": len(findings),
        },
        "assets": measured_assets,
        "findings": [
            {"code": item.code, "target": item.target, "detail": item.detail} for item in findings
        ],
    }


def render_markdown_summary(report: dict[str, Any]) -> str:
    """Render a concise Markdown summary suitable for GITHUB_STEP_SUMMARY."""
    summary = report["summary"]
    lines = [
        f"### Static Web Bundle Gzip Budget Gate (`{report['verdict']}`)",
        "",
        "| Asset | Raw (KiB) | Gzip (KiB) | Budget (KiB) | Status |",
        "| :--- | ---: | ---: | ---: | :---: |",
    ]
    for item in report["assets"]:
        lines.append(
            f"| `{item['path']}` | `{item['raw_kib']:.2f}` | `{item['gzip_kib']:.2f}` | "
            f"`<= {item['budget_kib']:.1f}` | `{item['status']}` |"
        )
    lines.append("")
    lines.append(
        f"- Total workspace assets: `{summary['total_workspace_gzip_kib']:.2f} KiB` "
        f"(budget `<= {summary['max_total_workspace_kib']:.1f} KiB`) · "
        f"Total GitHub Pages assets: `{summary['total_pages_gzip_kib']:.2f} KiB`"
    )
    return "\n".join(lines) + "\n"


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Enforce static web bundle gzip budgets for basisbook.")
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--max-total-workspace-kib", type=float, default=DEFAULT_TOTAL_WORKSPACE_BUDGET_KIB)
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    parser.add_argument("--step-summary", type=Path, default=None, help="Append Markdown table to file")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    parsed_args = parse_args(argv)
    report = audit_web_bundle_budgets(
        parsed_args.repo_root.resolve(),
        max_total_workspace_kib=parsed_args.max_total_workspace_kib,
    )
    if parsed_args.step_summary is not None:
        parsed_args.step_summary.parent.mkdir(parents=True, exist_ok=True)
        with parsed_args.step_summary.open("a", encoding="utf-8") as handle:
            handle.write(render_markdown_summary(report))
    if parsed_args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        summary = report["summary"]
        print(
            f"[WEB BUNDLE BUDGET {report['verdict']}] assets={summary['assets_audited']} "
            f"workspace_gzip={summary['total_workspace_gzip_kib']:.2f}KiB "
            f"pages_gzip={summary['total_pages_gzip_kib']:.2f}KiB "
            f"findings={summary['findings_count']}"
        )
        for item in report["findings"]:
            print(f"  - {item['code']} [{item['target']}]: {item['detail']}", file=sys.stderr)
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
