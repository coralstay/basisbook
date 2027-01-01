#!/usr/bin/env python3
# ---
# title: scripts.run_synthetic_traffic
# description: 'SSRF 허용 목록(127.0.0.1 로컬 또는 basisbook-api Cloud Run) 기반 합성 하트비트·카나리 워밍·읽기 전용 프로브 실행 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 로컬 서버 또는 향후 Cloud Run 배포 대상의 헬스·역량·보안 헤더 응답을 SSRF 차단 허용 목록 안에서
#   반복 검증하고 JSON/Markdown 요약 보고서를 남기기 위해 제공한다.
# [동작] 입력: --mode heartbeat|canary-fill|dry-run, --target-url ->
#   처리: 허용 URL 정규식 검사 -> /health · /ready · /api/v1/capabilities GET 요청 및 응답 코드·nosniff 헤더 검증 ->
#   출력: PASS/FAIL JSON 및 Markdown 리포트.
# [확인] python3 -B scripts/run_synthetic_traffic.py --mode heartbeat --target-url http://127.0.0.1:8000 --dry-run 및 scripts/test_pipeline_and_reports.py.
# [한계] 허용 목록 외 임의 외부 도메인이나 사설 메타데이터 주소(169.254.169.254 등)는 즉시 차단한다.

"""SSRF-guarded synthetic heartbeat and canary-warming traffic CLI for basisbook."""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ALLOWED_TARGET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"^http://127\.0\.0\.1:\d{2,5}$"),
    re.compile(r"^http://localhost:\d{2,5}$"),
    re.compile(r"^https://([a-z0-9-]+---)?basisbook-api-[a-z0-9-]+\.(a\.run\.app|asia-northeast3\.run\.app)$"),
)
PROBE_PATHS: tuple[str, ...] = ("/health", "/ready", "/api/v1/capabilities")


def validate_target_url(raw_url: str) -> str:
    """Reject any target URL outside strict loopback or basisbook-api Cloud Run patterns (SSRF guard)."""
    cleaned_url = raw_url.strip().rstrip("/")
    if not any(pattern.match(cleaned_url) for pattern in ALLOWED_TARGET_PATTERNS):
        raise ValueError(f"Disallowed target_url (SSRF guard): {raw_url!r}")
    return cleaned_url


def _probe_single_path(base_url: str, path: str, *, timeout_seconds: float = 10.0) -> dict[str, Any]:
    target_url = f"{base_url}{path}"
    request = urllib.request.Request(target_url, method="GET", headers={"User-Agent": "basisbook-synthetic-traffic/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            has_nosniff = response.headers.get("X-Content-Type-Options", "").lower() == "nosniff"
            return {"url": target_url, "status_code": int(response.status), "has_nosniff": has_nosniff, "ok": response.status == 200 and has_nosniff}
    except urllib.error.HTTPError as http_error:
        return {"url": target_url, "status_code": int(http_error.code), "has_nosniff": False, "ok": False}
    except OSError as os_error:
        return {"url": target_url, "status_code": 0, "has_nosniff": False, "ok": False, "error": str(os_error)}


def run_synthetic_scenario(
    *,
    mode: str,
    target_url: str,
    read_requests: int = 1,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Execute SSRF-validated read-only synthetic traffic probes and return structured results."""
    validated_url = validate_target_url(target_url)
    iterations = 1 if mode == "heartbeat" else max(1, min(read_requests, 50))
    if dry_run:
        return {
            "schema_version": 1,
            "mode": mode,
            "target_url": validated_url,
            "dry_run": True,
            "planned_probes": len(PROBE_PATHS) * iterations,
            "overall_status": "PASS",
            "probes": [],
        }

    probe_results: list[dict[str, Any]] = []
    for _ in range(iterations):
        for path in PROBE_PATHS:
            probe_results.append(_probe_single_path(validated_url, path))
    passed_count = sum(1 for item in probe_results if item["ok"])
    return {
        "schema_version": 1,
        "mode": mode,
        "target_url": validated_url,
        "dry_run": False,
        "overall_status": "PASS" if passed_count == len(probe_results) else "FAIL",
        "passed_probes": passed_count,
        "total_probes": len(probe_results),
        "probes": probe_results,
    }


def render_summary_markdown(result: dict[str, Any]) -> str:
    """Render concise Markdown summary of synthetic traffic probes."""
    lines = [
        f"## basisbook 합성 트래픽 프로브 결과 (`{result['mode']}` · `{result['overall_status']}`)",
        "",
        f"- **대상 주소**: `{result['target_url']}`",
        f"- **드라이런 여부**: `{result['dry_run']}`",
    ]
    if not result["dry_run"]:
        lines.append(f"- **통과 프로브**: `{result['passed_probes']}/{result['total_probes']}`")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for SSRF-guarded synthetic traffic probes."""
    parser = argparse.ArgumentParser(description="Run SSRF-guarded basisbook synthetic traffic probes.")
    parser.add_argument("--mode", choices=("heartbeat", "canary-fill"), default="heartbeat")
    parser.add_argument("--target-url", default="http://127.0.0.1:8000")
    parser.add_argument("--read-requests", type=int, default=1)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--json-out", type=Path, default=None)
    parser.add_argument("--markdown-out", type=Path, default=None)
    parsed_args = parser.parse_args(argv)

    try:
        result = run_synthetic_scenario(
            mode=parsed_args.mode,
            target_url=parsed_args.target_url,
            read_requests=parsed_args.read_requests,
            dry_run=parsed_args.dry_run,
        )
    except ValueError as error:
        print(f"[SYNTHETIC TRAFFIC BLOCKED] {error}", file=sys.stderr)
        return 1

    markdown_text = render_summary_markdown(result)
    if parsed_args.json_out is not None:
        parsed_args.json_out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if parsed_args.markdown_out is not None:
        parsed_args.markdown_out.write_text(markdown_text, encoding="utf-8")
    print(f"[SYNTHETIC TRAFFIC {result['overall_status']}] mode={result['mode']} target={result['target_url']}")
    return 0 if result["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
