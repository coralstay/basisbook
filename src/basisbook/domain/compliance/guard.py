# ---
# title: basisbook.domain.compliance.guard
# description: '금지명칭 Fail-Closed 린터·15개 국가 전문자격사 매핑·사전 고지(HTTP 428)·고영향 AI 차단·ComplianceGuardedArtifact 생성기'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] ADR-0002(D05·D07·D08)와 UC-28·UC-53에 따라 모든 산출물에 비우회 면책·AI 표시·15개 전문자격사 핸드오프를 강제하고
#   금지명칭과 고영향 AI 용도를 직렬화 전 Fail-Closed로 차단한다.
# [동작] 입력: 도메인 키, 산출 딕셔너리, 마크다운 텍스트, 기준일, AI 요약 여부 ->
#   처리: 금지명칭 스캔 -> 15개 업역 매핑 -> 비식별 SHA-256 봉인 -> 출력: ComplianceGuardedArtifact.
# [확인] tests/unit/test_privacy_and_compliance.py 및 FastAPI 계산 응답 통합 검증.
# [한계] 최종 거래·신고·결산·감정의 법적 적격성은 반드시 해당 국가 전문자격사가 직접 검토·확정한다.

"""Pure stdlib compliance envelope builder, forbidden-title linter, and 15-profession handoff mapper."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from typing import Any

from basisbook.domain.compliance.models import (
    ComplianceGuardedArtifact,
    ComplianceMetadataEnvelope,
    ForbiddenStatutoryTitleError,
    HighImpactAiProhibitedError,
    HighImpactAiUseCase,
    NoticeAcknowledgmentDecision,
    StatutoryProfessionEntry,
)

CURRENT_NOTICE_VERSION = "2027.01-v1"

STANDARD_DISCLAIMER_TEXT = (
    "본 산출물은 입력된 가정과 공표 기준일 데이터 팩을 바탕으로 계산한 참고용 시뮬레이션이며 법적 효력이 없습니다. "
    "관련 법령상 고의 또는 중대한 과실에 따른 책임이 인정되는 경우를 제외하고, 최종 의사결정과 대외 제출은 "
    "반드시 해당 분야 국가 전문자격사 및 법정 등록업종과 함께 검토·확정해야 합니다."
)

ARITHMETIC_SCOPE_TEXT = (
    "본 결과의 정확성 검증 범위는 입력 단가·요율·수식 대비 결정론적 산술 계산 일치(표시·광고의 공정화에 관한 법률 "
    "제10조 범위 내 객관 산술 한정)에 국한되며, 시장가치·세액·법적 적법성 보장이 아닙니다."
)

AI_DISCLOSURE_DETERMINISTIC_TEXT = (
    "본 계산 결과는 고정 결정론 파이썬 수식으로 산출되었으며, AI 생성 요약이 병기될 경우 "
    "인공지능 기본법 제31조에 따라 인공지능 생성물임을 명시합니다."
)

AI_DISCLOSURE_ASSISTED_TEXT = (
    "인공지능 기본법 제31조 표시: 본 결과의 보조 요약·추출 문구에는 인공지능 모델이 활용되었으며, "
    "핵심 수치 계산은 고정 결정론 파이썬 수식으로 검증되었습니다."
)

FORBIDDEN_STATUTORY_TITLES: tuple[str, ...] = (
    "감정평가서",
    "감정평가액",
    "세무조정계산서",
    "회계감사보고서",
    "적정의견",
    "노무관리진단서",
    "건축설계도서",
    "법률의견서",
    "투자권유",
    "확정 환급액",
    "법정진단서",
)

STATUTORY_PROFESSION_REGISTRY: tuple[StatutoryProfessionEntry, ...] = (
    StatutoryProfessionEntry("CERTIFIED_APPRAISER", "감정평가사", "부동산·호텔 법정 감정평가 확정"),
    StatutoryProfessionEntry("CERTIFIED_PUBLIC_ACCOUNTANT", "공인회계사", "재무제표 결산·K-IFRS 회계처리·외부감사"),
    StatutoryProfessionEntry("CERTIFIED_TAX_ACCOUNTANT", "세무사", "법인세·취득세·보유세·부가세 신고 및 세무조정"),
    StatutoryProfessionEntry("CERTIFIED_LABOR_ATTORNEY", "공인노무사", "근로조건·통상임금·취업규칙·도급/파견 적법성"),
    StatutoryProfessionEntry("LICENSED_ARCHITECT", "건축사", "건축·리모델링 인허가 및 실시설계·감리"),
    StatutoryProfessionEntry("PROFESSIONAL_ENGINEER", "기술사", "구조·소방·설비·에너지·안전 기술 진단"),
    StatutoryProfessionEntry("CERTIFIED_ADMINISTRATIVE_AGENT", "행정사", "관광숙박업 등록 및 지자체 인허가 행정 절차"),
    StatutoryProfessionEntry("ATTORNEY_AT_LAW", "변호사", "계약·임대차·개인정보·파견법·위반건축 법률 자문"),
    StatutoryProfessionEntry("LICENSED_REALTOR", "공인중개사", "부동산 매입·임대차 거래 및 권리 실사"),
    StatutoryProfessionEntry("REGISTERED_INSURANCE_EXPERT", "보험설계사·대리점·중개사·계리사·손해사정사", "화재·배상·사이버·D&O 보험 설계 및 손해사정"),
    StatutoryProfessionEntry("REGISTERED_FINANCIAL_ADVISOR", "등록 금융상품·투자자문업자", "PF·리파이낸싱·금융상품 조달 자문"),
    StatutoryProfessionEntry("FIRE_SAFETY_FACILITY_MANAGER", "소방시설관리업자·소방시설관리사", "소방시설 자체점검 및 방염·스프링클러 적법성"),
    StatutoryProfessionEntry("SAFETY_DIAGNOSIS_INSTITUTE", "안전진단전문기관", "시설물안전법 정밀안전점검 및 정밀안전진단"),
    StatutoryProfessionEntry("UTILITY_STATUTORY_MANAGER", "전기안전관리자·기계설비유지관리자·승강기 안전검사기관", "전기·기계설비·승강기 법정 선임 및 정기검사"),
    StatutoryProfessionEntry("SPECIAL_HEALTH_EXAM_INSTITUTE", "지정 특수건강진단기관·의사", "야간작업 특수건강진단 실시 및 의학적 판정"),
)

_PROFESSION_BY_CODE: dict[str, StatutoryProfessionEntry] = {
    entry.profession_code: entry for entry in STATUTORY_PROFESSION_REGISTRY
}

DOMAIN_HANDOFF_CODES: dict[str, tuple[str, ...]] = {
    "estimation": ("CERTIFIED_PUBLIC_ACCOUNTANT", "ATTORNEY_AT_LAW"),
    "hotel_operations": (
        "CERTIFIED_PUBLIC_ACCOUNTANT",
        "CERTIFIED_LABOR_ATTORNEY",
        "FIRE_SAFETY_FACILITY_MANAGER",
        "UTILITY_STATUTORY_MANAGER",
        "SPECIAL_HEALTH_EXAM_INSTITUTE",
    ),
    "budget_optimizer": ("CERTIFIED_PUBLIC_ACCOUNTANT", "CERTIFIED_TAX_ACCOUNTANT"),
    "expenditure_taxonomy": (
        "CERTIFIED_PUBLIC_ACCOUNTANT",
        "CERTIFIED_TAX_ACCOUNTANT",
        "REGISTERED_INSURANCE_EXPERT",
        "REGISTERED_FINANCIAL_ADVISOR",
    ),
    "remodeling": (
        "LICENSED_ARCHITECT",
        "PROFESSIONAL_ENGINEER",
        "CERTIFIED_ADMINISTRATIVE_AGENT",
        "SAFETY_DIAGNOSIS_INSTITUTE",
    ),
    "valuation": (
        "CERTIFIED_APPRAISER",
        "CERTIFIED_PUBLIC_ACCOUNTANT",
        "REGISTERED_FINANCIAL_ADVISOR",
        "LICENSED_REALTOR",
    ),
    "tax_accounting": ("CERTIFIED_TAX_ACCOUNTANT", "CERTIFIED_PUBLIC_ACCOUNTANT"),
    "tax_accounting_kr": ("CERTIFIED_TAX_ACCOUNTANT", "CERTIFIED_PUBLIC_ACCOUNTANT"),
    "commerce": (
        "CERTIFIED_TAX_ACCOUNTANT",
        "CERTIFIED_PUBLIC_ACCOUNTANT",
        "CERTIFIED_ADMINISTRATIVE_AGENT",
        "ATTORNEY_AT_LAW",
    ),
    "variance_analytics": ("CERTIFIED_PUBLIC_ACCOUNTANT",),
    "fnb_banquet": ("CERTIFIED_TAX_ACCOUNTANT", "CERTIFIED_PUBLIC_ACCOUNTANT"),
    "channel_revenue": ("CERTIFIED_PUBLIC_ACCOUNTANT",),
    "partner_packages": ("CERTIFIED_TAX_ACCOUNTANT", "ATTORNEY_AT_LAW"),
    "it_finops": ("CERTIFIED_PUBLIC_ACCOUNTANT", "ATTORNEY_AT_LAW"),
    "labor_hr_kr": (
        "CERTIFIED_LABOR_ATTORNEY",
        "ATTORNEY_AT_LAW",
        "SPECIAL_HEALTH_EXAM_INSTITUTE",
    ),
    "facility_mgmt": (
        "FIRE_SAFETY_FACILITY_MANAGER",
        "SAFETY_DIAGNOSIS_INSTITUTE",
        "UTILITY_STATUTORY_MANAGER",
        "PROFESSIONAL_ENGINEER",
        "CERTIFIED_PUBLIC_ACCOUNTANT",
    ),
    "remodeling_permit": (
        "LICENSED_ARCHITECT",
        "PROFESSIONAL_ENGINEER",
        "CERTIFIED_ADMINISTRATIVE_AGENT",
        "ATTORNEY_AT_LAW",
    ),
    "treasury_insurance": (
        "REGISTERED_INSURANCE_EXPERT",
        "REGISTERED_FINANCIAL_ADVISOR",
        "CERTIFIED_PUBLIC_ACCOUNTANT",
    ),
    "acquisition_dd": (
        "CERTIFIED_APPRAISER",
        "CERTIFIED_PUBLIC_ACCOUNTANT",
        "CERTIFIED_TAX_ACCOUNTANT",
        "CERTIFIED_LABOR_ATTORNEY",
        "LICENSED_ARCHITECT",
        "ATTORNEY_AT_LAW",
        "LICENSED_REALTOR",
    ),
    "audit_ledger": ("CERTIFIED_PUBLIC_ACCOUNTANT", "ATTORNEY_AT_LAW"),
    "all": tuple(entry.profession_code for entry in STATUTORY_PROFESSION_REGISTRY),
}

_PROHIBITED_HIGH_IMPACT_KEYWORDS: tuple[tuple[str, str], ...] = (
    ("개인 채용 판정", HighImpactAiUseCase.INDIVIDUAL_HIRING_DECISION.value),
    ("채용 자동 평가", HighImpactAiUseCase.INDIVIDUAL_HIRING_DECISION.value),
    ("개인 인사평가", HighImpactAiUseCase.INDIVIDUAL_PERFORMANCE_EVALUATION.value),
    ("개인 해고 판정", HighImpactAiUseCase.INDIVIDUAL_TERMINATION_DECISION.value),
    ("개인 대출 심사", HighImpactAiUseCase.INDIVIDUAL_LOAN_UNDERWRITING.value),
)


def resolve_handoff_professions(domain_key: str) -> tuple[StatutoryProfessionEntry, ...]:
    """Return statutory licensed professions mapped to a domain (non-commercial handoff only)."""
    codes = DOMAIN_HANDOFF_CODES.get(domain_key, DOMAIN_HANDOFF_CODES["estimation"])
    return tuple(_PROFESSION_BY_CODE[code] for code in codes)


def _collect_strings_recursive(value: Any, sink: list[str]) -> None:
    if isinstance(value, str):
        sink.append(value)
    elif isinstance(value, Mapping):
        for nested in value.values():
            _collect_strings_recursive(nested, sink)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _collect_strings_recursive(item, sink)


def detect_forbidden_statutory_titles(content: Any) -> tuple[str, ...]:
    """Detect any statutory-effect titles forbidden in reference-only simulation outputs."""
    text_chunks: list[str] = []
    _collect_strings_recursive(content, text_chunks)
    combined_text = "\n".join(text_chunks)
    return tuple(title for title in FORBIDDEN_STATUTORY_TITLES if title in combined_text)


def validate_non_high_impact_ai_usage(
    requested_use_case: str = "", *, free_text_context: str = ""
) -> None:
    """Block prohibited high-impact AI decisions under Korean AI Basic Act Art. 2(4)."""
    normalized_code = requested_use_case.strip().upper()
    prohibited_values = {member.value for member in HighImpactAiUseCase}
    if normalized_code in prohibited_values:
        raise HighImpactAiProhibitedError(normalized_code)
    upper_context = free_text_context.upper()
    for code in prohibited_values:
        if code in upper_context:
            raise HighImpactAiProhibitedError(code)
    for keyword, code in _PROHIBITED_HIGH_IMPACT_KEYWORDS:
        if keyword in free_text_context:
            raise HighImpactAiProhibitedError(code)


def verify_notice_acknowledgment(
    *,
    notice_acknowledged: bool,
    notice_version: str = "",
    required_version: str = CURRENT_NOTICE_VERSION,
) -> NoticeAcknowledgmentDecision:
    """Verify explicit user acknowledgment of reference-only simulation boundaries (HTTP 428 gate)."""
    cleaned_version = notice_version.strip()
    if not notice_acknowledged:
        return NoticeAcknowledgmentDecision(
            is_acknowledged=False,
            required_notice_version=required_version,
            provided_notice_version=cleaned_version,
            http_status_if_blocked=428,
            reason_code="NOTICE_ACKNOWLEDGMENT_REQUIRED",
        )
    if cleaned_version and cleaned_version != required_version:
        return NoticeAcknowledgmentDecision(
            is_acknowledged=False,
            required_notice_version=required_version,
            provided_notice_version=cleaned_version,
            http_status_if_blocked=428,
            reason_code="NOTICE_VERSION_MISMATCH",
        )
    return NoticeAcknowledgmentDecision(
        is_acknowledged=True,
        required_notice_version=required_version,
        provided_notice_version=cleaned_version or required_version,
        http_status_if_blocked=200,
        reason_code="NOTICE_ACKNOWLEDGED",
    )


def wrap_compliance_guarded_artifact(
    *,
    domain_key: str,
    payload: Mapping[str, Any],
    data_effective_date: str,
    uses_ai_summary: bool = False,
    notice_version: str = CURRENT_NOTICE_VERSION,
) -> ComplianceGuardedArtifact:
    """Enforce forbidden-title blocking and attach non-bypassable compliance metadata and handoff."""
    detected_titles = detect_forbidden_statutory_titles(payload)
    if detected_titles:
        raise ForbiddenStatutoryTitleError(detected_titles)

    handoff_professions = resolve_handoff_professions(domain_key)
    ai_disclosure = AI_DISCLOSURE_ASSISTED_TEXT if uses_ai_summary else AI_DISCLOSURE_DETERMINISTIC_TEXT
    payload_copy = dict(payload)
    digest_source = json.dumps(
        {
            "domain_key": domain_key,
            "notice_version": notice_version,
            "data_effective_date": data_effective_date,
            "payload": payload_copy,
        },
        ensure_ascii=False,
        sort_keys=True,
        default=str,
    ).encode("utf-8")
    artifact_sha256 = hashlib.sha256(digest_source).hexdigest()

    envelope = ComplianceMetadataEnvelope(
        notice_version=notice_version,
        statutory_legal_effect=False,
        submittable_as_statutory_filing=False,
        qualified_human_signoff_required=True,
        data_effective_date=data_effective_date,
        ai_generation_disclosure=ai_disclosure,
        standard_disclaimer=STANDARD_DISCLAIMER_TEXT,
        arithmetic_scope_statement=ARITHMETIC_SCOPE_TEXT,
        paid_referral_prohibited=True,
        handoff_professions=handoff_professions,
        artifact_sha256_hex=artifact_sha256,
    )
    return ComplianceGuardedArtifact(
        domain_key=domain_key,
        payload=payload_copy,
        compliance=envelope,
    )
