#!/usr/bin/env python3
# ---
# title: scripts.check_terraform_plan_safety
# description: 'Terraform 이전 Git 태그(infra-prod-*) 롤백 플랜 JSON의 파괴적 변경·보호 자원 교체를 사전 차단하는 순수 코어 및 CLI'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] settlebook 인프라 롤백 방어선을 파이썬 프로젝트에 이식해, Terraform 이전 태그 롤백 시
#   Artifact Registry·WIF 풀/공급자·Cloud SQL·VPC·Secret Manager·Storage 삭제/교체와 app-prod-* 오입력을 차단한다.
# [동작] 입력: --validate-ref <ref> 또는 --plan-json <path|-> ->
#   처리: infra-prod-YYYYMMDD-N 또는 40자 커밋 해시 검증 -> resource_changes 분류 및 보호 자원 점검 ->
#   출력: NO_CHANGES | SAFE_TO_APPLY | BLOCKED_DESTRUCTIVE | BLOCKED_PROTECTED_RESOURCE JSON/마크다운 및 종료 코드 0/1.
# [확인] python3 -B -m unittest scripts/test_ops_and_rollback.py -v 및 ruff check.
# [한계] terraform show -json 계획 차분만 정적 판정하며 실시간 GCP 할당량 오류는 실제 apply 시 확인한다.

"""Pure functional safety evaluator and CLI for Terraform Git-tag rollback plans."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
INFRA_TAG_PATTERN = re.compile(r"^infra-prod-(20\d{2})(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])-([1-9]\d*)$")
FULL_COMMIT_SHA_PATTERN = re.compile(r"^[0-9a-f]{40}$")

PROTECTED_RESOURCE_TYPES: frozenset[str] = frozenset({
    "google_sql_database_instance",
    "google_sql_database",
    "google_sql_user",
    "google_compute_network",
    "google_service_networking_connection",
    "google_secret_manager_secret",
    "google_iam_workload_identity_pool",
    "google_iam_workload_identity_pool_provider",
    "google_artifact_registry_repository",
    "google_storage_bucket",
})


def validate_infra_target_ref(raw_target_ref: str) -> str:
    """Validate that target_ref is an infra-prod-YYYYMMDD-N tag or 40-char lowercase commit SHA."""
    normalized = raw_target_ref.strip()
    if not normalized or normalized.startswith("-"):
        raise ValueError(f"Invalid target_ref: {raw_target_ref!r}")
    if normalized.startswith("app-prod-"):
        raise ValueError(
            f"Application tag {normalized!r} is rejected by Terraform rollback; "
            "use scripts/app_tag_rollback.py or rollout-control.yml for Cloud Run rollback"
        )
    if INFRA_TAG_PATTERN.match(normalized) or FULL_COMMIT_SHA_PATTERN.match(normalized):
        return normalized
    raise ValueError(
        f"Invalid infrastructure target_ref {raw_target_ref!r}: expected 'infra-prod-YYYYMMDD-N' or 40-char commit SHA"
    )


def classify_change_actions(actions: Sequence[str]) -> str:
    """Map Terraform resource_changes.change.actions into canonical action kind."""
    action_list = [str(action).strip().lower() for action in actions]
    if not action_list or action_list in (["no-op"], ["read"]):
        return "no-op"
    if "delete" in action_list and "create" in action_list:
        return "replace"
    if action_list in (["delete"], ["create"], ["update"]):
        return action_list[0]
    return "other"


def _collect_change_records(resource_changes: list[Any]) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    records: list[dict[str, Any]] = []
    protected_hazards: list[dict[str, str]] = []
    for entry in resource_changes:
        if not isinstance(entry, Mapping):
            continue
        change = entry.get("change")
        if not isinstance(change, Mapping) or not isinstance(change.get("actions"), list):
            continue
        kind = classify_change_actions(change["actions"])
        if kind == "no-op":
            continue
        address = str(entry.get("address") or "")
        resource_type = str(entry.get("type") or "")
        is_protected = resource_type in PROTECTED_RESOURCE_TYPES
        records.append({
            "address": address,
            "type": resource_type,
            "kind": kind,
            "actions": [str(item) for item in change["actions"]],
            "protected": is_protected,
        })
        if is_protected and kind in {"delete", "replace"}:
            protected_hazards.append({
                "address": address,
                "type": resource_type,
                "kind": kind,
                "reason": f"Protected stateful/control-plane resource would be {kind}d",
            })
    return records, protected_hazards


def evaluate_terraform_plan_safety(
    plan_document: Mapping[str, Any],
    *,
    target_ref: str = "",
    allow_destructive: bool = False,
    allow_protected_destructive: bool = False,
) -> dict[str, Any]:
    """Evaluate Terraform plan JSON for destructive actions and protected resource hazards."""
    validated_ref = validate_infra_target_ref(target_ref) if target_ref else ""
    resource_changes = plan_document.get("resource_changes")
    if not isinstance(resource_changes, list):
        raise TypeError("Terraform plan JSON must contain a list field 'resource_changes'")

    records, protected_hazards = _collect_change_records(resource_changes)
    blocking_reasons: list[str] = []
    if protected_hazards and not allow_protected_destructive:
        blocking_reasons.extend(
            f"Protected resource {hazard['kind']} blocked: {hazard['address']} ({hazard['type']})"
            for hazard in protected_hazards
        )
    non_protected_destructive = [
        record["address"] for record in records if record["kind"] in {"delete", "replace"} and not record["protected"]
    ]
    if non_protected_destructive and not allow_destructive:
        blocking_reasons.append(
            "Destructive Terraform changes require --allow-destructive: " + ", ".join(non_protected_destructive)
        )

    if protected_hazards and not allow_protected_destructive:
        verdict, passed = "BLOCKED_PROTECTED_RESOURCE", False
    elif non_protected_destructive and not allow_destructive:
        verdict, passed = "BLOCKED_DESTRUCTIVE", False
    elif not records:
        verdict, passed = "NO_CHANGES", True
    else:
        verdict, passed = "SAFE_TO_APPLY", True

    return {
        "schema_version": SCHEMA_VERSION,
        "tool": "basisbook-terraform-plan-safety",
        "target_ref": validated_ref,
        "verdict": verdict,
        "passed": passed,
        "allow_destructive": allow_destructive,
        "allow_protected_destructive": allow_protected_destructive,
        "counts": {
            "create": sum(1 for item in records if item["kind"] == "create"),
            "update": sum(1 for item in records if item["kind"] == "update"),
            "delete": sum(1 for item in records if item["kind"] == "delete"),
            "replace": sum(1 for item in records if item["kind"] == "replace"),
            "protected_hazards": len(protected_hazards),
        },
        "blocking_reasons": blocking_reasons,
        "protected_hazards": protected_hazards,
        "changes": records,
    }


def render_plan_safety_markdown(report: Mapping[str, Any]) -> str:
    """Render deterministic Markdown summary for GitHub Step Summary and operator review."""
    counts = report.get("counts", {})
    target_ref = str(report.get("target_ref") or "(working tree)")
    lines = [
        f"## Terraform Git 태그 롤백 플랜 안전성 판정 (`{target_ref}`)",
        "",
        f"- **최종 판정**: `{report.get('verdict')}` (`passed={report.get('passed')}`)",
        (
            f"- **변경 요약**: create `{counts.get('create', 0)}`, update `{counts.get('update', 0)}`, "
            f"delete `{counts.get('delete', 0)}`, replace `{counts.get('replace', 0)}`, "
            f"protected_hazards `{counts.get('protected_hazards', 0)}`"
        ),
    ]
    for reason in report.get("blocking_reasons") or []:
        lines.append(f"- 차단 사유: {reason}")
    if report.get("passed") and target_ref != "(working tree)":
        lines.extend([
            "",
            "```bash",
            f"python3 scripts/terraform_tag_rollback.py apply --ref {target_ref} --confirm-ref {target_ref}",
            "```",
        ])
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for validating infra-prod-* refs or Terraform rollback JSON plans."""
    parser = argparse.ArgumentParser(description="Validate infra-prod-* rollback refs and Terraform JSON plans.")
    parser.add_argument("--validate-ref", default="")
    parser.add_argument("--plan-json", default="")
    parser.add_argument("--target-ref", default="")
    parser.add_argument("--allow-destructive", action="store_true")
    parser.add_argument("--allow-protected-destructive", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--step-summary", default="")
    parsed_args = parser.parse_args(argv)

    if parsed_args.validate_ref:
        try:
            validated = validate_infra_target_ref(parsed_args.validate_ref)
        except ValueError as validation_error:
            print(f"[TERRAFORM REF INVALID] {validation_error}", file=sys.stderr)
            return 1
        print(json.dumps({"verdict": "PASS", "target_ref": validated}) if parsed_args.json else validated)
        return 0

    if not parsed_args.plan_json:
        parser.error("Either --validate-ref or --plan-json is required")

    try:
        raw_text = sys.stdin.read() if parsed_args.plan_json == "-" else Path(parsed_args.plan_json).read_text(encoding="utf-8")
        report = evaluate_terraform_plan_safety(
            json.loads(raw_text),
            target_ref=parsed_args.target_ref,
            allow_destructive=parsed_args.allow_destructive,
            allow_protected_destructive=parsed_args.allow_protected_destructive,
        )
    except (OSError, TypeError, ValueError, json.JSONDecodeError) as load_error:
        print(f"[TERRAFORM PLAN SAFETY ERROR] {load_error}", file=sys.stderr)
        return 1

    markdown_summary = render_plan_safety_markdown(report)
    if parsed_args.step_summary:
        with Path(parsed_args.step_summary).open("a", encoding="utf-8") as handle:
            handle.write(markdown_summary)
    print(json.dumps(report, ensure_ascii=False, indent=2) if parsed_args.json else markdown_summary)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
