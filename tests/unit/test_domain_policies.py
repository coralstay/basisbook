#!/usr/bin/env python3
# ---
# title: tests.unit.test_domain_policies
# description: '순수 도메인 코어의 수치 비교 가능성·주장 검증·예산 차단·소유권 인가·외부 의존성 0개 경계 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 근거 추적형 수치 비교 봇의 핵심 불변식(단위·통화·기간·기준 비교 차단, 미근거 수치 차단,
#   예산·반복 회로 차단, 타 테넌트 승인 차단, 도메인 코어 외부 의존성 0개)을 외부 인프라 없이 밀리초 단위로 검증한다.
# [동작] 입력: 합성 NumericFactRecord·CalculationRecord·DraftNumericClaim·ExecutionBudgetLimit 픽스처 ->
#   처리: comparison_policy, claim_verification_policy, control_guard_policy 및 AST import 경계 검사 실행 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] PYTHONPATH=src python3 -B -m unittest discover -s tests/unit -p "test_*.py" -v.
# [한계] 실제 PostgreSQL·Temporal·Docker 샌드박스 연동 검증은 2~3단계 통합 테스트에서 수행한다.

"""Unit tests for pure domain policies and zero-external-dependency boundary."""

from __future__ import annotations

import ast
import sys
import unittest
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPOSITORY_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from basisbook.domain.models import (  # noqa: E402
    CalculationRecord,
    ClaimVerificationStatus,
    DraftNumericClaim,
    ExecutionBudgetLimit,
    ExecutionUsageSnapshot,
    GuardrailAction,
    NumericFactRecord,
    RunOwnershipRecord,
    SourceLocation,
)
from basisbook.domain.policies.claim_verification_policy import verify_numeric_claims  # noqa: E402
from basisbook.domain.policies.comparison_policy import (  # noqa: E402
    detect_conflicting_facts,
    evaluate_comparison_compatibility,
)
from basisbook.domain.policies.control_guard_policy import (  # noqa: E402
    authorize_run_control_action,
    evaluate_budget_circuit_breaker,
)
from basisbook.domain.ports.control_ports import PORT_CONTRACTS  # noqa: E402


def _make_sample_fact(
    *,
    fact_id: str,
    exact_decimal_value: Decimal,
    unit_name: str = "KRW",
    currency_code: str | None = "KRW",
    scale_multiplier: Decimal = Decimal("1000000"),
    period_start_date: date = date(2025, 1, 1),
    period_end_date: date = date(2025, 12, 31),
    accounting_basis: str = "K-IFRS_consolidated",
) -> NumericFactRecord:
    return NumericFactRecord(
        fact_id=fact_id,
        tenant_id="tenant-alpha",
        metric_name="revenue",
        entity_name="Acme Corp",
        exact_decimal_value=exact_decimal_value,
        raw_value_text=str(exact_decimal_value),
        unit_name=unit_name,
        currency_code=currency_code,
        scale_multiplier=scale_multiplier,
        period_start_date=period_start_date,
        period_end_date=period_end_date,
        accounting_basis=accounting_basis,
        source_location=SourceLocation(
            document_id=f"doc-{fact_id}",
            document_sha256_hex="a" * 64,
            page_number=12,
            table_identifier="table-income-statement",
            row_label="Revenue",
            column_label="FY2025",
            exact_quote_text=f"Revenue: {exact_decimal_value} (unit: million {unit_name})",
        ),
        extraction_method="deterministic_csv_tsv_json",
        extraction_confidence_ratio=0.99,
    )


class TestDomainPolicies(unittest.TestCase):
    """Verify numerical comparison guards, claim verification, control guards, and core purity."""

    def test_comparison_allows_scale_normalized_same_basis_facts(self) -> None:
        baseline_millions = _make_sample_fact(
            fact_id="fact-2024",
            exact_decimal_value=Decimal("1200000"),
            scale_multiplier=Decimal("1000000"),
        )
        target_trillions = _make_sample_fact(
            fact_id="fact-2025",
            exact_decimal_value=Decimal("1.5"),
            scale_multiplier=Decimal("1000000000000"),
        )
        verdict = evaluate_comparison_compatibility(baseline_millions, target_trillions)
        self.assertTrue(verdict.is_directly_comparable)
        self.assertEqual(verdict.baseline_normalized_decimal, Decimal("1200000000000"))
        self.assertEqual(verdict.target_normalized_decimal, Decimal("1500000000000.0"))

    def test_comparison_blocks_currency_period_and_basis_mismatch(self) -> None:
        annual_krw_consolidated = _make_sample_fact(
            fact_id="fact-krw",
            exact_decimal_value=Decimal("1000"),
            currency_code="KRW",
            period_start_date=date(2025, 1, 1),
            period_end_date=date(2025, 12, 31),
            accounting_basis="K-IFRS_consolidated",
        )
        quarterly_usd_separate = _make_sample_fact(
            fact_id="fact-usd",
            exact_decimal_value=Decimal("100"),
            currency_code="USD",
            period_start_date=date(2025, 1, 1),
            period_end_date=date(2025, 3, 31),
            accounting_basis="K-IFRS_separate",
        )
        verdict = evaluate_comparison_compatibility(annual_krw_consolidated, quarterly_usd_separate)
        self.assertFalse(verdict.is_directly_comparable)
        joined_reasons = ",".join(verdict.mismatch_reasons)
        self.assertIn("currency_mismatch", joined_reasons)
        self.assertIn("accounting_basis_mismatch", joined_reasons)
        self.assertIn("period_length_mismatch", joined_reasons)

    def test_comparison_accepts_explicit_exchange_rate_conversion(self) -> None:
        krw_fact = _make_sample_fact(fact_id="fact-krw", exact_decimal_value=Decimal("1400"), currency_code="KRW")
        usd_fact = _make_sample_fact(fact_id="fact-usd", exact_decimal_value=Decimal("1"), currency_code="USD")
        verdict = evaluate_comparison_compatibility(
            krw_fact,
            usd_fact,
            explicit_currency_exchange_rate=Decimal("1400"),
        )
        self.assertTrue(verdict.is_directly_comparable)
        self.assertEqual(verdict.baseline_normalized_decimal, verdict.target_normalized_decimal)
        self.assertEqual(len(verdict.conversion_notes), 1)

    def test_detects_conflicting_provisional_and_audited_facts(self) -> None:
        provisional_fact = _make_sample_fact(fact_id="fact-provisional", exact_decimal_value=Decimal("1200"))
        audited_fact = _make_sample_fact(fact_id="fact-audited", exact_decimal_value=Decimal("1185"))
        conflicts = detect_conflicting_facts((provisional_fact, audited_fact))
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].conflicting_fact_ids, ("fact-provisional", "fact-audited"))

    def test_claim_verifier_passes_grounded_facts_and_blocks_hallucinated_numbers(self) -> None:
        fact_2024 = _make_sample_fact(fact_id="fact-2024", exact_decimal_value=Decimal("1000"))
        fact_2025 = _make_sample_fact(fact_id="fact-2025", exact_decimal_value=Decimal("1250"))
        calculation_record = CalculationRecord(
            calculation_id="calc-growth-1",
            run_id="run-001",
            description="Year-over-year revenue growth rate",
            input_fact_ids=("fact-2024", "fact-2025"),
            executed_python_code="growth_pct = ((Decimal('1250') - Decimal('1000')) / Decimal('1000')) * Decimal('100')",
            code_sha256_hex="b" * 64,
            output_metrics={"growth_percent": Decimal("25.00")},
            output_sha256_hex="c" * 64,
            executed_at_utc=datetime(2026, 12, 28, tzinfo=UTC),
        )
        valid_claims = (
            DraftNumericClaim(
                claim_text="2025 revenue reached 1,250 million KRW.",
                claimed_decimal_value=Decimal("1250"),
                claimed_unit_name="KRW",
                referenced_fact_ids=("fact-2025",),
            ),
            DraftNumericClaim(
                claim_text="Revenue grew by 25.00% year-over-year.",
                claimed_decimal_value=Decimal("25.00"),
                claimed_unit_name="%",
                referenced_calculation_id="calc-growth-1",
                referenced_metric_key="growth_percent",
            ),
        )
        passing_report = verify_numeric_claims("run-001", valid_claims, (fact_2024, fact_2025), (calculation_record,))
        self.assertTrue(passing_report.is_all_claims_verified)
        self.assertEqual(passing_report.unverified_claim_count, 0)

        hallucinated_claim = (
            DraftNumericClaim(
                claim_text="Revenue grew by 31.4% year-over-year.",
                claimed_decimal_value=Decimal("31.4"),
                claimed_unit_name="%",
                referenced_calculation_id="calc-growth-1",
                referenced_metric_key="growth_percent",
            ),
            DraftNumericClaim(
                claim_text="Unreferenced operating margin was 18%.",
                claimed_decimal_value=Decimal("18"),
                claimed_unit_name="%",
            ),
        )
        failing_report = verify_numeric_claims("run-001", hallucinated_claim, (fact_2024, fact_2025), (calculation_record,))
        self.assertFalse(failing_report.is_all_claims_verified)
        self.assertEqual(failing_report.unverified_claim_count, 2)
        self.assertEqual(failing_report.verified_claims[0].status, ClaimVerificationStatus.VALUE_MISMATCH)
        self.assertEqual(failing_report.verified_claims[1].status, ClaimVerificationStatus.UNVERIFIED_MISSING_SOURCE)

    def test_budget_circuit_breaker_and_ownership_authorization(self) -> None:
        budget_limit = ExecutionBudgetLimit(
            max_step_count=20,
            max_total_tokens=100000,
            max_cost_usd_micros=500000,
            max_wall_clock_seconds=300,
        )
        within_budget = ExecutionUsageSnapshot(
            consumed_step_count=5,
            consumed_total_tokens=20000,
            consumed_cost_usd_micros=50000,
            elapsed_wall_clock_seconds=45,
        )
        over_budget = ExecutionUsageSnapshot(
            consumed_step_count=20,
            consumed_total_tokens=120000,
            consumed_cost_usd_micros=600000,
            elapsed_wall_clock_seconds=45,
        )
        self.assertEqual(evaluate_budget_circuit_breaker(budget_limit, within_budget).action, GuardrailAction.ALLOW)
        blocked_budget = evaluate_budget_circuit_breaker(budget_limit, over_budget)
        self.assertEqual(blocked_budget.action, GuardrailAction.BLOCK)
        self.assertEqual(len(blocked_budget.violation_reasons), 3)

        ownership = RunOwnershipRecord(run_id="run-001", tenant_id="tenant-alpha", owner_user_id="user-alice")
        self.assertEqual(
            authorize_run_control_action(ownership, "tenant-beta", "user-alice", ("admin",), False).action,
            GuardrailAction.BLOCK,
        )
        self.assertEqual(
            authorize_run_control_action(ownership, "tenant-alpha", "user-alice", ("analyst",), True).action,
            GuardrailAction.BLOCK,
        )
        self.assertEqual(
            authorize_run_control_action(ownership, "tenant-alpha", "user-bob", ("approver",), True).action,
            GuardrailAction.ALLOW,
        )
        self.assertEqual(
            authorize_run_control_action(ownership, "tenant-alpha", "user-alice", ("analyst",), False).action,
            GuardrailAction.ALLOW,
        )

    def test_domain_core_imports_only_stdlib_and_domain_modules(self) -> None:
        domain_root = SRC_ROOT / "basisbook" / "domain"
        allowed_top_modules = set(sys.stdlib_module_names) | {"basisbook"}
        for python_file in sorted(domain_root.rglob("*.py")):
            syntax_tree = ast.parse(python_file.read_text(encoding="utf-8"))
            for node in ast.walk(syntax_tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top_level = alias.name.split(".", 1)[0]
                        self.assertIn(top_level, allowed_top_modules, f"Forbidden import {alias.name} in {python_file}")
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top_level = node.module.split(".", 1)[0]
                    self.assertIn(top_level, allowed_top_modules, f"Forbidden import {node.module} in {python_file}")
        self.assertEqual(len(PORT_CONTRACTS), 14)


if __name__ == "__main__":
    unittest.main()
