# ---
# title: basisbook.api.app
# description: 'Google Cloud Run v2 서버리스 운영용 FastAPI 앱(보안 헤더·3등급 속도 제한·본문 상한·구조화 로그·가견적/호텔운영/배낭최적화 엔드포인트)'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 순수 도메인 코어(가견적·호텔 운영 USALI 12판·P0/P1 배낭 최적화·7종 입력 형식 정책·규정준수 봉투)를
#   Google Cloud Run v2에서 HTTPS로 즉시 호출·프로브·카나리·블루그린·태그 롤백 검증할 수 있는 경량 API 서버를 제공한다.
# [동작] 입력: HTTP 요청 ->
#   처리: 본문 크기 2 MiB 검사 -> 3등급 토큰 버킷 속도 제한 -> 입구 개인·신용정보 HTTP 422 차단 ->
#   사전 고지(HTTP 428) 게이트 -> Pydantic 2 검증 -> 순수 도메인 엔진 호출 -> ComplianceGuardedArtifact 비우회 포장 ->
#   OWASP 보안 헤더 및 X-Basisbook-Revision(K_REVISION) 주입 -> 구조화 JSON 로그 기록 ->
#   출력: 결정론적 JSON 응답(Decimal 문자열 보존).
# [확인] 컨테이너 pytest/unittest 통합 검증, Cloud Run 라이브 프로브(/, /health, /ready, /api/v1/capabilities).
# [한계] 상태 비저장(stateless) 1단계 운영 API이며, 영속 원장(PostgreSQL/MinIO)은 2단계 어댑터로 확장한다.

"""FastAPI application wiring basisbook pure domain engines for Google Cloud Run v2 deployment."""

from __future__ import annotations

import contextvars
import json
import logging
import os
import time
import uuid
from dataclasses import asdict
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any
from urllib.parse import unquote

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from basisbook.api.privacy_guard import (
    build_privacy_block_response,
    sanitize_validation_error_detail,
    scan_raw_bytes_for_prohibited_data,
)
from basisbook.api.schemas import (
    BudgetOptimizeRequest,
    ClaimVerificationApiRequest,
    EstimateFromFileRequest,
    FactComparisonApiRequest,
    FormatValidationRequest,
    HistoryCompareApiRequest,
    HotelOperationsEstimateRequest,
    MerchandiseQuoteApiRequest,
    MultiFileEstimateCompareApiRequest,
    NumericFactApiSchema,
    ProcurementClassifyBatchRequest,
    ProcurementOptionSchema,
    ReferencePackUpsertApiRequest,
    VenueBundleEstimateApiRequest,
)
from basisbook.api.schemas_analytics import (
    ChannelComparisonApiRequest,
    FinopsSubscriptionAuditApiRequest,
    FnbBanquetApiRequest,
    PartnerSupplierCompareApiRequest,
    QuoteExpiryAuditApiRequest,
    SecurityBaselineApiRequest,
    StabilizedNoiApiRequest,
    VarianceAnalysisApiRequest,
)
from basisbook.api.schemas_field import (
    CapexRankingApiRequest,
    ConstructionLicenseAuditApiRequest,
    ContractorComplianceApiRequest,
    EquipmentLccApiRequest,
    FacilityEnergyBaselineApiRequest,
    FacilityStatutoryAuditApiRequest,
    HeadcountThresholdApiRequest,
    PayrollProjectionApiRequest,
    RegionalOrdinanceApiRequest,
    RemodelingBranchApiRequest,
    ShiftAndDailyWorkerApiRequest,
    TotalProjectCostApiRequest,
)
from basisbook.api.schemas_finance import (
    AcquisitionDueDiligenceApiRequest,
    AcquisitionTaxBranchApiRequest,
    FinancingLeaseAndPgApiRequest,
    InsuranceCompareApiRequest,
    KifrsBridgeApiRequest,
    KoreaFiveTaxesApiRequest,
    MultiMethodValuationApiRequest,
    RefinancingAndBidApiRequest,
    TourismFundCompareApiRequest,
)
from basisbook.api.security import (
    MAX_REQUEST_BODY_BYTES,
    STRICT_API_SECURITY_HEADERS,
    STRICT_UI_SECURITY_HEADERS,
    BoundedTokenBucketLimiter,
    classify_rate_limit_tier,
    extract_client_ip,
    is_workspace_or_static_path,
    verify_api_bearer_token,
)
from basisbook.domain.acquisition_dd import (
    AcquisitionDueDiligenceInput,
    evaluate_acquisition_due_diligence,
)
from basisbook.domain.audit_ledger import (
    DeidentifiedAuditHashLedger,
    query_audit_evidence_hashes,
    record_audit_evidence_entry,
)
from basisbook.domain.budget_optimizer.models import BudgetRequestItem, ItemValueScores, ProcurementOption
from basisbook.domain.budget_optimizer.optimizer import (
    optimize_budget_allocation,
    render_budget_plan_markdown,
)
from basisbook.domain.channel_revenue import (
    ChannelInputMetrics,
    compare_distribution_channels,
)
from basisbook.domain.commerce import (
    COMMERCE_PRODUCT_CATALOG,
    LINKED_VENUE_CATALOG,
    MerchandiseQuoteRequest,
    SettlementAccountingModel,
    SpatialChannel,
    TargetAudience,
    VenueBundleEstimateRequest,
    VenueBundleItemRequest,
    VenueOwnership,
    WeatherExposure,
    evaluate_merchandise_quote,
    evaluate_venue_bundle_estimate,
    render_commerce_bundle_markdown,
)
from basisbook.domain.compliance import (
    AI_DISCLOSURE_DETERMINISTIC_TEXT,
    ARITHMETIC_SCOPE_TEXT,
    CURRENT_NOTICE_VERSION,
    FORBIDDEN_STATUTORY_TITLES,
    STANDARD_DISCLAIMER_TEXT,
    STATUTORY_PROFESSION_REGISTRY,
    ForbiddenStatutoryTitleError,
    HighImpactAiProhibitedError,
    HighImpactAiUseCase,
    validate_non_high_impact_ai_usage,
    verify_notice_acknowledgment,
    wrap_compliance_guarded_artifact,
)
from basisbook.domain.estimation.engine import compare_estimates, compute_preliminary_estimate
from basisbook.domain.estimation.expiry import QuoteExpiryCandidate, audit_candidate_quote_expiry
from basisbook.domain.estimation.formatter import render_estimate_markdown
from basisbook.domain.estimation.models import (
    CostCategory,
    EstimateLineRequest,
    PricingPolicy,
    UnitPriceSelectionStrategy,
)
from basisbook.domain.expenditure_taxonomy import (
    STANDARD_EXPENDITURE_CATALOG,
    RawPurchaseRequest,
    classify_and_split_requests,
    render_classification_report_markdown,
)
from basisbook.domain.expenditure_taxonomy.three_track import (
    ThreeTrackPurchaseInput,
    classify_three_track_and_structured_p0,
)
from basisbook.domain.facility_mgmt import (
    BuildingFacilityProfile,
    CapexCandidateProject,
    EnergyMonthlyReading,
    EquipmentLccInput,
    audit_statutory_facility_obligations,
    compare_equipment_lifecycle_cost,
    forecast_seasonal_energy_baseline,
    rank_multiyear_capex_projects,
)
from basisbook.domain.fnb_banquet import (
    FnbBanquetEstimateRequest,
    evaluate_fnb_and_banquet_estimate,
)
from basisbook.domain.hotel_operations.engine import estimate_hotel_monthly_operations
from basisbook.domain.hotel_operations.formatter import format_hotel_operations_markdown
from basisbook.domain.hotel_operations.models import HotelPropertyProfile
from basisbook.domain.hotel_operations.stabilized_noi import (
    NonRecurringAdjustmentItem,
    UsaliAnnualNoiInput,
    compute_annual_stabilized_noi,
)
from basisbook.domain.ingestion.deterministic_parsers import parse_unit_price_candidates_from_bytes
from basisbook.domain.it_finops import (
    SecurityBaselineItem,
    SubscriptionLineInput,
    audit_it_subscriptions,
    evaluate_security_and_training_baseline,
)
from basisbook.domain.labor_hr_kr import (
    AnonymousWageGroupInput,
    ContractorComplianceInput,
    HeadcountThresholdInput,
    ShiftAndDailyWorkerInput,
    audit_outsourcing_dispatch_risk,
    audit_shift_e9_and_daily_workers,
    evaluate_headcount_thresholds_and_levy,
    project_korea_payroll_2026_to_2033,
)
from basisbook.domain.models import (
    CalculationRecord,
    DraftNumericClaim,
    NumericFactRecord,
    SourceLocation,
)
from basisbook.domain.partner_packages import (
    PartnerSupplierOption,
    compare_partner_suppliers,
)
from basisbook.domain.policies.claim_verification_policy import verify_numeric_claims
from basisbook.domain.policies.comparison_policy import (
    detect_conflicting_facts,
    evaluate_comparison_compatibility,
)
from basisbook.domain.policies.input_format_policy import (
    ALLOWED_EXTENSION_REGISTRY,
    UnsupportedDocumentFormatError,
    evaluate_document_format,
)
from basisbook.domain.remodeling_permit import (
    ConstructionLicenseAuditInput,
    RegionalOrdinanceInput,
    RemodelingBranchInput,
    TotalProjectCostInput,
    audit_construction_overhead_and_license,
    classify_remodeling_permit_branch,
    estimate_permitting_and_total_project_cost,
    evaluate_regional_ordinance_and_site_risks,
)
from basisbook.domain.tax_accounting_kr import (
    AcquisitionTaxBranchInput,
    KifrsBridgeInput,
    KoreaFiveTaxesInput,
    build_kifrs_eight_standards_bridge,
    evaluate_acquisition_tax_six_branches,
    simulate_korea_five_taxes,
)
from basisbook.domain.treasury_insurance import (
    FinancingLeaseAndPgInput,
    InsuranceProgramQuote,
    TourismFundCompareInput,
    compare_financing_lease_and_pg,
    compare_insurance_programs,
    compare_tourism_fund_vs_market_loan,
)
from basisbook.domain.valuation import (
    MultiMethodValuationInput,
    RefinancingAndBidInput,
    evaluate_refinancing_and_target_irr_bid,
    simulate_multi_method_valuation,
)
from basisbook.domain.variance_analytics import (
    VarianceLineInput,
    analyze_budget_vs_actual_variance,
)
from basisbook.ref_packs import (
    ReferencePackEntry,
    ReferencePackStatus,
    audit_all_reference_packs,
    resolve_reference_pack,
)
from basisbook.storage import (
    LocalSqliteDatabase,
    SqliteAuditHashLedger,
)

APP_VERSION = "0.1.0"
DEFAULT_DATA_EFFECTIVE_DATE = "2026-09-01"
WEB_ASSETS_DIR = Path(__file__).resolve().parent.parent / "web"
COMPUTE_COMPLIANCE_PATHS: frozenset[str] = frozenset({
    "/api/v1/estimates/from-file",
    "/api/v1/estimates/compare-files",
    "/api/v1/estimates/expiry-audit",
    "/api/v1/estimates/variance",
    "/api/v1/facts/compare",
    "/api/v1/claims/verify",
    "/api/v1/hotel/operations/estimate",
    "/api/v1/hotel/operations/stabilized-noi",
    "/api/v1/hotel/fnb/estimate",
    "/api/v1/hotel/channels/net-revpar",
    "/api/v1/partners/supplier-compare",
    "/api/v1/finops/subscription-audit",
    "/api/v1/finops/security-baseline",
    "/api/v1/labor/payroll-projection",
    "/api/v1/labor/shift-and-contractor-audit",
    "/api/v1/labor/headcount-thresholds",
    "/api/v1/labor/contractor-compliance",
    "/api/v1/facility/statutory-audit",
    "/api/v1/facility/lcc-compare",
    "/api/v1/facility/energy-baseline",
    "/api/v1/facility/capex-ranking",
    "/api/v1/permitting/total-project-cost",
    "/api/v1/permitting/regional-ordinance",
    "/api/v1/remodeling/overhead-and-license-audit",
    "/api/v1/permitting/remodeling-branch",
    "/api/v1/treasury/insurance-compare",
    "/api/v1/treasury/financing-and-pg-compare",
    "/api/v1/treasury/tourism-fund-compare",
    "/api/v1/valuation/simulate",
    "/api/v1/valuation/refinancing-and-bid",
    "/api/v1/tax/korea-five-taxes",
    "/api/v1/tax/acquisition-tax-branches",
    "/api/v1/accounting/kifrs-bridge",
    "/api/v1/acquisition/due-diligence",
    "/api/v1/budget/optimize",
    "/api/v1/procurement/classify",
    "/api/v1/commerce/merchandise/estimate",
    "/api/v1/commerce/bundle/estimate",
})
_logger = logging.getLogger("basisbook.api")
logging.basicConfig(level=logging.INFO, format="%(message)s")
_active_audit_context: contextvars.ContextVar[
    tuple[str, str, DeidentifiedAuditHashLedger, LocalSqliteDatabase, str, dict[str, Any]] | None
] = contextvars.ContextVar("_active_audit_context", default=None)


def _extract_active_social_pack_overrides(
    local_database: LocalSqliteDatabase,
    reference_date: date,
) -> tuple[dict[str, Decimal], list[dict[str, str]]]:
    overrides: dict[str, Decimal] = {}
    applied: list[dict[str, str]] = []
    packs = local_database.list_reference_packs()
    for pack in packs:
        if pack.domain_key != "labor_hr_kr":
            continue
        lookup = resolve_reference_pack(pack.pack_id, reference_date, packs=packs)
        if lookup.status not in {ReferencePackStatus.ACTIVE, ReferencePackStatus.EXPIRING_SOON}:
            continue
        for key in (
            "national_pension_employer_rate",
            "health_insurance_employer_rate",
            "long_term_care_ratio_of_health",
        ):
            raw_val = pack.payload.get(key)
            if raw_val is not None:
                overrides[key] = Decimal(str(raw_val))
        applied.append({
            "pack_id": pack.pack_id,
            "version": pack.version,
            "pack_sha256_hex": lookup.pack_sha256_hex,
        })
    return overrides, applied


def _extract_active_municipal_pack_overrides(
    local_database: LocalSqliteDatabase,
    reference_date: date,
) -> tuple[dict[str, dict[str, Decimal | str]], list[dict[str, str]]]:
    custom_packs: dict[str, dict[str, Decimal | str]] = {}
    applied: list[dict[str, str]] = []
    packs = local_database.list_reference_packs()
    for pack in packs:
        if not pack.pack_id.startswith("kr_municipal_ordinance_"):
            continue
        lookup = resolve_reference_pack(pack.pack_id, reference_date, packs=packs)
        if lookup.status not in {ReferencePackStatus.ACTIVE, ReferencePackStatus.EXPIRING_SOON}:
            continue
        municipality_token = pack.pack_id.removeprefix("kr_municipal_ordinance_").split("_", 1)[0].upper()
        sewerage_raw = pack.payload.get("sewerage_unit_fee_krw_per_ton") or pack.payload.get("sewerage_krw_per_ton")
        parking_raw = pack.payload.get("parking_sqm_per_slot")
        if sewerage_raw is None or parking_raw is None:
            continue
        cap_raw = pack.payload.get("converted_deposit_protection_cap_krw", "540000000")
        custom_packs[municipality_token] = {
            "name_ko": f"{pack.authority_name} ({pack.version} SQLite 팩)",
            "sewerage_krw_per_ton": Decimal(str(sewerage_raw)),
            "parking_sqm_per_slot": Decimal(str(parking_raw)),
            "converted_deposit_protection_cap_krw": Decimal(str(cap_raw)),
        }
        applied.append({
            "pack_id": pack.pack_id,
            "version": pack.version,
            "pack_sha256_hex": lookup.pack_sha256_hex,
        })
    return custom_packs, applied


def _to_domain_numeric_fact(schema: NumericFactApiSchema) -> NumericFactRecord:
    return NumericFactRecord(
        fact_id=schema.fact_id,
        tenant_id=schema.tenant_id,
        metric_name=schema.metric_name,
        entity_name=schema.entity_name,
        exact_decimal_value=schema.exact_decimal_value,
        raw_value_text=str(schema.exact_decimal_value),
        unit_name=schema.unit_name,
        currency_code=schema.currency_code,
        scale_multiplier=schema.scale_multiplier,
        period_start_date=schema.period_start_date,
        period_end_date=schema.period_end_date,
        accounting_basis=schema.accounting_basis,
        source_location=SourceLocation(
            document_id=schema.document_id,
            document_sha256_hex="0" * 64,
            exact_quote_text=schema.exact_quote_text or f"{schema.metric_name}={schema.exact_decimal_value}",
        ),
        extraction_method="api_structured_input",
        extraction_confidence_ratio=1.0,
    )


def _serialize_json_safe(value: Any) -> Any:
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, dict):
        return {str(key): _serialize_json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_serialize_json_safe(item) for item in value]
    if hasattr(value, "value"):
        return value.value
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


def _to_procurement_option(schema: ProcurementOptionSchema) -> ProcurementOption:
    return ProcurementOption(
        option_id=schema.option_id,
        option_label=schema.option_label,
        total_cost_krw=schema.total_cost_krw,
        value_multiplier=schema.value_multiplier,
        is_grounded=schema.is_grounded,
    )


def _build_domain_budget_items(payload: BudgetOptimizeRequest) -> tuple[BudgetRequestItem, ...]:
    return tuple(
        BudgetRequestItem(
            request_id=item.request_id,
            department=item.department,
            domain_scope=item.domain_scope,
            title=item.title,
            value_scores=ItemValueScores(
                financial_impact_score=item.financial_impact_score,
                guest_experience_score=item.guest_experience_score,
                seasonal_urgency_score=item.seasonal_urgency_score,
                supply_risk_score=item.supply_risk_score,
            ),
            mandatory_justification=item.mandatory_justification,
            mandatory_evidence_summary=item.mandatory_evidence_summary,
            minimum_mandatory_option=(
                _to_procurement_option(item.minimum_mandatory_option)
                if item.minimum_mandatory_option is not None
                else None
            ),
            discretionary_options=tuple(_to_procurement_option(opt) for opt in item.discretionary_options),
            uncertainty_penalty_points=item.uncertainty_penalty_points,
        )
        for item in payload.items
    )


def _apply_security_headers(response: Response, request_path: str, k_revision: str, request_id: str, remaining: int) -> None:
    security_headers = (
        STRICT_UI_SECURITY_HEADERS if is_workspace_or_static_path(request_path) else STRICT_API_SECURITY_HEADERS
    )
    for header_name, header_value in security_headers.items():
        if request_path == "/docs" and header_name == "Content-Security-Policy":
            continue
        response.headers[header_name] = header_value
    response.headers["X-Basisbook-Revision"] = k_revision
    response.headers["X-Request-Id"] = request_id
    response.headers["X-RateLimit-Remaining"] = str(remaining)


def _base_error_headers(k_revision: str, request_id: str) -> dict[str, str]:
    return {**STRICT_API_SECURITY_HEADERS, "X-Basisbook-Revision": k_revision, "X-Request-Id": request_id}


async def _check_ingress_body_and_privacy(
    request: Request, k_revision: str, request_id: str
) -> Response | None:
    if request.method.upper() not in {"POST", "PUT", "PATCH"}:
        return None
    raw_body = await request.body()
    if len(raw_body) > MAX_REQUEST_BODY_BYTES:
        return JSONResponse(
            status_code=413,
            content={"error": "payload_too_large", "max_bytes": MAX_REQUEST_BODY_BYTES},
            headers=_base_error_headers(k_revision, request_id),
        )
    privacy_report = scan_raw_bytes_for_prohibited_data(raw_body)
    if not privacy_report.is_clean:
        return JSONResponse(
            status_code=422,
            content=build_privacy_block_response(privacy_report),
            headers=_base_error_headers(k_revision, request_id),
        )
    return _check_high_impact_ai_ingress(raw_body, k_revision, request_id)


def _extract_json_or_raw_text(raw_body: bytes) -> str:
    decoded_text = raw_body.decode("utf-8", errors="ignore")
    try:
        parsed = json.loads(decoded_text)
    except json.JSONDecodeError:
        return decoded_text
    return decoded_text + "\n" + json.dumps(parsed, ensure_ascii=False)


def _check_high_impact_ai_ingress(
    raw_body: bytes, k_revision: str, request_id: str
) -> Response | None:
    if not raw_body:
        return None
    normalized_text = _extract_json_or_raw_text(raw_body)
    try:
        validate_non_high_impact_ai_usage(free_text_context=normalized_text)
    except HighImpactAiProhibitedError as prohibited_error:
        return JSONResponse(
            status_code=422,
            content={
                "error": "high_impact_ai_prohibited",
                "prohibited_use_case": prohibited_error.prohibited_use_case,
                "statutory_basis": "KR_AI_BASIC_ACT_ART_2_4",
                "message": (
                    "Individual hiring, performance evaluation, termination, and personal loan "
                    "underwriting decisions are permanently out of scope."
                ),
            },
            headers=_base_error_headers(k_revision, request_id),
        )
    return None


def _check_api_authentication(request: Request, k_revision: str, request_id: str) -> Response | None:
    configured_token = os.environ.get("BASISBOOK_API_TOKEN", "")
    require_auth = os.environ.get("BASISBOOK_REQUIRE_AUTH", "false").strip().lower() == "true"
    is_allowed, status_code, reason_code = verify_api_bearer_token(
        request.url.path,
        request.headers.get("authorization"),
        request.headers.get("x-api-key"),
        configured_token,
        require_auth=require_auth,
    )
    if is_allowed:
        return None
    headers = _base_error_headers(k_revision, request_id)
    if status_code == 401:
        headers["WWW-Authenticate"] = "Bearer"
    return JSONResponse(status_code=status_code, content={"error": reason_code.lower()}, headers=headers)


def _is_notice_ack_enforced() -> bool:
    explicit_setting = os.environ.get("BASISBOOK_REQUIRE_NOTICE_ACK", "").strip().lower()
    if explicit_setting in {"true", "1", "yes"}:
        return True
    if explicit_setting in {"false", "0", "no"}:
        return False
    return os.environ.get("BASISBOOK_ENVIRONMENT", "dev").strip().lower() == "prod"


def _check_notice_ack_gate(request: Request, k_revision: str, request_id: str) -> Response | None:
    if request.url.path not in COMPUTE_COMPLIANCE_PATHS:
        return None
    if not _is_notice_ack_enforced():
        return None
    acknowledged = request.headers.get("x-basisbook-notice-ack", "").strip().lower() == "true"
    notice_version = request.headers.get("x-basisbook-notice-version", "").strip()
    decision = verify_notice_acknowledgment(notice_acknowledged=acknowledged, notice_version=notice_version)
    if not decision.is_acknowledged:
        return JSONResponse(
            status_code=decision.http_status_if_blocked,
            content={
                "error": decision.reason_code,
                "required_notice_version": decision.required_notice_version,
                "notice_endpoint": "/api/v1/compliance/notice",
            },
            headers=_base_error_headers(k_revision, request_id),
        )
    return None


def _wrap_compute_response(
    domain_key: str, payload: dict[str, Any], *, data_effective_date: str = DEFAULT_DATA_EFFECTIVE_DATE
) -> dict[str, Any]:
    try:
        artifact = wrap_compliance_guarded_artifact(
            domain_key=domain_key,
            payload=payload,
            data_effective_date=data_effective_date,
        )
    except ForbiddenStatutoryTitleError as compliance_error:
        raise HTTPException(
            status_code=422,
            detail={"error": "forbidden_statutory_title", "count": len(compliance_error.detected_titles)},
        ) from compliance_error
    audit_context = _active_audit_context.get()
    if audit_context is not None:
        request_id, route_path, audit_ledger, local_database, scenario_name, parsed_input_payload = audit_context
        record_audit_evidence_entry(
            audit_ledger,
            request_id=request_id,
            domain_key=domain_key,
            route_path=route_path,
            notice_version=artifact.compliance.notice_version,
            data_effective_date=artifact.compliance.data_effective_date,
            artifact_sha256_hex=artifact.compliance.artifact_sha256_hex,
        )
        local_database.record_calculation_run(
            request_id=request_id,
            domain_key=domain_key,
            route_path=route_path,
            notice_version=artifact.compliance.notice_version,
            data_effective_date=artifact.compliance.data_effective_date,
            artifact_sha256_hex=artifact.compliance.artifact_sha256_hex,
            payload_summary=artifact.payload,
            scenario_name=scenario_name,
            input_payload=parsed_input_payload,
        )
    return {**artifact.payload, "compliance": _serialize_json_safe(asdict(artifact.compliance))}


async def _read_json_input_payload(request: Request) -> dict[str, Any]:
    if request.method not in {"POST", "PUT", "PATCH"}:
        return {}
    raw_request_body = await request.body()
    if not raw_request_body:
        return {}
    try:
        loaded_json = json.loads(raw_request_body.decode("utf-8", errors="ignore"))
        return loaded_json if isinstance(loaded_json, dict) else {}
    except ValueError:
        return {}


def _register_defense_middleware(
    application: FastAPI,
    limiter: BoundedTokenBucketLimiter,
    audit_ledger: DeidentifiedAuditHashLedger,
    local_database: LocalSqliteDatabase,
) -> None:
    @application.middleware("http")
    async def defense_and_observability_middleware(request: Request, call_next: Any) -> Response:
        started_at = time.perf_counter()
        request_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:16]
        k_revision = os.environ.get("K_REVISION", "local-dev")

        content_length_raw = request.headers.get("content-length")
        if content_length_raw and content_length_raw.isdigit() and int(content_length_raw) > MAX_REQUEST_BODY_BYTES:
            return JSONResponse(
                status_code=413,
                content={"error": "payload_too_large", "max_bytes": MAX_REQUEST_BODY_BYTES},
                headers=_base_error_headers(k_revision, request_id),
            )

        client_ip = extract_client_ip(
            request.headers.get("x-forwarded-for"),
            request.client.host if request.client else None,
        )
        tier = classify_rate_limit_tier(request.method, request.url.path)
        decision = limiter.check_and_consume(client_ip, tier)
        if not decision.allowed:
            return JSONResponse(
                status_code=429,
                content={"error": "rate_limit_exceeded", "tier": decision.tier_name},
                headers={
                    **_base_error_headers(k_revision, request_id),
                    "Retry-After": str(decision.retry_after_seconds),
                },
            )

        auth_blocked = _check_api_authentication(request, k_revision, request_id)
        if auth_blocked is not None:
            return auth_blocked
        blocked_response = await _check_ingress_body_and_privacy(request, k_revision, request_id)
        if blocked_response is not None:
            return blocked_response
        notice_blocked = _check_notice_ack_gate(request, k_revision, request_id)
        if notice_blocked is not None:
            return notice_blocked

        parsed_input_payload = await _read_json_input_payload(request)
        scenario_name = unquote(request.headers.get("x-basisbook-scenario-name", "").strip())[:120]

        context_token = _active_audit_context.set(
            (request_id, request.url.path, audit_ledger, local_database, scenario_name, parsed_input_payload)
        )
        try:
            response: Response = await call_next(request)
        finally:
            _active_audit_context.reset(context_token)
        _apply_security_headers(response, request.url.path, k_revision, request_id, decision.remaining_tokens)
        latency_millis = round((time.perf_counter() - started_at) * 1000, 2)
        _logger.info(
            json.dumps(
                {
                    "severity": "ERROR" if response.status_code >= 500 else "INFO",
                    "event": "http_request",
                    "request_id": request_id,
                    "k_revision": k_revision,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "latency_ms": latency_millis,
                    "rate_tier": tier,
                },
                ensure_ascii=False,
            )
        )
        return response


def _register_system_routes(application: FastAPI, local_database: LocalSqliteDatabase) -> None:
    @application.get("/")
    def get_root() -> dict[str, Any]:
        db_status = local_database.get_database_status()
        return {
            "service": "basisbook-api",
            "version": APP_VERSION,
            "environment": os.environ.get("BASISBOOK_ENVIRONMENT", "dev"),
            "k_revision": os.environ.get("K_REVISION", "local-dev"),
            "pdf_supported": False,
            "allowed_extensions": sorted(ALLOWED_EXTENSION_REGISTRY.keys()),
            "database": _serialize_json_safe(asdict(db_status)),
            "workspaces": {
                "hub": "/hub",
                "shop": "/shop",
                "ops": "/ops",
                "partner": "/partner",
                "audit": "/audit",
            },
            "onboarding_hub_url": "https://coralstay.github.io/basisbook/",
        }

    @application.get("/health")
    def get_health() -> dict[str, str]:
        return {"status": "ok", "k_revision": os.environ.get("K_REVISION", "local-dev")}

    @application.get("/ready")
    def get_ready() -> dict[str, str]:
        return {"status": "ready", "k_revision": os.environ.get("K_REVISION", "local-dev")}

    @application.get("/api/v1/capabilities")
    def get_capabilities() -> dict[str, Any]:
        db_status = local_database.get_database_status()
        return {
            "service": "basisbook-api",
            "version": APP_VERSION,
            "k_revision": os.environ.get("K_REVISION", "local-dev"),
            "database": _serialize_json_safe(asdict(db_status)),
            "input_policy": {
                "pdf_blocked": True,
                "tabular_formats": ["csv", "tsv"],
                "semi_structured_formats": ["json", "jsonl", "yaml"],
                "unstructured_text_formats": ["markdown", "plain_text"],
            },
            "standards": [
                "USALI 12th Revised Edition (2026)",
                "Korea Tourism Organization 1-5 Star Hotel Rating Criteria (2026)",
                "KDCA Legionella Control Guidelines (2026)",
                "Korea Minimum Wage 10,320 KRW & 2026 Employer Social Insurance",
                "CAK 2026 H2 Construction Labor Rates & PPS 2026 Building Overhead",
            ],
        }


def _register_domain_routes(application: FastAPI, local_database: LocalSqliteDatabase) -> None:
    @application.post("/api/v1/formats/validate")
    def post_validate_format(payload: FormatValidationRequest) -> dict[str, Any]:
        decision = evaluate_document_format(payload.filename)
        return _serialize_json_safe(asdict(decision))

    @application.post("/api/v1/estimates/from-file")
    def post_estimate_from_file(payload: EstimateFromFileRequest) -> dict[str, Any]:
        try:
            bundle = parse_unit_price_candidates_from_bytes(payload.filename, payload.raw_text.encode())
            if not bundle.candidates:
                raise HTTPException(status_code=422, detail="No unit price candidate rows extracted from input file")
            policy = PricingPolicy(
                policy_id="POL-API",
                policy_name=f"API-{payload.price_selection_strategy.value}",
                price_selection_strategy=payload.price_selection_strategy,
                quote_reference_date=payload.quote_reference_date,
                overhead_rate_percent=payload.overhead_rate_percent,
                profit_rate_percent=payload.profit_rate_percent,
                value_added_tax_rate_percent=payload.value_added_tax_rate_percent,
                rounding_unit_decimal=payload.rounding_unit_decimal,
                exchange_rates_to_target=payload.exchange_rates_to_target,
            )
            line_request = EstimateLineRequest(
                line_id=payload.line_id,
                category=payload.category,
                item_name=payload.item_name,
                specification=payload.specification,
                requested_quantity=payload.requested_quantity,
                unit_name=payload.unit_name,
                candidates=bundle.candidates,
                loss_rate_percent=payload.loss_rate_percent,
                minimum_order_quantity=payload.minimum_order_quantity,
            )
            summary = compute_preliminary_estimate(
                estimate_id=payload.estimate_id,
                estimate_title=payload.estimate_title,
                line_requests=(line_request,),
                pricing_policy=policy,
            )
            return _wrap_compute_response(
                "estimation",
                {
                    "document_sha256_hex": bundle.document_sha256_hex,
                    "document_format": bundle.document_format.value,
                    "candidate_count": len(bundle.candidates),
                    "summary": _serialize_json_safe(asdict(summary)),
                    "markdown": render_estimate_markdown(summary),
                },
                data_effective_date=payload.quote_reference_date.isoformat(),
            )
        except UnsupportedDocumentFormatError as format_error:
            raise HTTPException(status_code=415, detail=str(format_error)) from format_error
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/hotel/operations/estimate")
    def post_hotel_operations_estimate(payload: HotelOperationsEstimateRequest) -> dict[str, Any]:
        try:
            profile = HotelPropertyProfile(**payload.model_dump())
            rate_overrides, applied_packs = _extract_active_social_pack_overrides(local_database, date.today())
            estimate = estimate_hotel_monthly_operations(profile, payroll_rate_overrides=rate_overrides)
            return _wrap_compute_response(
                "hotel_operations",
                {
                    "estimate": _serialize_json_safe(asdict(estimate)),
                    "applied_reference_packs": applied_packs,
                    "markdown": format_hotel_operations_markdown(estimate),
                },
            )
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/budget/optimize")
    def post_budget_optimize(payload: BudgetOptimizeRequest) -> dict[str, Any]:
        try:
            plan = optimize_budget_allocation(
                plan_id=payload.plan_id,
                plan_title=payload.plan_title,
                total_budget_krw=payload.total_budget_krw,
                request_items=_build_domain_budget_items(payload),
                budget_bucket_krw=payload.budget_bucket_krw,
            )
            return _wrap_compute_response(
                "budget_optimizer",
                {
                    "plan": _serialize_json_safe(asdict(plan)),
                    "markdown": render_budget_plan_markdown(plan),
                },
            )
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _register_taxonomy_routes(application: FastAPI) -> None:
    @application.get("/api/v1/taxonomy/catalog")
    def get_taxonomy_catalog() -> dict[str, Any]:
        return {
            "total_items": len(STANDARD_EXPENDITURE_CATALOG),
            "items": [_serialize_json_safe(asdict(entry)) for entry in STANDARD_EXPENDITURE_CATALOG],
        }

    @application.post("/api/v1/procurement/classify")
    def post_classify_procurement(payload: ProcurementClassifyBatchRequest) -> dict[str, Any]:
        try:
            raw_requests = tuple(RawPurchaseRequest(**item.model_dump()) for item in payload.requests)
            report = classify_and_split_requests(raw_requests)
            three_track_inputs = tuple(
                ThreeTrackPurchaseInput(
                    request_id=req.request_id,
                    title=req.title,
                    description=req.description,
                    estimated_amount_krw=req.estimated_amount_krw,
                    requests_p0_mandatory=(
                        req.requested_priority is not None and req.requested_priority.value == "P0_mandatory"
                    ),
                )
                for req in raw_requests
            )
            three_track_report = classify_three_track_and_structured_p0(three_track_inputs)
            return _wrap_compute_response(
                "expenditure_taxonomy",
                {
                    "report": _serialize_json_safe(asdict(report)),
                    "three_track_report": _serialize_json_safe(asdict(three_track_report)),
                    "markdown": render_classification_report_markdown(report),
                },
            )
        except (KeyError, ValueError) as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _register_commerce_routes(application: FastAPI) -> None:
    @application.get("/api/v1/commerce/catalog")
    def get_commerce_catalog() -> dict[str, Any]:
        return {
            "commerce_categories": [_serialize_json_safe(asdict(entry)) for entry in COMMERCE_PRODUCT_CATALOG],
            "venue_categories": [_serialize_json_safe(asdict(entry)) for entry in LINKED_VENUE_CATALOG],
            "orthogonal_attributes": {
                "ownership": [item.value for item in VenueOwnership],
                "settlement_model": [item.value for item in SettlementAccountingModel],
                "spatial_channel": [item.value for item in SpatialChannel],
                "weather_exposure": [item.value for item in WeatherExposure],
                "audience": [item.value for item in TargetAudience],
            },
        }

    @application.post("/api/v1/commerce/merchandise/estimate")
    def post_commerce_merchandise_estimate(payload: MerchandiseQuoteApiRequest) -> dict[str, Any]:
        try:
            quote_request = MerchandiseQuoteRequest(**payload.model_dump())
            result = evaluate_merchandise_quote(quote_request)
            return _wrap_compute_response(
                "commerce",
                {"quote": _serialize_json_safe(asdict(result))},
            )
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/commerce/bundle/estimate")
    def post_commerce_bundle_estimate(payload: VenueBundleEstimateApiRequest) -> dict[str, Any]:
        try:
            bundle_request = VenueBundleEstimateRequest(
                bundle_id=payload.bundle_id,
                bundle_title=payload.bundle_title,
                audience=payload.audience,
                merchandise_items=tuple(MerchandiseQuoteRequest(**item.model_dump()) for item in payload.merchandise_items),
                venue_items=tuple(VenueBundleItemRequest(**item.model_dump()) for item in payload.venue_items),
                bundle_discount_percent=payload.bundle_discount_percent,
            )
            result = evaluate_venue_bundle_estimate(bundle_request)
            return _wrap_compute_response(
                "commerce",
                {
                    "bundle": _serialize_json_safe(asdict(result)),
                    "markdown": render_commerce_bundle_markdown(result),
                },
            )
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _serve_workspace_html(filename: str) -> FileResponse:
    target_path = WEB_ASSETS_DIR / filename
    if not target_path.is_file():
        raise HTTPException(status_code=404, detail="Workspace page not found")
    return FileResponse(target_path, media_type="text/html; charset=utf-8")


def _register_workspace_routes(application: FastAPI) -> None:
    if WEB_ASSETS_DIR.is_dir():
        application.mount("/static", StaticFiles(directory=str(WEB_ASSETS_DIR)), name="static")

    @application.get("/hub")
    def get_local_hub_workspace() -> FileResponse:
        return _serve_workspace_html("hub.html")

    @application.get("/shop")
    def get_customer_shop_workspace() -> FileResponse:
        return _serve_workspace_html("shop.html")

    @application.get("/ops")
    def get_internal_ops_workspace() -> FileResponse:
        return _serve_workspace_html("ops.html")

    @application.get("/partner")
    def get_linked_venue_partner_workspace() -> FileResponse:
        return _serve_workspace_html("partner.html")

    @application.get("/audit")
    def get_compliance_audit_workspace() -> FileResponse:
        return _serve_workspace_html("audit.html")


def _register_stage1_estimation_and_hotel_routes(application: FastAPI) -> None:
    @application.post("/api/v1/estimates/expiry-audit")
    def post_estimates_expiry_audit(payload: QuoteExpiryAuditApiRequest) -> dict[str, Any]:
        try:
            candidates = tuple(QuoteExpiryCandidate(**item.model_dump()) for item in payload.candidates)
            report = audit_candidate_quote_expiry(
                candidates, payload.reference_date, warning_window_days=payload.warning_window_days
            )
            return _wrap_compute_response("estimation", {"audit": _serialize_json_safe(asdict(report))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/estimates/variance")
    def post_estimates_variance(payload: VarianceAnalysisApiRequest) -> dict[str, Any]:
        try:
            lines = tuple(VarianceLineInput(**item.model_dump()) for item in payload.lines)
            report = analyze_budget_vs_actual_variance(payload.analysis_id, lines)
            return _wrap_compute_response("variance_analytics", {"variance": _serialize_json_safe(asdict(report))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/hotel/operations/stabilized-noi")
    def post_hotel_stabilized_noi(payload: StabilizedNoiApiRequest) -> dict[str, Any]:
        try:
            adjustments = tuple(NonRecurringAdjustmentItem(**item.model_dump()) for item in payload.adjustments)
            raw_fields = payload.model_dump(exclude={"adjustments"})
            noi_input = UsaliAnnualNoiInput(**raw_fields, adjustments=adjustments)
            result = compute_annual_stabilized_noi(noi_input)
            return _wrap_compute_response("hotel_operations", {"stabilized_noi": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/hotel/fnb/estimate")
    def post_hotel_fnb_estimate(payload: FnbBanquetApiRequest) -> dict[str, Any]:
        try:
            request_data = FnbBanquetEstimateRequest(**payload.model_dump())
            result = evaluate_fnb_and_banquet_estimate(request_data)
            return _wrap_compute_response("fnb_banquet", {"fnb_estimate": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _register_stage1_partner_and_finops_routes(application: FastAPI) -> None:
    @application.post("/api/v1/hotel/channels/net-revpar")
    def post_hotel_channels_net_revpar(payload: ChannelComparisonApiRequest) -> dict[str, Any]:
        try:
            channels = tuple(ChannelInputMetrics(**item.model_dump()) for item in payload.channels)
            result = compare_distribution_channels(payload.season_label, payload.available_room_nights, channels)
            return _wrap_compute_response("channel_revenue", {"channel_report": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/partners/supplier-compare")
    def post_partners_supplier_compare(payload: PartnerSupplierCompareApiRequest) -> dict[str, Any]:
        try:
            options = tuple(PartnerSupplierOption(**item.model_dump()) for item in payload.options)
            result = compare_partner_suppliers(
                payload.package_title,
                payload.participant_count,
                options,
                is_rain_or_adverse_weather=payload.is_rain_or_adverse_weather,
            )
            return _wrap_compute_response("partner_packages", {"supplier_report": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/finops/subscription-audit")
    def post_finops_subscription_audit(payload: FinopsSubscriptionAuditApiRequest) -> dict[str, Any]:
        try:
            items = tuple(SubscriptionLineInput(**item.model_dump()) for item in payload.items)
            result = audit_it_subscriptions(items)
            return _wrap_compute_response("it_finops", {"subscription_audit": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/finops/security-baseline")
    def post_finops_security_baseline(payload: SecurityBaselineApiRequest) -> dict[str, Any]:
        try:
            items = tuple(SecurityBaselineItem(**item.model_dump()) for item in payload.items)
            result = evaluate_security_and_training_baseline(
                items, payload.reference_date, warning_window_days=payload.warning_window_days
            )
            return _wrap_compute_response("it_finops", {"security_baseline": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _register_stage2_labor_routes(application: FastAPI, local_database: LocalSqliteDatabase) -> None:
    @application.post("/api/v1/labor/payroll-projection")
    def post_labor_payroll_projection(payload: PayrollProjectionApiRequest) -> dict[str, Any]:
        try:
            groups = tuple(AnonymousWageGroupInput(**item.model_dump()) for item in payload.groups)
            rate_overrides, applied_packs = _extract_active_social_pack_overrides(local_database, date.today())
            result = project_korea_payroll_2026_to_2033(
                groups,
                start_year=payload.start_year,
                end_year=payload.end_year,
                social_rate_overrides=rate_overrides,
            )
            return _wrap_compute_response(
                "labor_hr_kr",
                {
                    "payroll_projection": _serialize_json_safe(asdict(result)),
                    "applied_reference_packs": applied_packs,
                },
            )
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/labor/shift-and-contractor-audit")
    def post_labor_shift_audit(payload: ShiftAndDailyWorkerApiRequest) -> dict[str, Any]:
        try:
            result = audit_shift_e9_and_daily_workers(ShiftAndDailyWorkerInput(**payload.model_dump()))
            return _wrap_compute_response("labor_hr_kr", {"shift_audit": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/labor/headcount-thresholds")
    def post_labor_headcount_thresholds(payload: HeadcountThresholdApiRequest) -> dict[str, Any]:
        try:
            result = evaluate_headcount_thresholds_and_levy(HeadcountThresholdInput(**payload.model_dump()))
            return _wrap_compute_response("labor_hr_kr", {"headcount_thresholds": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/labor/contractor-compliance")
    def post_labor_contractor_compliance(payload: ContractorComplianceApiRequest) -> dict[str, Any]:
        try:
            result = audit_outsourcing_dispatch_risk(ContractorComplianceInput(**payload.model_dump()))
            return _wrap_compute_response("labor_hr_kr", {"contractor_audit": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _register_stage2_facility_routes(application: FastAPI) -> None:
    @application.post("/api/v1/facility/statutory-audit")
    def post_facility_statutory_audit(payload: FacilityStatutoryAuditApiRequest) -> dict[str, Any]:
        try:
            result = audit_statutory_facility_obligations(BuildingFacilityProfile(**payload.model_dump()))
            return _wrap_compute_response("facility_mgmt", {"statutory_audit": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/facility/lcc-compare")
    def post_facility_lcc_compare(payload: EquipmentLccApiRequest) -> dict[str, Any]:
        try:
            result = compare_equipment_lifecycle_cost(EquipmentLccInput(**payload.model_dump()))
            return _wrap_compute_response("facility_mgmt", {"lcc_comparison": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/facility/energy-baseline")
    def post_facility_energy_baseline(payload: FacilityEnergyBaselineApiRequest) -> dict[str, Any]:
        try:
            readings = tuple(EnergyMonthlyReading(**item.model_dump()) for item in payload.readings)
            result = forecast_seasonal_energy_baseline(payload.building_name, readings)
            return _wrap_compute_response("facility_mgmt", {"energy_baseline": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/facility/capex-ranking")
    def post_facility_capex_ranking(payload: CapexRankingApiRequest) -> dict[str, Any]:
        try:
            projects = tuple(
                CapexCandidateProject(
                    project_id=item.project_id,
                    project_name=item.project_name,
                    initial_capex_krw=item.initial_capex_krw,
                    annual_net_cash_inflows_krw=tuple(item.annual_net_cash_inflows_krw),
                )
                for item in payload.projects
            )
            result = rank_multiyear_capex_projects(projects, discount_rate_percent=payload.discount_rate_percent)
            return _wrap_compute_response("facility_mgmt", {"capex_ranking": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _register_stage2_permitting_routes(application: FastAPI, local_database: LocalSqliteDatabase) -> None:
    @application.post("/api/v1/permitting/total-project-cost")
    def post_permitting_total_project_cost(payload: TotalProjectCostApiRequest) -> dict[str, Any]:
        try:
            result = estimate_permitting_and_total_project_cost(TotalProjectCostInput(**payload.model_dump()))
            return _wrap_compute_response("remodeling_permit", {"total_project_cost": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/permitting/regional-ordinance")
    def post_permitting_regional_ordinance(payload: RegionalOrdinanceApiRequest) -> dict[str, Any]:
        try:
            custom_packs, applied_packs = _extract_active_municipal_pack_overrides(local_database, date.today())
            result = evaluate_regional_ordinance_and_site_risks(
                RegionalOrdinanceInput(**payload.model_dump()),
                custom_ordinance_packs=custom_packs,
            )
            return _wrap_compute_response(
                "remodeling_permit",
                {
                    "ordinance_audit": _serialize_json_safe(asdict(result)),
                    "applied_reference_packs": applied_packs,
                },
            )
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/remodeling/overhead-and-license-audit")
    def post_remodeling_overhead_and_license_audit(payload: ConstructionLicenseAuditApiRequest) -> dict[str, Any]:
        try:
            result = audit_construction_overhead_and_license(ConstructionLicenseAuditInput(**payload.model_dump()))
            return _wrap_compute_response("remodeling_permit", {"license_audit": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/permitting/remodeling-branch")
    def post_permitting_remodeling_branch(payload: RemodelingBranchApiRequest) -> dict[str, Any]:
        try:
            result = classify_remodeling_permit_branch(RemodelingBranchInput(**payload.model_dump()))
            return _wrap_compute_response("remodeling_permit", {"remodeling_branch": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _register_stage3_treasury_routes(application: FastAPI) -> None:
    @application.post("/api/v1/treasury/insurance-compare")
    def post_treasury_insurance_compare(payload: InsuranceCompareApiRequest) -> dict[str, Any]:
        try:
            quotes = tuple(InsuranceProgramQuote(**item.model_dump()) for item in payload.quotes)
            result = compare_insurance_programs(payload.property_name, payload.gross_floor_area_sqm, quotes)
            return _wrap_compute_response("treasury_insurance", {"insurance_comparison": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/treasury/financing-and-pg-compare")
    def post_treasury_financing_and_pg_compare(payload: FinancingLeaseAndPgApiRequest) -> dict[str, Any]:
        try:
            result = compare_financing_lease_and_pg(FinancingLeaseAndPgInput(**payload.model_dump()))
            return _wrap_compute_response("treasury_insurance", {"financing_comparison": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/treasury/tourism-fund-compare")
    def post_treasury_tourism_fund_compare(payload: TourismFundCompareApiRequest) -> dict[str, Any]:
        try:
            result = compare_tourism_fund_vs_market_loan(TourismFundCompareInput(**payload.model_dump()))
            return _wrap_compute_response("treasury_insurance", {"tourism_fund_comparison": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _register_stage3_valuation_and_tax_routes(application: FastAPI) -> None:
    @application.post("/api/v1/valuation/simulate")
    def post_valuation_simulate(payload: MultiMethodValuationApiRequest) -> dict[str, Any]:
        try:
            result = simulate_multi_method_valuation(MultiMethodValuationInput(**payload.model_dump()))
            return _wrap_compute_response("valuation", {"valuation_simulation": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/valuation/refinancing-and-bid")
    def post_valuation_refinancing_and_bid(payload: RefinancingAndBidApiRequest) -> dict[str, Any]:
        try:
            result = evaluate_refinancing_and_target_irr_bid(RefinancingAndBidInput(**payload.model_dump()))
            return _wrap_compute_response("valuation", {"refinancing_and_bid": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/tax/korea-five-taxes")
    def post_tax_korea_five_taxes(payload: KoreaFiveTaxesApiRequest) -> dict[str, Any]:
        try:
            result = simulate_korea_five_taxes(KoreaFiveTaxesInput(**payload.model_dump()))
            return _wrap_compute_response(
                "tax_accounting_kr",
                {"five_taxes_simulation": _serialize_json_safe(asdict(result))},
                data_effective_date=payload.reference_date.isoformat(),
            )
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/tax/acquisition-tax-branches")
    def post_tax_acquisition_tax_branches(payload: AcquisitionTaxBranchApiRequest) -> dict[str, Any]:
        try:
            result = evaluate_acquisition_tax_six_branches(AcquisitionTaxBranchInput(**payload.model_dump()))
            return _wrap_compute_response(
                "tax_accounting_kr",
                {"acquisition_tax_branch": _serialize_json_safe(asdict(result))},
                data_effective_date=payload.reference_date.isoformat(),
            )
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _register_stage3_accounting_dd_and_audit_routes(
    application: FastAPI,
    audit_ledger: DeidentifiedAuditHashLedger,
) -> None:
    @application.post("/api/v1/accounting/kifrs-bridge")
    def post_accounting_kifrs_bridge(payload: KifrsBridgeApiRequest) -> dict[str, Any]:
        try:
            result = build_kifrs_eight_standards_bridge(KifrsBridgeInput(**payload.model_dump()))
            return _wrap_compute_response("tax_accounting_kr", {"kifrs_bridge": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/acquisition/due-diligence")
    def post_acquisition_due_diligence(payload: AcquisitionDueDiligenceApiRequest) -> dict[str, Any]:
        try:
            result = evaluate_acquisition_due_diligence(AcquisitionDueDiligenceInput(**payload.model_dump()))
            return _wrap_compute_response("acquisition_dd", {"acquisition_dd": _serialize_json_safe(asdict(result))})
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.get("/api/v1/audit/evidence-hashes")
    def get_audit_evidence_hashes(
        artifact_hash: str | None = None,
        domain_key: str | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        try:
            result = query_audit_evidence_hashes(
                audit_ledger,
                artifact_hash=artifact_hash,
                domain_key=domain_key,
                limit=limit,
            )
            return _serialize_json_safe(asdict(result))
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.get("/api/v1/compliance/notice")
    def get_compliance_notice() -> dict[str, Any]:
        return {
            "notice_version": CURRENT_NOTICE_VERSION,
            "notice_ack_enforced": _is_notice_ack_enforced(),
            "required_headers": {
                "ack": "X-Basisbook-Notice-Ack: true",
                "version": f"X-Basisbook-Notice-Version: {CURRENT_NOTICE_VERSION}",
            },
            "statutory_legal_effect": False,
            "paid_referral_prohibited": True,
            "standard_disclaimer": STANDARD_DISCLAIMER_TEXT,
            "arithmetic_scope_statement": ARITHMETIC_SCOPE_TEXT,
            "ai_generation_disclosure": AI_DISCLOSURE_DETERMINISTIC_TEXT,
            "forbidden_statutory_titles": list(FORBIDDEN_STATUTORY_TITLES),
            "prohibited_high_impact_ai_use_cases": [member.value for member in HighImpactAiUseCase],
            "statutory_professions": [_serialize_json_safe(asdict(entry)) for entry in STATUTORY_PROFESSION_REGISTRY],
        }


def _register_local_database_routes(
    application: FastAPI,
    local_database: LocalSqliteDatabase,
) -> None:
    @application.get("/api/v1/history/calculations")
    def get_calculation_history(
        domain_key: str | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        try:
            runs = local_database.query_calculation_runs(domain_key=domain_key, limit=limit)
            db_status = local_database.get_database_status()
            return {
                "database": _serialize_json_safe(asdict(db_status)),
                "returned_count": len(runs),
                "runs": [_serialize_json_safe(asdict(entry)) for entry in runs],
            }
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.get("/api/v1/ref-packs")
    def get_reference_packs(reference_date: date | None = None) -> dict[str, Any]:
        target_date = reference_date or date.today()
        packs = local_database.list_reference_packs()
        audit_summary = audit_all_reference_packs(target_date, packs=packs)
        statuses = [
            _serialize_json_safe(asdict(resolve_reference_pack(entry.pack_id, target_date, packs=packs)))
            for entry in packs
        ]
        return {
            "reference_date": target_date.isoformat(),
            "audit_summary": _serialize_json_safe(asdict(audit_summary)),
            "packs": statuses,
        }

    @application.post("/api/v1/ref-packs")
    def post_upsert_reference_pack(payload: ReferencePackUpsertApiRequest) -> dict[str, Any]:
        try:
            entry = ReferencePackEntry(
                pack_id=payload.pack_id,
                domain_key=payload.domain_key,
                version=payload.version,
                effective_from=payload.effective_from,
                effective_to=payload.effective_to,
                authority_name=payload.authority_name,
                source_reference=payload.source_reference,
                payload=payload.payload,
            )
            saved_entry, pack_sha256_hex = local_database.upsert_reference_pack(entry)
            return {
                "status": "SAVED",
                "pack_sha256_hex": pack_sha256_hex,
                "pack": _serialize_json_safe(asdict(saved_entry)),
            }
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/history/compare")
    def post_compare_calculation_history(payload: HistoryCompareApiRequest) -> dict[str, Any]:
        try:
            return local_database.compare_calculation_runs(payload.baseline_run_id, payload.target_run_id)
        except KeyError as missing_error:
            raise HTTPException(status_code=404, detail=str(missing_error)) from missing_error
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _register_comparison_and_verification_routes(application: FastAPI) -> None:
    @application.post("/api/v1/estimates/compare-files")
    def post_compare_multi_file_estimates(payload: MultiFileEstimateCompareApiRequest) -> dict[str, Any]:
        try:
            all_candidates = []
            parsed_files_meta = []
            for file_item in payload.files:
                bundle = parse_unit_price_candidates_from_bytes(file_item.filename, file_item.raw_text.encode("utf-8"))
                all_candidates.extend(bundle.candidates)
                parsed_files_meta.append({
                    "filename": file_item.filename,
                    "document_format": bundle.document_format.value,
                    "document_sha256_hex": bundle.document_sha256_hex,
                    "candidate_count": len(bundle.candidates),
                })
            if not all_candidates:
                raise HTTPException(status_code=422, detail="No unit price candidate rows extracted from uploaded files")
            line_request = EstimateLineRequest(
                line_id="MULTI-01",
                category=CostCategory.MATERIAL,
                item_name=payload.item_name,
                specification="복수 견적 파일 교차 비교",
                requested_quantity=payload.requested_quantity,
                unit_name=payload.unit_name,
                candidates=tuple(all_candidates),
            )
            lowest_policy = PricingPolicy(
                policy_id="POL-LOWEST",
                policy_name="최저가 기준",
                price_selection_strategy=UnitPriceSelectionStrategy.LOWEST_PRICE,
                quote_reference_date=payload.quote_reference_date,
                exchange_rates_to_target=payload.exchange_rates_to_target,
            )
            median_policy = PricingPolicy(
                policy_id="POL-MEDIAN",
                policy_name="중앙값 기준",
                price_selection_strategy=UnitPriceSelectionStrategy.MEDIAN_PRICE,
                quote_reference_date=payload.quote_reference_date,
                exchange_rates_to_target=payload.exchange_rates_to_target,
            )
            baseline_estimate = compute_preliminary_estimate(
                estimate_id=f"{payload.estimate_id}-LOW",
                estimate_title=f"{payload.estimate_title} (최저가)",
                line_requests=(line_request,),
                pricing_policy=lowest_policy,
            )
            target_estimate = compute_preliminary_estimate(
                estimate_id=f"{payload.estimate_id}-MED",
                estimate_title=f"{payload.estimate_title} (중앙값)",
                line_requests=(line_request,),
                pricing_policy=median_policy,
            )
            comparison = compare_estimates(baseline_estimate, target_estimate)
            return _wrap_compute_response(
                "estimation",
                {
                    "files": parsed_files_meta,
                    "total_candidate_count": len(all_candidates),
                    "lowest_estimate": _serialize_json_safe(asdict(baseline_estimate)),
                    "median_estimate": _serialize_json_safe(asdict(target_estimate)),
                    "comparison": _serialize_json_safe(asdict(comparison)),
                    "markdown": render_estimate_markdown(baseline_estimate, comparison=comparison),
                },
                data_effective_date=payload.quote_reference_date.isoformat(),
            )
        except UnsupportedDocumentFormatError as format_error:
            raise HTTPException(status_code=415, detail=str(format_error)) from format_error
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/facts/compare")
    def post_compare_numeric_facts(payload: FactComparisonApiRequest) -> dict[str, Any]:
        try:
            baseline = _to_domain_numeric_fact(payload.baseline_fact)
            target = _to_domain_numeric_fact(payload.target_fact)
            verdict = evaluate_comparison_compatibility(
                baseline,
                target,
                explicit_currency_exchange_rate=payload.explicit_currency_exchange_rate,
            )
            all_facts = (baseline, target, *(_to_domain_numeric_fact(item) for item in payload.additional_facts))
            conflicts = detect_conflicting_facts(all_facts)
            return _wrap_compute_response(
                "policies",
                {
                    "compatibility": _serialize_json_safe(asdict(verdict)),
                    "conflicts": [_serialize_json_safe(asdict(entry)) for entry in conflicts],
                },
            )
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error

    @application.post("/api/v1/claims/verify")
    def post_verify_numeric_claims(payload: ClaimVerificationApiRequest) -> dict[str, Any]:
        try:
            facts = tuple(_to_domain_numeric_fact(item) for item in payload.numeric_facts)
            calculations = tuple(
                CalculationRecord(
                    calculation_id=calc.calculation_id,
                    run_id=payload.run_id,
                    description=calc.description,
                    input_fact_ids=tuple(calc.input_fact_ids),
                    executed_python_code="deterministic_decimal_engine",
                    code_sha256_hex="0" * 64,
                    output_metrics=dict(calc.output_metrics),
                    output_sha256_hex="0" * 64,
                    executed_at_utc=datetime.now(tz=UTC),
                )
                for calc in payload.calculation_records
            )
            claims = tuple(
                DraftNumericClaim(
                    claim_text=claim.claim_text,
                    claimed_decimal_value=claim.claimed_decimal_value,
                    claimed_unit_name=claim.claimed_unit_name,
                    referenced_fact_ids=tuple(claim.referenced_fact_ids),
                    referenced_calculation_id=claim.referenced_calculation_id,
                    referenced_metric_key=claim.referenced_metric_key,
                )
                for claim in payload.draft_claims
            )
            report = verify_numeric_claims(
                payload.run_id,
                claims,
                facts,
                calculations,
                decimal_tolerance=payload.decimal_tolerance,
            )
            return _wrap_compute_response(
                "policies",
                {"verification_report": _serialize_json_safe(asdict(report))},
            )
        except ValueError as validation_error:
            raise HTTPException(status_code=422, detail=str(validation_error)) from validation_error


def _register_non_echo_validation_handler(application: FastAPI) -> None:
    @application.exception_handler(RequestValidationError)
    async def non_echo_validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        request_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:16]
        k_revision = os.environ.get("K_REVISION", "local-dev")
        sanitized_fields = [
            {
                "loc": ".".join(str(part) for part in err.get("loc", ())),
                "type": str(err.get("type", "validation_error")),
            }
            for err in exc.errors()
        ]
        detail = sanitize_validation_error_detail("request_validation_failed")
        return JSONResponse(
            status_code=422,
            content={**detail, "error_count": len(sanitized_fields), "fields": sanitized_fields},
            headers=_base_error_headers(k_revision, request_id),
        )


def create_app(
    rate_limiter: BoundedTokenBucketLimiter | None = None,
    db_path: str | Path | None = None,
) -> FastAPI:
    """Build and configure the hardened FastAPI application backed by local SQLite 3 persistence."""
    limiter = rate_limiter or BoundedTokenBucketLimiter()
    local_database = LocalSqliteDatabase(db_path=db_path)
    audit_ledger: DeidentifiedAuditHashLedger = SqliteAuditHashLedger(local_database)
    is_docs_enabled = os.environ.get("BASISBOOK_PUBLIC_DOCS_ENABLED", "true").lower() == "true"

    application = FastAPI(
        title="basisbook API",
        version=APP_VERSION,
        description=(
            "Evidence-tracked hotel operations, USALI 12th estimation, P0/P1 knapsack budget optimization, "
            "strict 7-format (PDF-free) deterministic parser, and local SQLite 3 persistent ledger API."
        ),
        docs_url="/docs" if is_docs_enabled else None,
        redoc_url=None,
        openapi_url="/openapi.json" if is_docs_enabled else None,
    )
    application.state.local_database = local_database
    application.state.audit_ledger = audit_ledger
    _register_non_echo_validation_handler(application)
    _register_defense_middleware(application, limiter, audit_ledger, local_database)
    _register_system_routes(application, local_database)
    _register_workspace_routes(application)
    _register_domain_routes(application, local_database)
    _register_taxonomy_routes(application)
    _register_commerce_routes(application)
    _register_stage1_estimation_and_hotel_routes(application)
    _register_stage1_partner_and_finops_routes(application)
    _register_stage2_labor_routes(application, local_database)
    _register_stage2_facility_routes(application)
    _register_stage2_permitting_routes(application, local_database)
    _register_stage3_treasury_routes(application)
    _register_stage3_valuation_and_tax_routes(application)
    _register_stage3_accounting_dd_and_audit_routes(application, audit_ledger)
    _register_local_database_routes(application, local_database)
    _register_comparison_and_verification_routes(application)
    return application


app = create_app()
