# ---
# title: basisbook.domain.audit_ledger
# description: '개인정보 없는 비식별 검토·승인 증적 SHA-256 해시 체인 원장 및 조회·무결성 검증(UC-54) 순수 도메인 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 계산 산출물이 변조되지 않았고 사전 고지 버전·기준일·도메인 경계를 통과했음을 개인정보 저장 없이
#   SHA-256 해시 체인으로 보존·조회·검증(GCS Bucket Lock 3~5년 WORM 계약 대응)해야 한다.
# [동작] 입력: request_id, domain_key, route_path, notice_version, data_effective_date, artifact_sha256_hex ->
#   처리: 해시 체인 추가 기록 -> 조회·전수 무결성 검증 -> 출력: AuditHashQueryResult / AuditChainVerificationReport.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 GET /api/v1/audit/evidence-hashes.
# [한계] 인메모리 순수 코어 원장이며, 클라우드 영속화(GCS Bucket Lock WORM)는 2단계 어댑터로 연결한다.

"""Pure stdlib de-identified SHA-256 hash-chained audit evidence ledger (UC-54)."""

from basisbook.domain.audit_ledger.engine import (
    DEFAULT_BUCKET_LOCK_RETENTION_YEARS,
    GENESIS_CHAIN_HASH_HEX,
    AuditChainVerificationReport,
    AuditEvidenceEntry,
    AuditHashQueryResult,
    DeidentifiedAuditHashLedger,
    query_audit_evidence_hashes,
    record_audit_evidence_entry,
    verify_audit_hash_chain,
)

__all__ = [
    "AuditChainVerificationReport",
    "AuditEvidenceEntry",
    "AuditHashQueryResult",
    "DEFAULT_BUCKET_LOCK_RETENTION_YEARS",
    "DeidentifiedAuditHashLedger",
    "GENESIS_CHAIN_HASH_HEX",
    "query_audit_evidence_hashes",
    "record_audit_evidence_entry",
    "verify_audit_hash_chain",
]
