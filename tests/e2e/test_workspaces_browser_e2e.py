#!/usr/bin/env python3
# ---
# title: tests.e2e.test_workspaces_browser_e2e
# description: '실제 Headless Chrome(CDP)으로 5대 역할별 워크스페이스(/hub·/shop·/ops·/partner·/audit) DOM 렌더링·상호작용·시나리오 비교·무오류 콘솔을 검증하는 종단간(E2E) 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-02'
# ---
# [왜] 정적 구문 검사(node --check)와 서버 ASGI 통합 테스트만으로는 실제 Chromium 브라우저 환경에서의
#   Content-Security-Policy 위반, DOM 이벤트 바인딩 누락, 한글 시나리오 헤더 인코딩, 워크스페이스·GitHub Pages 쇼케이스 상호작용 오류를 잡을 수 없다.
# [동작] 입력: 임시 SQLite 데이터베이스로 기동한 로컬 uvicorn 서버·docs/ 정적 HTTP 서버와 실제 Headless Chrome ->
#   처리: 순수 표준 라이브러리 RFC 6455 WebSocket 기반 Chrome DevTools Protocol 클라이언트로
#   /hub, /shop, /ops, /partner, /audit 5개 화면 및 GitHub Pages 쇼케이스(docs/index.html)를 열고 상호작용을 수행 ->
#   출력: JS 콘솔 오류 0건, 미포착 예외 0건, HTTP 4xx/5xx 0건, 렌더링된 실측 결과 DOM 텍스트 단언.
# [확인] make test-e2e-browser 및 .github/workflows/ci.yml 브라우저 종단간 검증 단계.
# [한계] 로컬 또는 CI 러너에 Google Chrome/Chromium 바이너리와 FastAPI/uvicorn 런타임이 있어야 실행된다.

"""Real Headless Chrome (Chrome DevTools Protocol) End-to-End tests across all 5 basisbook workspaces."""

from __future__ import annotations

import base64
import contextlib
import functools
import hashlib
import http.server
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
CHROME_CANDIDATE_PATHS: tuple[str, ...] = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
)


def find_chrome_binary() -> str | None:
    """Locate an installed Google Chrome or Chromium executable."""
    override = os.environ.get("BASISBOOK_CHROME_BIN", "").strip()
    if override and Path(override).is_file():
        return override
    for candidate in CHROME_CANDIDATE_PATHS:
        if candidate.startswith("/") and Path(candidate).is_file():
            return candidate
        resolved = shutil.which(candidate)
        if resolved:
            return resolved
    return None


def allocate_free_loopback_port() -> int:
    """Bind an ephemeral socket on 127.0.0.1 and return an available port number."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe_socket:
        probe_socket.bind(("127.0.0.1", 0))
        return int(probe_socket.getsockname()[1])


def wait_for_http_json(url: str, timeout_seconds: float = 15.0) -> Any:
    """Poll a local loopback HTTP endpoint until it returns valid JSON or times out."""
    deadline = time.monotonic() + timeout_seconds
    last_error = ""
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.5) as response:
                if response.status == 200:
                    return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, OSError, json.JSONDecodeError) as exc:
            last_error = str(exc)
            time.sleep(0.15)
    raise TimeoutError(f"Timed out waiting for {url}: {last_error}")


class MinimalCdpClient:
    """Zero-dependency RFC 6455 WebSocket client speaking Chrome DevTools Protocol over 127.0.0.1."""

    def __init__(self, websocket_url: str, timeout_seconds: float = 15.0) -> None:
        parsed = urllib.parse.urlsplit(websocket_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        resource_path = parsed.path + (f"?{parsed.query}" if parsed.query else "")

        self._sock = socket.create_connection((host, port), timeout=timeout_seconds)
        self._sock.settimeout(timeout_seconds)
        self._buffer = bytearray()
        self._next_id = 1
        self.events: list[dict[str, Any]] = []
        self._handshake(host, port, resource_path)

    def _handshake(self, host: str, port: int, resource_path: str) -> None:
        nonce_key = base64.b64encode(os.urandom(16)).decode("ascii")
        expected_accept = base64.b64encode(
            hashlib.sha1((nonce_key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")).digest()
        ).decode("ascii")
        request_text = (
            f"GET {resource_path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {nonce_key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self._sock.sendall(request_text.encode("ascii"))
        while b"\r\n\r\n" not in self._buffer:
            chunk = self._sock.recv(4096)
            if not chunk:
                raise ConnectionError("CDP WebSocket closed during handshake")
            self._buffer.extend(chunk)
        header_end = self._buffer.index(b"\r\n\r\n") + 4
        header_text = self._buffer[:header_end].decode("latin-1")
        del self._buffer[:header_end]
        if "101" not in header_text.splitlines()[0] or expected_accept not in header_text:
            raise ConnectionError(f"Invalid CDP WebSocket handshake: {header_text}")

    def _read_exact(self, length: int) -> bytes:
        while len(self._buffer) < length:
            chunk = self._sock.recv(max(4096, length - len(self._buffer)))
            if not chunk:
                raise ConnectionError("CDP WebSocket closed unexpectedly")
            self._buffer.extend(chunk)
        result = bytes(self._buffer[:length])
        del self._buffer[:length]
        return result

    def _send_text_frame(self, text: str) -> None:
        payload = text.encode("utf-8")
        mask_key = os.urandom(4)
        header = bytearray([0x81])
        payload_len = len(payload)
        if payload_len < 126:
            header.append(0x80 | payload_len)
        elif payload_len < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", payload_len))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", payload_len))
        masked_payload = bytes(byte ^ mask_key[idx % 4] for idx, byte in enumerate(payload))
        self._sock.sendall(bytes(header) + mask_key + masked_payload)

    def _recv_message(self) -> dict[str, Any]:
        while True:
            first_two = self._read_exact(2)
            opcode = first_two[0] & 0x0F
            is_masked = bool(first_two[1] & 0x80)
            payload_len = first_two[1] & 0x7F
            if payload_len == 126:
                payload_len = struct.unpack("!H", self._read_exact(2))[0]
            elif payload_len == 127:
                payload_len = struct.unpack("!Q", self._read_exact(8))[0]
            mask_key = self._read_exact(4) if is_masked else b""
            payload = self._read_exact(payload_len)
            if is_masked:
                payload = bytes(byte ^ mask_key[idx % 4] for idx, byte in enumerate(payload))
            if opcode == 0x8:
                raise ConnectionError("CDP WebSocket closed by Chrome")
            if opcode == 0x9:
                continue
            if opcode == 0x1:
                return json.loads(payload.decode("utf-8"))

    def send(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        call_id = self._next_id
        self._next_id += 1
        self._send_text_frame(json.dumps({"id": call_id, "method": method, "params": params or {}}))
        while True:
            message = self._recv_message()
            if "id" not in message:
                self.events.append(message)
                continue
            if message["id"] == call_id:
                if "error" in message:
                    raise RuntimeError(f"CDP error for {method}: {message['error']}")
                return dict(message.get("result", {}))

    def evaluate(self, expression: str, *, await_promise: bool = False) -> Any:
        result = self.send(
            "Runtime.evaluate",
            {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": await_promise,
            },
        )
        if "exceptionDetails" in result:
            raise RuntimeError(f"JS exception evaluating expression: {result['exceptionDetails']}")
        return result.get("result", {}).get("value")

    def wait_until(self, js_predicate: str, *, timeout_seconds: float = 10.0) -> Any:
        deadline = time.monotonic() + timeout_seconds
        while time.monotonic() < deadline:
            value = self.evaluate(js_predicate)
            if value:
                return value
            time.sleep(0.15)
        raise TimeoutError(f"Timed out waiting for JS condition: {js_predicate}")

    def close(self) -> None:
        with contextlib.suppress(OSError):
            self._sock.close()


class TestWorkspacesBrowserE2E(unittest.TestCase):
    """Drive real Headless Chrome across /hub, /shop, /ops, /partner, and /audit workspaces."""

    server_process: subprocess.Popen[bytes] | None = None
    chrome_process: subprocess.Popen[bytes] | None = None
    temp_dir: tempfile.TemporaryDirectory[str] | None = None
    base_url: str = ""
    cdp_port: int = 0

    @classmethod
    def setUpClass(cls) -> None:
        chrome_binary = find_chrome_binary()
        if chrome_binary is None:
            raise unittest.SkipTest("Google Chrome / Chromium binary not found on host")
        try:
            import fastapi  # noqa: F401
            import uvicorn  # noqa: F401
        except ModuleNotFoundError as exc:
            raise unittest.SkipTest(f"FastAPI/uvicorn runtime unavailable: {exc}") from exc

        cls.temp_dir = tempfile.TemporaryDirectory(prefix="basisbook-e2e-")
        temp_root = Path(cls.temp_dir.name)
        db_path = temp_root / "e2e_basisbook.db"
        chrome_profile_dir = temp_root / "chrome-profile"
        chrome_profile_dir.mkdir(parents=True, exist_ok=True)

        app_port = allocate_free_loopback_port()
        cls.cdp_port = allocate_free_loopback_port()
        cls.base_url = f"http://127.0.0.1:{app_port}"

        server_env = {
            **os.environ,
            "PYTHONPATH": str(REPOSITORY_ROOT / "src"),
            "PYTHONDONTWRITEBYTECODE": "1",
            "BASISBOOK_DB_PATH": str(db_path),
            "BASISBOOK_REQUIRE_AUTH": "0",
        }
        cls.server_process = subprocess.Popen(
            [
                sys.executable,
                "-B",
                "-m",
                "basisbook.cli",
                "serve",
                "--host",
                "127.0.0.1",
                "--port",
                str(app_port),
            ],
            cwd=str(REPOSITORY_ROOT),
            env=server_env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        health = wait_for_http_json(f"{cls.base_url}/health", timeout_seconds=15.0)
        if health.get("status") != "ok":
            raise RuntimeError(f"Unexpected /health payload: {health}")

        chrome_cmd = [
            chrome_binary,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            f"--remote-debugging-port={cls.cdp_port}",
            "--remote-allow-origins=*",
            f"--user-data-dir={chrome_profile_dir}",
            "about:blank",
        ]
        cls.chrome_process = subprocess.Popen(
            chrome_cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        wait_for_http_json(f"http://127.0.0.1:{cls.cdp_port}/json/version", timeout_seconds=15.0)

    @classmethod
    def tearDownClass(cls) -> None:
        for process in (cls.chrome_process, cls.server_process):
            if process is not None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
        if cls.temp_dir is not None:
            cls.temp_dir.cleanup()

    def _open_url_cdp(self, target_url: str) -> MinimalCdpClient:
        targets = wait_for_http_json(f"http://127.0.0.1:{self.cdp_port}/json/list", timeout_seconds=10.0)
        page_target = next((item for item in targets if item.get("type") == "page"), None)
        self.assertIsNotNone(page_target, f"No page target returned by Chrome: {targets}")
        assert page_target is not None
        client = MinimalCdpClient(str(page_target["webSocketDebuggerUrl"]))
        client.send("Page.enable")
        client.send("Runtime.enable")
        client.send("Log.enable")
        client.send("Network.enable")
        client.send("Page.navigate", {"url": target_url})
        client.wait_until("document.readyState === 'complete'")
        return client

    def _open_page_cdp(self, path: str) -> MinimalCdpClient:
        return self._open_url_cdp(f"{self.base_url}{path}")

    def _assert_zero_browser_errors(self, client: MinimalCdpClient, page_path: str) -> None:
        console_errors: list[str] = []
        page_exceptions: list[str] = []
        http_failures: list[str] = []
        for event in client.events:
            method = event.get("method")
            params = event.get("params", {})
            if method == "Runtime.exceptionThrown":
                page_exceptions.append(json.dumps(params, ensure_ascii=False))
            elif method == "Runtime.consoleAPICalled" and params.get("type") == "error":
                console_errors.append(json.dumps(params.get("args", []), ensure_ascii=False))
            elif method == "Log.entryAdded" and params.get("entry", {}).get("level") == "error":
                console_errors.append(str(params.get("entry", {}).get("text", "")))
            elif method == "Network.responseReceived":
                response = params.get("response", {})
                status = int(response.get("status", 200))
                url = str(response.get("url", ""))
                if status >= 400 and "favicon" not in url:
                    http_failures.append(f"{status} {url}")

        self.assertEqual(page_exceptions, [], f"Uncaught JS exceptions on {page_path}: {page_exceptions}")
        self.assertEqual(console_errors, [], f"Browser console errors on {page_path}: {console_errors}")
        self.assertEqual(http_failures, [], f"HTTP >= 400 errors on {page_path}: {http_failures}")

    def test_01_hub_shop_partner_and_audit_workspaces_render_and_execute_live_apis(self) -> None:
        client = self._open_page_cdp("/hub")
        try:
            hub_text = str(
                client.wait_until(
                    "(document.getElementById('hub-db-status')?.innerText || '').includes('SQLite') "
                    "? document.getElementById('hub-db-status').innerText : ''"
                )
            )
            self.assertIn("v2", hub_text)
            self._assert_zero_browser_errors(client, "/hub")
        finally:
            client.close()

        client = self._open_page_cdp("/shop")
        try:
            client.evaluate("document.querySelector('#shop-bundle-form button[type=\"submit\"]').click()")
            shop_output = str(
                client.wait_until(
                    "(document.getElementById('shop-result-panel')?.innerText || '').includes('원') "
                    "? document.getElementById('shop-result-panel').innerText : ''"
                )
            )
            self.assertIn("원", shop_output)
            self._assert_zero_browser_errors(client, "/shop")
        finally:
            client.close()

        client = self._open_page_cdp("/partner")
        try:
            client.evaluate("document.querySelector('#partner-form button[type=\"submit\"]').click()")
            partner_output = str(
                client.wait_until(
                    "(document.getElementById('partner-result-panel')?.innerText || '').includes('원') "
                    "? document.getElementById('partner-result-panel').innerText : ''"
                )
            )
            self.assertIn("원", partner_output)
            self._assert_zero_browser_errors(client, "/partner")
        finally:
            client.close()

        client = self._open_page_cdp("/audit")
        try:
            client.evaluate("document.getElementById('audit-notice-btn').click()")
            audit_output = str(
                client.wait_until(
                    "(document.getElementById('audit-result-panel')?.innerText || '').includes('2027.01-v1') "
                    "? document.getElementById('audit-result-panel').innerText : ''"
                )
            )
            self.assertIn("2027.01-v1", audit_output)
            self._assert_zero_browser_errors(client, "/audit")
        finally:
            client.close()

    def test_02_ops_workspace_korean_scenario_naming_and_ab_diff_in_real_chrome(self) -> None:
        client = self._open_page_cdp("/ops")
        try:
            client.evaluate(
                """(() => {
                    const scenarioInput = document.getElementById('ops-scenario-name');
                    scenarioInput.value = '브라우저 E2E A안';
                    document.querySelector('#ops-md-form button[type="submit"]').click();
                })()"""
            )
            client.wait_until(
                "(document.getElementById('ops-result-panel')?.innerText || '').includes('원')"
            )

            client.evaluate(
                """(() => {
                    document.getElementById('ops-scenario-name').value = '브라우저 E2E B안';
                    document.getElementById('md-quantity').value = '25';
                    document.querySelector('#ops-md-form button[type="submit"]').click();
                })()"""
            )
            time.sleep(0.4)

            client.evaluate(
                """(() => {
                    const tabs = Array.from(document.querySelectorAll('#ops-subtab-bar button'));
                    const dbTab = tabs[tabs.length - 1];
                    dbTab.click();
                    document.querySelector('#ops-history-form button[type="submit"]').click();
                })()"""
            )
            history_loaded = str(
                client.wait_until(
                    "(document.getElementById('ops-history-quick-list')?.innerText || '').includes('브라우저 E2E B안') "
                    "? document.getElementById('ops-history-quick-list').innerText : ''"
                )
            )
            self.assertIn("브라우저 E2E A안", history_loaded)
            self.assertIn("브라우저 E2E B안", history_loaded)

            client.evaluate(
                """(() => {
                    const rows = Array.from(document.querySelectorAll('#ops-history-quick-list .actions-row'));
                    for (const row of rows) {
                        const buttons = row.querySelectorAll('button');
                        if (buttons.length >= 2) {
                            if (buttons[0].textContent.includes('브라우저 E2E A안')) {
                                buttons[0].click();
                            }
                            if (buttons[0].textContent.includes('브라우저 E2E B안')) {
                                buttons[1].click();
                            }
                        }
                    }
                    document.querySelector('#ops-history-compare-form button[type="submit"]').click();
                })()"""
            )
            diff_output = str(
                client.wait_until(
                    "(document.getElementById('ops-result-panel')?.innerText || '').includes('브라우저 E2E A안') "
                    "? document.getElementById('ops-result-panel').innerText : ''"
                )
            )
            self.assertIn("브라우저 E2E B안", diff_output)
            self._assert_zero_browser_errors(client, "/ops")
        finally:
            client.close()

    def test_03_github_pages_showcase_renders_12_dimensions_with_zero_errors(self) -> None:
        docs_dir = REPOSITORY_ROOT / "docs"
        quiet_handler = functools.partial(_QuietDocsHandler, directory=str(docs_dir))
        docs_port = allocate_free_loopback_port()
        http_server = http.server.ThreadingHTTPServer(("127.0.0.1", docs_port), quiet_handler)
        server_thread = threading.Thread(target=http_server.serve_forever, daemon=True)
        server_thread.start()
        try:
            client = self._open_url_cdp(f"http://127.0.0.1:{docs_port}/index.html")
            try:
                summary = json.loads(
                    str(
                        client.wait_until(
                            """(() => {
                                const c4Svg = document.querySelector('#onboarding-system-map svg');
                                const actorHandbooks = document.querySelectorAll('#actor-handbooks-grid .actor-handbook-card').length;
                                const slices = document.querySelectorAll('#onboarding-slices-grid .slice-card').length;
                                const openapiRows = document.querySelectorAll('#openapi-tbody tr').length;
                                const techRows = document.querySelectorAll('#tech-tbody tr').length;
                                const formalCards = document.querySelectorAll('#formal-verification-banner .formal-card').length;
                                const techTotal = (document.getElementById('tech-total-count')?.textContent || '').trim();
                                if (!c4Svg || actorHandbooks < 17 || slices < 11 || openapiRows < 15 || techRows < 10 || formalCards < 4) return '';
                                return JSON.stringify({actorHandbooks, slices, openapiRows, techRows, formalCards, techTotal});
                            })()"""
                        )
                    )
                )
                self.assertEqual(summary["actorHandbooks"], 17)
                self.assertEqual(summary["slices"], 11)
                self.assertEqual(summary["openapiRows"], 15)
                self.assertEqual(summary["techRows"], 10)
                self.assertEqual(summary["formalCards"], 4)
                self.assertEqual(summary["techTotal"], "18")

                client.evaluate("document.querySelector('#actor-handbooks-grid .actor-handbook-card .btn-primary-link').click()")
                actor_modal_text = str(
                    client.wait_until(
                        """(() => {
                            const modal = document.getElementById('doc-reader-dialog');
                            if (!modal || !modal.open) return '';
                            const bodyText = document.getElementById('doc-reader-body')?.innerText || '';
                            return bodyText.includes('A01') ? bodyText : '';
                        })()"""
                    )
                )
                self.assertIn("A01", actor_modal_text)
                client.evaluate("document.getElementById('doc-reader-close').click()")

                client.evaluate("document.getElementById('open-parity-inventory-btn').click()")
                modal_text = str(
                    client.wait_until(
                        """(() => {
                            const modal = document.getElementById('doc-reader-dialog');
                            if (!modal || !modal.open) return '';
                            const bodyText = document.getElementById('doc-reader-body')?.innerText || '';
                            return bodyText.includes('settlebook') ? bodyText : '';
                        })()"""
                    )
                )
                self.assertIn("settlebook", modal_text)
                client.evaluate("document.getElementById('doc-reader-close').click()")
                self._assert_zero_browser_errors(client, "/docs/index.html")
            finally:
                client.close()
        finally:
            http_server.shutdown()
            http_server.server_close()


class _QuietDocsHandler(http.server.SimpleHTTPRequestHandler):
    """Serve docs/ static showcase files silently during Headless Chrome E2E verification."""

    def log_message(self, format: str, *args: object) -> None:
        del format, args


if __name__ == "__main__":
    unittest.main()
