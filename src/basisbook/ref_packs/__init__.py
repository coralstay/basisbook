# ---
# title: basisbook.ref_packs
# description: '시행일 버전(effective_from/effective_to) 기반 공표 기준 팩 레지스트리 패키지'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 최저임금·4대보험·노임단가·제비율·세율·지자체 조례 기준 팩의 시행일과 만료일을 단일 진입점으로 관리한다.
# [동작] registry 모듈의 모델·조회·만료 감사 함수를 공개한다.
# [확인] tests/unit/test_stage1_ops_and_analytics.py.
# [한계] 기준 팩 개정 시 공표 원문 확인 후 버전 항목을 추가한다.

"""Effective-date versioned reference data packs for statutory rates, wages, taxes, and municipal ordinances."""

from basisbook.ref_packs.registry import (
    DEFAULT_REFERENCE_PACKS,
    ReferencePackAuditSummary,
    ReferencePackEntry,
    ReferencePackLookupResult,
    ReferencePackStatus,
    audit_all_reference_packs,
    compute_reference_pack_sha256,
    resolve_reference_pack,
)

__all__ = [
    "DEFAULT_REFERENCE_PACKS",
    "ReferencePackAuditSummary",
    "ReferencePackEntry",
    "ReferencePackLookupResult",
    "ReferencePackStatus",
    "audit_all_reference_packs",
    "compute_reference_pack_sha256",
    "resolve_reference_pack",
]
