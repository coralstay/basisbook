#!/usr/bin/env python3
# ---
# title: scripts.evaluate_capacity_tier
# description: '트래픽·지연·인스턴스 포화 지표 기반 tier0(스케일-투-제로) <-> tier1(상용) 용량 등급 전환 및 히스테리시스 판정 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 트래픽 급증 시 수동 감이 아니라 계측된 p95 지연·요청률·인스턴스 포화도와 히스테리시스 규칙으로
#   tier0 <-> tier1 용량 전환 여부를 결정론적으로 판정해 과소 배치와 불필요한 과금을 모두 방지한다.
# [동작] 입력: 현재 등급(--current-tier) 및 p95 지연·초당 요청 수·최대 동시 인스턴스 지표 ->
#   처리: scale_out / scale_down / hold 히스테리시스 임계치 비교 ->
#   출력: 권장 등급·사유 JSON 또는 요약 텍스트.
# [확인] python3 -B scripts/evaluate_capacity_tier.py --current-tier tier0 --json 및 scripts/test_pipeline_and_reports.py.
# [한계] 실제 Terraform capacity_tier 변경은 사람이 tfvars PR을 승인해 적용하며 자동 apply는 수행하지 않는다.

"""GitOps hysteresis evaluator for basisbook capacity tiers (local-only, tier0, tier1)."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

TIER0_SCALE_OUT_P95_MS = 2500.0
TIER0_SCALE_OUT_RPS = 15.0
TIER0_SCALE_OUT_INSTANCES = 3
TIER1_SCALE_DOWN_P95_MS = 600.0
TIER1_SCALE_DOWN_RPS = 3.0
TIER1_SCALE_DOWN_CONSECUTIVE_DAYS = 14


@dataclass(frozen=True)
class CapacityMetrics:
    """Observed workload metrics used to decide tier transitions."""

    p95_latency_ms: float
    peak_requests_per_second: float
    peak_active_instances: int
    low_utilization_days: int = 0


def evaluate_tier_transition(current_tier: str, metrics: CapacityMetrics) -> dict[str, Any]:
    """Deterministically recommend hold, scale_out, or scale_down with hysteresis protection."""
    normalized_tier = current_tier.strip().lower()
    if normalized_tier not in {"local-only", "tier0", "tier1"}:
        raise ValueError(f"Unsupported capacity tier: {current_tier!r}")

    if normalized_tier == "local-only":
        return {
            "current_tier": normalized_tier,
            "recommended_tier": "local-only",
            "action": "hold",
            "reasons": ["Local-only mode remains active until operator explicitly enables cloud cutover."],
        }

    if normalized_tier == "tier0":
        triggers: list[str] = []
        if metrics.p95_latency_ms > TIER0_SCALE_OUT_P95_MS:
            triggers.append(f"p95 latency {metrics.p95_latency_ms:.1f}ms > {TIER0_SCALE_OUT_P95_MS:.0f}ms")
        if metrics.peak_requests_per_second > TIER0_SCALE_OUT_RPS:
            triggers.append(f"peak RPS {metrics.peak_requests_per_second:.1f} > {TIER0_SCALE_OUT_RPS:.0f}")
        if metrics.peak_active_instances >= TIER0_SCALE_OUT_INSTANCES:
            triggers.append(f"active instances {metrics.peak_active_instances} hit tier0 cap ({TIER0_SCALE_OUT_INSTANCES})")
        if triggers:
            return {
                "current_tier": "tier0",
                "recommended_tier": "tier1",
                "action": "scale_out",
                "reasons": triggers,
            }
        return {
            "current_tier": "tier0",
            "recommended_tier": "tier0",
            "action": "hold",
            "reasons": ["All tier0 scale-to-zero latency and concurrency metrics are within bounds."],
        }

    can_scale_down = (
        metrics.p95_latency_ms <= TIER1_SCALE_DOWN_P95_MS
        and metrics.peak_requests_per_second <= TIER1_SCALE_DOWN_RPS
        and metrics.low_utilization_days >= TIER1_SCALE_DOWN_CONSECUTIVE_DAYS
    )
    if can_scale_down:
        return {
            "current_tier": "tier1",
            "recommended_tier": "tier0",
            "action": "scale_down",
            "reasons": [
                f"Sustained low traffic ({metrics.peak_requests_per_second:.1f} RPS, {metrics.p95_latency_ms:.1f}ms p95) for {metrics.low_utilization_days} days."
            ],
        }
    return {
        "current_tier": "tier1",
        "recommended_tier": "tier1",
        "action": "hold",
        "reasons": ["Hysteresis window or load threshold keeps tier1 active."],
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for capacity tier transition evaluation."""
    parser = argparse.ArgumentParser(description="Evaluate basisbook capacity tier hysteresis transition.")
    parser.add_argument("--current-tier", default="local-only", choices=("local-only", "tier0", "tier1"))
    parser.add_argument("--p95-ms", type=float, default=120.0)
    parser.add_argument("--peak-rps", type=float, default=1.0)
    parser.add_argument("--peak-instances", type=int, default=1)
    parser.add_argument("--low-days", type=int, default=0)
    parser.add_argument("--metrics-json", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    parsed_args = parser.parse_args(argv)

    if parsed_args.metrics_json is not None and parsed_args.metrics_json.is_file():
        loaded = json.loads(parsed_args.metrics_json.read_text(encoding="utf-8"))
        metrics = CapacityMetrics(
            p95_latency_ms=float(loaded.get("p95_latency_ms", parsed_args.p95_ms)),
            peak_requests_per_second=float(loaded.get("peak_requests_per_second", parsed_args.peak_rps)),
            peak_active_instances=int(loaded.get("peak_active_instances", parsed_args.peak_instances)),
            low_utilization_days=int(loaded.get("low_utilization_days", parsed_args.low_days)),
        )
    else:
        metrics = CapacityMetrics(
            p95_latency_ms=parsed_args.p95_ms,
            peak_requests_per_second=parsed_args.peak_rps,
            peak_active_instances=parsed_args.peak_instances,
            low_utilization_days=parsed_args.low_days,
        )

    decision = evaluate_tier_transition(parsed_args.current_tier, metrics)
    if parsed_args.json:
        print(json.dumps(decision, ensure_ascii=False, indent=2))
    else:
        print(
            f"[CAPACITY TIER {decision['action'].upper()}] "
            f"{decision['current_tier']} -> {decision['recommended_tier']} ({'; '.join(decision['reasons'])})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
