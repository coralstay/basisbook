#!/usr/bin/env python3
# ---
# title: scripts.check_deploy_status
# description: '실제 GCP basisbook-coralstay 라이브 Cloud Run 상태·보안 헤더·고아 과금 자원 5종(GKE·고정 IP·포워딩 규칙·VPC 커넥터·Cloud SQL) 점검 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] settlebook의 고아 과금 자원·라이브 프로브 감사 패턴을 이식해,
#   Cloud Run min=0/cpu-throttling/Ready 상태, 공개 HTTPS 프로브(/, /health, /ready, /api/v1/capabilities),
#   그리고 Terraform 밖 고아 과금 자원이 0건인지 단일 명령으로 검증한다.
# [동작] 입력: --project basisbook-coralstay --region asia-northeast3 ->
#   처리: 읽기 전용 gcloud JSON 조회 및 HTTPS 프로브 -> 순수 판정 함수 평가 ->
#   출력: 마크다운 보고서 또는 JSON 및 종료 코드 0/1.
# [확인] python3 -B -m unittest scripts/test_ops_and_rollback.py -v 및 라이브 basisbook-coralstay 실행.
# [한계] 라이브 조회에는 로컬 gcloud 또는 drift-ro WIF 읽기 권한이 필요하다.

"""Live Google Cloud serverless deployment status, security header, and orphan billing resource auditor."""

from __future__ import annotations

import argparse
import json
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Sequence
from typing import Any

DEFAULT_PROJECT_ID = "basisbook-coralstay"
DEFAULT_REGION = "asia-northeast3"
EXPECTED_SERVICE_NAME = "basisbook-api"
CLOUD_RUN_GFE_RESERVED_EXACT_PATHS = frozenset({"/quitquitquit", "/abortabortabort"})
LIVE_PROBE_PATHS: tuple[str, ...] = ("/", "/health", "/ready", "/api/v1/capabilities")


def is_cloud_run_reserved_external_path(path_or_url: str) -> bool:
    """Return True if Google Cloud Run GFE reserves the path and intercepts external requests with 404."""
    normalized = (urllib.parse.urlparse(path_or_url.strip()).path or "/").lower()
    if normalized == "/_ah" or normalized.startswith("/_ah/"):
        return True
    if normalized in CLOUD_RUN_GFE_RESERVED_EXACT_PATHS:
        return True
    segments = [seg for seg in normalized.split("/") if seg]
    return len(segments) == 1 and segments[0].endswith("z")


def _collect_service_failures(cloud_run_service: dict[str, Any] | None, capacity_tier: str) -> list[str]:
    if not cloud_run_service:
        return [f"Cloud Run service {EXPECTED_SERVICE_NAME} not found"]
    failures: list[str] = []
    if not cloud_run_service.get("ready"):
        failures.append(f"{EXPECTED_SERVICE_NAME} is not Ready")
    if capacity_tier != "tier0":
        return failures
    if int(cloud_run_service.get("min_instances", 0)) != 0:
        failures.append(f"tier0 min_instances must be 0, got {cloud_run_service.get('min_instances')}")
    if not bool(cloud_run_service.get("cpu_throttling", False)):
        failures.append("tier0 cpu_throttling (cpu_idle=true) must be enabled")
    if int(cloud_run_service.get("max_instances", 0)) > 3:
        failures.append(f"tier0 max_instances must be <= 3, got {cloud_run_service.get('max_instances')}")
    return failures


def evaluate_live_snapshot(
    cloud_run_service: dict[str, Any] | None,
    orphan_counts: dict[str, int | None],
    probe_results: list[dict[str, Any]],
    *,
    capacity_tier: str = "tier0",
) -> dict[str, Any]:
    """Purely evaluate Cloud Run configuration, fail-closed orphan counts, and live HTTP+security probes."""
    failures = _collect_service_failures(cloud_run_service, capacity_tier)
    for resource_kind, count in sorted(orphan_counts.items()):
        if count is None:
            failures.append(f"Orphan billable resource audit query failed (permission/API error): {resource_kind}")
        elif count > 0:
            failures.append(f"Orphan billable resource detected: {resource_kind}={count}")
    for probe in probe_results:
        if probe.get("status_code") != 200:
            failures.append(f"Probe failed: {probe.get('url')} -> HTTP {probe.get('status_code')}")
        elif probe.get("has_nosniff") is not True:
            failures.append(f"Probe missing X-Content-Type-Options: nosniff header: {probe.get('url')}")

    return {
        "overall_status": "FAIL" if failures else "PASS",
        "service": cloud_run_service,
        "orphan_counts": orphan_counts,
        "probes": probe_results,
        "failures": failures,
    }


def _gcloud_json(args: Sequence[str]) -> Any:
    proc = subprocess.run(["gcloud", *args, "--format=json", "--quiet"], capture_output=True, text=True, check=False, timeout=45)
    if proc.returncode != 0:
        return None
    return json.loads(proc.stdout) if proc.stdout.strip() else []


def _extract_service_summary(raw_service: dict[str, Any] | None) -> dict[str, Any] | None:
    if not isinstance(raw_service, dict):
        return None
    meta = raw_service.get("metadata") or {}
    tpl_ann = ((raw_service.get("spec") or {}).get("template") or {}).get("metadata", {}).get("annotations") or {}
    status = raw_service.get("status") or {}
    ready_cond = next((item for item in (status.get("conditions") or []) if item.get("type") == "Ready"), {})
    traffic = status.get("traffic") or []
    return {
        "name": str(meta.get("name") or EXPECTED_SERVICE_NAME),
        "url": str(status.get("url") or ""),
        "ready": str(ready_cond.get("status") or "False") == "True",
        "latest_revision": str(status.get("latestReadyRevisionName") or ""),
        "min_instances": int(str(tpl_ann.get("autoscaling.knative.dev/minScale") or "0")),
        "max_instances": int(str(tpl_ann.get("autoscaling.knative.dev/maxScale") or "0")),
        "cpu_throttling": str(tpl_ann.get("run.googleapis.com/cpu-throttling") or "true").lower() == "true",
        "traffic_tags": [str(item.get("tag")) for item in traffic if item.get("tag")],
    }


def _run_http_probes(base_url: str) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    if not base_url:
        return results
    cleaned = base_url.rstrip("/")
    for path in LIVE_PROBE_PATHS:
        target_url = f"{cleaned}{path}"
        request = urllib.request.Request(target_url, method="GET")
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                results.append({
                    "url": target_url,
                    "status_code": response.status,
                    "revision": response.headers.get("X-Basisbook-Revision", ""),
                    "has_nosniff": response.headers.get("X-Content-Type-Options", "").lower() == "nosniff",
                })
        except urllib.error.HTTPError as http_error:
            results.append({"url": target_url, "status_code": http_error.code, "revision": "", "has_nosniff": False})
        except OSError:
            results.append({"url": target_url, "status_code": 0, "revision": "", "has_nosniff": False})
    return results


def render_markdown_report(report: dict[str, Any]) -> str:
    """Render live deployment and orphan audit report in Markdown."""
    svc = report.get("service") or {}
    lines = [
        f"### basisbook 라이브 배포 · 고아 과금 자원 감사 (`{report['overall_status']}`)",
        "",
        f"- **서비스**: `{svc.get('name', '-')}` · **URL**: {svc.get('url', '-')}",
        f"- **상태**: Ready=`{svc.get('ready')}`, revision=`{svc.get('latest_revision', '-')}`, min/max=`{svc.get('min_instances')}/{svc.get('max_instances')}`, cpu_throttling=`{svc.get('cpu_throttling')}`",
        f"- **고아 과금 자원**: `{json.dumps(report.get('orphan_counts', {}), ensure_ascii=False)}`",
    ]
    for probe in report.get("probes") or []:
        lines.append(f"- 프로브 `{probe['url']}`: HTTP `{probe['status_code']}` (rev=`{probe['revision']}`, nosniff=`{probe['has_nosniff']}`)")
    for failure in report.get("failures") or []:
        lines.append(f"- 실패: {failure}")
    return "\n".join(lines) + "\n"


def _count_gcloud_resources(args: Sequence[str]) -> int | None:
    items = _gcloud_json(args)
    if items is None or not isinstance(items, list):
        return None
    return len(items)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for live GCP deployment and orphan resource checks."""
    parser = argparse.ArgumentParser(description="Check basisbook live Cloud Run status and orphan billing resources.")
    parser.add_argument("--project", default=DEFAULT_PROJECT_ID)
    parser.add_argument("--region", default=DEFAULT_REGION)
    parser.add_argument("--capacity-tier", default="tier0")
    parser.add_argument("--public-url", default="")
    parser.add_argument("--skip-http", action="store_true")
    parser.add_argument("--json", action="store_true")
    parsed = parser.parse_args(argv)

    raw_service = _gcloud_json(["run", "services", "describe", EXPECTED_SERVICE_NAME, f"--project={parsed.project}", f"--region={parsed.region}"])
    service_summary = _extract_service_summary(raw_service)
    orphan_counts: dict[str, int | None] = {
        "gke_clusters": _count_gcloud_resources(["container", "clusters", "list", f"--project={parsed.project}"]),
        "static_addresses": _count_gcloud_resources(["compute", "addresses", "list", f"--project={parsed.project}"]),
        "forwarding_rules": _count_gcloud_resources(["compute", "forwarding-rules", "list", f"--project={parsed.project}"]),
        "vpc_connectors": _count_gcloud_resources(["compute", "networks", "vpc-access", "connectors", "list", f"--project={parsed.project}", f"--region={parsed.region}"]),
        "cloudsql_instances": _count_gcloud_resources(["sql", "instances", "list", f"--project={parsed.project}"]),
    }
    base_url = parsed.public_url or (service_summary.get("url", "") if service_summary else "")
    probes = [] if parsed.skip_http else _run_http_probes(base_url)
    report = evaluate_live_snapshot(service_summary, orphan_counts, probes, capacity_tier=parsed.capacity_tier)

    print(json.dumps(report, ensure_ascii=False, indent=2) if parsed.json else render_markdown_report(report))
    return 0 if report["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
