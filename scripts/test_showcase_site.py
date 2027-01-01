#!/usr/bin/env python3
# ---
# title: scripts.test_showcase_site
# description: 'basisbook 정적 온보딩 허브(docs/ · scripts/site_data.py · scripts/build_site.py) 보안·AST 동기화·정본 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-02'
# ---
# [왜] basisbook 온보딩 정적 페이지와 코드 동기화 엔진이 OWASP ASVS 정적 보안(noopener/form/refresh/srcset/inert depth),
#   경로·비밀키 비유출, 줄 범위·인라인 파일·docs 루트 분류, 11개 온보딩 슬라이스·OpenAPI 3.1·4축 기술스택 정합성을 보증한다.
# [동작] 입력: site_data 순수 코어 함수, 임시 픽스처, 실저장소 build_site.py --check --strict --json ->
#   처리: 보안 변이 차단, 데이터 이스케이프, 줄 범위·인라인 파일·루트 분류, 스냅샷 드리프트 허용 모드, 실저장소 엄격 감사 실행 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_showcase_site.py -v.
# [한계] 오프라인 정적 보안·데이터 정합성만 검증하며 실제 브라우저 픽셀 렌더링은 Headless Chrome E2E 스위트가 보완한다.

"""Unit and strict static security tests for the basisbook onboarding hub."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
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
    SCHEMA_VERSION,
    StaticHtmlAuditor,
    _check_anatomy_inline_code_files,
    _check_docs_root_classification,
    _check_markdown_line_range,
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
        stale_html = (
            '<span id="kpi-domain-files">1</span>'
            '<strong id="verify-status">OLD</strong>'
            '<span id="verify-tests">0 / 0</span>'
        )
        sample_dataset = {
            "counts": {"domain_python_files": 9},
            "verification_summary": {"overall_status": "PASS & <OK>", "tests_passed": 10, "tests_total": 10},
        }
        synced_html = sync_static_html_fallbacks(stale_html, sample_dataset)
        self.assertIn('<span id="kpi-domain-files">9</span>', synced_html)
        self.assertIn('<strong id="verify-status">PASS &amp; &lt;OK&gt;</strong>', synced_html)
        self.assertIn('<span id="verify-tests">10 / 10</span>', synced_html)

    def test_static_html_auditor_blocks_hardened_owasp_violations(self) -> None:
        hostile_html = """<!doctype html>
        <html lang="ko">
        <head>
          <template><meta http-equiv="Content-Security-Policy" content="default-src 'self'"></template>
          <noscript><meta http-equiv="Content-Security-Policy" content="default-src 'self'"></noscript>
          <svg><meta http-equiv="Content-Security-Policy" content="default-src 'self'"></svg>
          <meta http-equiv="refresh" content="0;url=https://evil.example/">
          <link rel="stylesheet" href="https://cdn.example/site.css">
        </head>
        <body>
          <form action="/submit"><button type="submit">Go</button></form>
          <a href="https://github.com/coralstay/basisbook" target="_blank">Missing rel</a>
          <img src="favicon.svg" srcset="https://cdn.example/img.png 2x" alt="test">
        </body>
        </html>"""
        auditor = StaticHtmlAuditor()
        auditor.feed(hostile_html)
        self.assertEqual(auditor.csp_contents, [])
        self.assertIn("form", auditor.forbidden_tags)
        self.assertIn("meta[http-equiv=refresh]", auditor.forbidden_tags)
        self.assertTrue(any("srcset" in entry for entry in auditor.external_resources))
        self.assertTrue(any("link href" in entry for entry in auditor.external_resources))
        self.assertTrue(any("missing rel='noopener noreferrer'" in entry for entry in auditor.unsafe_links))

    def test_markdown_line_range_inline_code_and_docs_root_classification_guards(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            docs_dir = temp_root / "docs"
            docs_dir.mkdir(parents=True)
            (docs_dir / "README.md").write_text("# Index\n", encoding="utf-8")
            (docs_dir / "GUIDE.md").write_text("# Guide\n", encoding="utf-8")
            stray_doc = docs_dir / "STRAY_UNCLASSIFIED.md"
            stray_doc.write_text("# Stray\n", encoding="utf-8")

            root_findings = _check_docs_root_classification(docs_dir)
            self.assertEqual(len(root_findings), 1)
            self.assertEqual(root_findings[0]["code"], "UNCLASSIFIED_ROOT_DOC")

            target_source = temp_root / "sample.py"
            target_source.write_text("line1\nline2\nline3\n", encoding="utf-8")
            line_cache: dict[Path, int] = {}
            self.assertIsNone(_check_markdown_line_range(stray_doc, "sample.py", "L1-L3", target_source, line_cache))
            bad_range = _check_markdown_line_range(stray_doc, "sample.py", "L1-L99", target_source, line_cache)
            self.assertIsNotNone(bad_range)
            assert bad_range is not None
            self.assertEqual(bad_range["code"], "BROKEN_ANATOMY_LINE_RANGE")

            anatomy_markdown = (
                "Valid ref `src/basisbook/domain/models.py` and broken `src/basisbook/domain/ghost.py`.\n"
                "```\n`src/basisbook/domain/inside_code_fence.py`\n```\n"
            )
            inline_findings = _check_anatomy_inline_code_files(
                stray_doc,
                anatomy_markdown,
                {"src/basisbook/domain/models.py"},
            )
            self.assertEqual(len(inline_findings), 1)
            self.assertEqual(inline_findings[0]["code"], "MISSING_INLINE_CODE_FILE")
            self.assertIn("ghost.py", inline_findings[0]["message"])

    def test_schema_v2_dataset_contains_onboarding_openapi_4axis_tech_and_inventory(self) -> None:
        dataset = build_showcase_dataset(REPOSITORY_ROOT)
        self.assertEqual(dataset["schema_version"], SCHEMA_VERSION)
        onboarding = dataset["onboarding"]
        self.assertEqual(len(onboarding["reader_personas"]), 5)
        self.assertEqual(len(onboarding["actors"]), 6)
        self.assertEqual(len(onboarding["actor_handbooks"]), 17)
        self.assertEqual(len(onboarding["viewpoints"]), 4)
        self.assertEqual(len(onboarding["slices"]), 11)
        self.assertEqual(len(onboarding["formal_guarantees"]), 4)
        self.assertEqual(dataset["counts"]["actor_handbooks"], 17)
        self.assertGreaterEqual(dataset["counts"]["openapi_paths"], 55)
        self.assertGreaterEqual(len(dataset["openapi_operations"]), 55)
        self.assertEqual(len(dataset["tech_stack"]), 18)
        for tech_entry in dataset["tech_stack"]:
            self.assertTrue(tech_entry["why"], f"Missing why on {tech_entry['name']}")
            self.assertTrue(tech_entry["how"], f"Missing how on {tech_entry['name']}")
            self.assertTrue(tech_entry["limit"], f"Missing limit on {tech_entry['name']}")
            self.assertTrue(tech_entry["used_in"], f"Missing used_in on {tech_entry['name']}")
        pillar_ids = {entry["id"] for entry in dataset["reference_pillars"]}
        self.assertIn("settlebook-parity-inventory", pillar_ids)

    def test_real_repository_passes_strict_build_site_check_and_allow_snapshot_drift(self) -> None:
        expected_dataset = build_showcase_dataset(REPOSITORY_ROOT)
        findings = verify_site_artifacts(REPOSITORY_ROOT, expected_dataset=expected_dataset, strict=True)
        self.assertEqual(findings, [], f"Unexpected site audit findings: {findings}")

        drifted_expected = {**expected_dataset, "counts": {**expected_dataset["counts"], "use_cases": 999}}
        drift_findings = verify_site_artifacts(
            REPOSITORY_ROOT,
            expected_dataset=drifted_expected,
            strict=False,
            allow_snapshot_drift=False,
        )
        self.assertTrue(any(item["code"] == "DATASET_DRIFT" for item in drift_findings))
        allowed_findings = verify_site_artifacts(
            REPOSITORY_ROOT,
            expected_dataset=drifted_expected,
            strict=False,
            allow_snapshot_drift=True,
        )
        self.assertEqual(allowed_findings, [])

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
