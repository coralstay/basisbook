# ---
# title: basisbook.domain.policies.claim_verification_policy
# description: '보고서 초안의 모든 수치 주장을 수치 사실 원장과 샌드박스 계산 기록에 1:1 대조하는 순수 검증기'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 최종 응답에 원장 출처나 샌드박스 계산 기록과 일치하지 않는 환각 수치가 섞여 나가는 것을
#   출력 게이트 직전에서 결정론적으로 차단하거나 미검증 상태로 강제 표기한다.
# [동작] 입력: run_id, draft_claims, numeric_facts, calculation_records, tolerance_decimal ->
#   처리: 각 주장이 참조한 fact_id 또는 calculation_id의 실존·단위·정확 수치 일치 여부를 Decimal로 검증 ->
#   출력: ClaimVerificationReport(전체 검증 통과 여부, 개별 검증 결과, 미검증 건수, 상충 경고).
# [확인] tests/unit/test_domain_policies.py의 정상 통과·미출처 차단·수치 불일치 탐지 테스트.
# [한계] 자유 서술 마크다운에서 DraftNumericClaim을 추출하는 파서는 애플리케이션/어댑터 계층이 수행한다.

"""Pure claim-to-evidence verification policy for numeric research reports."""

from __future__ import annotations

from collections.abc import Sequence
from decimal import Decimal

from basisbook.domain.models import (
    CalculationRecord,
    ClaimVerificationReport,
    ClaimVerificationStatus,
    DraftNumericClaim,
    NumericFactRecord,
    VerifiedNumericClaim,
)
from basisbook.domain.policies.comparison_policy import detect_conflicting_facts


def _verify_against_calculation(
    draft_claim: DraftNumericClaim,
    calculations_by_id: dict[str, CalculationRecord],
    decimal_tolerance: Decimal,
) -> VerifiedNumericClaim:
    calculation_id = draft_claim.referenced_calculation_id
    if calculation_id is None or calculation_id not in calculations_by_id:
        return VerifiedNumericClaim(
            claim_text=draft_claim.claim_text,
            claimed_decimal_value=draft_claim.claimed_decimal_value,
            claimed_unit_name=draft_claim.claimed_unit_name,
            status=ClaimVerificationStatus.UNVERIFIED_MISSING_SOURCE,
            conflict_warning_text=f"Calculation record not found: {calculation_id}",
        )
    calculation_record = calculations_by_id[calculation_id]
    metric_key = draft_claim.referenced_metric_key or ""
    if metric_key not in calculation_record.output_metrics:
        return VerifiedNumericClaim(
            claim_text=draft_claim.claim_text,
            claimed_decimal_value=draft_claim.claimed_decimal_value,
            claimed_unit_name=draft_claim.claimed_unit_name,
            status=ClaimVerificationStatus.UNVERIFIED_MISSING_SOURCE,
            linked_calculation_ids=(calculation_id,),
            conflict_warning_text=f"Metric key missing in calculation output: {metric_key}",
        )
    recorded_value = calculation_record.output_metrics[metric_key]
    if abs(recorded_value - draft_claim.claimed_decimal_value) > decimal_tolerance:
        return VerifiedNumericClaim(
            claim_text=draft_claim.claim_text,
            claimed_decimal_value=draft_claim.claimed_decimal_value,
            claimed_unit_name=draft_claim.claimed_unit_name,
            status=ClaimVerificationStatus.VALUE_MISMATCH,
            linked_fact_ids=calculation_record.input_fact_ids,
            linked_calculation_ids=(calculation_id,),
            conflict_warning_text=f"Claimed {draft_claim.claimed_decimal_value}, recorded {recorded_value}",
        )
    return VerifiedNumericClaim(
        claim_text=draft_claim.claim_text,
        claimed_decimal_value=draft_claim.claimed_decimal_value,
        claimed_unit_name=draft_claim.claimed_unit_name,
        status=ClaimVerificationStatus.VERIFIED,
        linked_fact_ids=calculation_record.input_fact_ids,
        linked_calculation_ids=(calculation_id,),
    )


def _verify_against_facts(
    draft_claim: DraftNumericClaim,
    facts_by_id: dict[str, NumericFactRecord],
    decimal_tolerance: Decimal,
) -> VerifiedNumericClaim:
    if not draft_claim.referenced_fact_ids:
        return VerifiedNumericClaim(
            claim_text=draft_claim.claim_text,
            claimed_decimal_value=draft_claim.claimed_decimal_value,
            claimed_unit_name=draft_claim.claimed_unit_name,
            status=ClaimVerificationStatus.UNVERIFIED_MISSING_SOURCE,
            conflict_warning_text="Numeric claim has neither fact reference nor calculation reference",
        )
    missing_fact_ids = [
        fact_id for fact_id in draft_claim.referenced_fact_ids if fact_id not in facts_by_id
    ]
    if missing_fact_ids:
        return VerifiedNumericClaim(
            claim_text=draft_claim.claim_text,
            claimed_decimal_value=draft_claim.claimed_decimal_value,
            claimed_unit_name=draft_claim.claimed_unit_name,
            status=ClaimVerificationStatus.UNVERIFIED_MISSING_SOURCE,
            conflict_warning_text=f"Missing fact references: {', '.join(missing_fact_ids)}",
        )
    primary_fact = facts_by_id[draft_claim.referenced_fact_ids[0]]
    if primary_fact.unit_name != draft_claim.claimed_unit_name:
        return VerifiedNumericClaim(
            claim_text=draft_claim.claim_text,
            claimed_decimal_value=draft_claim.claimed_decimal_value,
            claimed_unit_name=draft_claim.claimed_unit_name,
            status=ClaimVerificationStatus.BASIS_CONFLICT,
            linked_fact_ids=draft_claim.referenced_fact_ids,
            conflict_warning_text=(
                f"Unit conflict: claimed '{draft_claim.claimed_unit_name}', "
                f"source '{primary_fact.unit_name}'"
            ),
        )
    raw_delta = abs(primary_fact.exact_decimal_value - draft_claim.claimed_decimal_value)
    scaled_delta = abs(primary_fact.normalized_base_decimal() - draft_claim.claimed_decimal_value)
    if min(raw_delta, scaled_delta) > decimal_tolerance:
        return VerifiedNumericClaim(
            claim_text=draft_claim.claim_text,
            claimed_decimal_value=draft_claim.claimed_decimal_value,
            claimed_unit_name=draft_claim.claimed_unit_name,
            status=ClaimVerificationStatus.VALUE_MISMATCH,
            linked_fact_ids=draft_claim.referenced_fact_ids,
            conflict_warning_text=(
                f"Claimed {draft_claim.claimed_decimal_value}, "
                f"source has raw={primary_fact.exact_decimal_value} "
                f"scaled={primary_fact.normalized_base_decimal()}"
            ),
        )
    return VerifiedNumericClaim(
        claim_text=draft_claim.claim_text,
        claimed_decimal_value=draft_claim.claimed_decimal_value,
        claimed_unit_name=draft_claim.claimed_unit_name,
        status=ClaimVerificationStatus.VERIFIED,
        linked_fact_ids=draft_claim.referenced_fact_ids,
    )


def verify_numeric_claims(
    run_id: str,
    draft_claims: Sequence[DraftNumericClaim],
    available_facts: Sequence[NumericFactRecord],
    available_calculations: Sequence[CalculationRecord],
    decimal_tolerance: Decimal = Decimal("0.0001"),
) -> ClaimVerificationReport:
    """Verify every numeric claim against immutable source facts or sandbox calculation records."""
    facts_by_id = {fact_record.fact_id: fact_record for fact_record in available_facts}
    calculations_by_id = {
        calculation_record.calculation_id: calculation_record
        for calculation_record in available_calculations
    }
    verified_results: list[VerifiedNumericClaim] = []
    for draft_claim in draft_claims:
        if draft_claim.referenced_calculation_id is not None:
            verdict = _verify_against_calculation(draft_claim, calculations_by_id, decimal_tolerance)
        else:
            verdict = _verify_against_facts(draft_claim, facts_by_id, decimal_tolerance)
        verified_results.append(verdict)

    conflict_findings = detect_conflicting_facts(tuple(available_facts))
    conflict_warnings = tuple(finding.conflict_summary for finding in conflict_findings)
    unverified_count = sum(
        1 for result in verified_results if result.status != ClaimVerificationStatus.VERIFIED
    )
    return ClaimVerificationReport(
        run_id=run_id,
        is_all_claims_verified=unverified_count == 0,
        verified_claims=tuple(verified_results),
        unverified_claim_count=unverified_count,
        conflict_warnings=conflict_warnings,
    )
