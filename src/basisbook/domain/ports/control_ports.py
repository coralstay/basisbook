# ---
# title: basisbook.domain.ports.control_ports
# description: '12개 에이전트 제어·문서 연구 계층의 추상 포트(Protocol) 단일 정본'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 채널 게이트웨이, Redis Streams 이벤트 버스, 보안 가드레일, LiteLLM/Gemini 모델 라우터,
#   LangGraph 오케스트레이터, Model Context Protocol 도구, MinIO 오브젝트 저장소, 문서 파서,
#   PostgreSQL 수치 원장, Docker/gVisor 샌드박스, 주장 검증기, Temporal 제어 평면, 관측성·평가 계층의
#   계약 경계를 단일 정본으로 고정한다.
# [동작] 입력: 없음 -> 처리: typing.Protocol 인터페이스 정의 -> 출력: 어댑터 구현체와 온보딩 허브가 참조하는 포트 계약.
# [확인] tests/unit/test_domain_policies.py의 포트 계약 카운트·시그니처 검증 및 scripts/build_site.py --check --strict.
# [한계] 구현 어댑터는 2~4단계에서 adapters/ 하위에 순차적으로 추가한다.

"""Port contracts for all 12 control and research layers of basisbook."""

from __future__ import annotations

from collections.abc import AsyncIterator, Mapping, Sequence
from typing import Any, Protocol

from basisbook.domain.models import (
    CalculationRecord,
    ChannelKind,
    ClaimVerificationReport,
    DocumentSnapshot,
    DraftNumericClaim,
    ExecutionBudgetLimit,
    GuardrailAction,
    ModelTier,
    NumericFactRecord,
)


class ChannelGatewayPort(Protocol):
    """Layer 1: Normalized ingress and streaming egress across web, CLI, and messengers."""

    channel_kind: ChannelKind

    async def publish_stream_event(
        self,
        channel_conversation_id: str,
        event_payload: Mapping[str, Any],
    ) -> None: ...


class EventBusPort(Protocol):
    """Layer 1b: Worker-to-gateway real-time event streaming over Redis Streams."""

    async def publish_run_event(
        self,
        run_id: str,
        event_payload: Mapping[str, Any],
    ) -> str: ...

    async def subscribe_run_events(
        self,
        run_id: str,
        last_seen_event_id: str | None = None,
    ) -> AsyncIterator[Mapping[str, Any]]: ...


class GuardrailPolicyPort(Protocol):
    """Layer 2: Input/tool/output security inspection, PII masking, and RBAC."""

    async def inspect_user_input(
        self,
        tenant_id: str,
        actor_roles: Sequence[str],
        message_text: str,
    ) -> GuardrailAction: ...

    async def inspect_tool_invocation(
        self,
        tenant_id: str,
        actor_roles: Sequence[str],
        tool_name: str,
        tool_arguments: Mapping[str, Any],
    ) -> GuardrailAction: ...


class ModelRouterPort(Protocol):
    """Layer 3: Tiered Gemini routing via LiteLLM with explicit context caching."""

    async def create_context_cache(
        self,
        tenant_id: str,
        model_tier: ModelTier,
        cache_content_blocks: Sequence[str],
        time_to_live_seconds: int,
    ) -> str: ...

    async def generate_completion(
        self,
        tenant_id: str,
        model_tier: ModelTier,
        messages: Sequence[Mapping[str, Any]],
        context_cache_identifier: str | None = None,
        max_output_tokens: int = 2048,
    ) -> Mapping[str, Any]: ...


class GraphOrchestratorPort(Protocol):
    """Layer 4: LangGraph state segment execution with PostgreSQL checkpoints."""

    async def execute_segment(
        self,
        run_id: str,
        thread_id: str,
        tenant_id: str,
        budget_limit: ExecutionBudgetLimit,
    ) -> Mapping[str, Any]: ...


class ToolRegistryPort(Protocol):
    """Layer 5: Model Context Protocol and OpenAPI tool execution with idempotency keys."""

    async def invoke_tool(
        self,
        idempotency_key: str,
        tool_name: str,
        tool_arguments: Mapping[str, Any],
        timeout_seconds: int,
    ) -> Mapping[str, Any]: ...


class ArtifactStorePort(Protocol):
    """Layer 6a: Immutable SHA-256 object storage over MinIO."""

    async def put_immutable_bytes(
        self,
        tenant_id: str,
        content_bytes: bytes,
        media_type: str,
    ) -> tuple[str, str]: ...

    async def get_bytes(
        self,
        tenant_id: str,
        artifact_storage_key: str,
    ) -> bytes: ...


class DocumentIngestionPort(Protocol):
    """Layer 6b: Deterministic parser restricted to CSV/TSV, JSON/JSONL/YAML, and Markdown/TXT (PDF blocked)."""

    async def parse_document(
        self,
        snapshot: DocumentSnapshot,
        raw_document_bytes: bytes,
    ) -> tuple[NumericFactRecord, ...]: ...


class NumericFactLedgerPort(Protocol):
    """Layer 7: Structured PostgreSQL numeric_facts ledger and pgvector hybrid retrieval."""

    async def save_facts(
        self,
        numeric_facts: Sequence[NumericFactRecord],
    ) -> None: ...

    async def query_facts(
        self,
        tenant_id: str,
        entity_names: Sequence[str] = (),
        metric_names: Sequence[str] = (),
    ) -> Sequence[NumericFactRecord]: ...

    async def save_calculation_record(
        self,
        calculation_record: CalculationRecord,
    ) -> None: ...


class SandboxExecutionPort(Protocol):
    """Layer 8: Isolated Docker/gVisor deterministic numerical computation runner."""

    async def execute_isolated(
        self,
        idempotency_key: str,
        source_code: str,
        timeout_seconds: int = 30,
        memory_limit_megabytes: int = 256,
        allow_network_access: bool = False,
    ) -> Mapping[str, Any]: ...


class ClaimVerificationPort(Protocol):
    """Layer 9: Mandatory claim-to-evidence and calculation verifier before response output."""

    async def verify_draft_claims(
        self,
        run_id: str,
        draft_claims: Sequence[DraftNumericClaim],
        available_facts: Sequence[NumericFactRecord],
        available_calculations: Sequence[CalculationRecord],
    ) -> ClaimVerificationReport: ...


class RunControlPlanePort(Protocol):
    """Layer 10: Durable Temporal workflow orchestration with ownership-verified signals."""

    async def start_agent_run(
        self,
        run_id: str,
        thread_id: str,
        tenant_id: str,
        actor_user_id: str,
    ) -> None: ...

    async def submit_approval_decision(
        self,
        run_id: str,
        tenant_id: str,
        actor_user_id: str,
        actor_roles: Sequence[str],
        interrupt_id: str,
        is_approved: bool,
    ) -> None: ...

    async def cancel_agent_run(
        self,
        run_id: str,
        tenant_id: str,
        actor_user_id: str,
        actor_roles: Sequence[str],
        cancellation_reason: str,
    ) -> None: ...


class ObservabilityAuditPort(Protocol):
    """Layer 11: OpenTelemetry, Langfuse, and immutable structured audit logging."""

    async def record_audit_event(
        self,
        run_id: str,
        tenant_id: str,
        actor_user_id: str,
        event_type: str,
        details: Mapping[str, Any],
    ) -> None: ...


class EvaluationHarnessPort(Protocol):
    """Layer 12: Automated golden dataset regression evaluation harness."""

    async def run_golden_suite(
        self,
        suite_name: str,
    ) -> Sequence[Mapping[str, Any]]: ...


PORT_CONTRACTS: tuple[type[Any], ...] = (
    ChannelGatewayPort,
    EventBusPort,
    GuardrailPolicyPort,
    ModelRouterPort,
    GraphOrchestratorPort,
    ToolRegistryPort,
    ArtifactStorePort,
    DocumentIngestionPort,
    NumericFactLedgerPort,
    SandboxExecutionPort,
    ClaimVerificationPort,
    RunControlPlanePort,
    ObservabilityAuditPort,
    EvaluationHarnessPort,
)
