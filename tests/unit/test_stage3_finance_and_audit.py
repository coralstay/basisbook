#!/usr/bin/env python3
# ---
# title: tests.unit.test_stage3_finance_and_audit
# description: '3단계 자금·보험(UC-47~49)·가치평가(UC-22/50)·세무/K-IFRS(UC-25/26/51)·인수실사(UC-52)·감사해시원장(UC-54) 결정론·반증 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 3단계 5개 순수 도메인 패키지의 Decimal 결정론, 금지명칭 0건, 일몰·추징·최소납부세제, 3모드 가치평가,
#   목표 IRR 입찰가 역산, 비식별 해시 체인 변조 탐지를 표준 라이브러리만으로 자동 회귀 검증한다.
# [동작] 입력: 10종 유즈케이스 정상·경계 픽스처 -> 처리: 도메인 엔진 + ComplianceGuardedArtifact + AuditHashLedger 검증 ->
#   출력: unittest PASS/FAIL.
# [확인] PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v.
# [한계] FastAPI 라이브 HTTP 통합 검증은 로컬호스트 ASGI/uvicorn 검증 단계에서 함께 수행한다.

"""Pure stdlib unit and falsification tests for Stage 3 finance, tax, valuation, acquisition DD, and audit ledger."""

from __future__ import annotations

import sys
import unittest
from dataclasses import asdict, replace
from datetime import date
from decimal import Decimal
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[2] / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from basisbook.domain.acquisition_dd import (  # noqa: E402
    AcquisitionDueDiligenceInput,
    DueDiligenceDecisionBand,
    evaluate_acquisition_due_diligence,
)
from basisbook.domain.audit_ledger import (  # noqa: E402
    DeidentifiedAuditHashLedger,
    query_audit_evidence_hashes,
    record_audit_evidence_entry,
    verify_audit_hash_chain,
)
from basisbook.domain.compliance import wrap_compliance_guarded_artifact  # noqa: E402
from basisbook.domain.tax_accounting_kr import (  # noqa: E402
    AcquisitionTaxBranchInput,
    AcquisitionTransactionKind,
    AssetOperatingModel,
    KifrsBridgeInput,
    KoreaFiveTaxesInput,
    build_kifrs_eight_standards_bridge,
    evaluate_acquisition_tax_six_branches,
    simulate_korea_five_taxes,
)
from basisbook.domain.treasury_insurance import (  # noqa: E402
    FinancingLeaseAndPgInput,
    InsuranceCoverageType,
    InsuranceProgramQuote,
    TourismFundCompareInput,
    TourismLoanPurpose,
    compare_financing_lease_and_pg,
    compare_insurance_programs,
    compare_tourism_fund_vs_market_loan,
)
from basisbook.domain.valuation import (  # noqa: E402
    MultiMethodValuationInput,
    RefinancingAndBidInput,
    ValuationPurposeMode,
    evaluate_refinancing_and_target_irr_bid,
    simulate_multi_method_valuation,
)


class TestStage3FinanceAndAudit(unittest.TestCase):
    """Verify Stage 3 treasury, valuation, tax/K-IFRS, acquisition DD, and audit ledger invariants."""

    def test_uc47_48_49_treasury_and_insurance_engines(self) -> None:
        insurance_report = compare_insurance_programs(
            "제주 해안 호텔",
            Decimal("4200"),
            (
                InsuranceProgramQuote(
                    quote_id="Q-CGL-1",
                    insurer_alias="손보A",
                    coverage_type=InsuranceCoverageType.COMMERCIAL_GENERAL_LIABILITY,
                    annual_premium_krw=Decimal("18000000"),
                    coverage_limit_krw=Decimal("5000000000"),
                ),
                InsuranceProgramQuote(
                    quote_id="Q-CGL-2",
                    insurer_alias="손보B",
                    coverage_type=InsuranceCoverageType.COMMERCIAL_GENERAL_LIABILITY,
                    annual_premium_krw=Decimal("22500000"),
                    coverage_limit_krw=Decimal("5000000000"),
                ),
            ),
        )
        self.assertTrue(insurance_report.requires_special_building_fire_insurance)
        self.assertEqual(insurance_report.lowest_combined_annual_premium_krw, Decimal("18000000"))
        self.assertEqual(insurance_report.total_spread_savings_potential_krw, Decimal("4500000"))
        self.assertTrue(any("P0_MANDATORY_FIRE_COVERAGE_GAP" in alert for alert in insurance_report.mandatory_gap_alerts))
        self.assertEqual(len(insurance_report.deterministic_hash_sha256), 64)

        financing_report = compare_financing_lease_and_pg(
            FinancingLeaseAndPgInput(
                scenario_name="객실 셔틀·주방장비 리스 및 카드수수료",
                asset_purchase_price_krw=Decimal("180000000"),
                asset_salvage_value_krw=Decimal("20000000"),
                lease_term_months=36,
                monthly_lease_payment_krw=Decimal("4800000"),
                incremental_borrowing_rate_percent=Decimal("5.50"),
                loan_principal_krw=Decimal("500000000"),
                loan_annual_interest_percent=Decimal("6.00"),
                loan_term_months=60,
                annual_domestic_card_volume_krw=Decimal("3000000000"),
                annual_foreign_card_volume_krw=Decimal("1000000000"),
                annual_pg_fixed_fee_krw=Decimal("6000000"),
            )
        )
        self.assertGreater(financing_report.kifrs_1116_lease_liability_pv_krw, Decimal("0"))
        self.assertLess(
            financing_report.kifrs_1116_lease_liability_pv_krw,
            financing_report.total_undiscounted_lease_payments_krw,
        )
        self.assertGreater(financing_report.loan_total_interest_krw, Decimal("0"))
        self.assertEqual(financing_report.annual_total_payment_processing_cost_krw, Decimal("103000000"))

        tourism_report = compare_tourism_fund_vs_market_loan(
            TourismFundCompareInput(
                project_name="리조트 전면 리모델링 기금 조달",
                loan_purpose=TourismLoanPurpose.RENOVATION_REMODELING,
                requested_principal_krw=Decimal("10000000000"),
                base_reference_rate_percent=Decimal("4.25"),
                tourism_fund_discount_percent_points=Decimal("1.25"),
                market_loan_annual_rate_percent=Decimal("6.50"),
                grace_period_years=3,
                repayment_years=5,
            )
        )
        self.assertEqual(tourism_report.statutory_fund_cap_krw, Decimal("8000000000"))
        self.assertEqual(tourism_report.eligible_fund_principal_krw, Decimal("8000000000"))
        self.assertEqual(tourism_report.overflow_market_principal_krw, Decimal("2000000000"))
        self.assertEqual(tourism_report.tourism_fund_effective_rate_percent, Decimal("3.00"))
        self.assertGreater(tourism_report.total_interest_savings_krw, Decimal("0"))

        for payload in (asdict(insurance_report), asdict(financing_report), asdict(tourism_report)):
            guarded = wrap_compliance_guarded_artifact(
                domain_key="treasury_insurance",
                payload=payload,
                data_effective_date="2026-09-01",
            )
            self.assertFalse(guarded.compliance.statutory_legal_effect)

    def test_uc22_and_uc50_valuation_9_methods_3_modes_and_bid_solver(self) -> None:
        valuation_report = simulate_multi_method_valuation(
            MultiMethodValuationInput(
                property_name="부산 오션뷰 150실",
                room_count=150,
                stabilized_annual_noi_krw=Decimal("2400000000"),
            )
        )
        self.assertEqual(valuation_report.direct_capitalization_reference_value_krw, Decimal("40000000000"))
        self.assertLess(
            valuation_report.rushmore_pure_real_estate_value_krw,
            valuation_report.rushmore_going_concern_value_krw,
        )
        self.assertEqual(len(valuation_report.cap_rate_sensitivity), 3)

        mode_1113 = evaluate_refinancing_and_target_irr_bid(
            RefinancingAndBidInput(
                property_name="부산 오션뷰 150실",
                valuation_mode=ValuationPurposeMode.KIFRS_1113_FAIR_VALUE,
                stabilized_annual_noi_krw=Decimal("2400000000"),
                reference_property_value_krw=Decimal("40000000000"),
                holding_period_years=8,
                selling_cost_percent=Decimal("2.50"),
            )
        )
        self.assertEqual(mode_1113.applied_selling_cost_percent, Decimal("0.00"))
        self.assertEqual(
            mode_1113.binding_max_loan_krw,
            min(
                mode_1113.max_debt_by_ltv_krw,
                mode_1113.max_debt_by_dscr_krw,
                mode_1113.max_debt_by_debt_yield_krw,
            ),
        )
        self.assertGreater(mode_1113.solved_target_irr_bid_price_krw, Decimal("0"))
        self.assertLessEqual(abs(mode_1113.verification_npv_at_target_irr_krw), Decimal("50"))

        mode_1036 = evaluate_refinancing_and_target_irr_bid(
            RefinancingAndBidInput(
                property_name="부산 오션뷰 150실",
                valuation_mode=ValuationPurposeMode.KIFRS_1036_VALUE_IN_USE,
                stabilized_annual_noi_krw=Decimal("2400000000"),
                reference_property_value_krw=Decimal("40000000000"),
                holding_period_years=10,
            )
        )
        self.assertEqual(mode_1036.applied_holding_years, 5)
        self.assertTrue(mode_1036.enhancement_capex_excluded)

        for payload in (asdict(valuation_report), asdict(mode_1113), asdict(mode_1036)):
            guarded = wrap_compliance_guarded_artifact(
                domain_key="valuation",
                payload=payload,
                data_effective_date="2026-09-01",
            )
            self.assertFalse(guarded.compliance.statutory_legal_effect)

    def test_uc25_uc51_and_uc26_korea_taxes_and_kifrs_bridge(self) -> None:
        five_tax_report = simulate_korea_five_taxes(
            KoreaFiveTaxesInput(
                entity_name="코랄스테이 운영법인",
                reference_date=date(2026, 9, 1),
                annual_taxable_income_krw=Decimal("1500000000"),
                is_reit_or_pfv=True,
                acquisition_price_krw=Decimal("10000000000"),
                building_assessed_value_krw=Decimal("6000000000"),
                land_assessed_value_krw=Decimal("12000000000"),
                annual_taxable_revenue_krw=Decimal("8000000000"),
                annual_input_vat_krw=Decimal("450000000"),
                foreign_tourist_vat_refund_sales_krw=Decimal("500000000"),
                fnb_agricultural_purchase_krw=Decimal("212000000"),
            )
        )
        self.assertEqual(five_tax_report.corporate_tax_national_krw, Decimal("300000000"))
        self.assertGreater(five_tax_report.comprehensive_real_estate_tax_krw, Decimal("0"))
        self.assertTrue(five_tax_report.is_foreign_tourist_vat_refund_active)
        self.assertEqual(five_tax_report.fnb_deemed_input_vat_credit_krw, Decimal("12000000"))

        expired_vat = simulate_korea_five_taxes(
            KoreaFiveTaxesInput(
                entity_name="코랄스테이 운영법인",
                reference_date=date(2029, 1, 15),
                annual_taxable_income_krw=Decimal("500000000"),
                foreign_tourist_vat_refund_sales_krw=Decimal("500000000"),
            )
        )
        self.assertFalse(expired_vat.is_foreign_tourist_vat_refund_active)
        self.assertEqual(expired_vat.foreign_tourist_vat_reference_refund_krw, Decimal("0"))

        acq_branch = evaluate_acquisition_tax_six_branches(
            AcquisitionTaxBranchInput(
                project_name="강남 부티크 호텔 매입",
                reference_date=date(2026, 9, 1),
                transaction_kind=AcquisitionTransactionKind.OVER_METRO_PURCHASE,
                acquisition_tax_base_krw=Decimal("20000000000"),
                is_reit_or_pfv=True,
                claims_foreign_investment_exemption=True,
                has_sprinkler_retrofit_art47_6=True,
                claims_startup_reduction=True,
            )
        )
        self.assertTrue(any("REIT_PFV_2YR_CLAWBACK" in note for note in acq_branch.compliance_and_clawback_warnings))
        self.assertTrue(any("FOREIGN_INVEST_SUNSET_EXPIRED" in note for note in acq_branch.compliance_and_clawback_warnings))
        self.assertTrue(any("STARTUP_OVER_METRO_EXCLUDED" in note for note in acq_branch.compliance_and_clawback_warnings))

        min_tax_branch = evaluate_acquisition_tax_six_branches(
            AcquisitionTaxBranchInput(
                project_name="지방 창업 + 스프링클러 감면",
                reference_date=date(2026, 9, 1),
                transaction_kind=AcquisitionTransactionKind.GENERAL_NON_METRO_PURCHASE,
                acquisition_tax_base_krw=Decimal("1000000000"),
                has_sprinkler_retrofit_art47_6=True,
                claims_startup_reduction=True,
            )
        )
        self.assertTrue(min_tax_branch.minimum_tax_gate_applied)

        luxury_branch = evaluate_acquisition_tax_six_branches(
            AcquisitionTaxBranchInput(
                project_name="사치성 재산 중과 검증",
                reference_date=date(2026, 9, 1),
                transaction_kind=AcquisitionTransactionKind.GENERAL_NON_METRO_PURCHASE,
                acquisition_tax_base_krw=Decimal("1000000000"),
                is_luxury_property=True,
            )
        )
        self.assertEqual(luxury_branch.applied_total_rate_percent, Decimal("13.40"))

        kifrs_report = build_kifrs_eight_standards_bridge(
            KifrsBridgeInput(
                entity_name="코랄스테이 운영법인",
                operating_model=AssetOperatingModel.OWNER_OPERATED_HOTEL,
                accounting_carrying_amount_krw=Decimal("30000000000"),
                tax_base_amount_krw=Decimal("25000000000"),
                qualifying_construction_borrowing_cost_krw=Decimal("500000000"),
                fair_value_level3_krw=Decimal("29000000000"),
                fair_value_disposal_cost_krw=Decimal("500000000"),
                value_in_use_krw=Decimal("29500000000"),
                lease_liability_pv_krw=Decimal("1000000000"),
                lease_remaining_years=5,
                usali_adjusted_noi_mpm_krw=Decimal("2400000000"),
                annual_depreciation_and_amortization_krw=Decimal("900000000"),
                ffe_reserve_cash_setaside_krw=Decimal("300000000"),
            )
        )
        self.assertIn("K-IFRS 1016", kifrs_report.primary_asset_standard)
        self.assertEqual(kifrs_report.kifrs_1036_impairment_loss_krw, Decimal("1000000000"))
        self.assertTrue(kifrs_report.kifrs_1012_is_undiscounted_enforced)
        self.assertEqual(len(kifrs_report.kifrs_1118_reconciliation_lines), 4)

        for payload in (asdict(five_tax_report), asdict(acq_branch), asdict(kifrs_report)):
            guarded = wrap_compliance_guarded_artifact(
                domain_key="tax_accounting_kr",
                payload=payload,
                data_effective_date="2026-09-01",
            )
            self.assertFalse(guarded.compliance.statutory_legal_effect)

    def test_uc52_acquisition_dd_and_uc54_audit_hash_chain_tamper_detection(self) -> None:
        dd_report = evaluate_acquisition_due_diligence(
            AcquisitionDueDiligenceInput(
                target_property_name="노후 도심 비즈니스 호텔",
                purchase_price_krw=Decimal("25000000000"),
                acquisition_tax_rate_percent=Decimal("9.40"),
                has_building_code_violation=True,
                estimated_violation_penalty_krw=Decimal("300000000"),
                remodeling_total_project_cost_krw=Decimal("5000000000"),
                annual_labor_succession_delta_krw=Decimal("150000000"),
                stabilized_annual_noi_krw=Decimal("1800000000"),
                reference_cap_rate_percent=Decimal("6.50"),
            )
        )
        self.assertEqual(dd_report.screening_band, DueDiligenceDecisionBand.HIGH_RISK_HOLD)
        self.assertTrue(any("BUILDING_VIOLATION_ACTIVE" in code for code in dd_report.red_flag_codes))

        guarded_dd = wrap_compliance_guarded_artifact(
            domain_key="acquisition_dd",
            payload=asdict(dd_report),
            data_effective_date="2026-09-01",
        )
        self.assertFalse(guarded_dd.compliance.statutory_legal_effect)

        ledger = DeidentifiedAuditHashLedger()
        first = record_audit_evidence_entry(
            ledger,
            request_id="req-dd-001",
            domain_key="acquisition_dd",
            route_path="/api/v1/acquisition/due-diligence",
            notice_version=guarded_dd.compliance.notice_version,
            data_effective_date=guarded_dd.compliance.data_effective_date,
            artifact_sha256_hex=guarded_dd.compliance.artifact_sha256_hex,
        )
        second = record_audit_evidence_entry(
            ledger,
            request_id="req-tax-002",
            domain_key="tax_accounting_kr",
            route_path="/api/v1/tax/korea-five-taxes",
            notice_version="2027.01-v1",
            data_effective_date="2026-09-01",
            artifact_sha256_hex="b" * 64,
        )
        self.assertEqual(second.previous_chain_sha256, first.entry_chain_sha256)

        query_by_hash = query_audit_evidence_hashes(ledger, artifact_hash=guarded_dd.compliance.artifact_sha256_hex)
        self.assertEqual(query_by_hash.matched_entry_count, 1)
        self.assertTrue(query_by_hash.chain_verification.is_chain_valid)

        with self.assertRaises(ValueError):
            record_audit_evidence_entry(
                ledger,
                request_id="req-bad",
                domain_key="valuation",
                route_path="/api/v1/valuation/simulate",
                notice_version="2027.01-v1",
                data_effective_date="2026-09-01",
                artifact_sha256_hex="not-a-valid-sha256",
            )

        tampered = (replace(first, artifact_sha256_hex="f" * 64), second)
        tamper_report = verify_audit_hash_chain(tampered)
        self.assertFalse(tamper_report.is_chain_valid)
        self.assertIn(1, tamper_report.broken_sequence_numbers)


if __name__ == "__main__":
    unittest.main()
