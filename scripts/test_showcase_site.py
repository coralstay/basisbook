#!/usr/bin/env python3
# ---
# title: scripts.test_showcase_site
# description: 'basisbook 정적 온보딩 허브(docs/ · scripts/site_data.py · scripts/build_site.py) 보안·AST 동기화·정본 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] basisbook 온보딩 정적 페이지와 코드 동기화 엔진이 OWASP ASVS 정적 보안, 경로·비밀키 비유출,
#   AST 포트 추출 정확도, 해부 상대 링크 실존, HTML 정적 폴백 1:1 일치를 지속적으로 만족하는지 검증한다.
# [동작] 입력: site_data 순수 코어 함수 및 실저장소 build_site.py --check --strict --json ->
#   처리: 보안 변이 차단, 데이터 이스케이프, 포트 추출, 실저장소 엄격 감사 실행 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_showcase_site.py -v.
# [한계] 오프라인 정적 보안·데이터 정합성만 검증하며 실제 브라우저 픽셀 렌더링은 별도 확인한다.

"""Unit and strict static security tests for the basisbook onboarding hub."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_site import render_data_js  # noqa: E402
from render_mermaid_diagrams import (  # noqa: E402
    find_unsafe_diagram_svg_issues,
    verify_rendered_diagrams,
)
from site_data import (  # noqa: E402
    build_showcase_dataset,
    extract_port_contracts,
    has_unsafe_css_resource,
    has_unsafe_js_sink,
    has_unsafe_svg,
    is_allowlisted_external_url,
    resolve_python_symbol_line,
    sanitize_public_text,
    strip_inline_markdown,
    sync_static_html_fallbacks,
    verify_site_artifacts,
)


class TestOnboardingSite(unittest.TestCase):
    """Verify static onboarding security guards, AST port extraction, and strict SSOT parity."""

    def test_sanitize_public_text_strips_local_home_paths(self) -> None:
        raw_text = "local=/Users/alice/githubs/basisbook ci=/home/runner/work/basisbook"
        sanitized = sanitize_public_text(raw_text)
        self.assertNotIn("/Users/alice", sanitized)
        self.assertNotIn("/home/runner", sanitized)
        self.assertIn("~/githubs/basisbook", sanitized)
        self.assertIn("~/work/basisbook", sanitized)

    def test_unsafe_js_css_svg_detectors_block_forbidden_sinks(self) -> None:
        self.assertTrue(has_unsafe_js_sink("node.innerHTML = payload;"))
        self.assertTrue(has_unsafe_js_sink("fetch('https://attacker.example/x.json')"))
        self.assertFalse(has_unsafe_js_sink('fetch("./data.json")'))
        self.assertTrue(has_unsafe_css_resource("body { background: url('https://cdn.example/a.png'); }"))
        self.assertTrue(has_unsafe_css_resource("@import url('http://cdn.example/font.css');"))
        self.assertFalse(has_unsafe_css_resource("body { color: var(--ink); }"))
        self.assertTrue(has_unsafe_svg("<svg><script>alert(1)</script></svg>"))
        self.assertTrue(has_unsafe_svg('<svg onload="x()"></svg>'))
        self.assertFalse(has_unsafe_svg('<svg viewBox="0 0 64 64"><rect width="64" height="64"/></svg>'))

    def test_allowlist_and_markdown_strip_and_data_js_escaping(self) -> None:
        self.assertTrue(is_allowlisted_external_url("https://github.com/coralstay/basisbook/blob/main/README.md"))
        self.assertFalse(is_allowlisted_external_url("https://github.com/other/repo"))
        self.assertFalse(is_allowlisted_external_url("javascript:alert(1)"))
        self.assertEqual(strip_inline_markdown("01. 코어 ([`models.py`](../../models.py)) **핵심**"), "01. 코어 (models.py) 핵심")

        rendered_js = render_data_js({"probe": "</script><!--\u2028\u2029"})
        self.assertNotIn("</script>", rendered_js)
        self.assertNotIn("<!--", rendered_js)
        self.assertNotIn("\u2028", rendered_js)
        self.assertNotIn("\u2029", rendered_js)

    def test_ast_extracts_all_14_port_contracts(self) -> None:
        extracted_ports = extract_port_contracts(REPOSITORY_ROOT)
        self.assertEqual(len(extracted_ports), 14)
        port_names = {entry["name"] for entry in extracted_ports}
        self.assertIn("NumericFactLedgerPort", port_names)
        self.assertIn("ClaimVerificationPort", port_names)
        self.assertIn("SandboxExecutionPort", port_names)
        self.assertIn("EventBusPort", port_names)

    def test_use_case_symbol_resolver_tracks_live_functions(self) -> None:
        knapsack_line = resolve_python_symbol_line(
            REPOSITORY_ROOT,
            "src/basisbook/domain/budget_optimizer/optimizer.py",
            "_solve_multiple_choice_knapsack",
        )
        self.assertIsNotNone(knapsack_line)
        missing_line = resolve_python_symbol_line(
            REPOSITORY_ROOT,
            "src/basisbook/domain/budget_optimizer/optimizer.py",
            "nonexistent_symbol",
        )
        self.assertIsNone(missing_line)

    def test_sync_static_html_fallbacks_updates_stale_counts_automatically(self) -> None:
        stale_html = '<span id="kpi-domain-files">1</span><span id="verify-tests">0 / 0</span>'
        sample_dataset = {
            "counts": {"domain_python_files": 9},
            "verification_summary": {"tests_passed": 10, "tests_total": 10},
        }
        synced_html = sync_static_html_fallbacks(stale_html, sample_dataset)
        self.assertIn('<span id="kpi-domain-files">9</span>', synced_html)
        self.assertIn('<span id="verify-tests">10 / 10</span>', synced_html)

    def test_real_repository_passes_strict_build_site_check(self) -> None:
        expected_dataset = build_showcase_dataset(REPOSITORY_ROOT)
        findings = verify_site_artifacts(REPOSITORY_ROOT, expected_dataset=expected_dataset, strict=True)
        self.assertEqual(findings, [], f"Unexpected site audit findings: {findings}")

        cli_result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "build_site.py"), "--check", "--strict", "--json"],
            cwd=str(REPOSITORY_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(cli_result.returncode, 0, cli_result.stdout + cli_result.stderr)
        envelope = json.loads(cli_result.stdout)
        self.assertEqual(envelope["verdict"], "PASS")
        self.assertEqual(envelope["summary"]["findings"], 0)

    def test_mermaid_svg_security_guard_and_manifest_parity(self) -> None:
        self.assertTrue(find_unsafe_diagram_svg_issues("<svg><foreignObject><div/></foreignObject></svg>"))
        self.assertTrue(find_unsafe_diagram_svg_issues("<svg><script>alert(1)</script></svg>"))
        self.assertTrue(find_unsafe_diagram_svg_issues('<svg><path marker-end="url(https://evil.example/a)"/></svg>'))
        self.assertEqual(
            find_unsafe_diagram_svg_issues('<svg xmlns="http://www.w3.org/2000/svg"><path marker-end="url(#arrow-1)"/></svg>'),
            [],
        )
        self.assertEqual(verify_rendered_diagrams(REPOSITORY_ROOT), [])

        expected_dataset = build_showcase_dataset(REPOSITORY_ROOT)
        pillars_by_id = {entry["id"]: entry for entry in expected_dataset["reference_pillars"]}
        self.assertEqual(len(pillars_by_id["business-actor-mermaid-diagrams"]["mermaid_svg_paths"]), 16)
        self.assertEqual(len(pillars_by_id["ops-actor-mermaid-diagrams"]["mermaid_svg_paths"]), 3)
        self.assertEqual(len(pillars_by_id["expenditure-taxonomy-diagrams"]["mermaid_svg_paths"]), 4)


if __name__ == "__main__":
    unittest.main()
