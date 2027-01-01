#!/usr/bin/env python3
# ---
# title: tests.integration.test_api_http_integration
# description: 'httpx 없이 순수 표준 라이브러리 ASGI 3.0 호출로 FastAPI 미들웨어·보안 헤더·SQLite 재기동 영속성·웹 UI 100% 경로 커버리지를 검증하는 통합 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 순수 도메인 단위 테스트만으로는 FastAPI 미들웨어 체인(개인정보 422·고영향 AI 422·사전 고지 428·
#   Pydantic 비반사 422·Bearer 인증 401/503·속도 제한 429·OWASP CSP 헤더)과 SQLite 3 재기동 영속성,
#   웹 UI 100% API 연결 정합성 회귀를 잡을 수 없으므로 실제 ASGI 왕복 통합 테스트로 자동 검증한다.
# [동작] 입력: 임시 SQLite DB 경로로 생성한 create_app() ASGI 인스턴스 ->
#   처리: asyncio 기반 순수 ASGI 3.0 HTTP 요청 송수신 ->
#   출력: 상태 코드, 보안 헤더, 비반사 검증, 재기동 후 DB 영속성, 웹 100% 경로 커버리지 단언.
# [확인] make test-integration-api 및 .github/workflows/ci.yml.
# [한계] 실제 브라우저 DOM 레이아웃 렌더링은 로컬 라이브 접속으로 보완하며, 여기서는 정적 HTML/JS 계약과 ASGI 응답을 검증한다.

"""Full FastAPI ASGI 3.0 HTTP integration tests (zero httpx dependency) with SQLite restart durability."""

from __future__ import annotations

import asyncio
import json
import os
import re
import sys
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlsplit

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPOSITORY_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from basisbook.api.app import create_app  # noqa: E402
from basisbook.api.security import BoundedTokenBucketLimiter, RateLimitBucketSpec  # noqa: E402


@dataclass(frozen=True, slots=True)
class AsgiHttpResponse:
    """Captured HTTP response from an in-process ASGI 3.0 invocation."""

    status_code: int
    headers: dict[str, str]
    body_bytes: bytes

    def json_body(self) -> Any:
        """Decode UTF-8 response payload as JSON."""
        return json.loads(self.body_bytes.decode("utf-8"))

    def text_body(self) -> str:
        """Decode UTF-8 response payload as text."""
        return self.body_bytes.decode("utf-8")


async def _invoke_asgi_async(
    asgi_app: Any,
    method: str,
    target_url: str,
    *,
    headers: dict[str, str] | None = None,
    json_payload: Any | None = None,
    raw_body: bytes | None = None,
) -> AsgiHttpResponse:
    parts = urlsplit(target_url)
    body_bytes = raw_body if raw_body is not None else b""
    request_headers: list[tuple[bytes, bytes]] = [(b"host", b"127.0.0.1:8000")]
    if json_payload is not None:
        body_bytes = json.dumps(json_payload, ensure_ascii=False).encode("utf-8")
        request_headers.append((b"content-type", b"application/json"))
    if body_bytes:
        request_headers.append((b"content-length", str(len(body_bytes)).encode("ascii")))
    for header_name, header_value in (headers or {}).items():
        request_headers.append((header_name.lower().encode("ascii"), header_value.encode("utf-8")))

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method.upper(),
        "scheme": "http",
        "path": parts.path,
        "raw_path": parts.path.encode("utf-8"),
        "query_string": parts.query.encode("utf-8"),
        "headers": request_headers,
        "client": ("127.0.0.1", 51234),
        "server": ("127.0.0.1", 8000),
    }

    body_sent = False
    response_status = 500
    response_headers: dict[str, str] = {}
    response_chunks: list[bytes] = []

    async def receive() -> dict[str, Any]:
        nonlocal body_sent
        if not body_sent:
            body_sent = True
            return {"type": "http.request", "body": body_bytes, "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message: dict[str, Any]) -> None:
        nonlocal response_status
        if message["type"] == "http.response.start":
            response_status = int(message["status"])
            for raw_key, raw_val in message.get("headers", []):
                response_headers[raw_key.decode("latin-1").lower()] = raw_val.decode("latin-1")
        elif message["type"] == "http.response.body":
            response_chunks.append(message.get("body", b""))

    await asgi_app(scope, receive, send)
    return AsgiHttpResponse(
        status_code=response_status,
        headers=response_headers,
        body_bytes=b"".join(response_chunks),
    )


def invoke_asgi(
    asgi_app: Any,
    method: str,
    target_url: str,
    *,
    headers: dict[str, str] | None = None,
    json_payload: Any | None = None,
    raw_body: bytes | None = None,
) -> AsgiHttpResponse:
    """Synchronously invoke an ASGI 3.0 FastAPI app for deterministic unittest execution."""
    return asyncio.run(
        _invoke_asgi_async(
            asgi_app,
            method,
            target_url,
            headers=headers,
            json_payload=json_payload,
            raw_body=raw_body,
        )
    )


class TestFastApiHttpIntegration(unittest.TestCase):
    """End-to-end ASGI tests for security middleware, SQLite durability, and 100% web coverage."""

    def setUp(self) -> None:
        self._saved_env = {
            key: os.environ.get(key)
            for key in (
                "BASISBOOK_ENVIRONMENT",
                "BASISBOOK_REQUIRE_NOTICE_ACK",
                "BASISBOOK_API_TOKEN",
                "BASISBOOK_REQUIRE_AUTH",
                "BASISBOOK_DB_PATH",
            )
        }
        for key in self._saved_env:
            os.environ.pop(key, None)

    def tearDown(self) -> None:
        for key, value in self._saved_env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def test_all_five_workspaces_and_static_assets_serve_zero_inline_csp(self) -> None:
        app = create_app(db_path=":memory:")
        try:
            for workspace_path in ("/hub", "/shop", "/ops", "/partner", "/audit"):
                resp = invoke_asgi(app, "GET", workspace_path)
                self.assertEqual(resp.status_code, 200, workspace_path)
                csp = resp.headers.get("content-security-policy", "")
                self.assertIn("script-src 'self'", csp)
                self.assertNotIn("unsafe-inline", csp)
                self.assertEqual(resp.headers.get("x-content-type-options"), "nosniff")
                self.assertEqual(resp.headers.get("x-frame-options"), "DENY")

            for static_path in ("/static/workspace.js", "/static/styles.css"):
                resp = invoke_asgi(app, "GET", static_path)
                self.assertEqual(resp.status_code, 200, static_path)
        finally:
            app.state.local_database.close()

    def test_ingress_privacy_high_impact_ai_non_echo_and_notice_ack_gates(self) -> None:
        os.environ["BASISBOOK_REQUIRE_NOTICE_ACK"] = "true"
        app = create_app(db_path=":memory:")
        try:
            synthetic_rrn = "-".join(("900101", "1234567"))
            pii_resp = invoke_asgi(app, "POST", "/api/v1/formats/validate", json_payload={"filename": f"{synthetic_rrn}.csv"})
            self.assertEqual(pii_resp.status_code, 422)
            self.assertNotIn(synthetic_rrn, pii_resp.text_body())

            utf8_ai_resp = invoke_asgi(
                app,
                "POST",
                "/api/v1/formats/validate",
                json_payload={"filename": "개인 대출 심사 자동화.csv"},
            )
            self.assertEqual(utf8_ai_resp.status_code, 422)
            self.assertEqual(utf8_ai_resp.json_body()["statutory_basis"], "KR_AI_BASIC_ACT_ART_2_4")

            ascii_escaped_body = json.dumps({"filename": "개인 대출 심사 자동화.csv"}, ensure_ascii=True).encode("ascii")
            escaped_ai_resp = invoke_asgi(
                app,
                "POST",
                "/api/v1/formats/validate",
                headers={"Content-Type": "application/json"},
                raw_body=ascii_escaped_body,
            )
            self.assertEqual(escaped_ai_resp.status_code, 422)

            bad_field_resp = invoke_asgi(
                app,
                "POST",
                "/api/v1/formats/validate",
                json_payload={"filename": "ok.csv", "unexpected_secret_field": "DO-NOT-ECHO-SECRET-999"},
            )
            self.assertEqual(bad_field_resp.status_code, 422)
            self.assertNotIn("DO-NOT-ECHO-SECRET-999", bad_field_resp.text_body())

            valuation_payload = {
                "property_name": "로컬 검증 호텔 100실",
                "room_count": 100,
                "stabilized_annual_noi_krw": "1800000000",
            }
            blocked_428 = invoke_asgi(app, "POST", "/api/v1/valuation/simulate", json_payload=valuation_payload)
            self.assertEqual(blocked_428.status_code, 428)

            notice_info = invoke_asgi(app, "GET", "/api/v1/compliance/notice").json_body()
            allowed_200 = invoke_asgi(
                app,
                "POST",
                "/api/v1/valuation/simulate",
                headers={
                    "X-Basisbook-Notice-Ack": "true",
                    "X-Basisbook-Notice-Version": notice_info["notice_version"],
                },
                json_payload=valuation_payload,
            )
            self.assertEqual(allowed_200.status_code, 200)
            self.assertIn("compliance", allowed_200.json_body())
        finally:
            app.state.local_database.close()

    def test_bearer_auth_and_rate_limit_429_middleware(self) -> None:
        os.environ["BASISBOOK_API_TOKEN"] = "local-secret-token"
        os.environ["BASISBOOK_REQUIRE_AUTH"] = "true"
        strict_limiter = BoundedTokenBucketLimiter(
            tiers={
                "health": RateLimitBucketSpec("health", 60, 10),
                "read": RateLimitBucketSpec("read", 60, 10),
                "compute": RateLimitBucketSpec("compute", 60, 2),
            }
        )
        app = create_app(rate_limiter=strict_limiter, db_path=":memory:")
        try:
            self.assertEqual(invoke_asgi(app, "GET", "/health").status_code, 200)
            unauth = invoke_asgi(app, "POST", "/api/v1/formats/validate", json_payload={"filename": "ok.csv"})
            self.assertEqual(unauth.status_code, 401)

            auth_headers = {"Authorization": "Bearer local-secret-token"}
            first_ok = invoke_asgi(
                app,
                "POST",
                "/api/v1/formats/validate",
                headers=auth_headers,
                json_payload={"filename": "ok.csv"},
            )
            self.assertEqual(first_ok.status_code, 200)

            second_429 = invoke_asgi(
                app,
                "POST",
                "/api/v1/formats/validate",
                headers=auth_headers,
                json_payload={"filename": "ok.csv"},
            )
            self.assertEqual(second_429.status_code, 429)
            self.assertIn("retry-after", second_429.headers)
        finally:
            app.state.local_database.close()

    def test_sqlite_audit_ledger_history_and_ref_packs_persist_across_app_restart(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            db_file = Path(tmp_dir) / "restart_integration.db"

            first_app = create_app(db_path=db_file)
            try:
                compute_resp = invoke_asgi(
                    first_app,
                    "POST",
                    "/api/v1/valuation/simulate",
                    json_payload={
                        "property_name": "제주 테스트 호텔",
                        "room_count": 80,
                        "stabilized_annual_noi_krw": "1500000000",
                    },
                )
                self.assertEqual(compute_resp.status_code, 200)
                artifact_hash = compute_resp.json_body()["compliance"]["artifact_sha256_hex"]

                upsert_resp = invoke_asgi(
                    first_app,
                    "POST",
                    "/api/v1/ref-packs",
                    json_payload={
                        "pack_id": "kr_local_restart_2027",
                        "domain_key": "hotel_operations",
                        "version": "2027.01-local",
                        "effective_from": "2027-01-01",
                        "effective_to": "2027-12-31",
                        "authority_name": "사내 재무위원회",
                        "source_reference": "재기동 영속 검증 팩",
                        "payload": {"sample_rate_krw": "15000"},
                    },
                )
                self.assertEqual(upsert_resp.status_code, 200)
                self.assertEqual(upsert_resp.json_body()["status"], "SAVED")
            finally:
                first_app.state.local_database.close()

            restarted_app = create_app(db_path=db_file)
            try:
                ledger_resp = invoke_asgi(restarted_app, "GET", "/api/v1/audit/evidence-hashes")
                self.assertEqual(ledger_resp.status_code, 200)
                ledger_body = ledger_resp.json_body()
                self.assertEqual(ledger_body["total_recorded_entries"], 1)
                self.assertTrue(ledger_body["chain_verification"]["is_chain_valid"])
                self.assertEqual(ledger_body["entries"][0]["artifact_sha256_hex"], artifact_hash)

                history_resp = invoke_asgi(restarted_app, "GET", "/api/v1/history/calculations?domain_key=valuation")
                self.assertEqual(history_resp.status_code, 200)
                history_body = history_resp.json_body()
                self.assertEqual(history_body["returned_count"], 1)
                self.assertEqual(history_body["runs"][0]["artifact_sha256_hex"], artifact_hash)

                packs_resp = invoke_asgi(restarted_app, "GET", "/api/v1/ref-packs?reference_date=2027-06-01")
                self.assertEqual(packs_resp.status_code, 200)
                active_ids = packs_resp.json_body()["audit_summary"]["active_pack_ids"]
                self.assertIn("kr_local_restart_2027", active_ids)
                self.assertIn("kr_social_insurance_2027", active_ids)
            finally:
                restarted_app.state.local_database.close()

    def test_web_workspace_js_covers_100_percent_of_api_v1_routes(self) -> None:
        app_source = (REPOSITORY_ROOT / "src" / "basisbook" / "api" / "app.py").read_text(encoding="utf-8")
        workspace_js = (REPOSITORY_ROOT / "src" / "basisbook" / "web" / "workspace.js").read_text(encoding="utf-8")
        declared_api_routes = sorted(
            set(re.findall(r'@\w+\.(?:get|post|put|delete|patch)\(\s*"(/api/v1/[^"]+)"', app_source))
        )
        wired_web_routes = set(re.findall(r"/api/v1/[a-zA-Z0-9_/-]+", workspace_js))
        unwired = [route for route in declared_api_routes if route not in wired_web_routes]
        self.assertEqual(unwired, [], f"API routes missing from src/basisbook/web/workspace.js: {unwired}")

    def test_dynamic_sqlite_pack_override_multi_file_facts_claims_and_scenario_diff(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            db_file = Path(tmp_dir) / "option_a_integration.db"
            app = create_app(db_path=db_file)
            try:
                # Register a brand-new municipality pack (INCHEON) in SQLite and verify immediate calculation impact
                upsert = invoke_asgi(
                    app,
                    "POST",
                    "/api/v1/ref-packs",
                    json_payload={
                        "pack_id": "kr_municipal_ordinance_incheon_2027",
                        "domain_key": "remodeling_permit",
                        "version": "2027.INCHEON",
                        "effective_from": "2027-01-01",
                        "effective_to": "2027-12-31",
                        "authority_name": "인천광역시",
                        "source_reference": "2027 인천 하수도·주차 조례 로컬 등록",
                        "payload": {"sewerage_unit_fee_krw_per_ton": "2000000", "parking_sqm_per_slot": "120"},
                    },
                )
                self.assertEqual(upsert.status_code, 200)

                ordinance_resp = invoke_asgi(
                    app,
                    "POST",
                    "/api/v1/permitting/regional-ordinance",
                    headers={"X-Basisbook-Scenario-Name": quote("인천 2027 신규 조례안")},
                    json_payload={
                        "municipality_code": "INCHEON",
                        "gross_floor_area_sqm": "2400",
                        "estimated_daily_sewage_tons": "30",
                        "distance_to_nearest_school_meters": 300,
                    },
                )
                self.assertEqual(ordinance_resp.status_code, 200)
                ord_body = ordinance_resp.json_body()
                self.assertTrue(ord_body["ordinance_audit"]["is_verified_municipality"])
                self.assertEqual(ord_body["ordinance_audit"]["estimated_sewerage_levy_krw"], "60000000")
                self.assertEqual(ord_body["ordinance_audit"]["required_parking_slots"], 20)
                self.assertTrue(any(p["pack_id"] == "kr_municipal_ordinance_incheon_2027" for p in ord_body["applied_reference_packs"]))

                # Scenario A vs B comparison via SQLite v2 calculation_runs
                run_a = invoke_asgi(
                    app,
                    "POST",
                    "/api/v1/valuation/simulate",
                    headers={"X-Basisbook-Scenario-Name": quote("A안 기준")},
                    json_payload={"property_name": "호텔A", "room_count": 100, "stabilized_annual_noi_krw": "1800000000"},
                )
                run_b = invoke_asgi(
                    app,
                    "POST",
                    "/api/v1/valuation/simulate",
                    headers={"X-Basisbook-Scenario-Name": quote("B안 증액")},
                    json_payload={"property_name": "호텔A", "room_count": 100, "stabilized_annual_noi_krw": "2400000000"},
                )
                self.assertEqual(run_a.status_code, 200)
                self.assertEqual(run_b.status_code, 200)

                hist = invoke_asgi(app, "GET", "/api/v1/history/calculations?domain_key=valuation").json_body()
                self.assertEqual(hist["returned_count"], 2)
                self.assertEqual(hist["runs"][0]["scenario_name"], "B안 증액")
                self.assertEqual(hist["runs"][1]["input_payload"]["stabilized_annual_noi_krw"], "1800000000")

                diff_resp = invoke_asgi(
                    app,
                    "POST",
                    "/api/v1/history/compare",
                    json_payload={
                        "baseline_run_id": hist["runs"][1]["run_id"],
                        "target_run_id": hist["runs"][0]["run_id"],
                    },
                )
                self.assertEqual(diff_resp.status_code, 200)
                self.assertGreater(diff_resp.json_body()["changed_field_count"], 0)

                # Multi-file quote comparison (CSV + JSON)
                multi_resp = invoke_asgi(
                    app,
                    "POST",
                    "/api/v1/estimates/compare-files",
                    json_payload={
                        "item_name": "객실 타월",
                        "requested_quantity": "100",
                        "files": [
                            {
                                "filename": "a.csv",
                                "raw_text": "vendor,unit_price,currency,unit,tax_mode,package_quantity,quoted_on_date,valid_until_date\nA,5000,KRW,EA,tax_excluded,1,2026-12-20,2027-06-30\n",
                            },
                            {
                                "filename": "b.json",
                                "raw_text": json.dumps([{"vendor": "B", "unit_price": "6600", "currency": "KRW", "unit": "EA", "tax_mode": "tax_included", "package_quantity": 1}]),
                            },
                        ],
                    },
                )
                self.assertEqual(multi_resp.status_code, 200)
                self.assertEqual(multi_resp.json_body()["total_candidate_count"], 2)

                # Fact compatibility & Claim verification endpoints
                fact_resp = invoke_asgi(
                    app,
                    "POST",
                    "/api/v1/facts/compare",
                    json_payload={
                        "baseline_fact": {"fact_id": "F1", "metric_name": "rev", "entity_name": "H1", "exact_decimal_value": "1380", "unit_name": "KRW", "currency_code": "KRW"},
                        "target_fact": {"fact_id": "F2", "metric_name": "rev", "entity_name": "H1", "exact_decimal_value": "1", "unit_name": "KRW", "currency_code": "USD"},
                        "explicit_currency_exchange_rate": "1380",
                    },
                )
                self.assertEqual(fact_resp.status_code, 200)
                self.assertTrue(fact_resp.json_body()["compatibility"]["is_directly_comparable"])

                claim_resp = invoke_asgi(
                    app,
                    "POST",
                    "/api/v1/claims/verify",
                    json_payload={
                        "numeric_facts": [{"fact_id": "F1", "metric_name": "rev", "entity_name": "H1", "exact_decimal_value": "100", "unit_name": "KRW"}],
                        "draft_claims": [
                            {"claim_text": "grounded", "claimed_decimal_value": "100", "claimed_unit_name": "KRW", "referenced_fact_ids": ["F1"]},
                            {"claim_text": "hallucinated", "claimed_decimal_value": "999", "claimed_unit_name": "KRW", "referenced_fact_ids": []},
                        ],
                    },
                )
                self.assertEqual(claim_resp.status_code, 200)
                self.assertFalse(claim_resp.json_body()["verification_report"]["is_all_claims_verified"])
                self.assertEqual(claim_resp.json_body()["verification_report"]["unverified_claim_count"], 1)
            finally:
                app.state.local_database.close()


if __name__ == "__main__":
    unittest.main()
