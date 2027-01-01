#!/usr/bin/env python3
# ---
# title: scripts.test_web_bundle_budget
# description: '정적 웹 번들 gzip 예산 및 외부 CDN 금지 게이트(check_web_bundle_budget) 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 정적 웹 번들 예산 게이트가 실제 저장소에서 통과하고, 예산 초과·외부 CDN 유입·자산 누락을
#   확실히 차단하는지 단위 테스트로 보증해야 한다.
# [동작] 입력: 실제 basisbook 저장소와 임시 위반 픽스처 디렉터리 ->
#   처리: audit_web_bundle_budgets 실행 -> 출력: PASS/FAIL 및 위반 코드 단언.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_web_bundle_budget.py -v.
# [한계] 정적 자산 파일 검사만 다루며 런타임 네트워크 요청은 브라우저 E2E가 검증한다.

"""Unit tests for basisbook static web bundle gzip budget and zero-CDN gate."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
REPOSITORY_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from check_web_bundle_budget import (  # noqa: E402
    audit_web_bundle_budgets,
    render_markdown_summary,
)


class TestWebBundleBudget(unittest.TestCase):
    """Verify static gzip budgets and external CDN bans for basisbook web assets."""

    def test_real_repository_assets_pass_default_budgets(self) -> None:
        report = audit_web_bundle_budgets(REPOSITORY_ROOT)
        self.assertEqual(report["verdict"], "PASS", report["findings"])
        self.assertEqual(report["summary"]["assets_audited"], 11)
        markdown = render_markdown_summary(report)
        self.assertIn("Static Web Bundle Gzip Budget Gate (`PASS`)", markdown)

    def test_detects_gzip_budget_overflow_and_external_cdn_violation(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            web_dir = temp_root / "src" / "basisbook" / "web"
            web_dir.mkdir(parents=True)
            oversized_js = web_dir / "workspace.js"
            oversized_js.write_bytes(os.urandom(8192))
            cdn_html = web_dir / "hub.html"
            cdn_html.write_text(
                '<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>\n',
                encoding="utf-8",
            )
            custom_budgets = (
                ("src/basisbook/web/workspace.js", 1.0, "workspace_js"),
                ("src/basisbook/web/hub.html", 5.0, "workspace_html"),
                ("src/basisbook/web/missing.html", 5.0, "workspace_html"),
            )
            report = audit_web_bundle_budgets(
                temp_root,
                asset_budgets=custom_budgets,
                max_total_workspace_kib=5.0,
            )
            self.assertEqual(report["verdict"], "FAIL")
            finding_codes = {item["code"] for item in report["findings"]}
            self.assertIn("ASSET_GZIP_BUDGET_EXCEEDED", finding_codes)
            self.assertIn("FORBIDDEN_EXTERNAL_CDN", finding_codes)
            self.assertIn("MISSING_WEB_ASSET", finding_codes)
            self.assertIn("TOTAL_WORKSPACE_BUDGET_EXCEEDED", finding_codes)


if __name__ == "__main__":
    unittest.main()
