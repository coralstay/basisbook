#!/usr/bin/env python3
# ---
# title: scripts.live_pricing
# description: '서울 리전(asia-northeast3) Google Cloud Run v2 · Artifact Registry 단위 원가 시뮬레이터 및 오프라인 $10 예산 한도 검증 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] Infracost 외부 토큰 없이도 서울 리전 Cloud Run v2와 Artifact Registry의 월간 추정 비용을
#   결정론적 Decimal 연산으로 시뮬레이션하고 로컬 유휴($0) · tier0($10 이하) · tier1 전환 비용을 투명하게 비교한다.
# [동작] 입력: --mode idle|tier0|tier1, 요청 수, 응답 시간, 저장 용량 ->
#   처리: 무료 티어 차감 후 vCPU-초 · GiB-초 · 요청 수 · Artifact Registry 스토리지 단가 합산 ->
#   출력: 월간 추정 정가(USD/KRW) 및 예산 한도 통과 판정 JSON/Markdown.
# [확인] python3 -B scripts/live_pricing.py --mode tier0 --json 및 scripts/test_pipeline_and_reports.py.
# [한계] 오프라인 기준 단가는 Google Cloud 서울 리전 공표 기준표 스냅샷이며 환율·단가 개정 시 주기적으로 갱신한다.

"""Seoul-region (asia-northeast3) GCP serverless monthly unit-cost simulator for basisbook."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

# Published asia-northeast3 Cloud Run v2 request-based rates (USD) and free-tier monthly grants
VCPU_SECOND_USD = Decimal("0.0000336")
GIB_SECOND_USD = Decimal("0.0000035")
REQUEST_MILLION_USD = Decimal("0.40")
ARTIFACT_STORAGE_GIB_USD = Decimal("0.10")

FREE_VCPU_SECONDS = Decimal("180000")
FREE_GIB_SECONDS = Decimal("360000")
FREE_REQUESTS = Decimal("2000000")
FREE_ARTIFACT_GIB = Decimal("0.5")

DEFAULT_USD_TO_KRW = Decimal("1450")
TIER0_MONTHLY_CAP_USD = Decimal("10.00")


@dataclass(frozen=True)
class PricingScenario:
    """Monthly workload parameters for serverless cost simulation."""

    mode: str
    monthly_requests: int
    average_duration_ms: int
    vcpu_limit: Decimal
    memory_gib: Decimal
    min_instances: int
    artifact_storage_gib: Decimal


PRESET_SCENARIOS: dict[str, PricingScenario] = {
    "idle": PricingScenario("idle", 0, 0, Decimal("1"), Decimal("0.5"), 0, Decimal("0.0")),
    "tier0": PricingScenario("tier0", 10000, 180, Decimal("1"), Decimal("0.5"), 0, Decimal("1.0")),
    "tier1": PricingScenario("tier1", 500000, 200, Decimal("1"), Decimal("0.5"), 1, Decimal("2.0")),
}


def _round_money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def simulate_monthly_cost(scenario: PricingScenario, *, usd_to_krw: Decimal = DEFAULT_USD_TO_KRW) -> dict[str, Any]:
    """Deterministically compute monthly gross/billable USD and KRW costs after GCP free tier."""
    seconds_per_month = Decimal("2592000")
    request_seconds = (Decimal(scenario.monthly_requests) * Decimal(scenario.average_duration_ms)) / Decimal("1000")
    idle_seconds = Decimal(scenario.min_instances) * seconds_per_month
    total_instance_seconds = request_seconds + idle_seconds

    billable_vcpu_seconds = max(Decimal("0"), total_instance_seconds * scenario.vcpu_limit - FREE_VCPU_SECONDS)
    billable_gib_seconds = max(Decimal("0"), total_instance_seconds * scenario.memory_gib - FREE_GIB_SECONDS)
    billable_requests = max(Decimal("0"), Decimal(scenario.monthly_requests) - FREE_REQUESTS)
    billable_storage_gib = max(Decimal("0"), scenario.artifact_storage_gib - FREE_ARTIFACT_GIB)

    compute_usd = billable_vcpu_seconds * VCPU_SECOND_USD + billable_gib_seconds * GIB_SECOND_USD
    requests_usd = (billable_requests / Decimal("1000000")) * REQUEST_MILLION_USD
    storage_usd = billable_storage_gib * ARTIFACT_STORAGE_GIB_USD
    total_usd = _round_money(compute_usd + requests_usd + storage_usd)
    total_krw = int((total_usd * usd_to_krw).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

    within_tier0_cap = total_usd <= TIER0_MONTHLY_CAP_USD
    return {
        "schema_version": 1,
        "region": "asia-northeast3",
        "mode": scenario.mode,
        "monthly_requests": scenario.monthly_requests,
        "min_instances": scenario.min_instances,
        "artifact_storage_gib": str(scenario.artifact_storage_gib),
        "compute_usd": str(_round_money(compute_usd)),
        "requests_usd": str(_round_money(requests_usd)),
        "storage_usd": str(_round_money(storage_usd)),
        "estimated_monthly_usd": str(total_usd),
        "estimated_monthly_krw": total_krw,
        "tier0_cap_usd": str(TIER0_MONTHLY_CAP_USD),
        "within_tier0_cap": within_tier0_cap,
    }


def render_pricing_markdown(result: dict[str, Any]) -> str:
    """Render monthly cost simulation summary as a compact Markdown table."""
    return "\n".join([
        f"### basisbook 서울 리전 월간 비용 시뮬레이션 (`{result['mode']}`)",
        "",
        "| 항목 | 추정치 |",
        "| :--- | ---: |",
        f"| Cloud Run 컴퓨트 | `${result['compute_usd']} USD` |",
        f"| Cloud Run 요청 | `${result['requests_usd']} USD` |",
        f"| Artifact Registry 저장 | `${result['storage_usd']} USD` |",
        f"| **월 합계 (USD / KRW)** | **`${result['estimated_monthly_usd']} USD` (`{result['estimated_monthly_krw']:,}원`)** |",
        f"| Tier 0 상한 (`$10.00`) 충족 | `{result['within_tier0_cap']}` |",
        "",
    ])


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for Seoul-region serverless monthly cost simulation."""
    parser = argparse.ArgumentParser(description="Simulate basisbook Seoul-region GCP monthly serverless cost.")
    parser.add_argument("--mode", choices=tuple(PRESET_SCENARIOS.keys()), default="idle")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--markdown", action="store_true")
    parsed_args = parser.parse_args(argv)

    result = simulate_monthly_cost(PRESET_SCENARIOS[parsed_args.mode])
    if parsed_args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif parsed_args.markdown:
        print(render_pricing_markdown(result))
    else:
        print(
            f"[LIVE PRICING {result['mode']}] "
            f"monthly=${result['estimated_monthly_usd']} USD ({result['estimated_monthly_krw']:,} KRW) "
            f"within_tier0_cap={result['within_tier0_cap']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
