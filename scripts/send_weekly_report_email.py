#!/usr/bin/env python3
# ---
# title: scripts.send_weekly_report_email
# description: '통합 주간 운영 리포트 단일 파일을 Python 표준 smtplib(TLS/STARTTLS)로 이메일 발송하고 미설정 시 우아하게 건너뛰는 전송 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 외부 유료 메일 서비스 의존 없이 Python 표준 라이브러리와 TLS SMTP만으로
#   단일 통합 주간 리포트 첨부 메일을 안전하게 발송하고, 비밀값 미설정 시 비정상 실패 없이 건너뛴다.
# [동작] 입력: Markdown/HTML 리포트 경로 및 SMTP 환경 변수 ->
#   처리: UTF-8 multipart/alternative + 단일 .md 첨부 MIME 조립 후 465(SMTP_SSL)/587(STARTTLS) 또는 로컬 mock SMTP 전송 ->
#   출력: 발송·건너뜀·드라이런 JSON 또는 요약 로그.
# [확인] python3 -B scripts/send_weekly_report_email.py --markdown <파일> --mock-smtp 및 scripts/test_pipeline_and_reports.py.
# [한계] 실제 메일함 수신 검증은 GitHub Actions Secrets에 SMTP 계정을 등록한 뒤 workflow_dispatch로 확인한다.

"""Send consolidated weekly digest email via Python stdlib smtplib over TLS."""

from __future__ import annotations

import argparse
import datetime as dt
import email.policy
import json
import os
import smtplib
import socketserver
import ssl
import sys
import threading
from dataclasses import dataclass
from email.message import EmailMessage
from pathlib import Path
from typing import Any

DEFAULT_SUBJECT = "basisbook 주간 운영 리포트 및 이슈"
REQUIRED_SMTP_ENV_VARS: tuple[str, ...] = (
    "SMTP_HOST",
    "SMTP_USERNAME",
    "SMTP_PASSWORD",
    "SMTP_FROM",
    "REPORT_MAIL_TO",
)


@dataclass(frozen=True)
class SmtpConfig:
    """Validated SMTP delivery parameters loaded from environment variables."""

    host: str
    port: int
    username: str
    password: str
    mail_from: str
    recipients: tuple[str, ...]
    use_ssl: bool


def parse_recipients(raw_recipients: str) -> tuple[str, ...]:
    """Parse comma- or semicolon-separated recipient email addresses."""
    normalized = raw_recipients.replace(";", ",")
    return tuple(address.strip() for address in normalized.split(",") if address.strip())


def load_smtp_config_from_env(
    env: dict[str, str] | None = None,
    *,
    recipient_override: str | None = None,
) -> tuple[SmtpConfig | None, list[str]]:
    """Load SMTP settings from environment and report any missing variables."""
    source_env = env if env is not None else dict(os.environ)
    effective_recipients = (recipient_override or source_env.get("REPORT_MAIL_TO") or "").strip()
    missing_vars: list[str] = []
    for var_name in REQUIRED_SMTP_ENV_VARS:
        value = effective_recipients if var_name == "REPORT_MAIL_TO" else (source_env.get(var_name) or "").strip()
        if not value:
            missing_vars.append(var_name)
    if missing_vars:
        return None, missing_vars

    port = int((source_env.get("SMTP_PORT") or "587").strip())
    recipients = parse_recipients(effective_recipients)
    if not recipients:
        return None, ["REPORT_MAIL_TO"]

    return (
        SmtpConfig(
            host=source_env["SMTP_HOST"].strip(),
            port=port,
            username=source_env["SMTP_USERNAME"].strip(),
            password=source_env["SMTP_PASSWORD"],
            mail_from=source_env["SMTP_FROM"].strip(),
            recipients=recipients,
            use_ssl=(port == 465),
        ),
        [],
    )


def build_digest_email_message(
    *,
    subject: str,
    mail_from: str,
    recipients: tuple[str, ...],
    markdown_text: str,
    html_text: str | None,
    attachment_filename: str,
) -> EmailMessage:
    """Build a UTF-8 MIME email with text/plain + optional text/html and one Markdown attachment."""
    message = EmailMessage(policy=email.policy.SMTPUTF8)
    message["Subject"] = subject
    message["From"] = mail_from
    message["To"] = ", ".join(recipients)
    message.set_content(markdown_text, subtype="plain", charset="utf-8")
    if html_text:
        message.add_alternative(html_text, subtype="html", charset="utf-8")
    message.add_attachment(
        markdown_text.encode("utf-8"),
        maintype="text",
        subtype="markdown",
        filename=attachment_filename,
        params={"charset": "utf-8"},
    )
    return message


def send_via_smtp(
    message: EmailMessage,
    config: SmtpConfig,
    *,
    allow_insecure_local: bool = False,
    timeout_seconds: float = 20.0,
) -> None:
    """Deliver EmailMessage via SMTP_SSL (465) or STARTTLS (587) with strict TLS verification."""
    if allow_insecure_local:
        if config.host not in ("127.0.0.1", "localhost"):
            raise ValueError("allow_insecure_local is strictly restricted to 127.0.0.1/localhost")
        with smtplib.SMTP(config.host, config.port, timeout=timeout_seconds) as client:
            client.ehlo()
            client.send_message(message, from_addr=config.mail_from, to_addrs=list(config.recipients))
        return

    tls_context = ssl.create_default_context()
    if config.use_ssl:
        with smtplib.SMTP_SSL(config.host, config.port, timeout=timeout_seconds, context=tls_context) as client:
            client.login(config.username, config.password)
            client.send_message(message, from_addr=config.mail_from, to_addrs=list(config.recipients))
        return

    with smtplib.SMTP(config.host, config.port, timeout=timeout_seconds) as client:
        client.ehlo()
        client.starttls(context=tls_context)
        client.ehlo()
        client.login(config.username, config.password)
        client.send_message(message, from_addr=config.mail_from, to_addrs=list(config.recipients))


class _CapturedMailStore:
    def __init__(self) -> None:
        self.mail_from: str = ""
        self.rcpt_to: list[str] = []
        self.raw_data: bytes = b""


def _handle_smtp_command(
    raw_line: bytes,
    store: _CapturedMailStore,
    writer: Any,
) -> tuple[bool, bool]:
    upper_text = raw_line.decode("utf-8", errors="replace").strip().upper()
    if upper_text.startswith(("EHLO", "HELO")):
        writer.write(b"250-basisbook-mock-smtp\r\n250 SMTPUTF8\r\n")
    elif upper_text.startswith("MAIL FROM:"):
        store.mail_from = raw_line.decode("utf-8", errors="replace").split(":", 1)[1].strip()
        writer.write(b"250 2.1.0 OK\r\n")
    elif upper_text.startswith("RCPT TO:"):
        store.rcpt_to.append(raw_line.decode("utf-8", errors="replace").split(":", 1)[1].strip())
        writer.write(b"250 2.1.5 OK\r\n")
    elif upper_text == "DATA":
        writer.write(b"354 End data with <CR><LF>.<CR><LF>\r\n")
        writer.flush()
        return True, False
    elif upper_text == "QUIT":
        writer.write(b"221 Bye\r\n")
        writer.flush()
        return False, True
    else:
        writer.write(b"250 OK\r\n")
    writer.flush()
    return False, False


def run_mock_smtp_delivery_test(message: EmailMessage, recipients: tuple[str, ...]) -> dict[str, Any]:
    """Run an ephemeral loopback 127.0.0.1 SMTP server and verify MIME transmission end-to-end."""
    store = _CapturedMailStore()

    class MockSmtpHandler(socketserver.StreamRequestHandler):
        def handle(self) -> None:
            self.wfile.write(b"220 basisbook-mock-smtp ESMTP\r\n")
            self.wfile.flush()
            in_data_mode = False
            data_chunks: list[bytes] = []
            while True:
                line = self.rfile.readline()
                if not line:
                    break
                if in_data_mode:
                    if line in (b".\r\n", b".\n"):
                        store.raw_data = b"".join(data_chunks)
                        in_data_mode = False
                        self.wfile.write(b"250 2.0.0 OK queued\r\n")
                        self.wfile.flush()
                    else:
                        data_chunks.append(line[1:] if line.startswith(b"..") else line)
                    continue
                enter_data, should_quit = _handle_smtp_command(line, store, self.wfile)
                in_data_mode = enter_data
                if should_quit:
                    break

    class ReusableTcpServer(socketserver.TCPServer):
        allow_reuse_address = True

    server = ReusableTcpServer(("127.0.0.1", 0), MockSmtpHandler)
    port = int(server.server_address[1])
    worker = threading.Thread(target=server.handle_request, daemon=True)
    worker.start()
    try:
        local_config = SmtpConfig(
            host="127.0.0.1",
            port=port,
            username="mock",
            password="mock",
            mail_from=str(message["From"]),
            recipients=recipients,
            use_ssl=False,
        )
        send_via_smtp(message, local_config, allow_insecure_local=True, timeout_seconds=5.0)
    finally:
        worker.join(timeout=5.0)
        server.server_close()

    parsed = email.message_from_bytes(store.raw_data, policy=email.policy.SMTPUTF8)
    attachments = [part.get_filename() for part in parsed.walk() if part.get_content_disposition() == "attachment"]
    return {
        "verdict": "PASS" if store.raw_data and len(attachments) == 1 else "FAIL",
        "mock_smtp_port": port,
        "mail_from": store.mail_from,
        "rcpt_to": store.rcpt_to,
        "subject": str(parsed["Subject"]),
        "attachments": attachments,
        "raw_bytes": len(store.raw_data),
    }


def _emit_result(payload: dict[str, Any], *, as_json: bool, stream: Any = sys.stdout) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2), file=stream)
    else:
        print(f"[WEEKLY EMAIL {payload.get('verdict', 'UNKNOWN')}] {payload}", file=stream)


def _parse_cli_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Send consolidated weekly basisbook digest email via TLS SMTP.")
    parser.add_argument("--markdown", type=Path, required=True)
    parser.add_argument("--html", type=Path, default=None)
    parser.add_argument("--subject", type=str, default=DEFAULT_SUBJECT)
    parser.add_argument("--attachment-name", type=str, default=None)
    parser.add_argument("--recipient-override", type=str, default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--mock-smtp", action="store_true")
    parser.add_argument("--skip-if-unconfigured", action="store_true")
    parser.add_argument("--json", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for dry-run, mock-smtp, or TLS SMTP weekly digest delivery."""
    args = _parse_cli_args(argv)
    if not args.markdown.is_file():
        print(f"ERROR: Markdown report file not found: {args.markdown}", file=sys.stderr)
        return 1

    markdown_text = args.markdown.read_text(encoding="utf-8")
    html_text = args.html.read_text(encoding="utf-8") if args.html and args.html.is_file() else None
    kst_today = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date().isoformat()
    attachment_name = args.attachment_name or f"basisbook-weekly-report-{kst_today}.md"

    if args.mock_smtp:
        recipients = parse_recipients(args.recipient_override or "ops-test@basisbook.local")
        message = build_digest_email_message(
            subject=args.subject,
            mail_from="noreply@basisbook.local",
            recipients=recipients,
            markdown_text=markdown_text,
            html_text=html_text,
            attachment_filename=attachment_name,
        )
        result = run_mock_smtp_delivery_test(message, recipients)
        _emit_result(result, as_json=args.json)
        return 0 if result["verdict"] == "PASS" else 1

    if args.dry_run:
        recipients = parse_recipients(args.recipient_override or os.environ.get("REPORT_MAIL_TO") or "dry-run@basisbook.local")
        message = build_digest_email_message(
            subject=args.subject,
            mail_from=os.environ.get("SMTP_FROM") or "dry-run@basisbook.local",
            recipients=recipients,
            markdown_text=markdown_text,
            html_text=html_text,
            attachment_filename=attachment_name,
        )
        payload = {
            "verdict": "DRY_RUN",
            "subject": args.subject,
            "attachment": attachment_name,
            "recipients_count": len(recipients),
            "mime_bytes": len(message.as_bytes()),
        }
        _emit_result(payload, as_json=args.json)
        return 0

    config, missing_vars = load_smtp_config_from_env(recipient_override=args.recipient_override)
    if config is None:
        payload = {
            "verdict": "SKIPPED_MISSING_SECRETS" if args.skip_if_unconfigured else "FAIL_MISSING_SECRETS",
            "missing_env_vars": missing_vars,
        }
        _emit_result(payload, as_json=args.json, stream=sys.stdout if args.skip_if_unconfigured else sys.stderr)
        return 0 if args.skip_if_unconfigured else 1

    message = build_digest_email_message(
        subject=args.subject,
        mail_from=config.mail_from,
        recipients=config.recipients,
        markdown_text=markdown_text,
        html_text=html_text,
        attachment_filename=attachment_name,
    )
    send_via_smtp(message, config)
    _emit_result(
        {
            "verdict": "SENT",
            "subject": args.subject,
            "smtp_host": config.host,
            "smtp_port": config.port,
            "recipients_count": len(config.recipients),
            "attachment": attachment_name,
        },
        as_json=args.json,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
