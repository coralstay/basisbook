# ---
# title: basisbook.api.privacy_guard
# description: '개인정보 보호법·신용정보법 입구 HTTP 422 Fail-Closed 차단기, 원문 비반사 오류 정리 및 국외이전(제28조의8) 게이트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 주민등록번호(제24조의2), 외국인등록번호, 여권·운전면허번호, 야간작업 특수건강진단 결과(제23조 민감정보),
#   개인신용정보(신용정보법)가 파싱·로깅·원장에 유입되거나 예외 응답에 반사되고 해외 LLM으로 무단 전송되는 법령 위반을 차단한다.
# [동작] 입력: HTTP 원시 본문 바이트 또는 JSON 구조 및 국외이전 요청 ->
#   처리: 정규식·체크섬(Luhn/주민번호)·금지 필드명 스캔 -> 위반 시 원문 값 없이 유형·경로·법령 근거만 반환 ->
#   출력: PrivacyScanReport, 비반사 HTTP 422 응답 사전, OverseasTransferDecision.
# [확인] tests/unit/test_privacy_and_compliance.py 및 FastAPI 미들웨어 통합 검증.
# [한계] 결정론적 1차 입구 필터이므로 비정형 자연어에 위장 기재된 개인정보까지 100% 식별하지 못하며, 익명 집계 스키마 입력 원칙을 전제로 한다.

"""Pure stdlib ingress privacy, sensitive-data, personal-credit, and overseas-transfer guards."""

from __future__ import annotations

import hashlib
import json
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

DOMESTIC_LLM_REGIONS: frozenset[str] = frozenset({"asia-northeast3", "kr", "local"})

PROHIBITED_KEY_RULES: tuple[tuple[str, str, str], ...] = (
    ("resident_registration_number", "KR_RRN_KEY", "PIPA_ART_24_2"),
    ("주민등록번호", "KR_RRN_KEY", "PIPA_ART_24_2"),
    ("주민번호", "KR_RRN_KEY", "PIPA_ART_24_2"),
    ("외국인등록번호", "KR_FOREIGNER_ID_KEY", "PIPA_ART_24_2"),
    ("foreigner_registration_number", "KR_FOREIGNER_ID_KEY", "PIPA_ART_24_2"),
    ("passport_number", "KR_PASSPORT_KEY", "PIPA_ART_24"),
    ("여권번호", "KR_PASSPORT_KEY", "PIPA_ART_24"),
    ("driver_license_number", "KR_DRIVER_LICENSE_KEY", "PIPA_ART_24"),
    ("운전면허번호", "KR_DRIVER_LICENSE_KEY", "PIPA_ART_24"),
    ("employee_name", "INDIVIDUAL_IDENTITY_KEY", "PIPA_ANONYMOUS_SCHEMA"),
    ("근로자성명", "INDIVIDUAL_IDENTITY_KEY", "PIPA_ANONYMOUS_SCHEMA"),
    ("직원성명", "INDIVIDUAL_IDENTITY_KEY", "PIPA_ANONYMOUS_SCHEMA"),
    ("mobile_phone", "INDIVIDUAL_PHONE_KEY", "PIPA_ANONYMOUS_SCHEMA"),
    ("개인전화번호", "INDIVIDUAL_PHONE_KEY", "PIPA_ANONYMOUS_SCHEMA"),
    ("health_exam_result", "SENSITIVE_HEALTH_KEY", "PIPA_ART_23"),
    ("medical_diagnosis", "SENSITIVE_HEALTH_KEY", "PIPA_ART_23"),
    ("night_shift_medical_grade", "SENSITIVE_HEALTH_KEY", "PIPA_ART_23"),
    ("특수건강진단결과", "SENSITIVE_HEALTH_KEY", "PIPA_ART_23"),
    ("건강진단결과", "SENSITIVE_HEALTH_KEY", "PIPA_ART_23"),
    ("질병이력", "SENSITIVE_HEALTH_KEY", "PIPA_ART_23"),
    ("장애등급", "SENSITIVE_HEALTH_KEY", "PIPA_ART_23"),
    ("credit_score_personal", "PERSONAL_CREDIT_KEY", "CREDIT_INFO_ACT"),
    ("personal_delinquency", "PERSONAL_CREDIT_KEY", "CREDIT_INFO_ACT"),
    ("personal_loan_screening", "PERSONAL_CREDIT_KEY", "CREDIT_INFO_ACT"),
    ("개인신용점수", "PERSONAL_CREDIT_KEY", "CREDIT_INFO_ACT"),
    ("개인신용등급", "PERSONAL_CREDIT_KEY", "CREDIT_INFO_ACT"),
    ("개인연체이력", "PERSONAL_CREDIT_KEY", "CREDIT_INFO_ACT"),
)

_RRN_HYPHEN_RE = re.compile(r"(?<!\d)(\d{2})(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])-([1-4])\d{6}(?!\d)")
_FOREIGNER_HYPHEN_RE = re.compile(r"(?<!\d)(\d{2})(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])-([5-8])\d{6}(?!\d)")
_RRN_COMPACT_RE = re.compile(r"(?<!\d)(\d{2})(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])([1-8]\d{6})(?!\d)")
_DRIVER_LICENSE_RE = re.compile(
    r"(?<!\d)(?:1[1-9]|2[0-8]|서울|부산|대구|인천|광주|대전|울산|경기|강원|충북|충남|전북|전남|경북|경남|제주)-\d{2}-\d{6}-\d{2}(?!\d)"
)
_PASSPORT_CONTEXT_RE = re.compile(
    r"(?:여권번호|passport(?:_no|_number)?)\s*[:=#]?\s*[MSRG]\d{3}[A-Z0-9]\d{4}\b", re.IGNORECASE
)
_CARD_CANDIDATE_RE = re.compile(r"(?<!\d)(?:\d{4}[-\s]?){3}\d{1,4}(?!\d)")
_SENSITIVE_TEXT_MARKERS: tuple[tuple[str, str, str], ...] = (
    ("특수건강진단 결과", "SENSITIVE_HEALTH_DATA", "PIPA_ART_23"),
    ("특수건강진단 판정", "SENSITIVE_HEALTH_DATA", "PIPA_ART_23"),
    ("유소견자 판정", "SENSITIVE_HEALTH_DATA", "PIPA_ART_23"),
    ("개인신용점수", "PERSONAL_CREDIT_DATA", "CREDIT_INFO_ACT"),
    ("개인신용등급", "PERSONAL_CREDIT_DATA", "CREDIT_INFO_ACT"),
    ("개인연체이력", "PERSONAL_CREDIT_DATA", "CREDIT_INFO_ACT"),
)
_RRN_WEIGHTS: tuple[int, ...] = (2, 3, 4, 5, 6, 7, 8, 9, 2, 3, 4, 5)


@dataclass(frozen=True, slots=True)
class PrivacyViolationFinding:
    """Non-reflecting finding describing a prohibited data class and location without echoing raw values."""

    category: str
    field_path: str
    statutory_basis: str


@dataclass(frozen=True, slots=True)
class PrivacyScanReport:
    """Deterministic result of scanning an incoming payload for prohibited personal/sensitive/credit data."""

    is_clean: bool
    violations: tuple[PrivacyViolationFinding, ...]


@dataclass(frozen=True, slots=True)
class PrivacyClearanceToken:
    """Explicit anonymization clearance attestation required before any permitted overseas LLM transfer."""

    token_id: str
    payload_sha256_hex: str
    verified_by: str


@dataclass(frozen=True, slots=True)
class OverseasTransferDecision:
    """Fail-closed verdict for domestic vs overseas model/observability data transfer."""

    allowed: bool
    destination_region: str
    reason_code: str
    violations: tuple[PrivacyViolationFinding, ...] = ()


def _passes_korean_rrn_checksum(thirteen_digits: str) -> bool:
    if len(thirteen_digits) != 13 or not thirteen_digits.isdigit():
        return False
    weighted_sum = sum(int(thirteen_digits[index]) * _RRN_WEIGHTS[index] for index in range(12))
    expected_check = (11 - (weighted_sum % 11)) % 10
    return expected_check == int(thirteen_digits[12])


def _passes_luhn_checksum(raw_candidate: str) -> bool:
    digits = [int(ch) for ch in raw_candidate if ch.isdigit()]
    if not (13 <= len(digits) <= 19):
        return False
    total = 0
    parity = len(digits) % 2
    for index, digit in enumerate(digits):
        if index % 2 == parity:
            doubled = digit * 2
            total += doubled - 9 if doubled > 9 else doubled
        else:
            total += digit
    return total % 10 == 0


def _scan_text_patterns(text: str, field_path: str) -> list[PrivacyViolationFinding]:
    findings: list[PrivacyViolationFinding] = []
    if _RRN_HYPHEN_RE.search(text):
        findings.append(PrivacyViolationFinding("KR_RRN", field_path, "PIPA_ART_24_2"))
    elif any(
        _passes_korean_rrn_checksum("".join(match.groups()))
        for match in _RRN_COMPACT_RE.finditer(text)
    ):
        findings.append(PrivacyViolationFinding("KR_RRN_OR_FOREIGNER_ID", field_path, "PIPA_ART_24_2"))

    if _FOREIGNER_HYPHEN_RE.search(text):
        findings.append(PrivacyViolationFinding("KR_FOREIGNER_ID", field_path, "PIPA_ART_24_2"))
    if _DRIVER_LICENSE_RE.search(text):
        findings.append(PrivacyViolationFinding("KR_DRIVER_LICENSE", field_path, "PIPA_ART_24"))
    if _PASSPORT_CONTEXT_RE.search(text):
        findings.append(PrivacyViolationFinding("KR_PASSPORT", field_path, "PIPA_ART_24"))
    if any(_passes_luhn_checksum(match.group(0)) for match in _CARD_CANDIDATE_RE.finditer(text)):
        findings.append(PrivacyViolationFinding("PAYMENT_CARD_NUMBER", field_path, "CREDIT_INFO_ACT"))

    for marker_text, category, statutory_basis in _SENSITIVE_TEXT_MARKERS:
        if marker_text in text:
            findings.append(PrivacyViolationFinding(category, field_path, statutory_basis))
    return findings


def _check_prohibited_key(raw_key: str, field_path: str) -> list[PrivacyViolationFinding]:
    normalized = raw_key.strip().lower()
    return [
        PrivacyViolationFinding(category, field_path, statutory_basis)
        for forbidden_key, category, statutory_basis in PROHIBITED_KEY_RULES
        if normalized == forbidden_key.lower()
    ]


def _scan_recursive(value: Any, field_path: str, sink: list[PrivacyViolationFinding]) -> None:
    if isinstance(value, Mapping):
        for raw_key, nested_value in value.items():
            key_text = str(raw_key)
            child_path = f"{field_path}.{key_text}"
            sink.extend(_check_prohibited_key(key_text, child_path))
            _scan_recursive(nested_value, child_path, sink)
    elif isinstance(value, list):
        for item_index, item_value in enumerate(value):
            _scan_recursive(item_value, f"{field_path}[{item_index}]", sink)
    elif isinstance(value, str):
        sink.extend(_scan_text_patterns(value, field_path))


def _deduplicate_findings(
    findings: list[PrivacyViolationFinding],
) -> tuple[PrivacyViolationFinding, ...]:
    seen: set[tuple[str, str, str]] = set()
    unique: list[PrivacyViolationFinding] = []
    for finding in findings:
        key = (finding.category, finding.field_path, finding.statutory_basis)
        if key not in seen:
            seen.add(key)
            unique.append(finding)
    return tuple(unique)


def scan_payload_for_prohibited_data(payload: Any) -> PrivacyScanReport:
    """Scan a parsed JSON structure or raw text for prohibited personal, sensitive, or credit data."""
    collected: list[PrivacyViolationFinding] = []
    _scan_recursive(payload, "$", collected)
    deduplicated = _deduplicate_findings(collected)
    return PrivacyScanReport(is_clean=not deduplicated, violations=deduplicated)


def scan_raw_bytes_for_prohibited_data(raw_bytes: bytes) -> PrivacyScanReport:
    """Decode and scan raw HTTP request bytes before Pydantic parsing or domain logging."""
    if not raw_bytes:
        return PrivacyScanReport(is_clean=True, violations=())
    decoded_text = raw_bytes.decode("utf-8", errors="ignore")
    try:
        parsed_json = json.loads(decoded_text)
    except json.JSONDecodeError:
        return scan_payload_for_prohibited_data(decoded_text)
    return scan_payload_for_prohibited_data(parsed_json)


def build_privacy_block_response(report: PrivacyScanReport) -> dict[str, Any]:
    """Return a strictly non-reflecting HTTP 422 response body without any raw matched text."""
    return {
        "error": "prohibited_personal_or_sensitive_data",
        "message": (
            "Personal identifiers, sensitive health data, and personal credit data are prohibited "
            "at ingress; submit anonymized corporate aggregates only."
        ),
        "violation_count": len(report.violations),
        "violations": [
            {
                "category": finding.category,
                "field_path": finding.field_path,
                "statutory_basis": finding.statutory_basis,
            }
            for finding in report.violations
        ],
    }


def sanitize_validation_error_detail(error_code: str, field_hint: str = "") -> dict[str, str]:
    """Build a non-reflecting validation error payload preventing raw user input echo in HTTP 422."""
    payload = {
        "error": error_code,
        "message": "Input failed deterministic validation; raw input values are intentionally omitted.",
    }
    if field_hint:
        payload["field"] = field_hint
    return payload


def evaluate_overseas_transfer_gate(
    payload: Any,
    destination_region: str,
    *,
    clearance_token: PrivacyClearanceToken | None = None,
    allow_overseas_override: bool | None = None,
) -> OverseasTransferDecision:
    """Enforce PIPA Art. 28-8: domestic region priority and fail-closed overseas LLM transfer gate."""
    normalized_region = destination_region.strip().lower()
    scan_report = scan_payload_for_prohibited_data(payload)
    if not scan_report.is_clean:
        return OverseasTransferDecision(
            allowed=False,
            destination_region=normalized_region,
            reason_code="RESCAN_PII_DETECTED",
            violations=scan_report.violations,
        )

    if normalized_region in DOMESTIC_LLM_REGIONS:
        return OverseasTransferDecision(
            allowed=True,
            destination_region=normalized_region,
            reason_code="DOMESTIC_REGION_ALLOWED",
        )

    allow_overseas = (
        allow_overseas_override
        if allow_overseas_override is not None
        else os.environ.get("BASISBOOK_ALLOW_OVERSEAS_LLM", "false").strip().lower() == "true"
    )
    if not allow_overseas:
        return OverseasTransferDecision(
            allowed=False,
            destination_region=normalized_region,
            reason_code="OVERSEAS_TRANSFER_DISABLED",
        )

    if clearance_token is None or not clearance_token.token_id.strip():
        return OverseasTransferDecision(
            allowed=False,
            destination_region=normalized_region,
            reason_code="MISSING_CLEARANCE_TOKEN",
        )

    canonical_bytes = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    actual_sha256 = hashlib.sha256(canonical_bytes).hexdigest()
    if clearance_token.payload_sha256_hex.strip().lower() != actual_sha256:
        return OverseasTransferDecision(
            allowed=False,
            destination_region=normalized_region,
            reason_code="CLEARANCE_HASH_MISMATCH",
        )

    return OverseasTransferDecision(
        allowed=True,
        destination_region=normalized_region,
        reason_code="OVERSEAS_TRANSFER_CLEARED",
    )
