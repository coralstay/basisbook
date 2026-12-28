#!/usr/bin/env python3
# ---
# title: scripts.terraform_tag_rollback
# description: 'Terraform 기준점 서명 Git 태그(infra-prod-YYYYMMDD-N) 생성 및 격리 git worktree 롤백 플랜·적용 운영자 CLI'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] settlebook의 최소 권한 원칙(GitHub Actions에 Terraform 쓰기 권한 미부여)을 따라,
#   운영자가 정상 적용 시점마다 infra-prod-YYYYMMDD-N 서명 태그를 남기고,
#   장애 시 격리 임시 git worktree에서 안전성 게이트를 통과한 롤백 플랜만 적용·사후 검증한다.
# [동작] 입력: tag-baseline | plan --ref <infra-prod-*> | apply --ref <infra-prod-*> --confirm-ref <infra-prod-*> ->
#   처리: 깨끗한 트리/PLAN_RC=0 확인 후 서명 태그 생성, 또는 임시 worktree에서 init/plan/safety/apply/사후 PLAN_RC=0 검증 후 worktree 강제 정리 ->
#   출력: JSON 또는 마크다운 판정 및 종료 코드 0/1.
# [확인] python3 -B -m unittest scripts/test_ops_and_rollback.py -v.
# [한계] 실제 GCP apply와 사후 검증은 로컬 운영자 gcloud/ADC 인증 및 GCS 원격 상태 버킷 접근이 필요하다.

"""Operator CLI for signed infra-prod-* Terraform baseline tags and isolated git-worktree rollbacks."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from check_terraform_plan_safety import (  # noqa: E402
    INFRA_TAG_PATTERN,
    evaluate_terraform_plan_safety,
    render_plan_safety_markdown,
    validate_infra_target_ref,
)

DEFAULT_PROJECT_ID = "basisbook-coralstay"
DEFAULT_REGION = "asia-northeast3"
DEFAULT_TFSTATE_PREFIX = "basisbook/prod"
DEFAULT_BILLING_ACCOUNT_ID = ""
DEFAULT_BUDGET_CURRENCY = "KRW"
DEFAULT_MONTHLY_BUDGET_AMOUNT = "15000"


@dataclass(frozen=True, slots=True)
class TerraformRuntimeVariables:
    """Explicit Terraform variable bundle aligned with drift-check.yml."""

    project_id: str = DEFAULT_PROJECT_ID
    region: str = DEFAULT_REGION
    tfstate_bucket: str = f"{DEFAULT_PROJECT_ID}-tfstate"
    tfstate_prefix: str = DEFAULT_TFSTATE_PREFIX
    capacity_tier: str = "tier0"
    cloud_run_max_instances: str = "3"
    cloud_run_deletion_protection: str = "false"
    enable_public_docs: str = "true"
    billing_account_id: str = DEFAULT_BILLING_ACCOUNT_ID
    budget_currency: str = DEFAULT_BUDGET_CURRENCY
    monthly_budget_amount: str = DEFAULT_MONTHLY_BUDGET_AMOUNT
    alert_email: str = ""
    alert_webhook_url: str = ""


CommandRunner = Callable[[Sequence[str], Path], subprocess.CompletedProcess[str]]


def _resolve_terraform_binary() -> str:
    workspace_tf = REPOSITORY_ROOT.parent / "bin" / "terraform"
    if workspace_tf.is_file() and os.access(workspace_tf, os.X_OK):
        return str(workspace_tf)
    return shutil.which("terraform") or "terraform"


def _default_runner(command: Sequence[str], working_directory: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(list(command), cwd=str(working_directory), capture_output=True, text=True, check=False)


def compute_next_infra_baseline_tag(existing_tags: Sequence[str], date_yyyymmdd: str) -> str:
    """Compute the next sequential infra-prod-YYYYMMDD-N tag."""
    if not (len(date_yyyymmdd) == 8 and date_yyyymmdd.isdigit()):
        raise ValueError(f"date_yyyymmdd must be 8 digits, got {date_yyyymmdd!r}")
    highest_sequence = 0
    for tag_name in existing_tags:
        matched = INFRA_TAG_PATTERN.match(tag_name.strip())
        if matched and f"{matched.group(1)}{matched.group(2)}{matched.group(3)}" == date_yyyymmdd:
            highest_sequence = max(highest_sequence, int(matched.group(4)))
    return validate_infra_target_ref(f"infra-prod-{date_yyyymmdd}-{highest_sequence + 1}")


def build_terraform_var_arguments(runtime_vars: TerraformRuntimeVariables) -> list[str]:
    """Build deterministic -var=... CLI arguments matching drift-check.yml."""
    return [
        f"-var=project_id={runtime_vars.project_id}",
        f"-var=region={runtime_vars.region}",
        "-var=deploy_mode=serverless",
        f"-var=capacity_tier={runtime_vars.capacity_tier}",
        f"-var=cloud_run_max_instances={runtime_vars.cloud_run_max_instances}",
        f"-var=cloud_run_deletion_protection={runtime_vars.cloud_run_deletion_protection}",
        f"-var=enable_public_docs={runtime_vars.enable_public_docs}",
        f"-var=tfstate_bucket={runtime_vars.tfstate_bucket}",
        f"-var=billing_account_id={runtime_vars.billing_account_id}",
        f"-var=budget_currency={runtime_vars.budget_currency}",
        f"-var=monthly_budget_amount={runtime_vars.monthly_budget_amount}",
        f"-var=alert_email={runtime_vars.alert_email}",
        f"-var=alert_webhook_url={runtime_vars.alert_webhook_url}",
    ]


def _run_checked(runner: CommandRunner, command: Sequence[str], cwd: Path, label: str) -> subprocess.CompletedProcess[str]:
    proc = runner(command, cwd)
    if proc.returncode != 0:
        raise RuntimeError(f"{label} failed: {proc.stderr.strip() or proc.stdout.strip()}")
    return proc


def run_tag_baseline(
    repository_root: Path,
    *,
    runtime_vars: TerraformRuntimeVariables,
    date_yyyymmdd: str,
    explicit_tag: str = "",
    note: str = "",
    execute: bool = False,
    skip_live_plan_check: bool = False,
    signing_key_path: str = "",
    runner: CommandRunner = _default_runner,
) -> dict[str, Any]:
    """Verify clean tree (and optionally PLAN_RC=0) and create signed infra-prod-* baseline tag."""
    status_proc = _run_checked(runner, ["git", "status", "--porcelain"], repository_root, "git status")
    if status_proc.stdout.strip():
        raise RuntimeError("Working tree is dirty; commit changes before creating an infra baseline tag")

    head_sha = _run_checked(runner, ["git", "rev-parse", "HEAD"], repository_root, "git rev-parse HEAD").stdout.strip()
    tags_out = _run_checked(runner, ["git", "tag", "-l", "infra-prod-*"], repository_root, "git tag -l").stdout
    existing_tags = [line.strip() for line in tags_out.splitlines() if line.strip()]
    target_tag = validate_infra_target_ref(explicit_tag) if explicit_tag else compute_next_infra_baseline_tag(existing_tags, date_yyyymmdd)
    if target_tag in existing_tags:
        raise RuntimeError(f"Tag already exists: {target_tag}")

    live_plan_rc: int | None = None
    if not skip_live_plan_check:
        tf_bin = _resolve_terraform_binary()
        tf_dir = repository_root / "infra" / "terraform"
        _run_checked(
            runner,
            [tf_bin, f"-chdir={tf_dir}", "init", "-input=false", f"-backend-config=bucket={runtime_vars.tfstate_bucket}", f"-backend-config=prefix={runtime_vars.tfstate_prefix}"],
            repository_root,
            "terraform init",
        )
        plan_proc = runner(
            [tf_bin, f"-chdir={tf_dir}", "plan", "-detailed-exitcode", "-lock=false", "-input=false", "-no-color", *build_terraform_var_arguments(runtime_vars)],
            repository_root,
        )
        live_plan_rc = plan_proc.returncode
        if plan_proc.returncode != 0:
            raise RuntimeError(f"Cannot create baseline tag while Terraform drift exists (PLAN_RC={plan_proc.returncode})")

    tag_message = note.strip() or f"Verified Terraform prod baseline ({runtime_vars.project_id}, PLAN_RC=0, commit={head_sha[:12]})"
    tag_cmd = ["git"]
    if signing_key_path:
        tag_cmd.extend(["-c", f"user.signingkey={signing_key_path}"])
    tag_cmd.extend(["tag", "-s", target_tag, "-m", tag_message, head_sha])
    if execute:
        _run_checked(runner, tag_cmd, repository_root, "git tag -s")

    return {
        "mode": "tag-baseline",
        "executed": execute,
        "tag": target_tag,
        "commit_sha": head_sha,
        "live_plan_exit_code": live_plan_rc,
        "tag_message": tag_message,
        "push_command": f"git push origin {target_tag}",
    }


def _execute_plan_in_worktree(
    repository_root: Path,
    terraform_dir: Path,
    plan_file_path: Path,
    validated_ref: str,
    runtime_vars: TerraformRuntimeVariables,
    apply_changes: bool,
    allow_destructive: bool,
    allow_protected_destructive: bool,
    runner: CommandRunner,
) -> tuple[int, dict[str, Any], list[str]]:
    tf_bin = _resolve_terraform_binary()
    _run_checked(
        runner,
        [tf_bin, f"-chdir={terraform_dir}", "init", "-input=false", f"-backend-config=bucket={runtime_vars.tfstate_bucket}", f"-backend-config=prefix={runtime_vars.tfstate_prefix}"],
        repository_root,
        "terraform init",
    )
    var_args = build_terraform_var_arguments(runtime_vars)
    plan_cmd = [tf_bin, f"-chdir={terraform_dir}", "plan", "-detailed-exitcode", "-input=false", "-no-color", f"-out={plan_file_path}", *var_args]
    if not apply_changes:
        plan_cmd.insert(4, "-lock=false")
    plan_proc = runner(plan_cmd, repository_root)
    if plan_proc.returncode not in (0, 2):
        raise RuntimeError(f"terraform plan failed (exit {plan_proc.returncode}): {plan_proc.stderr.strip() or plan_proc.stdout.strip()}")

    show_proc = _run_checked(runner, [tf_bin, f"-chdir={terraform_dir}", "show", "-json", str(plan_file_path)], repository_root, "terraform show -json")
    safety = evaluate_terraform_plan_safety(
        json.loads(show_proc.stdout),
        target_ref=validated_ref,
        allow_destructive=allow_destructive,
        allow_protected_destructive=allow_protected_destructive,
    )
    return plan_proc.returncode, safety, var_args


def run_worktree_rollback(
    repository_root: Path,
    *,
    target_ref: str,
    runtime_vars: TerraformRuntimeVariables,
    apply_changes: bool = False,
    confirm_ref: str = "",
    allow_destructive: bool = False,
    allow_protected_destructive: bool = False,
    dry_run: bool = False,
    runner: CommandRunner = _default_runner,
) -> dict[str, Any]:
    """Plan or apply a prior infra-prod-* baseline inside an isolated temporary git worktree."""
    validated_ref = validate_infra_target_ref(target_ref)
    if apply_changes and confirm_ref.strip() != validated_ref:
        raise ValueError(f"apply requires --confirm-ref matching --ref exactly ({validated_ref!r})")
    resolved_sha = _run_checked(runner, ["git", "rev-parse", "--verify", f"{validated_ref}^{{commit}}"], repository_root, "git rev-parse").stdout.strip()

    if dry_run:
        return {"mode": "apply" if apply_changes else "plan", "status": "DRY_RUN", "target_ref": validated_ref, "resolved_commit_sha": resolved_sha}

    with tempfile.TemporaryDirectory(prefix="basisbook-tf-rollback-") as temp_parent:
        worktree_dir = Path(temp_parent) / "worktree"
        plan_file_path = Path(temp_parent) / "rollback.tfplan"
        _run_checked(runner, ["git", "worktree", "add", "--detach", str(worktree_dir), resolved_sha], repository_root, "git worktree add")
        try:
            terraform_dir = worktree_dir / "infra" / "terraform"
            if not terraform_dir.is_dir():
                raise RuntimeError(f"Target ref {validated_ref} does not contain infra/terraform")
            plan_rc, safety, var_args = _execute_plan_in_worktree(
                repository_root, terraform_dir, plan_file_path, validated_ref, runtime_vars,
                apply_changes, allow_destructive, allow_protected_destructive, runner,
            )
            applied = False
            post_rc: int | None = None
            if apply_changes and safety["passed"]:
                tf_bin = _resolve_terraform_binary()
                if plan_rc == 2:
                    _run_checked(runner, [tf_bin, f"-chdir={terraform_dir}", "apply", "-input=false", "-no-color", str(plan_file_path)], repository_root, "terraform apply")
                    applied = True
                verify_proc = runner([tf_bin, f"-chdir={terraform_dir}", "plan", "-detailed-exitcode", "-lock=false", "-input=false", "-no-color", *var_args], repository_root)
                post_rc = verify_proc.returncode
                if verify_proc.returncode != 0:
                    raise RuntimeError(f"Post-apply drift remains (PLAN_RC={verify_proc.returncode})")
            return {
                "mode": "apply" if apply_changes else "plan",
                "status": "PASS" if safety["passed"] else "BLOCKED",
                "target_ref": validated_ref,
                "resolved_commit_sha": resolved_sha,
                "plan_exit_code": plan_rc,
                "applied": applied,
                "post_apply_plan_exit_code": post_rc,
                "safety_report": safety,
            }
        finally:
            runner(["git", "worktree", "remove", "--force", str(worktree_dir)], repository_root)


def _add_runtime_var_arguments(subparser: argparse.ArgumentParser) -> None:
    """Attach Terraform runtime variable CLI arguments with environment fallbacks."""
    subparser.add_argument("--project-id", default=os.environ.get("GCP_PROJECT_ID", DEFAULT_PROJECT_ID))
    subparser.add_argument("--region", default=os.environ.get("GCP_REGION", DEFAULT_REGION))
    subparser.add_argument("--tfstate-bucket", default=os.environ.get("GCP_TFSTATE_BUCKET", ""))
    subparser.add_argument("--tfstate-prefix", default=os.environ.get("GCP_TFSTATE_PREFIX", DEFAULT_TFSTATE_PREFIX))
    subparser.add_argument("--capacity-tier", default=os.environ.get("GCP_CAPACITY_TIER", "tier0"))
    subparser.add_argument("--max-instances", default=os.environ.get("GCP_CLOUD_RUN_MAX_INSTANCES", "3"))
    subparser.add_argument(
        "--deletion-protection",
        default=os.environ.get("GCP_CLOUD_RUN_DELETION_PROTECTION", "false"),
    )
    subparser.add_argument("--enable-public-docs", default=os.environ.get("GCP_ENABLE_PUBLIC_DOCS", "true"))
    subparser.add_argument(
        "--billing-account-id",
        default=os.environ.get("GCP_BILLING_ACCOUNT_ID", DEFAULT_BILLING_ACCOUNT_ID),
    )
    subparser.add_argument("--budget-currency", default=os.environ.get("GCP_BUDGET_CURRENCY", DEFAULT_BUDGET_CURRENCY))
    subparser.add_argument(
        "--monthly-budget-amount",
        default=os.environ.get("GCP_MONTHLY_BUDGET_AMOUNT", DEFAULT_MONTHLY_BUDGET_AMOUNT),
    )
    subparser.add_argument("--alert-email", default=os.environ.get("GCP_ALERT_EMAIL", ""))
    subparser.add_argument("--alert-webhook-url", default=os.environ.get("GCP_ALERT_WEBHOOK_URL", ""))


def _build_runtime_variables(parsed: argparse.Namespace) -> TerraformRuntimeVariables:
    """Construct TerraformRuntimeVariables from parsed CLI options and env fallbacks."""
    tfstate_bucket = parsed.tfstate_bucket or f"{parsed.project_id}-tfstate"
    return TerraformRuntimeVariables(
        project_id=parsed.project_id,
        region=parsed.region,
        tfstate_bucket=tfstate_bucket,
        tfstate_prefix=parsed.tfstate_prefix,
        capacity_tier=parsed.capacity_tier,
        cloud_run_max_instances=parsed.max_instances,
        cloud_run_deletion_protection=parsed.deletion_protection,
        enable_public_docs=parsed.enable_public_docs,
        billing_account_id=parsed.billing_account_id,
        budget_currency=parsed.budget_currency,
        monthly_budget_amount=parsed.monthly_budget_amount,
        alert_email=parsed.alert_email,
        alert_webhook_url=parsed.alert_webhook_url,
    )


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for infra-prod-* baseline tagging and isolated worktree rollback."""
    parser = argparse.ArgumentParser(description="basisbook Terraform Git-tag baseline and rollback CLI.")
    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    tag_parser = subparsers.add_parser("tag-baseline")
    _add_runtime_var_arguments(tag_parser)
    tag_parser.add_argument("--date", default=dt.datetime.now(dt.UTC).strftime("%Y%m%d"))
    tag_parser.add_argument("--tag", default="")
    tag_parser.add_argument("--note", default="")
    tag_parser.add_argument("--signing-key", default="")
    tag_parser.add_argument("--execute", action="store_true")
    tag_parser.add_argument("--skip-live-plan-check", action="store_true")

    for mode_name in ("plan", "apply"):
        sub = subparsers.add_parser(mode_name)
        _add_runtime_var_arguments(sub)
        sub.add_argument("--ref", required=True)
        sub.add_argument("--confirm-ref", default="")
        sub.add_argument("--allow-destructive", action="store_true")
        sub.add_argument("--allow-protected-destructive", action="store_true")
        sub.add_argument("--dry-run", action="store_true")
        sub.add_argument("--json", action="store_true")

    parsed = parser.parse_args(argv)
    runtime_vars = _build_runtime_variables(parsed)
    try:
        if parsed.subcommand == "tag-baseline":
            result = run_tag_baseline(
                REPOSITORY_ROOT,
                runtime_vars=runtime_vars,
                date_yyyymmdd=parsed.date,
                explicit_tag=parsed.tag,
                note=parsed.note,
                execute=parsed.execute,
                skip_live_plan_check=parsed.skip_live_plan_check,
                signing_key_path=parsed.signing_key,
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        result = run_worktree_rollback(
            REPOSITORY_ROOT,
            target_ref=parsed.ref,
            runtime_vars=runtime_vars,
            apply_changes=(parsed.subcommand == "apply"),
            confirm_ref=parsed.confirm_ref,
            allow_destructive=parsed.allow_destructive,
            allow_protected_destructive=parsed.allow_protected_destructive,
            dry_run=parsed.dry_run,
        )
    except (RuntimeError, ValueError, OSError, json.JSONDecodeError) as error:
        print(f"[TERRAFORM TAG ROLLBACK ERROR] {error}", file=sys.stderr)
        return 1

    if getattr(parsed, "json", False) or result.get("status") == "DRY_RUN":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(render_plan_safety_markdown(result["safety_report"]))
    return 0 if result.get("status") in {"PASS", "DRY_RUN"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
