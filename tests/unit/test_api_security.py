# ---
# title: tests.unit.test_api_security
# description: 'FastAPI 방어선(3등급 토큰 버킷 속도 제한, IP 테이블 상한 축출, OWASP 보안 헤더, 클라이언트 IP 추출) 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 공개 Cloud Run API의 요청 폭주(HTTP 429)·메모리 고갈(IP 테이블 상한)·보안 헤더 누락을
#   외부 프레임워크 없이 결정적 가상 시계로 단위 검증한다.
# [동작] 입력: 가상 시계 기반 BoundedTokenBucketLimiter 및 헤더·경로 샘플 ->
#   처리: 버스트 소진·재충전·상한 축출·경로 분류 검증 -> 출력: unittest PASS/FAIL.
# [확인] PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests/unit/test_api_security.py -v.
# [한계] 실제 HTTP 왕복 통합 테스트는 Docker Python 3.12 컨테이너 빌드 검증 단계에서 병행한다.

"""Unit tests for pure stdlib API defense primitives in basisbook.api.security."""

from __future__ import annotations

import unittest

from basisbook.api.security import (
    STRICT_API_SECURITY_HEADERS,
    STRICT_UI_SECURITY_HEADERS,
    BoundedTokenBucketLimiter,
    RateLimitBucketSpec,
    classify_rate_limit_tier,
    extract_client_ip,
    is_workspace_or_static_path,
    verify_api_bearer_token,
)


class TestApiSecurityPrimitives(unittest.TestCase):
    """Verify 3-tier token bucket rate limiting, bounded IP tracking, and OWASP security headers."""

    def test_token_bucket_burst_exhaustion_and_refill(self) -> None:
        fake_now = [100.0]
        limiter = BoundedTokenBucketLimiter(
            tiers={"compute": RateLimitBucketSpec(tier_name="compute", requests_per_minute=60, burst_capacity=2)},
            max_tracked_keys=10,
            clock=lambda: fake_now[0],
        )
        first = limiter.check_and_consume("203.0.113.10", "compute")
        second = limiter.check_and_consume("203.0.113.10", "compute")
        third = limiter.check_and_consume("203.0.113.10", "compute")

        self.assertTrue(first.allowed)
        self.assertTrue(second.allowed)
        self.assertFalse(third.allowed)
        self.assertGreaterEqual(third.retry_after_seconds, 1)

        fake_now[0] += 1.5
        refilled = limiter.check_and_consume("203.0.113.10", "compute")
        self.assertTrue(refilled.allowed)

    def test_bounded_ip_table_evicts_oldest_entries_against_memory_dos(self) -> None:
        limiter = BoundedTokenBucketLimiter(max_tracked_keys=3)
        for index in range(10):
            limiter.check_and_consume(f"198.51.100.{index}", "read")
        self.assertEqual(limiter.tracked_key_count, 3)

    def test_route_tier_classification_ip_extraction_and_headers(self) -> None:
        self.assertEqual(classify_rate_limit_tier("GET", "/health"), "health")
        self.assertEqual(classify_rate_limit_tier("GET", "/ready"), "health")
        self.assertEqual(classify_rate_limit_tier("GET", "/api/v1/capabilities"), "read")
        self.assertEqual(classify_rate_limit_tier("POST", "/api/v1/budget/optimize"), "compute")
        self.assertEqual(extract_client_ip("198.51.100.5, 203.0.113.9", "127.0.0.1"), "203.0.113.9")
        self.assertEqual(extract_client_ip("198.51.100.5", "127.0.0.1"), "198.51.100.5")
        self.assertEqual(STRICT_API_SECURITY_HEADERS["X-Content-Type-Options"], "nosniff")
        self.assertEqual(STRICT_API_SECURITY_HEADERS["X-Frame-Options"], "DENY")

    def test_bearer_auth_keeps_public_probes_open_and_protects_compute_routes(self) -> None:
        self.assertEqual(verify_api_bearer_token("/health", None, None, "secret-token")[0:2], (True, 200))
        self.assertEqual(verify_api_bearer_token("/api/v1/capabilities", None, None, "secret-token")[0:2], (True, 200))
        self.assertEqual(verify_api_bearer_token("/api/v1/budget/optimize", None, None, "secret-token")[0:2], (False, 401))
        self.assertEqual(
            verify_api_bearer_token("/api/v1/budget/optimize", "Bearer wrong", None, "secret-token")[0:2],
            (False, 401),
        )
        self.assertEqual(
            verify_api_bearer_token("/api/v1/budget/optimize", "Bearer secret-token", None, "secret-token")[0:2],
            (True, 200),
        )
        self.assertEqual(
            verify_api_bearer_token("/api/v1/budget/optimize", None, "secret-token", "secret-token")[0:2],
            (True, 200),
        )
        self.assertEqual(
            verify_api_bearer_token("/api/v1/budget/optimize", None, None, "", require_auth=True)[0:2],
            (False, 503),
        )

    def test_role_workspaces_and_static_assets_use_strict_zero_inline_csp(self) -> None:
        for workspace_path in ("/hub", "/shop", "/ops", "/partner", "/audit", "/static/workspace.js", "/static/styles.css"):
            self.assertTrue(is_workspace_or_static_path(workspace_path), workspace_path)
            self.assertEqual(verify_api_bearer_token(workspace_path, None, None, "secret-token")[0:2], (True, 200))
        self.assertFalse(is_workspace_or_static_path("/api/v1/commerce/bundle/estimate"))
        self.assertEqual(
            verify_api_bearer_token("/api/v1/commerce/merchandise/estimate", None, None, "secret-token")[0:2],
            (False, 401),
        )
        ui_csp = STRICT_UI_SECURITY_HEADERS["Content-Security-Policy"]
        self.assertIn("script-src 'self'", ui_csp)
        self.assertNotIn("unsafe-inline", ui_csp)
        self.assertIn("frame-ancestors 'none'", ui_csp)


if __name__ == "__main__":
    unittest.main()
