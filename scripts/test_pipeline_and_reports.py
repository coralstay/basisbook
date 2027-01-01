#!/usr/bin/env python3
# ---
# title: scripts.test_pipeline_and_reports
# description: '전체 GitHub Actions 워크플로 보안·위생 메타 계약(ubuntu-24.04·SHA40·timeout·concurrency·permissions·스크립트 실존) 및 피트니스·SSOT·중복·리포트·카오스·다이제스트·단가·전환 스크립트 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 16개 GitHub Actions 워크플로 중 어느 하나라도 40자 SHA 고정이 풀리거나 timeout·concurrency·permissions가 누락되거나
#   거버넌스·카오스·리포트·다이제스트 스크립트가 회귀하는 사고를 로컬 단위 테스트 단계에서 즉시 차단한다.
# [동작] 입력: .github/workflows/*.yml 전체, infracost*.yml, 및 신규 거버넌스 스크립트 함수들 ->
#   처리: 워크플로 메타 계약 전수 검증 + 피트니스·Code-as-SSOT·중복·봉인 리포트·카오스·다이제스트·SMTP·컷오버·용량·단가·적대적 근거·합성 트래픽 단위 검증 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] python3 -B -m unittest scripts/test_pipeline_and_reports.py -v.
# [한계] 실제 GitHub Actions 러너 및 원격 SMTP 서버 전송은 CI 실행과 workflow_dispatch에서 검증한다.

"""Meta-contract tests for all GitHub Actions workflows and unit tests for governance/report/chaos automation scripts."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_weekly_digest_report import (  # noqa: E402
    build_digest_payload,
    render_digest_html,
    render_digest_markdown,
)
from check_prod_cutover_readiness import evaluate_cutover_readiness  # noqa: E402
from code_doc_impact_guard import audit_living_doc_references, evaluate_pr_doc_impact  # noqa: E402
from create_verified_pr_commit import _normalize_prefix, _validate_rel_path  # noqa: E402
from doc_dedup_guard import run_dedup_audit  # noqa: E402
from evaluate_capacity_tier import CapacityMetrics, evaluate_tier_transition  # noqa: E402
from generate_ops_report import (  # noqa: E402
    build_ops_summary,
    render_ops_markdown,
    verify_committed_ops_report,
)
from generate_verification_reports import (  # noqa: E402
    build_verification_summary,
    render_verification_markdown,
    verify_committed_reports,
)
from live_pricing import PRESET_SCENARIOS, simulate_monthly_cost  # noqa: E402
from report_workflow_incident import should_escalate_severity_label  # noqa: E402
from run_chaos_suite import (  # noqa: E402
    execute_chaos_suite,
    validate_chaos_catalog,
    verify_committed_chaos_report,
)
from run_llm_adversarial_chaos import (  # noqa: E402
    build_adversarial_report,
    ground_hypothesis,
    render_adversarial_markdown,
    verify_sealed_output,
)
from run_synthetic_traffic import run_synthetic_scenario, validate_target_url  # noqa: E402
from send_weekly_report_email import build_digest_email_message, load_smtp_config_from_env  # noqa: E402
from sync_fitness_functions import verify_fitness_catalog  # noqa: E402
from weekly_copilot_review import verify_reviews_directory  # noqa: E402

USES_ACTION_RE = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)", re.MULTILINE)
SHA40_PIN_RE = re.compile(r"@[0-9a-f]{40}$")
SCRIPT_REF_RE = re.compile(r"\b(scripts/[A-Za-z0-9_]+\.py|infra/terraform/[A-Za-z0-9_]+\.py)\b")


class TestWorkflowContracts(unittest.TestCase):
    """Enforce security, pinning, timeout, concurrency, and script-existence contracts across all workflows."""

    def test_all_workflows_meet_security_and_hygiene_contracts(self) -> None:
        workflow_files = sorted((REPOSITORY_ROOT / ".github" / "workflows").glob("*.yml"))
        self.assertGreaterEqual(len(workflow_files), 15)

        for workflow_path in workflow_files:
            content = workflow_path.read_text(encoding="utf-8")
            with self.subTest(workflow=workflow_path.name):
                self.assertIn("permissions:", content)
                self.assertIn("concurrency:", content)
                self.assertIn("timeout-minutes:", content)
                self.assertNotIn("write-all", content)
                if "runs-on:" in content:
                    self.assertIn("ubuntu-24.04", content)
                for action_ref in USES_ACTION_RE.findall(content):
                    if action_ref.startswith("./"):
                        continue
                    self.assertRegex(action_ref, SHA40_PIN_RE, f"Unpinned action in {workflow_path.name}: {action_ref}")
                for script_relpath in SCRIPT_REF_RE.findall(content):
                    self.assertTrue(
                        (REPOSITORY_ROOT / script_relpath).is_file(),
                        f"Missing script referenced in {workflow_path.name}: {script_relpath}",
                    )

    def test_required_ruleset_job_names_and_infracost_configs_intact(self) -> None:
        ci_text = (REPOSITORY_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        cost_text = (REPOSITORY_ROOT / ".github" / "workflows" / "cost.yml").read_text(encoding="utf-8")
        sec_text = (REPOSITORY_ROOT / ".github" / "workflows" / "security.yml").read_text(encoding="utf-8")
        self.assertIn("Verify domain, onboarding sync, IaC, and docs", ci_text)
        self.assertIn("Terraform Cost Policy ($10 Serverless Gate)", cost_text)
        self.assertIn("Secret Scan & Supply Chain Security", sec_text)
        self.assertTrue((REPOSITORY_ROOT / "infracost.yml").is_file())
        self.assertTrue((REPOSITORY_ROOT / "infracost-usage.yml").is_file())
        self.assertTrue((REPOSITORY_ROOT / ".gitleaks.toml").is_file())
        self.assertTrue((REPOSITORY_ROOT / ".actrc").is_file())
        self.assertTrue((REPOSITORY_ROOT / ".agents" / "hooks.json").is_file())


class TestGovernanceAndReportScripts(unittest.TestCase):
    """Verify fitness functions, Code-as-SSOT, dedup, sealed reports, chaos, digest, pricing, and ops helpers."""

    def test_fitness_code_ssot_and_dedup_guards_pass_on_repo(self) -> None:
        fitness_report = verify_fitness_catalog(REPOSITORY_ROOT)
        self.assertEqual(fitness_report["verdict"], "PASS", fitness_report["findings"])

        ref_findings = audit_living_doc_references(REPOSITORY_ROOT)
        self.assertEqual(ref_findings, [])

        dedup_report = run_dedup_audit(REPOSITORY_ROOT)
        self.assertEqual(dedup_report["verdict"], "PASS", dedup_report["findings"])

    def test_pr_doc_impact_enforces_cochange_and_accepts_escape_hatch(self) -> None:
        fail_result = evaluate_pr_doc_impact(["src/basisbook/storage/sqlite_store.py"], REPOSITORY_ROOT)
        self.assertEqual(fail_result["verdict"], "FAIL")

        pass_with_doc = evaluate_pr_doc_impact(
            ["src/basisbook/storage/sqlite_store.py", "docs/specs/LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md"],
            REPOSITORY_ROOT,
        )
        self.assertEqual(pass_with_doc["verdict"], "PASS")

        pass_with_hatch = evaluate_pr_doc_impact(
            ["src/basisbook/storage/sqlite_store.py"],
            REPOSITORY_ROOT,
            pr_context_text="Doc-Impact: none (internal refactor with zero behavioral change)",
        )
        self.assertEqual(pass_with_hatch["verdict"], "PASS")

    def test_sealed_verification_ops_chaos_and_reviews_pass(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            fake_root = Path(temp_dir)
            raw_dir = fake_root / "docs" / "reports" / "raw"
            raw_dir.mkdir(parents=True)
            (raw_dir / "unit-tests.xml").write_text(
                '<testsuites><testsuite name="domain" tests="10" failures="0" errors="0" skipped="0"/></testsuites>\n',
                encoding="utf-8",
            )
            (raw_dir / "coverage.json").write_text(
                json.dumps({"totals": {"percent_covered_lines": 91.5, "percent_covered_branches": 74.0, "percent_covered": 88.9}}),
                encoding="utf-8",
            )
            (raw_dir / "formal-verification.json").write_text(
                json.dumps({"verdict": "PASS", "engines": {"alloy": {"checks_passed": 9}, "tla_tlc": {"distinct_states": 1600}, "z3": {"properties_checked": 6}}}),
                encoding="utf-8",
            )
            (raw_dir / "ruff.json").write_text("[]\n", encoding="utf-8")
            (raw_dir / "gitleaks.json").write_text("[]\n", encoding="utf-8")
            (raw_dir / "source-header.json").write_text('{"exit_code": 0}\n', encoding="utf-8")
            (raw_dir / "tech-stack.json").write_text('{"exit_code": 0}\n', encoding="utf-8")
            (raw_dir / "experiments.json").write_text("[]\n", encoding="utf-8")

            summary = build_verification_summary(fake_root)
            self.assertEqual(summary["overall_status"], "PASS")
            (fake_root / "docs" / "reports" / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
            (fake_root / "docs" / "reports" / "VERIFICATION_REPORT.md").write_text(render_verification_markdown(summary), encoding="utf-8")
            ok_ver, ver_errors = verify_committed_reports(fake_root)
            self.assertTrue(ok_ver, ver_errors)

            (raw_dir / "ruff.json").write_text('[{"code": "F401"}]\n', encoding="utf-8")
            tampered_ok, _ = verify_committed_reports(fake_root)
            self.assertFalse(tampered_ok)

            (fake_root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
            openapi_dir = fake_root / "contracts" / "openapi"
            openapi_dir.mkdir(parents=True)
            (openapi_dir / "basisbook-v1.openapi.json").write_text(json.dumps({"paths": {"/health": {}}}), encoding="utf-8")
            ops_summary = build_ops_summary(fake_root)
            self.assertEqual(ops_summary["overall_status"], "PASS")
            ops_dir = fake_root / "docs" / "ops-reports"
            ops_dir.mkdir(parents=True)
            (ops_dir / "summary.json").write_text(json.dumps(ops_summary, indent=2) + "\n", encoding="utf-8")
            (ops_dir / "OPS_REPORT.md").write_text(render_ops_markdown(ops_summary), encoding="utf-8")
            ok_ops, ops_errors = verify_committed_ops_report(fake_root)
            self.assertTrue(ok_ops, ops_errors)

        chaos_report = execute_chaos_suite(REPOSITORY_ROOT, mode="fast", environment="ci-ephemeral")
        self.assertEqual(chaos_report["overall_status"], "PASS")
        self.assertEqual(chaos_report["summary"]["passed"], 12)
        ok_chaos, chaos_errors = verify_committed_chaos_report(
            REPOSITORY_ROOT,
            REPOSITORY_ROOT / "docs" / "reports" / "chaos-engineering",
            mode="fast",
            environment="ci-ephemeral",
        )
        self.assertTrue(ok_chaos, chaos_errors)

        bad_catalog = {"blast_radius_guard": {"prod_write_forbidden": False, "allowed_environments": []}, "experiments": []}
        self.assertTrue(validate_chaos_catalog(REPOSITORY_ROOT, bad_catalog))

        review_result = verify_reviews_directory(REPOSITORY_ROOT, expected_license="MIT")
        self.assertEqual(review_result["verdict"], "PASS", review_result["errors"])

    def test_weekly_digest_and_email_builder(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            fake_root = Path(temp_dir)
            for rel_path, content in (
                ("docs/reports/summary.json", json.dumps({"overall_status": "PASS", "metrics": {"unit_tests": {"verdict": "PASS", "passed": 10, "tests": 10, "suites": 1}}})),
                ("docs/ops-reports/summary.json", json.dumps({"overall_status": "PASS", "runtime_mode": "local-only", "openapi_paths_count": 55, "gitleaks_findings": 0, "license_spdx": "MIT"})),
                ("docs/reports/chaos-engineering/latest.json", json.dumps({"overall_status": "PASS", "mode": "fast", "summary": {"passed": 12, "total": 12}})),
                ("docs/specs/fitness-functions/catalog.json", json.dumps({"functions": [{"id": "FF-01"}]})),
            ):
                target = fake_root / rel_path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
            digest = build_digest_payload(fake_root, report_date="2027-01-01")
        self.assertEqual(digest["overall_status"], "PASS")
        markdown_text = render_digest_markdown(digest)
        html_text = render_digest_html(digest, markdown_text)
        self.assertIn("basisbook 주간 운영", markdown_text)
        self.assertIn("<html", html_text)

        email_msg = build_digest_email_message(
            subject="basisbook 주간 운영 리포트 및 이슈",
            mail_from="noreply@basisbook.local",
            recipients=("ops@basisbook.local",),
            markdown_text=markdown_text,
            html_text=html_text,
            attachment_filename="basisbook-weekly-report-2027-01-01.md",
        )
        attachments = [part.get_filename() for part in email_msg.walk() if part.get_content_disposition() == "attachment"]
        self.assertEqual(attachments, ["basisbook-weekly-report-2027-01-01.md"])
        config, missing = load_smtp_config_from_env({})
        self.assertIsNone(config)
        self.assertIn("SMTP_HOST", missing)

    def test_cutover_capacity_pricing_adversarial_synthetic_and_verified_commit_helpers(self) -> None:
        local_cutover = evaluate_cutover_readiness(REPOSITORY_ROOT)
        self.assertFalse(local_cutover["ready_for_prod_cutover"])
        full_cutover = evaluate_cutover_readiness(
            REPOSITORY_ROOT,
            tfvars_overrides={
                "cloud_run_deletion_protection": "true",
                "enable_public_docs": "false",
                "alert_email": "ops@example.com",
                "alert_webhook_url": "https://hooks.example.com/basisbook",
                "billing_account_id": "011993-8376E4-60BCF2",
            },
        )
        self.assertTrue(full_cutover["ready_for_prod_cutover"])

        scale_out = evaluate_tier_transition("tier0", CapacityMetrics(3000.0, 20.0, 3))
        self.assertEqual(scale_out["action"], "scale_out")
        scale_down = evaluate_tier_transition("tier1", CapacityMetrics(150.0, 1.0, 1, low_utilization_days=14))
        self.assertEqual(scale_down["action"], "scale_down")

        idle_cost = simulate_monthly_cost(PRESET_SCENARIOS["idle"])
        tier0_cost = simulate_monthly_cost(PRESET_SCENARIOS["tier0"])
        self.assertEqual(Decimal(idle_cost["estimated_monthly_usd"]), Decimal("0.00"))
        self.assertTrue(tier0_cost["within_tier0_cap"])

        ungrounded = ground_hypothesis(
            REPOSITORY_ROOT,
            {"id": "ADV-99", "severity": "HIGH", "title": "Fake", "target_file": "src/missing.py", "target_symbol": "nope", "mitigation_status": "OPEN"},
        )
        self.assertEqual(ungrounded["grounding"], "UNGROUNDED_CLAIM")

        with tempfile.TemporaryDirectory() as temp_dir:
            out_dir = Path(temp_dir)
            adv_report = build_adversarial_report(REPOSITORY_ROOT)
            (out_dir / "latest.json").write_text(json.dumps(adv_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            (out_dir / "ADVERSARIAL_REPORT.md").write_text(render_adversarial_markdown(adv_report), encoding="utf-8")
            ok_adv, adv_errors = verify_sealed_output(out_dir)
            self.assertTrue(ok_adv, adv_errors)

        self.assertEqual(validate_target_url("http://127.0.0.1:8000/"), "http://127.0.0.1:8000")
        with self.assertRaises(ValueError):
            validate_target_url("http://169.254.169.254/latest/meta-data")
        dry_probe = run_synthetic_scenario(mode="heartbeat", target_url="http://127.0.0.1:8000", dry_run=True)
        self.assertEqual(dry_probe["overall_status"], "PASS")

        self.assertEqual(_normalize_prefix("docs/reports/"), "docs/reports/")
        self.assertEqual(_validate_rel_path("docs/reports/summary.json", ("docs/reports/",)), "docs/reports/summary.json")
        with self.assertRaises(ValueError):
            _validate_rel_path("src/basisbook/api/app.py", ("docs/reports/",))
        self.assertTrue(should_escalate_severity_label(["SEV-3"], "SEV-1"))
        self.assertFalse(should_escalate_severity_label(["SEV-1"], "SEV-2"))


if __name__ == "__main__":
    unittest.main()
