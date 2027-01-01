# ---
# title: basisbook.api.security
# description: 'settlebook 방어 패턴을 파이썬으로 이식한 3등급 토큰 버킷 속도 제한기, OWASP 보안 헤더, 요청 크기 상한, 구조화 로그 유틸리티'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 공개 Cloud Run 엔드포인트에서 과도한 요청·대용량 페이로드 DoS·X-Forwarded-For 위조·비인가 계산 호출·MIME 스니핑을
#   외부 인프라 비용 $0으로 1차 방어하고, 순수 표준 라이브러리로 작성해 프레임워크 없이도 단위 검증한다.
# [동작] 입력: 클라이언트 헤더(X-Forwarded-For·Authorization/X-API-Key), 경로 분류(health/read/compute), 현재 시각 ->
#   처리: 우측 신뢰 홉 IP 추출 -> 상수 시간 Bearer/API Key 검증 -> IP 상한(10,000) 토큰 버킷 차감 ->
#   출력: RateLimitDecision 및 인증 판정 결과.
# [확인] tests/unit/test_api_security.py 및 컨테이너 HTTP 통합 프로브.
# [한계] 단일 인스턴스 인메모리 상태이므로 Cloud Run 다중 인스턴스 분산 속도 제한은 상용 Tier 1 Cloud Armor에서 보강한다.

"""Pure stdlib defense-in-depth primitives: 3-tier token bucket rate limiter, OWASP headers, and body guards."""

from __future__ import annotations

import hmac
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass

MAX_REQUEST_BODY_BYTES = 2 * 1024 * 1024  # 2 MiB hard cap against oversized JSON/CSV DoS
MAX_TRACKED_CLIENT_KEYS = 10_000

PUBLIC_UNAUTHENTICATED_PATHS: frozenset[str] = frozenset({
    "/",
    "/health",
    "/ready",
    "/api/v1/capabilities",
    "/api/v1/compliance/notice",
    "/docs",
    "/openapi.json",
})
PUBLIC_WORKSPACE_PATHS: frozenset[str] = frozenset({
    "/hub",
    "/shop",
    "/ops",
    "/partner",
    "/audit",
})
PUBLIC_STATIC_PREFIX = "/static/"

STRICT_API_SECURITY_HEADERS: dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
    "Cache-Control": "no-store, private",
}
STRICT_UI_SECURITY_HEADERS: dict[str, str] = {
    **STRICT_API_SECURITY_HEADERS,
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
        "connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
    ),
}


@dataclass(frozen=True, slots=True)
class RateLimitBucketSpec:
    """Rate limit refill rate and burst capacity for one endpoint tier."""

    tier_name: str
    requests_per_minute: int
    burst_capacity: int


DEFAULT_RATE_LIMIT_TIERS: dict[str, RateLimitBucketSpec] = {
    "health": RateLimitBucketSpec(tier_name="health", requests_per_minute=300, burst_capacity=60),
    "read": RateLimitBucketSpec(tier_name="read", requests_per_minute=120, burst_capacity=30),
    "compute": RateLimitBucketSpec(tier_name="compute", requests_per_minute=60, burst_capacity=15),
}


@dataclass(frozen=True, slots=True)
class RateLimitDecision:
    """Result of evaluating a single incoming request against the token bucket."""

    allowed: bool
    tier_name: str
    remaining_tokens: int
    retry_after_seconds: int


@dataclass(slots=True)
class _ClientBucketState:
    tokens: float
    last_refill_monotonic: float


def classify_rate_limit_tier(method: str, path: str) -> str:
    """Classify an HTTP request into health, read, or compute rate-limit buckets."""
    normalized_path = path.rstrip("/") or "/"
    if normalized_path in {"/health", "/ready"}:
        return "health"
    if method.upper() in {"GET", "HEAD", "OPTIONS"}:
        return "read"
    return "compute"


def extract_client_ip(
    x_forwarded_for: str | None, fallback_host: str | None, *, trusted_proxy_hops: int = 1
) -> str:
    """Extract the rightmost trusted client IP from X-Forwarded-For to block left-hop spoofing."""
    if x_forwarded_for:
        hops = [segment.strip() for segment in x_forwarded_for.split(",") if segment.strip()]
        if hops:
            hop_count = max(trusted_proxy_hops, 1)
            selected_index = max(len(hops) - hop_count, 0)
            return hops[selected_index][:64]
    if fallback_host:
        return fallback_host.strip()[:64]
    return "unknown"


def is_workspace_or_static_path(request_path: str) -> bool:
    """Return True when the path serves a role-separated workspace shell or static asset."""
    normalized_path = request_path.rstrip("/") or "/"
    return normalized_path in PUBLIC_WORKSPACE_PATHS or request_path.startswith(PUBLIC_STATIC_PREFIX)


def verify_api_bearer_token(
    request_path: str,
    authorization_header: str | None,
    api_key_header: str | None,
    configured_token: str | None,
    *,
    require_auth: bool = False,
) -> tuple[bool, int, str]:
    """Verify constant-time Bearer/API Key auth for compute routes while keeping probes and UI shells open."""
    normalized_path = request_path.rstrip("/") or "/"
    if normalized_path in PUBLIC_UNAUTHENTICATED_PATHS:
        return True, 200, "PUBLIC_PROBE_ALLOWED"
    if is_workspace_or_static_path(request_path):
        return True, 200, "PUBLIC_WORKSPACE_ALLOWED"

    expected_token = (configured_token or "").strip()
    if not expected_token:
        if require_auth:
            return False, 503, "AUTH_NOT_CONFIGURED"
        return True, 200, "AUTH_OPTIONAL_DEV_MODE"

    presented = ""
    if authorization_header and authorization_header.strip().lower().startswith("bearer "):
        presented = authorization_header.strip()[7:].strip()
    elif api_key_header:
        presented = api_key_header.strip()

    if presented and hmac.compare_digest(presented.encode("utf-8"), expected_token.encode("utf-8")):
        return True, 200, "AUTHORIZED"
    return False, 401, "UNAUTHORIZED"


class BoundedTokenBucketLimiter:
    """Thread-safe LRU-bounded 3-tier token bucket limiter preventing both request floods and IP-map DoS."""

    def __init__(
        self,
        tiers: dict[str, RateLimitBucketSpec] | None = None,
        max_tracked_keys: int = MAX_TRACKED_CLIENT_KEYS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._tiers = dict(tiers or DEFAULT_RATE_LIMIT_TIERS)
        self._max_tracked_keys = max(max_tracked_keys, 1)
        self._clock = clock
        self._lock = threading.Lock()
        self._buckets: OrderedDict[tuple[str, str], _ClientBucketState] = OrderedDict()

    def check_and_consume(self, client_key: str, tier_name: str) -> RateLimitDecision:
        """Consume 1 token if available, otherwise return HTTP 429 decision with Retry-After seconds."""
        spec = self._tiers.get(tier_name, self._tiers["compute"])
        refill_per_second = spec.requests_per_minute / 60.0
        now = self._clock()
        bucket_key = (client_key, spec.tier_name)

        with self._lock:
            state = self._buckets.get(bucket_key)
            if state is None:
                if len(self._buckets) >= self._max_tracked_keys:
                    self._buckets.popitem(last=False)
                state = _ClientBucketState(tokens=float(spec.burst_capacity), last_refill_monotonic=now)
                self._buckets[bucket_key] = state
            else:
                self._buckets.move_to_end(bucket_key)
                elapsed = max(now - state.last_refill_monotonic, 0.0)
                state.tokens = min(float(spec.burst_capacity), state.tokens + elapsed * refill_per_second)
                state.last_refill_monotonic = now

            if state.tokens >= 1.0:
                state.tokens -= 1.0
                return RateLimitDecision(
                    allowed=True,
                    tier_name=spec.tier_name,
                    remaining_tokens=int(state.tokens),
                    retry_after_seconds=0,
                )

            deficit = 1.0 - state.tokens
            retry_after = max(int((deficit / refill_per_second) + 0.999), 1)
            return RateLimitDecision(
                allowed=False,
                tier_name=spec.tier_name,
                remaining_tokens=0,
                retry_after_seconds=retry_after,
            )

    @property
    def tracked_key_count(self) -> int:
        """Return current number of tracked (client, tier) entries."""
        with self._lock:
            return len(self._buckets)
