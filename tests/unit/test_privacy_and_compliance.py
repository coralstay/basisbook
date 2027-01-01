#!/usr/bin/env python3
# ---
# title: tests.unit.test_privacy_and_compliance
# description: 'UC-27 입구 개인·신용·민감정보 HTTP 422 차단·비반사·국외이전 게이트, UC-28/53 면책 봉투·금지명칭·15개 업역·고영향 AI 차단 및 UC-08 배낭 버킷 상한 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 개인정보 보호법·신용정보법·인공지능 기본법·약관법·표시광고법·15개 국가 전문자격사 경계와
#   예외 원문 비반사·배낭 OOM 상한이 실제 반증 입력에서 정확히 차단되는지 순수 stdlib로 검증한다.
# [동작] 입력: 합성 주민번호·외국인번호·카드번호·민감정보·금지명칭·고영향 AI·비정상 Decimal·대용량 버킷 ->
#   처리: privacy_guard, domain.compliance, deterministic_parsers, budget_optimizer 호출 ->
#   출력: 차단 여부·원문 비반사·면책 메타데이터 일치 단언.
# [확인] PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v.
# [한계] 오프라인 단위·반증 검증이며 실제 HTTP 왕복 통합은 컨테이너 스모크 테스트에서 보완한다.

"""Unit and falsification tests for UC-27 privacy guard, UC-28/53 compliance envelope, and UC-08 DoS cap."""

from __future__ import annotations

import hashlib
import json
import unittest
from decimal import Decimal
from pathlib import Path

from basisbook.api.privacy_guard import (
    PrivacyClearanceToken,
    build_privacy_block_response,
    evaluate_overseas_transfer_gate,
    sanitize_validation_error_detail,
    scan_payload_for_prohibited_data,
    scan_raw_bytes_for_prohibited_data,
)
from basisbook.domain.budget_optimizer.models import (
    BudgetDomainScope,
    BudgetRequestItem,
    ItemValueScores,
    ProcurementOption,
)
from basisbook.domain.budget_optimizer.optimizer import MAX_KNAPSACK_BUCKETS, optimize_budget_allocation
from basisbook.domain.compliance import (
    CURRENT_NOTICE_VERSION,
    STATUTORY_PROFESSION_REGISTRY,
    ForbiddenStatutoryTitleError,
    HighImpactAiProhibitedError,
    HighImpactAiUseCase,
    detect_forbidden_statutory_titles,
    resolve_handoff_professions,
    validate_non_high_impact_ai_usage,
    verify_notice_acknowledgment,
    wrap_compliance_guarded_artifact,
)
from basisbook.domain.ingestion.deterministic_parsers import parse_unit_price_candidates_from_bytes


class TestPrivacyAndComplianceGates(unittest.TestCase):
    """Verify P0-1 privacy blocking, non-reflection, overseas gate, compliance envelope, and DoS cap."""

    def test_blocks_korean_rrn_foreigner_id_card_and_sensitive_health_without_reflection(self) -> None:
        synthetic_rrn = "900101-1234567"
        synthetic_foreigner = "910202-5234567"
        synthetic_card = "4532-0151-1283-0366"
        payload = {
            "raw_text": f"참조 {synthetic_rrn} / {synthetic_foreigner} / 카드 {synthetic_card} / 특수건강진단 결과 이상",
            "employee_name": "홍길동",
            "개인신용점수": 820,
        }
        report = scan_raw_bytes_for_prohibited_data(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
        self.assertFalse(report.is_clean)
        categories = {finding.category for finding in report.violations}
        self.assertIn("KR_RRN", categories)
        self.assertIn("KR_FOREIGNER_ID", categories)
        self.assertIn("PAYMENT_CARD_NUMBER", categories)
        self.assertIn("SENSITIVE_HEALTH_DATA", categories)
        self.assertIn("INDIVIDUAL_IDENTITY_KEY", categories)
        self.assertIn("PERSONAL_CREDIT_KEY", categories)

        response_body = build_privacy_block_response(report)
        serialized = json.dumps(response_body, ensure_ascii=False)
        self.assertNotIn(synthetic_rrn, serialized)
        self.assertNotIn(synthetic_foreigner, serialized)
        self.assertNotIn(synthetic_card, serialized)
        self.assertNotIn("홍길동", serialized)

    def test_allows_anonymized_corporate_aggregates_and_budget_terms(self) -> None:
        clean_payload = {
            "hotel_name": "코랄스테이 제주",
            "headcount_total": 85,
            "notes": "야간작업 특수건강진단 예산 편성 및 장애인고용부담금 집계",
            "raw_text": "vendor,unit_price,unit\n업체A,25500,EA\n",
        }
        report = scan_payload_for_prohibited_data(clean_payload)
        self.assertTrue(report.is_clean, report.violations)

    def test_parser_invalid_decimal_does_not_reflect_raw_input_value(self) -> None:
        secret_like_token = "SENSITIVE_TOKEN_990101"
        csv_bytes = f"vendor,unit_price,unit\n업체A,{secret_like_token},EA\n".encode()
        with self.assertRaises(ValueError) as context:
            parse_unit_price_candidates_from_bytes("quotes.csv", csv_bytes)
        self.assertNotIn(secret_like_token, str(context.exception))

    def test_overseas_transfer_gate_defaults_to_block_and_requires_matching_clearance(self) -> None:
        aggregate_payload = {"department": "housekeeping", "monthly_cost_krw": "45000000"}
        domestic = evaluate_overseas_transfer_gate(aggregate_payload, "asia-northeast3")
        self.assertTrue(domestic.allowed)
        self.assertEqual(domestic.reason_code, "DOMESTIC_REGION_ALLOWED")

        blocked_default = evaluate_overseas_transfer_gate(
            aggregate_payload, "us-central1", allow_overseas_override=False
        )
        self.assertFalse(blocked_default.allowed)
        self.assertEqual(blocked_default.reason_code, "OVERSEAS_TRANSFER_DISABLED")

        blocked_missing_token = evaluate_overseas_transfer_gate(
            aggregate_payload, "us-central1", allow_overseas_override=True
        )
        self.assertFalse(blocked_missing_token.allowed)
        self.assertEqual(blocked_missing_token.reason_code, "MISSING_CLEARANCE_TOKEN")

        canonical_hash = hashlib.sha256(
            json.dumps(aggregate_payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()
        valid_token = PrivacyClearanceToken(
            token_id="CLR-2027-001", payload_sha256_hex=canonical_hash, verified_by="cpo-review"
        )
        cleared = evaluate_overseas_transfer_gate(
            aggregate_payload,
            "us-central1",
            clearance_token=valid_token,
            allow_overseas_override=True,
        )
        self.assertTrue(cleared.allowed)
        self.assertEqual(cleared.reason_code, "OVERSEAS_TRANSFER_CLEARED")

        pii_payload = {"raw_text": "880505-1234567"}
        blocked_rescan = evaluate_overseas_transfer_gate(
            pii_payload, "asia-northeast3", allow_overseas_override=True
        )
        self.assertFalse(blocked_rescan.allowed)
        self.assertEqual(blocked_rescan.reason_code, "RESCAN_PII_DETECTED")

    def test_compliance_envelope_blocks_forbidden_titles_and_lists_15_professions(self) -> None:
        self.assertEqual(len(STATUTORY_PROFESSION_REGISTRY), 15)
        self.assertTrue(all(entry.paid_referral_prohibited for entry in STATUTORY_PROFESSION_REGISTRY))
        self.assertGreaterEqual(len(resolve_handoff_professions("valuation")), 3)

        self.assertEqual(detect_forbidden_statutory_titles({"markdown": "감정평가서 초안"}), ("감정평가서",))
        with self.assertRaises(ForbiddenStatutoryTitleError):
            wrap_compliance_guarded_artifact(
                domain_key="valuation",
                payload={"markdown": "본 문서는 공식 세무조정계산서입니다."},
                data_effective_date="2026-09-01",
            )

        artifact = wrap_compliance_guarded_artifact(
            domain_key="hotel_operations",
            payload={"markdown": "참고용 월간 운영 시뮬레이션 요약"},
            data_effective_date="2026-09-01",
            uses_ai_summary=True,
        )
        self.assertFalse(artifact.compliance.statutory_legal_effect)
        self.assertFalse(artifact.compliance.submittable_as_statutory_filing)
        self.assertTrue(artifact.compliance.qualified_human_signoff_required)
        self.assertTrue(artifact.compliance.paid_referral_prohibited)
        self.assertIn("인공지능 기본법 제31조", artifact.compliance.ai_generation_disclosure)
        self.assertIn("고의 또는 중대한 과실", artifact.compliance.standard_disclaimer)
        self.assertEqual(len(artifact.compliance.artifact_sha256_hex), 64)

    def test_notice_acknowledgment_http_428_and_high_impact_ai_blocking(self) -> None:
        unacked = verify_notice_acknowledgment(notice_acknowledged=False)
        self.assertFalse(unacked.is_acknowledged)
        self.assertEqual(unacked.http_status_if_blocked, 428)

        mismatched = verify_notice_acknowledgment(notice_acknowledged=True, notice_version="2025.01-old")
        self.assertFalse(mismatched.is_acknowledged)
        self.assertEqual(mismatched.reason_code, "NOTICE_VERSION_MISMATCH")

        acked = verify_notice_acknowledgment(notice_acknowledged=True, notice_version=CURRENT_NOTICE_VERSION)
        self.assertTrue(acked.is_acknowledged)

        with self.assertRaises(HighImpactAiProhibitedError):
            validate_non_high_impact_ai_usage(HighImpactAiUseCase.INDIVIDUAL_HIRING_DECISION.value)
        with self.assertRaises(HighImpactAiProhibitedError):
            validate_non_high_impact_ai_usage(free_text_context="신청자 개인 대출 심사 자동 승인")
        with self.assertRaises(HighImpactAiProhibitedError):
            validate_non_high_impact_ai_usage(free_text_context='{"mode": "individual_hiring_decision"}')

        sanitized_err = sanitize_validation_error_detail("request_validation_failed", "amount")
        self.assertEqual(sanitized_err["error"], "request_validation_failed")
        self.assertNotIn("input", sanitized_err)

    def test_notice_file_and_pyproject_exclude_agpl_minio_dependency(self) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        pyproject_text = (repo_root / "pyproject.toml").read_text(encoding="utf-8")
        self.assertNotIn('"minio', pyproject_text)
        self.assertIn("google-cloud-storage", pyproject_text)

        notice_text = (repo_root / "NOTICE").read_text(encoding="utf-8")
        self.assertIn("@mermaid-js/mermaid-cli", notice_text)
        self.assertIn("LGPL-3.0", notice_text)
        self.assertIn("google-cloud-storage", notice_text)

    def test_budget_optimizer_blocks_excessive_knapsack_buckets_oom_dos(self) -> None:
        item = BudgetRequestItem(
            request_id="REQ-DOS",
            department="객실팀",
            domain_scope=BudgetDomainScope.HOTEL_OPERATIONS,
            title="대용량 버킷 테스트",
            value_scores=ItemValueScores(
                financial_impact_score=Decimal("80"),
                guest_experience_score=Decimal("70"),
                seasonal_urgency_score=Decimal("60"),
                supply_risk_score=Decimal("50"),
            ),
            discretionary_options=(
                ProcurementOption(
                    option_id="OPT-1",
                    option_label="표준",
                    total_cost_krw=Decimal("10000"),
                ),
            ),
        )
        with self.assertRaises(ValueError) as context:
            optimize_budget_allocation(
                plan_id="PLAN-DOS",
                plan_title="OOM 방어 검증",
                total_budget_krw=Decimal(MAX_KNAPSACK_BUCKETS + 100),
                request_items=(item,),
                budget_bucket_krw=Decimal("1"),
            )
        self.assertIn(str(MAX_KNAPSACK_BUCKETS), str(context.exception))


if __name__ == "__main__":
    unittest.main()
