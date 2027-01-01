#!/usr/bin/env python3
# ---
# title: scripts.report_workflow_incident
# description: '드리프트·워치독 실패 또는 자동 롤백 시 중복 방지 GitHub 인시던트 이슈 생성·복구 기록 및 선택적 HTTPS 웹훅 전송 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-02'
# ---
# [왜] drift-check.yml이나 canary-watchdog.yml이 실패하거나 자동 롤백을 실행할 때 별도 유료 SaaS 없이
#   중복 방지 HTML 마커 기반 GitHub 인시던트 이슈와 선택적 Slack/Discord 웹훅으로 즉시 인지·추적한다.
# [동작] 입력: --repo, --dedup-key, --status(failed|recovered), --severity(SEV-1~3), --title, --run-url ->
#   처리: 열린 incident 이슈 마커 탐색 -> 실패 시 신규 생성 또는 코멘트, 복구 시 [AUTO-RECOVERED] 기록 ->
#   출력: action·issue_number·webhook_sent JSON.
# [확인] python3 -B -m unittest scripts/test_ops_and_rollback.py -v.
# [한계] 복구 시 이슈를 자동 닫기하지 않으며 운영자가 docs/runbooks/incident-response.md 종료 판정 후 닫는다.

"""Deduplicated GitHub Incident Issue reporter and optional HTTPS webhook notifier (stdlib only)."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Sequence
from typing import Any

GITHUB_API_BASE = "https://api.github.com"
MAX_SUMMARY_CHARS = 2500
VALID_SEVERITIES = frozenset({"SEV-1", "SEV-2", "SEV-3"})


SEVERITY_RANK: dict[str, int] = {"SEV-3": 1, "SEV-2": 2, "SEV-1": 3}


def should_escalate_severity_label(existing_labels: Sequence[str], new_severity: str) -> bool:
    """Return True when new_severity is strictly higher than any existing SEV-* label."""
    target_rank = SEVERITY_RANK.get(new_severity, 0)
    current_max = max((SEVERITY_RANK.get(str(label), 0) for label in existing_labels), default=0)
    return target_rank > current_max


def marker_for(dedup_key: str) -> str:
    """Build deterministic hidden HTML marker used to deduplicate open incident issues."""
    cleaned = dedup_key.strip()
    if not cleaned or any(ch in cleaned for ch in ("\n", "\r", "<", ">")):
        raise ValueError(f"Invalid dedup_key: {dedup_key!r}")
    return f"<!-- incident-key:{cleaned} -->"


def validate_webhook_url(raw_url: str) -> str:
    """Ensure optional webhook URL uses strict HTTPS with a non-empty host."""
    url = raw_url.strip()
    if not url:
        return ""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("Webhook URL must use https:// with a valid host")
    return url


def build_issue_body(
    *,
    repo: str,
    dedup_key: str,
    severity: str,
    run_url: str,
    runbook_section: str,
    summary_text: str,
    timestamp_utc: str,
) -> str:
    """Build standardized incident issue body linking directly to incident-response.md."""
    runbook_url = f"https://github.com/{repo}/blob/main/docs/runbooks/incident-response.md"
    clipped = summary_text.strip()[:MAX_SUMMARY_CHARS] or "(요약 없음)"
    return "\n".join([
        marker_for(dedup_key),
        f"## 자동 인시던트 보고 (`{severity}`)",
        "",
        f"- **탐지 시각 (UTC)**: `{timestamp_utc}`",
        f"- **중복 방지 키**: `{dedup_key}`",
        f"- **워크플로 실행**: {run_url}",
        f"- **대응 런북 ({runbook_section})**: [incident-response.md]({runbook_url})",
        "",
        "```text",
        clipped,
        "```",
        "",
    ])


def _github_request(method: str, url: str, token: str, payload: dict[str, Any] | None = None) -> Any:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "basisbook-incident-reporter",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as response:
        raw = response.read().decode("utf-8")
        return json.loads(raw) if raw.strip() else {}


def _send_webhook(webhook_url: str, message: str) -> bool:
    if not webhook_url:
        return False
    webhook_host = (urllib.parse.urlparse(webhook_url).hostname or "").lower()
    is_discord_host = webhook_host in {"discord.com", "discordapp.com"} or webhook_host.endswith(".discord.com")
    payload = {"content": message[:1900]} if is_discord_host else {"text": message[:2500]}
    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode(),
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": "basisbook-incident-reporter"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15):
            return True
    except (urllib.error.URLError, OSError):
        return False


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for automated workflow incident tracking."""
    parser = argparse.ArgumentParser(description="Report or mark recovered workflow incidents on GitHub Issues.")
    parser.add_argument("--repo", required=True)
    parser.add_argument("--dedup-key", required=True)
    parser.add_argument("--status", choices=("failed", "recovered"), required=True)
    parser.add_argument("--severity", choices=sorted(VALID_SEVERITIES), required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--run-url", required=True)
    parser.add_argument("--runbook-section", default="시나리오 1")
    parser.add_argument("--summary-text", default="")
    parser.add_argument("--summary-file", default="")
    parser.add_argument("--webhook-url", default="")
    parser.add_argument("--dry-run", action="store_true")
    parsed = parser.parse_args(argv)

    summary_text = parsed.summary_text
    if parsed.summary_file:
        from pathlib import Path

        summary_file_path = Path(parsed.summary_file)
        if summary_file_path.is_file():
            summary_text = summary_file_path.read_text(encoding="utf-8")

    timestamp_utc = dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    webhook_url = validate_webhook_url(parsed.webhook_url or os.environ.get("ALERT_WEBHOOK_URL", ""))
    body = build_issue_body(
        repo=parsed.repo,
        dedup_key=parsed.dedup_key,
        severity=parsed.severity,
        run_url=parsed.run_url,
        runbook_section=parsed.runbook_section,
        summary_text=summary_text,
        timestamp_utc=timestamp_utc,
    )
    if parsed.dry_run:
        print(json.dumps({"action": "dry_run", "marker": marker_for(parsed.dedup_key), "body_bytes": len(body)}))
        return 0

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        print("[INCIDENT ERROR] GITHUB_TOKEN is required outside --dry-run", file=sys.stderr)
        return 1

    marker = marker_for(parsed.dedup_key)
    open_issues = _github_request("GET", f"{GITHUB_API_BASE}/repos/{parsed.repo}/issues?state=open&labels=incident&per_page=100", token)
    existing = next((issue for issue in open_issues if isinstance(issue, dict) and marker in str(issue.get("body") or "")), None)

    action = "noop"
    issue_number: int | None = None
    if parsed.status == "failed":
        if existing is None:
            created = _github_request(
                "POST",
                f"{GITHUB_API_BASE}/repos/{parsed.repo}/issues",
                token,
                {"title": parsed.title, "body": body, "labels": ["incident", parsed.severity]},
            )
            action, issue_number = "created", created.get("number")
        else:
            issue_number = existing.get("number")
            _github_request(
                "POST",
                f"{GITHUB_API_BASE}/repos/{parsed.repo}/issues/{issue_number}/comments",
                token,
                {"body": f"재감지 (`{timestamp_utc}`, `{parsed.severity}`): {parsed.run_url}\n\n```text\n{parsed.summary_text[:1000]}\n```"},
            )
            action = "commented"
    elif existing is not None:
        issue_number = existing.get("number")
        _github_request(
            "POST",
            f"{GITHUB_API_BASE}/repos/{parsed.repo}/issues/{issue_number}/comments",
            token,
            {"body": f"[AUTO-RECOVERED] `{timestamp_utc}` 정상 복구 확인: {parsed.run_url}\n{parsed.summary_text[:1000]}"},
        )
        action = "recovered"

    webhook_sent = _send_webhook(webhook_url, f"[{parsed.severity}/{action}] {parsed.title}\n{parsed.run_url}") if action != "noop" else False
    print(json.dumps({"action": action, "issue_number": issue_number, "webhook_sent": webhook_sent}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
