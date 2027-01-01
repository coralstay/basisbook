#!/usr/bin/env python3
# ---
# title: scripts.test_ops_and_rollback
# description: '비용 가드레일·이중 태그 롤백(app-prod/infra-prod)·SPDX 라이선스·브랜치 보호·고아 과금 감사·인시던트 보고 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] settlebook 수준의 배포·롤백·보안·비용 방어 게이트가 파이썬 버전(basisbook)에서도
#   회귀 없이 결정론적으로 동작하는지 오프라인 모의 실행으로 전부 검증한다.
# [동작] 입력: 실 Terraform 디렉터리, 모의 plan JSON, 모의 SBOM/Git 태그/GCP 상태/브랜치 보호 페이로드 ->
#   처리: 각 순수 판정 함수 호출 -> 출력: PASS/BLOCK 판정 단언.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_ops_and_rollback.py -v.
# [한계] 실제 원격 GCP/GitHub API 호출은 라이브 배포 및 롤백 훈련 단계에서 별도 검증한다.

"""Comprehensive offline unit tests for basisbook deployment, rollback, license, cost, and ops gates."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Sequence
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
REPOSITORY_ROOT = SCRIPTS_DIR.parent
TERRAFORM_DIR = REPOSITORY_ROOT / "infra" / "terraform"
for path_str in (str(SCRIPTS_DIR), str(TERRAFORM_DIR)):
    if path_str not in sys.path:
        sys.path.insert(0, path_str)

from check_cost_guardrails import evaluate_terraform_cost_guardrails  # noqa: E402

from app_tag_rollback import (  # noqa: E402
    compute_next_app_release_tag,
    format_app_release_annotation,
    parse_app_release_annotation,
    run_app_tag_rollback,
    validate_app_release_tag,
)
from check_branch_protection import (  # noqa: E402
    EXPECTED_REQUIRED_CHECKS,
    evaluate_branch_protection,
    evaluate_production_environment,
    evaluate_repository_rulesets,
)
from check_deploy_status import evaluate_live_snapshot, is_cloud_run_reserved_external_path  # noqa: E402
from check_license_policy import (  # noqa: E402
    audit_cyclonedx_sbom,
    evaluate_spdx_expression,
    verify_root_license_file,
)
from check_terraform_plan_safety import (  # noqa: E402
    evaluate_terraform_plan_safety,
    validate_infra_target_ref,
)
from report_workflow_incident import marker_for, validate_webhook_url  # noqa: E402
from terraform_tag_rollback import (  # noqa: E402
    DEFAULT_BILLING_ACCOUNT_ID,
    _add_runtime_var_arguments,
    _build_runtime_variables,
    compute_next_infra_baseline_tag,
)


class TestOpsAndRollbackGates(unittest.TestCase):
    """Verify all settlebook-ported GCP ops, cost, license, security, and dual tag-rollback gates."""

    def test_real_terraform_passes_cost_guardrails(self) -> None:
        violations = evaluate_terraform_cost_guardrails(TERRAFORM_DIR)
        self.assertEqual(violations, [])

    def test_infra_and_app_tag_validation_blocks_cross_input(self) -> None:
        self.assertEqual(validate_infra_target_ref("infra-prod-20261228-1"), "infra-prod-20261228-1")
        with self.assertRaises(ValueError):
            validate_infra_target_ref("app-prod-20261228-1")
        self.assertEqual(compute_next_infra_baseline_tag(["infra-prod-20261228-1"], "20261228"), "infra-prod-20261228-2")

        self.assertEqual(validate_app_release_tag("app-prod-20261228-1"), "app-prod-20261228-1")
        with self.assertRaises(ValueError):
            validate_app_release_tag("infra-prod-20261228-1")
        self.assertEqual(compute_next_app_release_tag(["app-prod-20261228-1"], "20261228"), "app-prod-20261228-2")

    def test_app_release_annotation_roundtrip_requires_sha256_digest(self) -> None:
        digest = "asia-northeast3-docker.pkg.dev/basisbook-coralstay/basisbook/basisbook-api@sha256:" + ("a" * 64)
        annotation = format_app_release_annotation({
            "service": "basisbook-api",
            "revision": "basisbook-api-00001-abc",
            "image_digest": digest,
        })
        parsed = parse_app_release_annotation(annotation)
        self.assertEqual(parsed["revision"], "basisbook-api-00001-abc")
        with self.assertRaises(ValueError):
            format_app_release_annotation({"service": "basisbook-api", "image_digest": "basisbook-api:latest"})

    def test_terraform_plan_safety_blocks_protected_resource_delete(self) -> None:
        unsafe_plan = {
            "resource_changes": [
                {
                    "address": "google_artifact_registry_repository.docker",
                    "type": "google_artifact_registry_repository",
                    "change": {"actions": ["delete", "create"]},
                }
            ]
        }
        report = evaluate_terraform_plan_safety(unsafe_plan, target_ref="infra-prod-20261228-1")
        self.assertFalse(report["passed"])
        self.assertEqual(report["verdict"], "BLOCKED_PROTECTED_RESOURCE")

        safe_plan = {
            "resource_changes": [
                {
                    "address": "google_monitoring_alert_policy.cloudrun_high_latency",
                    "type": "google_monitoring_alert_policy",
                    "change": {"actions": ["update"]},
                }
            ]
        }
        safe_report = evaluate_terraform_plan_safety(safe_plan, target_ref="infra-prod-20261228-1")
        self.assertTrue(safe_report["passed"])
        self.assertEqual(safe_report["verdict"], "SAFE_TO_APPLY")

    def test_spdx_license_policy_allows_mit_apache_and_blocks_agpl(self) -> None:
        policy = json.loads((REPOSITORY_ROOT / "license-policy.json").read_text(encoding="utf-8"))
        self.assertEqual(policy["projectLicense"], "MIT")
        self.assertEqual(verify_root_license_file(REPOSITORY_ROOT / "LICENSE", "MIT"), [])
        self.assertEqual(evaluate_spdx_expression("MIT OR AGPL-3.0-only", policy), "ALLOW")
        self.assertEqual(evaluate_spdx_expression("MIT AND AGPL-3.0-only", policy), "DENY")

        sbom = {
            "components": [
                {"name": "fastapi", "purl": "pkg:pypi/fastapi@0.115.0", "licenses": [{"license": {"id": "MIT"}}]},
                {"name": "badpkg", "purl": "pkg:pypi/badpkg@1.0.0", "licenses": [{"license": {"id": "AGPL-3.0-only"}}]},
            ]
        }
        audit = audit_cyclonedx_sbom(sbom, policy)
        self.assertFalse(audit["passed"])
        self.assertEqual(len(audit["denied"]), 1)

    def test_branch_protection_deploy_status_and_incident_helpers(self) -> None:
        good_protection = {
            "required_status_checks": {"strict": True, "contexts": list(EXPECTED_REQUIRED_CHECKS)},
            "enforce_admins": {"enabled": True},
            "required_signatures": {"enabled": True},
            "required_linear_history": {"enabled": True},
            "allow_force_pushes": {"enabled": False},
            "allow_deletions": {"enabled": False},
        }
        self.assertEqual(evaluate_branch_protection(good_protection)["overall_status"], "PASS")

        good_env = {
            "name": "production",
            "protection_rules": [
                {"type": "required_reviewers", "reviewers": [{"reviewer": {"login": "coralstay"}}]},
                {"type": "branch_policy"},
            ],
        }
        self.assertEqual(evaluate_production_environment(good_env)["overall_status"], "PASS")

        self.assertTrue(is_cloud_run_reserved_external_path("/healthz"))
        self.assertFalse(is_cloud_run_reserved_external_path("/health"))

        live_pass = evaluate_live_snapshot(
            {"name": "basisbook-api", "ready": True, "min_instances": 0, "max_instances": 3, "cpu_throttling": True},
            {"gke_clusters": 0, "cloudsql_instances": 0},
            [{"url": "https://example.run.app/health", "status_code": 200, "has_nosniff": True}],
        )
        self.assertEqual(live_pass["overall_status"], "PASS")

        live_orphan_fail = evaluate_live_snapshot(
            {"name": "basisbook-api", "ready": True, "min_instances": 0, "max_instances": 3, "cpu_throttling": True},
            {"gke_clusters": 1},
            [{"url": "https://example.run.app/health", "status_code": 200, "has_nosniff": True}],
        )
        self.assertEqual(live_orphan_fail["overall_status"], "FAIL")

        live_query_error_fail = evaluate_live_snapshot(
            {"name": "basisbook-api", "ready": True, "min_instances": 0, "max_instances": 3, "cpu_throttling": True},
            {"gke_clusters": None},
            [{"url": "https://example.run.app/health", "status_code": 200, "has_nosniff": True}],
        )
        self.assertEqual(live_query_error_fail["overall_status"], "FAIL")

        live_missing_nosniff_fail = evaluate_live_snapshot(
            {"name": "basisbook-api", "ready": True, "min_instances": 0, "max_instances": 3, "cpu_throttling": True},
            {"gke_clusters": 0},
            [{"url": "https://example.run.app/health", "status_code": 200, "has_nosniff": False}],
        )
        self.assertEqual(live_missing_nosniff_fail["overall_status"], "FAIL")

        good_ruleset = {
            "name": "coralstay-main-standard",
            "target": "branch",
            "enforcement": "active",
            "bypass_actors": [],
            "rules": [
                {"type": "required_signatures"},
                {"type": "required_linear_history"},
                {"type": "non_fast_forward"},
                {"type": "deletion"},
                {
                    "type": "required_status_checks",
                    "parameters": {
                        "strict_required_status_checks_policy": True,
                        "required_status_checks": [{"context": name} for name in EXPECTED_REQUIRED_CHECKS],
                    },
                },
            ],
        }
        self.assertEqual(evaluate_repository_rulesets([good_ruleset])["overall_status"], "PASS")
        bad_ruleset = {**good_ruleset, "bypass_actors": [{"actor_id": 1}]}
        self.assertEqual(evaluate_repository_rulesets([bad_ruleset])["overall_status"], "FAIL")

        self.assertEqual(marker_for("drift-check-prod"), "<!-- incident-key:drift-check-prod -->")
        with self.assertRaises(ValueError):
            validate_webhook_url("http://insecure.example/hook")

    def test_app_rollback_verifies_signature_removes_stale_tags_and_probes_health(self) -> None:
        digest = "asia-northeast3-docker.pkg.dev/basisbook-coralstay/basisbook/basisbook-api@sha256:" + ("b" * 64)
        annotation = format_app_release_annotation({
            "project_id": "basisbook-coralstay",
            "region": "asia-northeast3",
            "service": "basisbook-api",
            "revision": "basisbook-api-00001-ok",
            "image_digest": digest,
        })
        service_payload = json.dumps({
            "status": {
                "url": "https://basisbook-api.run.app",
                "traffic": [
                    {"tag": "stable", "revisionName": "basisbook-api-00002-bad", "percent": 95},
                    {"tag": "canary", "revisionName": "basisbook-api-00003-can", "percent": 5},
                ],
            }
        })
        recorded_commands: list[list[str]] = []

        def fake_runner(command: Sequence[str], _cwd: Path) -> subprocess.CompletedProcess[str]:
            cmd_list = list(command)
            recorded_commands.append(cmd_list)
            if cmd_list[:3] == ["git", "tag", "-v"]:
                return subprocess.CompletedProcess(cmd_list, 0, "Good signature", "")
            if cmd_list[:3] == ["git", "tag", "-l"]:
                return subprocess.CompletedProcess(cmd_list, 0, annotation, "")
            if "services" in cmd_list and "describe" in cmd_list:
                return subprocess.CompletedProcess(cmd_list, 0, service_payload, "")
            if "revisions" in cmd_list and "describe" in cmd_list:
                return subprocess.CompletedProcess(cmd_list, 0, digest + "\n", "")
            return subprocess.CompletedProcess(cmd_list, 0, "ok", "")

        result = run_app_tag_rollback(
            REPOSITORY_ROOT,
            target_tag="app-prod-20261228-1",
            confirm_tag="app-prod-20261228-1",
            execute=True,
            runner=fake_runner,
            health_prober=lambda url: {"url": f"{url}/health", "status_code": 200, "has_nosniff": True},
        )
        self.assertEqual(result["status"], "ROLLED_BACK")
        self.assertEqual(result["removed_stale_tags"], ["canary"])
        traffic_cmds = [cmd for cmd in recorded_commands if "update-traffic" in cmd]
        self.assertTrue(any("--remove-tags=canary" in arg for arg in traffic_cmds[0]))

        with self.assertRaises(RuntimeError):
            run_app_tag_rollback(
                REPOSITORY_ROOT,
                target_tag="app-prod-20261228-1",
                confirm_tag="app-prod-20261228-1",
                execute=True,
                runner=fake_runner,
                health_prober=lambda url: {"url": f"{url}/health", "status_code": 503, "has_nosniff": False},
            )

    def test_tampered_root_license_and_hardcoded_billing_id_are_blocked(self) -> None:
        self.assertEqual(DEFAULT_BILLING_ACCOUNT_ID, "")
        parser = argparse.ArgumentParser()
        _add_runtime_var_arguments(parser)
        parsed = parser.parse_args([
            "--billing-account-id",
            "000000-111111-222222",
            "--alert-email",
            "ops@example.com",
            "--alert-webhook-url",
            "https://hooks.example.com/alert",
        ])
        runtime_vars = _build_runtime_variables(parsed)
        self.assertEqual(runtime_vars.billing_account_id, "000000-111111-222222")
        self.assertEqual(runtime_vars.alert_email, "ops@example.com")
        self.assertEqual(runtime_vars.alert_webhook_url, "https://hooks.example.com/alert")

        valid_text = (REPOSITORY_ROOT / "LICENSE").read_text(encoding="utf-8")
        tampered_mit_text = valid_text.replace("without restriction", "for non-commercial use only")
        with tempfile.TemporaryDirectory() as tmp_dir:
            tampered_mit_path = Path(tmp_dir) / "LICENSE"
            tampered_mit_path.write_text(tampered_mit_text, encoding="utf-8")
            mit_errors = verify_root_license_file(tampered_mit_path, "MIT")
            self.assertTrue(any("non-commercial" in message for message in mit_errors))
            self.assertTrue(any("SHA-256 mismatch" in message for message in mit_errors))

            tampered_apache_path = Path(tmp_dir) / "LICENSE_APACHE"
            tampered_apache_path.write_text(
                "Apache License\nnon-commercial clause\nEND OF TERMS AND CONDITIONS\n",
                encoding="utf-8",
            )
            apache_errors = verify_root_license_file(tampered_apache_path, "Apache-2.0")
            self.assertTrue(any("non-commercial" in message for message in apache_errors))
            self.assertTrue(any("SHA-256 mismatch" in message for message in apache_errors))


if __name__ == "__main__":
    unittest.main()
