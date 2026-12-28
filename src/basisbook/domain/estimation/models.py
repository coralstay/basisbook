# ---
# title: basisbook.domain.estimation.models
# description: '재료비·노무비·경비 가견적 항목, 단가 후보, 가격 결정 정책, 산출 결과 및 시나리오 비교 불변 모델'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 재료·노무·경비 원가 구조와 4종 단가 채택 기준, 부가가치세·포장 단위·환율 정규화, 하한/기준/상한 가견적,
#   승인 사유와 출처 좌표를 불변 값 객체로 고정한다.
# [동작] 입력: 표준 파이썬 타입과 Decimal -> 처리: 불변 dataclass 및 StrEnum 정의 -> 출력: 타입 안전 가견적 모델.
# [확인] tests/unit/test_estimation_engine.py 및 ~/githubs/bin/ruff check.
# [한계] JSON/Excel 직렬화는 외곽 어댑터 계층에서 수행한다.

"""Immutable domain models for the basisbook preliminary cost estimation engine."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import StrEnum

from basisbook.domain.models import SourceLocation


class CostCategory(StrEnum):
    """Universal cost breakdown categories."""

    MATERIAL = "material"
    LABOR = "labor"
    EXPENSE = "expense"


class UnitPriceSelectionStrategy(StrEnum):
    """Supported deterministic strategies for selecting a unit price from candidates."""

    LOWEST_PRICE = "lowest_price"
    MEDIAN_PRICE = "median_price"
    TRIMMED_MEAN_PRICE = "trimmed_mean_price"
    LATEST_ACTUAL_ORDER = "latest_actual_order"
    REFERENCE_RATE_TABLE = "reference_rate_table"


class TaxInclusionMode(StrEnum):
    """Whether a quoted unit price already includes value-added tax."""

    TAX_EXCLUDED = "tax_excluded"
    TAX_INCLUDED = "tax_included"


class EvidenceSourceKind(StrEnum):
    """Origin classification of a unit price candidate."""

    VENDOR_QUOTE = "vendor_quote"
    ACTUAL_ORDER = "actual_order"
    REFERENCE_RATE_TABLE = "reference_rate_table"
    ESTIMATED_FALLBACK = "estimated_fallback"


@dataclass(frozen=True, slots=True)
class UnitPriceCandidate:
    """Single unit price evidence entry extracted from a quote, order, or rate table."""

    candidate_id: str
    vendor_or_source_name: str
    exact_unit_price_decimal: Decimal
    unit_name: str
    currency_code: str
    tax_mode: TaxInclusionMode
    source_kind: EvidenceSourceKind
    source_location: SourceLocation
    package_quantity: Decimal = Decimal("1")
    tax_rate_percent: Decimal = Decimal("10")
    quoted_on_date: date | None = None
    valid_until_date: date | None = None


@dataclass(frozen=True, slots=True)
class EstimateLineRequest:
    """Single requested material, labor, or expense line item to estimate."""

    line_id: str
    category: CostCategory
    item_name: str
    specification: str
    requested_quantity: Decimal
    unit_name: str
    candidates: tuple[UnitPriceCandidate, ...] = ()
    loss_rate_percent: Decimal = Decimal("0")
    minimum_order_quantity: Decimal = Decimal("0")


@dataclass(frozen=True, slots=True)
class PricingPolicy:
    """Explicit pricing criteria governing selection, markups, tax, truncation, and approval."""

    policy_id: str
    policy_name: str
    price_selection_strategy: UnitPriceSelectionStrategy
    quote_reference_date: date
    target_currency_code: str = "KRW"
    indirect_labor_rate_percent: Decimal = Decimal("0")
    overhead_rate_percent: Decimal = Decimal("6")
    profit_rate_percent: Decimal = Decimal("10")
    contingency_rate_percent: Decimal = Decimal("0")
    value_added_tax_rate_percent: Decimal = Decimal("10")
    rounding_unit_decimal: Decimal = Decimal("1000")
    approval_amount_threshold: Decimal | None = None
    exchange_rates_to_target: Mapping[str, Decimal] = field(default_factory=dict)
    unit_conversion_factors: Mapping[tuple[str, str], Decimal] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class NormalizedCandidate:
    """Candidate unit price converted to base unit, target currency, and tax-excluded basis."""

    original_candidate: UnitPriceCandidate
    normalized_unit_price: Decimal
    is_expired: bool
    normalization_notes: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class EstimatedLineResult:
    """Deterministic estimation output for a single line item with full evidence links."""

    line_id: str
    category: CostCategory
    item_name: str
    specification: str
    unit_name: str
    requested_quantity: Decimal
    effective_quantity: Decimal
    selected_unit_price: Decimal
    line_subtotal: Decimal
    lower_bound_subtotal: Decimal
    upper_bound_subtotal: Decimal
    is_grounded: bool
    warning_codes: tuple[str, ...]
    selected_candidate_ids: tuple[str, ...]
    selected_source_locations: tuple[SourceLocation, ...]
    formula_explanation: str


@dataclass(frozen=True, slots=True)
class EstimateSummaryResult:
    """Full preliminary estimate summary with 3-band totals, approval flags, and hash."""

    estimate_id: str
    estimate_title: str
    policy_id: str
    policy_name: str
    price_selection_strategy: UnitPriceSelectionStrategy
    currency_code: str
    material_subtotal: Decimal
    labor_subtotal: Decimal
    expense_subtotal: Decimal
    direct_cost_subtotal: Decimal
    indirect_labor_amount: Decimal
    overhead_amount: Decimal
    profit_amount: Decimal
    contingency_amount: Decimal
    supply_amount_before_tax: Decimal
    value_added_tax_amount: Decimal
    grand_total_amount: Decimal
    lower_bound_grand_total: Decimal
    upper_bound_grand_total: Decimal
    requires_human_approval: bool
    approval_reasons: tuple[str, ...]
    line_results: tuple[EstimatedLineResult, ...]
    calculation_hash_sha256: str


@dataclass(frozen=True, slots=True)
class EstimateLineDiff:
    """Line-level difference between a baseline estimate and an alternative scenario."""

    line_id: str
    item_name: str
    category: CostCategory
    baseline_unit_price: Decimal
    alternative_unit_price: Decimal
    baseline_subtotal: Decimal
    alternative_subtotal: Decimal
    subtotal_delta: Decimal
    subtotal_delta_percent: Decimal | None


@dataclass(frozen=True, slots=True)
class EstimateComparisonDiff:
    """Scenario comparison result between two preliminary estimates."""

    baseline_estimate_id: str
    alternative_estimate_id: str
    baseline_policy_name: str
    alternative_policy_name: str
    baseline_grand_total: Decimal
    alternative_grand_total: Decimal
    grand_total_delta: Decimal
    grand_total_delta_percent: Decimal | None
    line_diffs: tuple[EstimateLineDiff, ...]
