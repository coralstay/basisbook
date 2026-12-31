# ---
# title: basisbook.domain.compliance.models
# description: 'ComplianceGuardedArtifact 불변 봉투·15개 국가 전문자격사 레지스트리·사전 고지·고영향 AI 차단 모델'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 법정 문서 오인 금지, 약관법 제7조 고의·중과실 유보, 표시광고법 제10조 산술 한정, 인공지능 기본법 제31조 표시,
#   15개 법정 업역 핸드오프 메타데이터를 불변 데이터 구조로 고정한다.
# [동작] 순수 dataclass와 Enum, Fail-Closed 도메인 예외를 정의한다.
# [확인] tests/unit/test_privacy_and_compliance.py 및 tests/unit/test_domain_policies.py.
# [한계] 도메인 코어 불변 모델만 선언하며 HTTP 상태 코드 매핑은 api 계층에서 처리한다.

"""Immutable compliance envelope models, 15 statutory professions schema, and fail-closed exceptions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class ForbiddenStatutoryTitleError(ValueError):
    """Raised when an output contains statutory document titles reserved for licensed professionals."""

    def __init__(self, detected_titles: tuple[str, ...]) -> None:
        self.detected_titles = detected_titles
        super().__init__(f"Forbidden statutory title(s) detected: {', '.join(detected_titles)}")


class HighImpactAiProhibitedError(ValueError):
    """Raised when a request attempts prohibited high-impact AI usage under KR AI Basic Act Art. 2(4)."""

    def __init__(self, prohibited_use_case: str) -> None:
        self.prohibited_use_case = prohibited_use_case
        super().__init__(f"Prohibited high-impact AI use case blocked: {prohibited_use_case}")


class HighImpactAiUseCase(StrEnum):
    """High-impact AI decision domains permanently out-of-scope for basisbook."""

    INDIVIDUAL_HIRING_DECISION = "INDIVIDUAL_HIRING_DECISION"
    INDIVIDUAL_PERFORMANCE_EVALUATION = "INDIVIDUAL_PERFORMANCE_EVALUATION"
    INDIVIDUAL_TERMINATION_DECISION = "INDIVIDUAL_TERMINATION_DECISION"
    INDIVIDUAL_LOAN_UNDERWRITING = "INDIVIDUAL_LOAN_UNDERWRITING"


@dataclass(frozen=True, slots=True)
class StatutoryProfessionEntry:
    """One of the 15 Korean statutory licensed professions or registered sectors for handoff."""

    profession_code: str
    korean_name: str
    statutory_scope: str
    paid_referral_prohibited: bool = True


@dataclass(frozen=True, slots=True)
class NoticeAcknowledgmentDecision:
    """Result of verifying user pre-acknowledgment of reference-only simulation boundaries."""

    is_acknowledged: bool
    required_notice_version: str
    provided_notice_version: str
    http_status_if_blocked: int
    reason_code: str


@dataclass(frozen=True, slots=True)
class ComplianceMetadataEnvelope:
    """Non-bypassable legal disclaimer, AI disclosure, and licensed-profession handoff metadata."""

    notice_version: str
    statutory_legal_effect: bool
    submittable_as_statutory_filing: bool
    qualified_human_signoff_required: bool
    data_effective_date: str
    ai_generation_disclosure: str
    standard_disclaimer: str
    arithmetic_scope_statement: str
    paid_referral_prohibited: bool
    handoff_professions: tuple[StatutoryProfessionEntry, ...]
    artifact_sha256_hex: str


@dataclass(frozen=True, slots=True)
class ComplianceGuardedArtifact:
    """Final non-bypassable container combining verified calculation payload and compliance metadata."""

    domain_key: str
    payload: dict[str, Any]
    compliance: ComplianceMetadataEnvelope
