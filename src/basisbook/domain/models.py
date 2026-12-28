# ---
# title: basisbook.domain.models
# description: '근거 추적형 문서 연구·수치 비교·제어 평면의 불변 도메인 값 객체 정의'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 문서 위치 좌표, 구조화 수치 사실, 결정적 계산 기록, 주장 검증 결과, 실행 예산과 접근 제어 정보를
#   불변 값 객체로 고정해 모든 어댑터와 오케스트레이션 계층이 동일한 계약을 공유하게 한다.
# [동작] 입력: 표준 파이썬 원시 타입과 Decimal -> 처리: 불변 dataclass 생성 및 불변식 검증 -> 출력: 타입 안전 도메인 모델.
# [확인] PYTHONPATH=src python3 -B -m unittest discover -s tests/unit -p "test_*.py" -v.
# [한계] JSON 스키마 파싱과 HTTP 직렬화는 게이트웨이 어댑터(Pydantic 2)가 담당한다.

"""Immutable domain value objects for basisbook."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum


class ChannelKind(StrEnum):
    """Supported user ingress channel types."""

    WEB_HTTP = "web_http"
    COMMAND_LINE = "command_line"
    SLACK = "slack"
    DISCORD = "discord"
    TELEGRAM = "telegram"


class RunStatus(StrEnum):
    """Lifecycle states of an agent research run."""

    QUEUED = "queued"
    RUNNING = "running"
    WAITING_FOR_APPROVAL = "waiting_for_approval"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"


class GuardrailAction(StrEnum):
    """Enforcement outcomes returned by security and policy guardrails."""

    ALLOW = "allow"
    MASK_AND_ALLOW = "mask_and_allow"
    REQUIRE_APPROVAL = "require_approval"
    BLOCK = "block"


class ModelTier(StrEnum):
    """Cost and capability tiers for Gemini model routing."""

    EXTRACTION_FAST = "extraction_fast"
    REASONING_HIGH = "reasoning_high"
    MULTIMODAL_VISION = "multimodal_vision"


class InputDataClass(StrEnum):
    """Bounded input data families accepted by basisbook (PDF and binary office formats excluded)."""

    TABULAR = "tabular"
    SEMI_STRUCTURED = "semi_structured"
    UNSTRUCTURED_TEXT = "unstructured_text"


class SupportedDocumentFormat(StrEnum):
    """Strict 7-format allowlist: tabular (2), semi-structured (3), unstructured text (2)."""

    CSV = "csv"
    TSV = "tsv"
    JSON = "json"
    JSONL = "jsonl"
    YAML = "yaml"
    MARKDOWN = "markdown"
    PLAIN_TEXT = "plain_text"


class ClaimVerificationStatus(StrEnum):
    """Verification status of a single numeric claim in a draft report."""

    VERIFIED = "verified"
    UNVERIFIED_MISSING_SOURCE = "unverified_missing_source"
    VALUE_MISMATCH = "value_mismatch"
    BASIS_CONFLICT = "basis_conflict"


@dataclass(frozen=True, slots=True)
class SourceLocation:
    """Exact immutable pointer back to an original CSV/TSV/JSON/JSONL/YAML/Markdown/TXT coordinate."""

    document_id: str
    document_sha256_hex: str
    exact_quote_text: str
    line_number: int | None = None
    json_pointer: str | None = None
    page_number: int | None = None
    sheet_name: str | None = None
    table_identifier: str | None = None
    row_label: str | None = None
    column_label: str | None = None
    bounding_box_coordinates: tuple[float, float, float, float] | None = None


@dataclass(frozen=True, slots=True)
class DocumentSnapshot:
    """Immutable archived document snapshot keyed by content SHA-256."""

    document_id: str
    tenant_id: str
    document_title: str
    media_type: str
    sha256_hex: str
    artifact_storage_key: str
    document_version_label: str
    ingested_at_utc: datetime
    published_on_date: date | None = None


@dataclass(frozen=True, slots=True)
class NumericFactRecord:
    """Structured numerical fact extracted from a document with unit and period metadata."""

    fact_id: str
    tenant_id: str
    metric_name: str
    entity_name: str
    exact_decimal_value: Decimal
    raw_value_text: str
    unit_name: str
    source_location: SourceLocation
    extraction_method: str
    extraction_confidence_ratio: float
    currency_code: str | None = None
    scale_multiplier: Decimal = Decimal("1")
    period_start_date: date | None = None
    period_end_date: date | None = None
    accounting_basis: str | None = None
    footnote_references: tuple[str, ...] = ()

    def normalized_base_decimal(self) -> Decimal:
        """Return exact decimal scaled to base unit (value * scale_multiplier)."""
        return self.exact_decimal_value * self.scale_multiplier


@dataclass(frozen=True, slots=True)
class CalculationRecord:
    """Deterministic sandbox calculation output anchored to input fact IDs and code hash."""

    calculation_id: str
    run_id: str
    description: str
    input_fact_ids: tuple[str, ...]
    executed_python_code: str
    code_sha256_hex: str
    output_metrics: Mapping[str, Decimal]
    output_sha256_hex: str
    executed_at_utc: datetime
    unit_conversion_notes: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class DraftNumericClaim:
    """Numeric claim extracted from a draft report before final publication."""

    claim_text: str
    claimed_decimal_value: Decimal
    claimed_unit_name: str
    referenced_fact_ids: tuple[str, ...] = ()
    referenced_calculation_id: str | None = None
    referenced_metric_key: str | None = None


@dataclass(frozen=True, slots=True)
class VerifiedNumericClaim:
    """Verification verdict for a single numeric claim."""

    claim_text: str
    claimed_decimal_value: Decimal
    claimed_unit_name: str
    status: ClaimVerificationStatus
    linked_fact_ids: tuple[str, ...] = ()
    linked_calculation_ids: tuple[str, ...] = ()
    conflict_warning_text: str | None = None


@dataclass(frozen=True, slots=True)
class ClaimVerificationReport:
    """Aggregated claim verification outcome for a draft report."""

    run_id: str
    is_all_claims_verified: bool
    verified_claims: tuple[VerifiedNumericClaim, ...]
    unverified_claim_count: int
    conflict_warnings: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ExecutionBudgetLimit:
    """Hard ceilings for steps, tokens, cost, and wall-clock execution duration."""

    max_step_count: int
    max_total_tokens: int
    max_cost_usd_micros: int
    max_wall_clock_seconds: int


@dataclass(frozen=True, slots=True)
class ExecutionUsageSnapshot:
    """Observed resource usage during an active run."""

    consumed_step_count: int
    consumed_total_tokens: int
    consumed_cost_usd_micros: int
    elapsed_wall_clock_seconds: int


@dataclass(frozen=True, slots=True)
class RunOwnershipRecord:
    """Ownership metadata enforced before approving or cancelling an active run."""

    run_id: str
    tenant_id: str
    owner_user_id: str
    allowed_approver_roles: tuple[str, ...] = field(default_factory=lambda: ("admin", "approver"))
