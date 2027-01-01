#!/usr/bin/env python3
# ---
# title: scripts.pre_staging_gate
# description: '외곽 사람 서명 Document Pre-Staging Gate(비허용 PDF·XML·HTML 차단, 7종 계약 파일 SHA-256 봉투 생성·검증)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 외부 PDF 견적서나 비정형 문서를 도메인 코어에 직접 투입하면 비결정적 파싱 오차가 발생하므로,
#   외곽 전처리 단계에서 7종 계약 형식으로 변환한 뒤 사람 서명 검수와 SHA-256 봉투가 검증된 파일만 반입한다.
# [동작] 입력: 원본 파일명·변환 파일명·바이트·검수자 식별자·서명 키 ->
#   처리: 7종 허용 확장자 검증 -> PDF/XML/HTML 원천 차단 -> 바이트 SHA-256 및 사람 서명 HMAC 검증 ->
#   출력: PreStagingEnvelope 및 PreStagingGateDecision(PASS/FAIL).
# [확인] tests/unit/test_stage1_ops_and_analytics.py 및 python3 -B scripts/pre_staging_gate.py --help.
# [한계] 실제 PDF 텍스트 추출은 외곽 별도 도구가 수행하며 본 게이트는 반입 계약·해시 무결성·사람 검수 서명만 통제한다.

"""Human-signed Document Pre-Staging Gate enforcing 7-format contract and SHA-256 provenance."""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

ALLOWED_CONTRACT_EXTENSIONS: frozenset[str] = frozenset({
    ".csv",
    ".tsv",
    ".json",
    ".jsonl",
    ".yaml",
    ".yml",
    ".md",
    ".txt",
})
FORBIDDEN_RAW_EXTENSIONS: frozenset[str] = frozenset({".pdf", ".xml", ".html", ".htm", ".doc", ".docx", ".xlsx"})


@dataclass(frozen=True, slots=True)
class PreStagingEnvelope:
    """Tamper-evident provenance envelope signed by a human reviewer before core ingestion."""

    envelope_id: str
    raw_source_filename: str
    raw_source_sha256_hex: str
    staged_filename: str
    staged_extension: str
    staged_sha256_hex: str
    human_reviewer_id: str
    reviewed_at_utc: str
    reviewer_signature_hex: str
    review_notes: str = ""


@dataclass(frozen=True, slots=True)
class PreStagingGateDecision:
    """Fail-Closed verdict deciding whether a staged document may enter the deterministic core."""

    is_allowed: bool
    envelope_id: str
    staged_filename: str
    staged_sha256_hex: str
    blocking_reasons: tuple[str, ...]


def _compute_signature(
    envelope_id: str,
    raw_source_sha256_hex: str,
    staged_filename: str,
    staged_sha256_hex: str,
    human_reviewer_id: str,
    reviewed_at_utc: str,
    signing_secret: str,
) -> str:
    canonical_payload = "|".join((
        envelope_id,
        raw_source_sha256_hex,
        staged_filename,
        staged_sha256_hex,
        human_reviewer_id,
        reviewed_at_utc,
    )).encode("utf-8")
    return hmac.new(signing_secret.encode("utf-8"), canonical_payload, hashlib.sha256).hexdigest()


def create_signed_pre_staging_envelope(
    *,
    envelope_id: str,
    raw_source_filename: str,
    raw_source_bytes: bytes,
    staged_filename: str,
    staged_bytes: bytes,
    human_reviewer_id: str,
    signing_secret: str,
    review_notes: str = "",
    reviewed_at_utc: str | None = None,
) -> PreStagingEnvelope:
    """Validate staged contract format and issue a human-signed SHA-256 provenance envelope."""
    staged_extension = Path(staged_filename).suffix.lower()
    if staged_extension in FORBIDDEN_RAW_EXTENSIONS or staged_extension not in ALLOWED_CONTRACT_EXTENSIONS:
        raise ValueError(f"Unsupported staged format '{staged_extension}'; only 7 contract formats are allowed")
    cleaned_reviewer = human_reviewer_id.strip()
    if len(cleaned_reviewer) < 3:
        raise ValueError("Human reviewer identifier must be at least 3 characters")
    cleaned_secret = signing_secret.strip()
    if len(cleaned_secret) < 8:
        raise ValueError("Signing secret must be at least 8 characters")
    if not staged_bytes:
        raise ValueError("Staged contract payload must not be empty")

    raw_digest = hashlib.sha256(raw_source_bytes).hexdigest()
    staged_digest = hashlib.sha256(staged_bytes).hexdigest()
    timestamp_iso = reviewed_at_utc or datetime.now(UTC).isoformat()
    signature_hex = _compute_signature(
        envelope_id,
        raw_digest,
        staged_filename,
        staged_digest,
        cleaned_reviewer,
        timestamp_iso,
        cleaned_secret,
    )
    return PreStagingEnvelope(
        envelope_id=envelope_id,
        raw_source_filename=raw_source_filename,
        raw_source_sha256_hex=raw_digest,
        staged_filename=staged_filename,
        staged_extension=staged_extension,
        staged_sha256_hex=staged_digest,
        human_reviewer_id=cleaned_reviewer,
        reviewed_at_utc=timestamp_iso,
        reviewer_signature_hex=signature_hex,
        review_notes=review_notes.strip(),
    )


def verify_pre_staging_envelope(
    envelope: PreStagingEnvelope,
    staged_bytes: bytes,
    signing_secret: str,
) -> PreStagingGateDecision:
    """Verify format allowlist, byte SHA-256 integrity, and human reviewer HMAC signature."""
    blocking_reasons: list[str] = []
    staged_extension = Path(envelope.staged_filename).suffix.lower()
    if staged_extension in FORBIDDEN_RAW_EXTENSIONS or staged_extension not in ALLOWED_CONTRACT_EXTENSIONS:
        blocking_reasons.append("FORBIDDEN_OR_UNSUPPORTED_STAGED_FORMAT")

    actual_digest = hashlib.sha256(staged_bytes).hexdigest()
    if not hmac.compare_digest(actual_digest, envelope.staged_sha256_hex):
        blocking_reasons.append("STAGED_PAYLOAD_SHA256_MISMATCH")

    if len(envelope.human_reviewer_id.strip()) < 3:
        blocking_reasons.append("MISSING_HUMAN_REVIEWER_ID")

    expected_signature = _compute_signature(
        envelope.envelope_id,
        envelope.raw_source_sha256_hex,
        envelope.staged_filename,
        envelope.staged_sha256_hex,
        envelope.human_reviewer_id,
        envelope.reviewed_at_utc,
        signing_secret.strip(),
    )
    if not hmac.compare_digest(expected_signature, envelope.reviewer_signature_hex):
        blocking_reasons.append("INVALID_HUMAN_REVIEWER_SIGNATURE")

    return PreStagingGateDecision(
        is_allowed=not blocking_reasons,
        envelope_id=envelope.envelope_id,
        staged_filename=envelope.staged_filename,
        staged_sha256_hex=actual_digest,
        blocking_reasons=tuple(blocking_reasons),
    )


def main(argv: list[str] | None = None) -> int:
    """Verify a JSON pre-staging envelope file against a staged contract document on disk."""
    parser = argparse.ArgumentParser(description="Verify human-signed basisbook Document Pre-Staging Gate envelope.")
    parser.add_argument("--envelope", type=Path, required=True, help="Path to envelope JSON file")
    parser.add_argument("--staged-file", type=Path, required=True, help="Path to staged 7-format contract file")
    parser.add_argument("--secret", required=True, help="Human review verification secret")
    args = parser.parse_args(argv)

    raw_envelope = json.loads(args.envelope.read_text(encoding="utf-8"))
    envelope = PreStagingEnvelope(**raw_envelope)
    decision = verify_pre_staging_envelope(envelope, args.staged_file.read_bytes(), args.secret)
    print(json.dumps(asdict(decision), ensure_ascii=False, indent=2))
    return 0 if decision.is_allowed else 1


if __name__ == "__main__":
    sys.exit(main())
