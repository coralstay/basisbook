#!/usr/bin/env python3
# ---
# title: tests.unit.test_stage1_ops_and_analytics
# description: '1단계 운영 게이트(OPS-01·02) 및 운영 분석 코어(UC-30·31·33·34·35·36·37·38·40) 결정론·반증 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 1단계에서 승격한 2개 운영 게이트와 9개 비즈니스 유즈케이스의 Decimal 보존식, Fail-Closed 차단,
#   만료·위조·우천 대체·의제매입·구조화 P0 증빙 불변식을 외부 의존성 없이 밀리초 단위로 검증한다.
# [동작] 입력: 합성 계약 파일·기준 팩·단가·실적·NOI·식음·채널·제휴·FinOps 픽스처 ->
#   처리: 각 순수 도메인 엔진 및 게이트 호출 -> 출력: unittest PASS/FAIL.
# [확인] PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v.
# [한계] HTTP 직렬화 및 미들웨어 통합은 FastAPI 라이브 검증에서 병행 확인한다.

"""Unit and falsification tests for Stage 1 ops gates (OPS-01..02) and analytics core (UC-30..40)."""

from __future__ import annotations

import sys
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
for extra_path in (REPOSITORY_ROOT / "src", REPOSITORY_ROOT / "scripts"):
    if str(extra_path) not in sys.path:
        sys.path.insert(0, str(extra_path))

from basisbook.domain.channel_revenue import ChannelInputMetrics, compare_distribution_channels  # noqa: E402
from basisbook.domain.estimation.expiry import (  # noqa: E402
    QuoteExpiryCandidate,
    QuoteExpiryStatus,
    audit_candidate_quote_expiry,
)
from basisbook.domain.expenditure_taxonomy.three_track import (  # noqa: E402
    CapitalizationTrack,
    StructuredP0Evidence,
    ThreeTrackPurchaseInput,
    classify_three_track_and_structured_p0,
)
from basisbook.domain.fnb_banquet import (  # noqa: E402
    FnbBanquetEstimateRequest,
    evaluate_fnb_and_banquet_estimate,
)
from basisbook.domain.hotel_operations.stabilized_noi import (  # noqa: E402
    NonRecurringAdjustmentItem,
    UsaliAnnualNoiInput,
    compute_annual_stabilized_noi,
)
from basisbook.domain.it_finops import (  # noqa: E402
    SecurityBaselineItem,
    SubscriptionLineInput,
    audit_it_subscriptions,
    evaluate_security_and_training_baseline,
)
from basisbook.domain.partner_packages import (  # noqa: E402
    PartnerSupplierOption,
    compare_partner_suppliers,
)
from basisbook.domain.variance_analytics import (  # noqa: E402
    VarianceLineInput,
    analyze_budget_vs_actual_variance,
)
from basisbook.ref_packs import (  # noqa: E402
    ReferencePackStatus,
    audit_all_reference_packs,
    resolve_reference_pack,
)
from pre_staging_gate import (  # noqa: E402
    create_signed_pre_staging_envelope,
    verify_pre_staging_envelope,
)


class TestStage1OpsAndAnalytics(unittest.TestCase):
    """Verify OPS-01..02 and UC-30, 31, 33, 34, 35, 36, 37, 38, 40 invariants."""

    def test_ops01_pre_staging_gate_blocks_pdf_and_detects_tampering(self) -> None:
        raw_pdf_bytes = b"%PDF-1.7 raw vendor quote"
        staged_csv_bytes = b"vendor,unit_price,unit\nAcme,12000,EA\n"
        with self.assertRaises(ValueError):
            create_signed_pre_staging_envelope(
                envelope_id="ENV-BAD",
                raw_source_filename="quote.pdf",
                raw_source_bytes=raw_pdf_bytes,
                staged_filename="quote.pdf",
                staged_bytes=raw_pdf_bytes,
                human_reviewer_id="reviewer-kim",
                signing_secret="local-test-secret-01",
            )

        envelope = create_signed_pre_staging_envelope(
            envelope_id="ENV-001",
            raw_source_filename="quote.pdf",
            raw_source_bytes=raw_pdf_bytes,
            staged_filename="quote.csv",
            staged_bytes=staged_csv_bytes,
            human_reviewer_id="reviewer-kim",
            signing_secret="local-test-secret-01",
        )
        valid_decision = verify_pre_staging_envelope(envelope, staged_csv_bytes, "local-test-secret-01")
        self.assertTrue(valid_decision.is_allowed)

        tampered_decision = verify_pre_staging_envelope(envelope, staged_csv_bytes + b"9", "local-test-secret-01")
        self.assertFalse(tampered_decision.is_allowed)
        self.assertIn("STAGED_PAYLOAD_SHA256_MISMATCH", tampered_decision.blocking_reasons)

        bad_sig_decision = verify_pre_staging_envelope(envelope, staged_csv_bytes, "wrong-secret-99")
        self.assertFalse(bad_sig_decision.is_allowed)
        self.assertIn("INVALID_HUMAN_REVIEWER_SIGNATURE", bad_sig_decision.blocking_reasons)

    def test_ops02_reference_pack_expiry_fail_closed_and_approval_override(self) -> None:
        active = resolve_reference_pack("kr_min_wage_2026", date(2026, 6, 15))
        self.assertEqual(active.status, ReferencePackStatus.ACTIVE)
        self.assertTrue(active.is_usable)

        expiring = resolve_reference_pack("kr_min_wage_2026", date(2026, 12, 15))
        self.assertEqual(expiring.status, ReferencePackStatus.EXPIRING_SOON)
        self.assertTrue(expiring.is_usable)

        expired_blocked = resolve_reference_pack("kr_min_wage_2026", date(2027, 1, 2))
        self.assertEqual(expired_blocked.status, ReferencePackStatus.EXPIRED_BLOCKED)
        self.assertFalse(expired_blocked.is_usable)

        expired_approved = resolve_reference_pack(
            "kr_min_wage_2026", date(2027, 1, 2), allow_expired_with_human_approval=True
        )
        self.assertEqual(expired_approved.status, ReferencePackStatus.EXPIRED_APPROVED)
        self.assertTrue(expired_approved.is_usable)
        self.assertTrue(expired_approved.requires_human_approval)

        summary = audit_all_reference_packs(date(2027, 1, 2))
        self.assertGreaterEqual(len(summary.expired_pack_ids), 4)
        self.assertIn("kr_municipal_ordinance_seoul_2026", summary.active_pack_ids)

    def test_uc30_quote_expiry_and_uc31_variance_conservation(self) -> None:
        audit = audit_candidate_quote_expiry(
            candidates=(
                QuoteExpiryCandidate("Q-1", "A사", "타월", Decimal("5000"), "EA", date(2026, 12, 1), date(2027, 2, 15)),
                QuoteExpiryCandidate("Q-2", "B사", "타월", Decimal("4800"), "EA", date(2026, 12, 1), date(2027, 1, 10)),
                QuoteExpiryCandidate("Q-3", "C사", "타월", Decimal("4700"), "EA", date(2026, 11, 1), date(2026, 12, 20)),
                QuoteExpiryCandidate("Q-4", "D사", "타월", Decimal("4900"), "EA", date(2026, 12, 1), None),
            ),
            reference_date=date(2027, 1, 1),
            warning_window_days=14,
        )
        self.assertEqual(audit.active_count, 1)
        self.assertEqual(audit.expiring_soon_count, 1)
        self.assertEqual(audit.expired_count, 1)
        self.assertEqual(audit.missing_validity_count, 1)
        self.assertEqual(len(audit.requote_checklist), 3)
        self.assertEqual(audit.items[1].status, QuoteExpiryStatus.EXPIRING_SOON)

        variance = analyze_budget_vs_actual_variance(
            "VAR-2027-Q1",
            (
                VarianceLineInput("L-1", "린넨", "EA", Decimal("100"), Decimal("10000"), Decimal("110"), Decimal("11500")),
                VarianceLineInput("L-2", "샴푸", "EA", Decimal("200"), Decimal("5000"), Decimal("195"), Decimal("5000")),
            ),
        )
        self.assertEqual(
            variance.total_price_variance_krw + variance.total_quantity_variance_krw,
            variance.total_variance_krw,
        )
        self.assertIn("L-1", variance.over_tolerance_line_ids)
        self.assertNotIn("L-2", variance.over_tolerance_line_ids)

    def test_uc33_three_track_capitalization_and_structured_p0_gate(self) -> None:
        valid_evidence = StructuredP0Evidence(
            document_sha256_hex="a" * 64,
            expiry_or_deadline_date=date(2027, 2, 28),
            measured_metric_name="hot_water_tank_celsius",
            measured_value_text="54C (<60C)",
            statutory_basis="감염병예방법 레지오넬라 관리지침",
        )
        report = classify_three_track_and_structured_p0((
            ThreeTrackPurchaseInput("R-1", "온수 탱크 긴급 정비", "법정 온도 미달", Decimal("3000000"), 1, False, True, valid_evidence),
            ThreeTrackPurchaseInput("R-2", "객실 매트리스 교체", "FF&E Reserve 집기 교체", Decimal("8000000"), 5, True, True, None),
            ThreeTrackPurchaseInput("R-3", "로비 대수선 리모델링", "실내건축 구조 보강", Decimal("45000000"), 10, False, False, None),
        ))
        self.assertEqual(report.decisions[0].capitalization_track, CapitalizationTrack.OPEX)
        self.assertEqual(report.decisions[0].final_priority_tier, "P0_mandatory")
        self.assertEqual(report.decisions[1].capitalization_track, CapitalizationTrack.FFE_RESERVE)
        self.assertEqual(report.decisions[1].final_priority_tier, "P1_value_add")
        self.assertEqual(report.decisions[2].capitalization_track, CapitalizationTrack.CAPEX)
        self.assertEqual(report.verified_p0_count, 1)
        self.assertEqual(report.downgraded_unstructured_p0_count, 1)

    def test_uc34_stabilized_noi_and_uc35_fnb_and_uc36_channels(self) -> None:
        noi = compute_annual_stabilized_noi(
            UsaliAnnualNoiInput(
                property_name="코랄스테이",
                fiscal_year=2026,
                annual_rooms_revenue_krw=Decimal("8000000000"),
                annual_fnb_revenue_krw=Decimal("2000000000"),
                annual_other_operated_revenue_krw=Decimal("0"),
                annual_departmental_expenses_krw=Decimal("3200000000"),
                annual_undistributed_expenses_krw=Decimal("2400000000"),
                schedule_11_property_tax_krw=Decimal("180000000"),
                schedule_11_insurance_krw=Decimal("60000000"),
                adjustments=(NonRecurringAdjustmentItem("ADJ-1", "일회성 보험금 수령", Decimal("120000000"), True),),
            )
        )
        self.assertEqual(noi.gross_operating_profit_krw, Decimal("4400000000"))
        self.assertEqual(noi.stabilized_annual_noi_krw, noi.reported_noi_krw - Decimal("120000000"))

        fnb = evaluate_fnb_and_banquet_estimate(
            FnbBanquetEstimateRequest(
                event_or_outlet_name="연회 갈라 디너",
                guest_count=200,
                food_revenue_per_guest_krw=Decimal("95000"),
                beverage_revenue_per_guest_krw=Decimal("25000"),
                banquet_casual_staff_count=12,
            )
        )
        self.assertGreater(fnb.estimated_deemed_input_vat_credit_krw, Decimal("0"))
        self.assertGreater(fnb.contribution_margin_krw, Decimal("0"))

        channels = compare_distribution_channels(
            "성수기",
            4500,
            (
                ChannelInputMetrics("DIRECT", "자사 직판", 1500, Decimal("200000"), Decimal("0"), Decimal("2.5"), Decimal("5000000")),
                ChannelInputMetrics("OTA", "글로벌 OTA", 2000, Decimal("210000"), Decimal("18.0"), Decimal("2.5"), Decimal("0")),
            ),
        )
        self.assertEqual(channels.highest_net_adr_channel_id, "DIRECT")

    def test_uc37_partner_suppliers_and_uc38_40_it_finops(self) -> None:
        partners = compare_partner_suppliers(
            "동해안 액티비티",
            10,
            (
                PartnerSupplierOption("S-OUT", "서핑 스쿨", "아웃도어", 2500, False, Decimal("65000"), Decimal("40000")),
                PartnerSupplierOption("S-IN", "실내 아로마 스파", "웰니스", 800, True, Decimal("70000"), Decimal("48000")),
            ),
            is_rain_or_adverse_weather=True,
        )
        self.assertEqual(partners.recommended_primary_supplier_id, "S-IN")
        self.assertEqual(partners.recommended_indoor_fallback_id, "S-IN")

        subs = audit_it_subscriptions((
            SubscriptionLineInput("SUB-1", "핵심 PMS 클라우드", "Cloud", True, 50, 50, Decimal("1200000")),
            SubscriptionLineInput("SUB-2", "중복 협업 툴", "SaaS", False, 30, 12, Decimal("600000"), True),
        ))
        self.assertEqual(subs.total_annual_savings_krw, Decimal("7200000"))

        sec = evaluate_security_and_training_baseline(
            (
                SecurityBaselineItem("SEC-1", "ISMS-P 갱신 심사", "SECURITY", Decimal("18000000"), date(2027, 1, 20)),
                SecurityBaselineItem("SEC-2", "도메인·SSL 만료", "INFRA", Decimal("350000"), date(2026, 12, 28)),
            ),
            reference_date=date(2027, 1, 1),
        )
        self.assertEqual(sec.expired_item_ids, ("SEC-2",))
        self.assertEqual(sec.expiring_soon_item_ids, ("SEC-1",))


if __name__ == "__main__":
    unittest.main()
