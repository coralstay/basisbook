# ---
# title: basisbook.domain.policies.comparison_policy
# description: '두 구조화 수치 사실 간 단위·통화·기간·회계기준 비교 가능성과 상충 여부를 판정하는 순수 정책'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 통화·단위·기간·회계기준이 다른 수치를 근거 없이 가감하거나 비율 계산하는 Apples-to-Oranges 비교 오류와
#   동일 지표의 잠정치·확정치 버전 충돌 누락을 도메인 코어 단계에서 결정론적으로 차단한다.
# [동작] 입력: baseline_fact, target_fact, optional_exchange_rate_ratio ->
#   처리: 통화·단위·기간 길이·회계기준 일치 검사 및 기준 정규화 값 계산 가능성 판정 ->
#   출력: ComparisonCompatibilityVerdict(비교 가능 여부, 불일치 사유 목록, 정규화 기준 값).
# [확인] tests/unit/test_domain_policies.py의 통화/단위/기간/회계기준/버전충돌 경계값 테스트.
# [한계] 실시간 외환 환율 수집과 복합 물리 단위 차원 해석(pint)은 격리 샌드박스 및 도구 계층에서 수행한다.

"""Pure comparability and conflict detection policies for numeric facts."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from basisbook.domain.models import NumericFactRecord


@dataclass(frozen=True, slots=True)
class ComparisonCompatibilityVerdict:
    """Outcome of checking whether two numeric facts can be directly compared."""

    is_directly_comparable: bool
    mismatch_reasons: tuple[str, ...]
    baseline_normalized_decimal: Decimal
    target_normalized_decimal: Decimal
    conversion_notes: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class FactConflictFinding:
    """Detected value conflict for the same entity, metric, and period across documents."""

    entity_name: str
    metric_name: str
    conflicting_fact_ids: tuple[str, ...]
    observed_values: tuple[Decimal, ...]
    conflict_summary: str


def _compute_period_days(fact_record: NumericFactRecord) -> int | None:
    if fact_record.period_start_date is None or fact_record.period_end_date is None:
        return None
    return (fact_record.period_end_date - fact_record.period_start_date).days + 1


def evaluate_comparison_compatibility(
    baseline_fact: NumericFactRecord,
    target_fact: NumericFactRecord,
    explicit_currency_exchange_rate: Decimal | None = None,
) -> ComparisonCompatibilityVerdict:
    """Check whether baseline and target numeric facts share compatible unit, currency, period, and basis."""
    mismatch_reasons: list[str] = []
    conversion_notes: list[str] = []

    baseline_scaled = baseline_fact.normalized_base_decimal()
    target_scaled = target_fact.normalized_base_decimal()

    if baseline_fact.unit_name != target_fact.unit_name:
        mismatch_reasons.append(
            f"unit_mismatch:{baseline_fact.unit_name}!={target_fact.unit_name}"
        )

    if baseline_fact.currency_code != target_fact.currency_code:
        if explicit_currency_exchange_rate is not None and explicit_currency_exchange_rate > Decimal("0"):
            target_scaled = target_scaled * explicit_currency_exchange_rate
            conversion_notes.append(
                f"converted_{target_fact.currency_code}_to_{baseline_fact.currency_code}"
                f"_at_{explicit_currency_exchange_rate}"
            )
        else:
            mismatch_reasons.append(
                f"currency_mismatch:{baseline_fact.currency_code}!={target_fact.currency_code}"
            )

    if (
        baseline_fact.accounting_basis is not None
        and target_fact.accounting_basis is not None
        and baseline_fact.accounting_basis != target_fact.accounting_basis
    ):
        mismatch_reasons.append(
            f"accounting_basis_mismatch:{baseline_fact.accounting_basis}!={target_fact.accounting_basis}"
        )

    baseline_days = _compute_period_days(baseline_fact)
    target_days = _compute_period_days(target_fact)
    if baseline_days is not None and target_days is not None:
        day_difference = abs(baseline_days - target_days)
        if day_difference > 5:
            mismatch_reasons.append(
                f"period_length_mismatch:{baseline_days}d!={target_days}d"
            )

    return ComparisonCompatibilityVerdict(
        is_directly_comparable=not mismatch_reasons,
        mismatch_reasons=tuple(mismatch_reasons),
        baseline_normalized_decimal=baseline_scaled,
        target_normalized_decimal=target_scaled,
        conversion_notes=tuple(conversion_notes),
    )


def detect_conflicting_facts(
    fact_records: tuple[NumericFactRecord, ...],
) -> tuple[FactConflictFinding, ...]:
    """Identify identical entity/metric/period/unit facts whose normalized values disagree across sources."""
    grouped_facts: dict[tuple[str, str, str, object, object], list[NumericFactRecord]] = {}
    for fact_record in fact_records:
        group_key = (
            fact_record.entity_name,
            fact_record.metric_name,
            fact_record.unit_name,
            fact_record.period_start_date,
            fact_record.period_end_date,
        )
        grouped_facts.setdefault(group_key, []).append(fact_record)

    findings: list[FactConflictFinding] = []
    for (entity_name, metric_name, _unit, _start, _end), group_items in grouped_facts.items():
        distinct_values = sorted({item.normalized_base_decimal() for item in group_items})
        if len(distinct_values) > 1:
            fact_ids = tuple(item.fact_id for item in group_items)
            findings.append(
                FactConflictFinding(
                    entity_name=entity_name,
                    metric_name=metric_name,
                    conflicting_fact_ids=fact_ids,
                    observed_values=tuple(distinct_values),
                    conflict_summary=(
                        f"Conflicting values for {entity_name}.{metric_name}: "
                        f"{', '.join(str(value) for value in distinct_values)}"
                    ),
                )
            )
    return tuple(findings)
