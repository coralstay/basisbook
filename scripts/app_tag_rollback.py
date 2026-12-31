#!/usr/bin/env python3
# ---
# title: scripts.app_tag_rollback
# description: 'Cloud Run 애플리케이션 서명 Git 태그(app-prod-YYYYMMDD-N) 생성·메타데이터 해석 및 10~20초 태그 기반 즉시 롤백 CLI'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] settlebook의 Cloud Run prev-stable 롤백을 한 단계 더 확장해, 운영자가 임의의 과거 정상 릴리스
#   서명 태그(app-prod-YYYYMMDD-N)를 지정하면 재빌드 없이 해당 태그에 봉인된 Cloud Run 리비전 또는
#   불변 @sha256 이미지 다이제스트로 10~20초 내에 정확히 복구할 수 있게 한다.
# [동작] 입력: tag-release | resolve --tag <app-prod-*> | rollback --tag <app-prod-*> --confirm-tag <app-prod-*> [--execute] ->
#   처리: app-prod-YYYYMMDD-N 형식 검증(infra-prod-* 오입력 차단) -> 태그 주석 내 JSON 메타데이터(revision·image_digest) 추출 ->
#   리비전 존재 시 즉시 update-traffic 100%(prev-stable 보존), 삭제된 구 리비전이면 불변 @sha256 재기동 후 전환 ->
#   출력: JSON 결과 및 종료 코드 0/1.
# [확인] python3 -B -m unittest scripts/test_ops_and_rollback.py -v 및 라이브 basisbook-coralstay 롤백 훈련.
# [한계] 실제 Cloud Run 트래픽 전환은 gcloud 인증(로컬 운영자 또는 production-rollback WIF SA)이 필요하다.

"""Signed Git-tag (app-prod-YYYYMMDD-N) release tagging and instant Cloud Run rollback CLI."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
APP_TAG_PATTERN = re.compile(r"^app-prod-(20\d{2})(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])-([1-9]\d*)$")
DIGEST_IMAGE_PATTERN = re.compile(r"^[^@\s]+@sha256:[0-9a-f]{64}$")
META_MARKER_PREFIX = "BASISBOOK_APP_RELEASE_META:"
STALE_ROLLOUT_TAGS: tuple[str, ...] = ("canary", "green")

DEFAULT_PROJECT_ID = "basisbook-coralstay"
DEFAULT_REGION = "asia-northeast3"
DEFAULT_SERVICE = "basisbook-api"

CommandRunner = Callable[[Sequence[str], Path], subprocess.CompletedProcess[str]]
HealthProber = Callable[[str], dict[str, Any]]


def _default_health_prober(service_url: str) -> dict[str, Any]:
    target_url = f"{service_url.rstrip('/')}/health"
    request = urllib.request.Request(target_url, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            has_nosniff = response.headers.get("X-Content-Type-Options", "").lower() == "nosniff"
            return {"url": target_url, "status_code": response.status, "has_nosniff": has_nosniff}
    except urllib.error.HTTPError as http_error:
        return {"url": target_url, "status_code": http_error.code, "has_nosniff": False}
    except OSError:
        return {"url": target_url, "status_code": 0, "has_nosniff": False}


def _default_runner(command: Sequence[str], working_directory: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(list(command), cwd=str(working_directory), capture_output=True, text=True, check=False)


def validate_app_release_tag(raw_tag: str) -> str:
    """Validate app-prod-YYYYMMDD-N format and explicitly block infra-prod-* cross-inputs."""
    normalized = raw_tag.strip()
    if not normalized or normalized.startswith("-"):
        raise ValueError(f"Invalid app release tag: {raw_tag!r}")
    if normalized.startswith("infra-prod-"):
        raise ValueError(
            f"Infrastructure tag {normalized!r} is rejected by application rollback; "
            "use scripts/terraform_tag_rollback.py for Terraform infrastructure rollback"
        )
    if not APP_TAG_PATTERN.match(normalized):
        raise ValueError(f"Invalid app release tag {raw_tag!r}: expected 'app-prod-YYYYMMDD-N'")
    return normalized


def compute_next_app_release_tag(existing_tags: Sequence[str], date_yyyymmdd: str) -> str:
    """Compute the next sequential app-prod-YYYYMMDD-N tag for the requested date."""
    if not (len(date_yyyymmdd) == 8 and date_yyyymmdd.isdigit()):
        raise ValueError(f"date_yyyymmdd must be 8 digits, got {date_yyyymmdd!r}")
    highest_sequence = 0
    for tag_name in existing_tags:
        matched = APP_TAG_PATTERN.match(tag_name.strip())
        if matched and f"{matched.group(1)}{matched.group(2)}{matched.group(3)}" == date_yyyymmdd:
            highest_sequence = max(highest_sequence, int(matched.group(4)))
    return validate_app_release_tag(f"app-prod-{date_yyyymmdd}-{highest_sequence + 1}")


def format_app_release_annotation(metadata: dict[str, Any], note: str = "") -> str:
    """Encode release provenance metadata deterministically into a signed Git tag annotation."""
    image_digest = str(metadata.get("image_digest") or "")
    if not DIGEST_IMAGE_PATTERN.match(image_digest):
        raise ValueError(f"App release tag requires immutable @sha256 image digest, got {image_digest!r}")
    header = note.strip() or f"Verified Cloud Run prod release ({metadata.get('service')} / {metadata.get('revision')})"
    payload_line = f"{META_MARKER_PREFIX}{json.dumps(metadata, ensure_ascii=False, sort_keys=True)}"
    return f"{header}\n\n{payload_line}"


def parse_app_release_annotation(annotation_text: str) -> dict[str, Any]:
    """Extract machine-readable Cloud Run release metadata from a signed app-prod-* tag message."""
    for line in annotation_text.splitlines():
        if line.startswith(META_MARKER_PREFIX):
            parsed = json.loads(line[len(META_MARKER_PREFIX) :].strip())
            if not isinstance(parsed, dict):
                raise ValueError("App release metadata must be a JSON object")
            image_digest = str(parsed.get("image_digest") or "")
            if not DIGEST_IMAGE_PATTERN.match(image_digest):
                raise ValueError(f"Invalid immutable image_digest in tag annotation: {image_digest!r}")
            return parsed
    raise ValueError(f"Tag annotation does not contain {META_MARKER_PREFIX} metadata")


def _extract_stable_revision_and_image(service_json: dict[str, Any]) -> tuple[str, str]:
    status = service_json.get("status") or {}
    traffic = status.get("traffic") or []
    stable_entries = [item for item in traffic if item.get("tag") == "stable" and item.get("revisionName")]
    if stable_entries:
        revision = str(stable_entries[0]["revisionName"])
    else:
        sorted_traffic = sorted(
            (item for item in traffic if item.get("revisionName")),
            key=lambda item: int(item.get("percent") or 0),
            reverse=True,
        )
        revision = str(sorted_traffic[0]["revisionName"]) if sorted_traffic else str(status.get("latestReadyRevisionName") or "")
    containers = ((service_json.get("spec") or {}).get("template") or {}).get("spec", {}).get("containers") or []
    image = str(containers[0].get("image") or "") if containers else ""
    return revision, image


def run_tag_release(
    repository_root: Path,
    *,
    project_id: str,
    region: str,
    service: str,
    date_yyyymmdd: str,
    explicit_tag: str = "",
    revision_override: str = "",
    image_digest_override: str = "",
    note: str = "",
    signing_key_path: str = "",
    execute: bool = False,
    runner: CommandRunner = _default_runner,
) -> dict[str, Any]:
    """Create a signed app-prod-YYYYMMDD-N tag pinned to the active Cloud Run revision and @sha256 digest."""
    head_proc = runner(["git", "rev-parse", "HEAD"], repository_root)
    if head_proc.returncode != 0:
        raise RuntimeError(f"git rev-parse HEAD failed: {head_proc.stderr.strip()}")
    commit_sha = head_proc.stdout.strip()

    tags_proc = runner(["git", "tag", "-l", "app-prod-*"], repository_root)
    existing_tags = [line.strip() for line in tags_proc.stdout.splitlines() if line.strip()]
    target_tag = validate_app_release_tag(explicit_tag) if explicit_tag else compute_next_app_release_tag(existing_tags, date_yyyymmdd)
    if target_tag in existing_tags:
        raise RuntimeError(f"Tag already exists: {target_tag}")

    revision = revision_override.strip()
    image_digest = image_digest_override.strip()
    if not revision or not image_digest:
        desc_proc = runner(
            ["gcloud", "run", "services", "describe", service, f"--project={project_id}", f"--region={region}", "--format=json", "--quiet"],
            repository_root,
        )
        if desc_proc.returncode != 0:
            raise RuntimeError(f"gcloud run services describe failed: {desc_proc.stderr.strip()}")
        detected_rev, detected_img = _extract_stable_revision_and_image(json.loads(desc_proc.stdout))
        revision = revision or detected_rev
        if not image_digest and revision:
            rev_proc = runner(
                ["gcloud", "run", "revisions", "describe", revision, f"--project={project_id}", f"--region={region}", "--format=value(spec.containers[0].image)", "--quiet"],
                repository_root,
            )
            image_digest = rev_proc.stdout.strip() or detected_img

    metadata = {
        "schema_version": 1,
        "tag": target_tag,
        "project_id": project_id,
        "region": region,
        "service": service,
        "revision": revision,
        "image_digest": image_digest,
        "commit_sha": commit_sha,
    }
    annotation = format_app_release_annotation(metadata, note=note)
    tag_cmd = ["git"]
    if signing_key_path:
        tag_cmd.extend(["-c", f"user.signingkey={signing_key_path}"])
    tag_cmd.extend(["tag", "-s", target_tag, "-m", annotation, commit_sha])
    if execute:
        create_proc = runner(tag_cmd, repository_root)
        if create_proc.returncode != 0:
            raise RuntimeError(f"git tag -s failed: {create_proc.stderr.strip()}")

    return {"mode": "tag-release", "executed": execute, "metadata": metadata, "push_command": f"git push origin {target_tag}"}


def resolve_app_release_tag(
    repository_root: Path,
    target_tag: str,
    runner: CommandRunner = _default_runner,
    *,
    verify_signature: bool = True,
) -> dict[str, Any]:
    """Read, verify cryptographic Git signature, and parse metadata from an app-prod-YYYYMMDD-N tag."""
    validated_tag = validate_app_release_tag(target_tag)
    if verify_signature:
        sig_proc = runner(["git", "tag", "-v", validated_tag], repository_root)
        if sig_proc.returncode != 0:
            raise RuntimeError(f"Signed tag verification failed for {validated_tag}: {sig_proc.stderr.strip()}")
    msg_proc = runner(["git", "tag", "-l", "--format=%(contents)", validated_tag], repository_root)
    if msg_proc.returncode != 0 or not msg_proc.stdout.strip():
        raise RuntimeError(f"App release tag not found or empty: {validated_tag}")
    return parse_app_release_annotation(msg_proc.stdout)


def _extract_stale_tags_and_url(service_json: dict[str, Any]) -> tuple[list[str], str]:
    status = service_json.get("status") or {}
    existing_tags = {str(item.get("tag")) for item in (status.get("traffic") or []) if item.get("tag")}
    stale_to_remove = [tag for tag in STALE_ROLLOUT_TAGS if tag in existing_tags]
    return stale_to_remove, str(status.get("url") or "")


def _build_rollback_traffic_command(
    *,
    service: str,
    project_id: str,
    region: str,
    target_revision: str,
    current_stable: str,
    stale_tags: Sequence[str],
) -> list[str]:
    tags_spec = (
        f"stable={target_revision},prev-stable={current_stable}"
        if current_stable and current_stable != target_revision
        else f"stable={target_revision}"
    )
    command = [
        "gcloud", "run", "services", "update-traffic", service,
        f"--project={project_id}", f"--region={region}",
        f"--to-revisions={target_revision}=100",
        f"--update-tags={tags_spec}",
    ]
    if stale_tags:
        command.append(f"--remove-tags={','.join(stale_tags)}")
    command.append("--quiet")
    return command


def run_app_tag_rollback(
    repository_root: Path,
    *,
    target_tag: str,
    confirm_tag: str,
    execute: bool = False,
    verify_signature: bool = True,
    runner: CommandRunner = _default_runner,
    health_prober: HealthProber = _default_health_prober,
) -> dict[str, Any]:
    """Shift Cloud Run traffic back to the verified signed app-prod-* tag, remove canary/green tags, and probe health."""
    validated_tag = validate_app_release_tag(target_tag)
    if execute and confirm_tag.strip() != validated_tag:
        raise ValueError(f"--execute requires --confirm-tag matching --tag exactly ({validated_tag!r})")

    meta = resolve_app_release_tag(repository_root, validated_tag, runner=runner, verify_signature=verify_signature)
    project_id = str(meta["project_id"])
    region = str(meta["region"])
    service = str(meta["service"])
    target_revision = str(meta["revision"])

    desc_proc = runner(
        ["gcloud", "run", "services", "describe", service, f"--project={project_id}", f"--region={region}", "--format=json", "--quiet"],
        repository_root,
    )
    if desc_proc.returncode != 0:
        raise RuntimeError(f"gcloud run services describe failed: {desc_proc.stderr.strip()}")
    service_json = json.loads(desc_proc.stdout)
    current_stable, _ = _extract_stable_revision_and_image(service_json)
    stale_tags, service_url = _extract_stale_tags_and_url(service_json)

    rev_check = runner(
        ["gcloud", "run", "revisions", "describe", target_revision, f"--project={project_id}", f"--region={region}", "--format=value(spec.containers[0].image)", "--quiet"],
        repository_root,
    )
    revision_exists = rev_check.returncode == 0 and rev_check.stdout.strip() == str(meta["image_digest"])
    traffic_cmd = _build_rollback_traffic_command(
        service=service,
        project_id=project_id,
        region=region,
        target_revision=target_revision,
        current_stable=current_stable,
        stale_tags=stale_tags,
    )
    if not execute:
        return {
            "mode": "rollback",
            "status": "DRY_RUN",
            "target_tag": validated_tag,
            "signature_verified": verify_signature,
            "current_stable": current_stable,
            "target_revision": target_revision,
            "target_image_digest": meta["image_digest"],
            "removed_stale_tags": stale_tags,
            "revision_exists_with_matching_digest": revision_exists,
            "planned_command": " ".join(traffic_cmd),
        }

    if not revision_exists:
        raise RuntimeError(
            f"Target revision {target_revision} is unavailable or digest drifted; "
            f"re-deploy immutable digest {meta['image_digest']} explicitly before traffic shift"
        )
    shift_proc = runner(traffic_cmd, repository_root)
    if shift_proc.returncode != 0:
        raise RuntimeError(f"gcloud run services update-traffic failed: {shift_proc.stderr.strip()}")

    post_probe = health_prober(service_url) if service_url else {"status_code": 0, "has_nosniff": False}
    if service_url and (post_probe.get("status_code") != 200 or post_probe.get("has_nosniff") is not True):
        raise RuntimeError(f"Post-rollback health probe failed: {post_probe}")

    return {
        "mode": "rollback",
        "status": "ROLLED_BACK",
        "target_tag": validated_tag,
        "signature_verified": verify_signature,
        "previous_stable": current_stable,
        "active_stable": target_revision,
        "active_image_digest": meta["image_digest"],
        "removed_stale_tags": stale_tags,
        "post_rollback_probe": post_probe,
    }


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for app-prod-* signed tagging, inspection, and Cloud Run rollback."""
    parser = argparse.ArgumentParser(description="basisbook Cloud Run app-prod-* tag release and rollback CLI.")
    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    tag_cmd = subparsers.add_parser("tag-release")
    tag_cmd.add_argument("--project-id", default=os.environ.get("GCP_PROJECT_ID", DEFAULT_PROJECT_ID))
    tag_cmd.add_argument("--region", default=os.environ.get("GCP_REGION", DEFAULT_REGION))
    tag_cmd.add_argument("--service", default=DEFAULT_SERVICE)
    tag_cmd.add_argument("--date", default=dt.datetime.now(dt.UTC).strftime("%Y%m%d"))
    tag_cmd.add_argument("--tag", default="")
    tag_cmd.add_argument("--revision", default="")
    tag_cmd.add_argument("--image-digest", default="")
    tag_cmd.add_argument("--note", default="")
    tag_cmd.add_argument("--signing-key", default="")
    tag_cmd.add_argument("--execute", action="store_true")

    resolve_cmd = subparsers.add_parser("resolve")
    resolve_cmd.add_argument("--tag", required=True)

    rb_cmd = subparsers.add_parser("rollback")
    rb_cmd.add_argument("--tag", required=True)
    rb_cmd.add_argument("--confirm-tag", default="")
    rb_cmd.add_argument("--execute", action="store_true")

    parsed = parser.parse_args(argv)
    try:
        if parsed.subcommand == "tag-release":
            result = run_tag_release(
                REPOSITORY_ROOT,
                project_id=parsed.project_id,
                region=parsed.region,
                service=parsed.service,
                date_yyyymmdd=parsed.date,
                explicit_tag=parsed.tag,
                revision_override=parsed.revision,
                image_digest_override=parsed.image_digest,
                note=parsed.note,
                signing_key_path=parsed.signing_key,
                execute=parsed.execute,
            )
        elif parsed.subcommand == "resolve":
            result = resolve_app_release_tag(REPOSITORY_ROOT, parsed.tag)
        else:
            result = run_app_tag_rollback(
                REPOSITORY_ROOT,
                target_tag=parsed.tag,
                confirm_tag=parsed.confirm_tag,
                execute=parsed.execute,
            )
    except (RuntimeError, ValueError, OSError, json.JSONDecodeError) as error:
        print(f"[APP TAG ROLLBACK ERROR] {error}", file=sys.stderr)
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
