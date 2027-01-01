# ---
# title: basisbook.domain.compliance
# description: 'ComplianceGuardedArtifact 비우회 면책 봉투·금지명칭 차단·15개 국가 전문자격사 핸드오프·사전 고지(HTTP 428)·고영향 AI 차단 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 모든 참고용 시뮬레이션 산출물이 법정 문서로 오인되거나 고영향 AI 용도로 오남용되지 않도록
#   순수 표준 라이브러리 규정준수 봉투와 15개 법정 업역 핸드오프 계약을 제공한다.
# [동작] models와 guard의 공개 기호를 패키지 최상위에서 재노출한다.
# [확인] tests/unit/test_privacy_and_compliance.py 및 tests/unit/test_domain_policies.py(외부 import 0건).
# [한계] 법적 효력 부여나 유상 알선은 범위 밖이며 결정론적 1차 규정준수 게이트만 제공한다.

"""Pure stdlib compliance envelope, forbidden-title linter, notice gate, and 15-profession handoff."""

from basisbook.domain.compliance.guard import (
    AI_DISCLOSURE_DETERMINISTIC_TEXT,
    ARITHMETIC_SCOPE_TEXT,
    CURRENT_NOTICE_VERSION,
    FORBIDDEN_STATUTORY_TITLES,
    STANDARD_DISCLAIMER_TEXT,
    STATUTORY_PROFESSION_REGISTRY,
    detect_forbidden_statutory_titles,
    resolve_handoff_professions,
    validate_non_high_impact_ai_usage,
    verify_notice_acknowledgment,
    wrap_compliance_guarded_artifact,
)
from basisbook.domain.compliance.models import (
    ComplianceGuardedArtifact,
    ComplianceMetadataEnvelope,
    ForbiddenStatutoryTitleError,
    HighImpactAiProhibitedError,
    HighImpactAiUseCase,
    NoticeAcknowledgmentDecision,
    StatutoryProfessionEntry,
)

__all__ = [
    "AI_DISCLOSURE_DETERMINISTIC_TEXT",
    "ARITHMETIC_SCOPE_TEXT",
    "CURRENT_NOTICE_VERSION",
    "FORBIDDEN_STATUTORY_TITLES",
    "STANDARD_DISCLAIMER_TEXT",
    "STATUTORY_PROFESSION_REGISTRY",
    "ComplianceGuardedArtifact",
    "ComplianceMetadataEnvelope",
    "ForbiddenStatutoryTitleError",
    "HighImpactAiProhibitedError",
    "HighImpactAiUseCase",
    "NoticeAcknowledgmentDecision",
    "StatutoryProfessionEntry",
    "detect_forbidden_statutory_titles",
    "resolve_handoff_professions",
    "validate_non_high_impact_ai_usage",
    "verify_notice_acknowledgment",
    "wrap_compliance_guarded_artifact",
]
