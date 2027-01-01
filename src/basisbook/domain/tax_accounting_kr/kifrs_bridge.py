# ---
# title: basisbook.domain.tax_accounting_kr.kifrs_bridge
# description: 'K-IFRS 8개 기준서(1012/1016/1023/1036/1040/1113/1116/1118) 이중 원장 브리지 및 2027 MPM 차이조정표(UC-26)'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 호텔 경영지표(USALI GOP·Adjusted NOI)와 K-IFRS 재무제표, 세무 기준액 사이에는 1016/1040 분류, 1023 자본화,
#   1036 손상, 1113 공정가치, 1116 리스, 1012 미할인 이연법인세, 2027 K-IFRS 1118 MPM 공시 차이가 발생한다.
# [동작] build_kifrs_eight_standards_bridge: 8개 기준서별 수치 요약, 회계-세무 일시적 차이(미할인 이연법인세),
#   USALI MPM -> K-IFRS 영업이익 차이조정표와 외부감사인 독립성 점검 경고를 결정론적으로 산출한다.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 POST /api/v1/accounting/kifrs-bridge.
# [한계] 결산 보조 참고표이며 외부감사 확정이나 세무 신고서를 대체하지 않는다.

"""Pure stdlib K-IFRS 8-standard dual-ledger bridge and 2027 K-IFRS 1118 MPM reconciliation (UC-26)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

_ONE_WON = Decimal("1")
_HUNDRED = Decimal("100")

AUDITOR_INDEPENDENCE_WARNING = (
    "외부감사인 독립성 점검: 주식회사 등의 외부감사에 관한 법률 및 공인회계사 윤리기준상 "
    "감사 대상 회사의 외부감사인은 가치 추정·재무제표 작성·세무 대리 등 비감사용역 병행 제한을 확인해야 한다."
)


class AssetOperatingModel(StrEnum):
    """Distinguishes owner-operated hotel (K-IFRS 1016 PPE) from master-leased investment property (K-IFRS 1040)."""

    OWNER_OPERATED_HOTEL = "owner_operated_hotel"
    MASTER_LEASED_INVESTMENT = "master_leased_investment"


@dataclass(frozen=True, slots=True)
class KifrsMpmAdjustmentItem:
    """Single reconciliation line between Management Performance Measure (MPM) and K-IFRS Operating Profit."""

    adjustment_code: str
    description: str
    amount_krw: Decimal


@dataclass(frozen=True, slots=True)
class KifrsBridgeInput:
    """Inputs for K-IFRS 8-standard dual-ledger bridge and 2027 K-IFRS 1118 MPM reconciliation (UC-26)."""

    entity_name: str
    operating_model: AssetOperatingModel
    accounting_carrying_amount_krw: Decimal
    tax_base_amount_krw: Decimal
    statutory_tax_rate_percent: Decimal = Decimal("22.00")
    qualifying_construction_borrowing_cost_krw: Decimal = Decimal("0")
    fair_value_level3_krw: Decimal = Decimal("0")
    fair_value_disposal_cost_krw: Decimal = Decimal("0")
    value_in_use_krw: Decimal = Decimal("0")
    lease_liability_pv_krw: Decimal = Decimal("0")
    lease_remaining_years: int = 5
    usali_adjusted_noi_mpm_krw: Decimal = Decimal("0")
    annual_depreciation_and_amortization_krw: Decimal = Decimal("0")
    ffe_reserve_cash_setaside_krw: Decimal = Decimal("0")
    non_recurring_other_operating_delta_krw: Decimal = Decimal("0")


@dataclass(frozen=True, slots=True)
class KifrsBridgeReport:
    """Dual-ledger summary across K-IFRS 1012/1016/1023/1036/1040/1113/1116/1118 (UC-26)."""

    entity_name: str
    primary_asset_standard: str
    kifrs_1023_capitalized_borrowing_cost_krw: Decimal
    kifrs_1113_fair_value_reference_krw: Decimal
    kifrs_1036_recoverable_amount_krw: Decimal
    kifrs_1036_impairment_loss_krw: Decimal
    kifrs_1116_rou_asset_initial_krw: Decimal
    kifrs_1116_annual_rou_depreciation_krw: Decimal
    kifrs_1012_temporary_difference_krw: Decimal
    kifrs_1012_deferred_tax_liability_krw: Decimal
    kifrs_1012_deferred_tax_asset_krw: Decimal
    kifrs_1012_is_undiscounted_enforced: bool
    kifrs_1118_mpm_label: str
    kifrs_1118_mpm_amount_krw: Decimal
    kifrs_1118_reconciled_operating_profit_krw: Decimal
    kifrs_1118_reconciliation_lines: tuple[KifrsMpmAdjustmentItem, ...]
    auditor_independence_warning: str
    deterministic_hash_sha256: str


def _round_won(amount: Decimal) -> Decimal:
    return amount.quantize(_ONE_WON, rounding=ROUND_HALF_UP)


def _compute_sha256(payload: dict[str, object]) -> str:
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def build_kifrs_eight_standards_bridge(bridge_input: KifrsBridgeInput) -> KifrsBridgeReport:
    """Build K-IFRS 8-standard dual-ledger summary and 2027 K-IFRS 1118 MPM bridge (UC-26)."""
    if bridge_input.accounting_carrying_amount_krw < Decimal("0") or bridge_input.tax_base_amount_krw < Decimal("0"):
        raise ValueError("Carrying amount and tax base must be non-negative.")

    primary_standard = (
        "K-IFRS 1016 (유형자산 - 자가운영 호텔)"
        if bridge_input.operating_model == AssetOperatingModel.OWNER_OPERATED_HOTEL
        else "K-IFRS 1040 (투자부동산 - 마스터리스 임대)"
    )
    capitalized_borrowing = _round_won(max(Decimal("0"), bridge_input.qualifying_construction_borrowing_cost_krw))
    adjusted_carrying = _round_won(bridge_input.accounting_carrying_amount_krw + capitalized_borrowing)

    fair_value_less_disposal = _round_won(
        max(Decimal("0"), bridge_input.fair_value_level3_krw - bridge_input.fair_value_disposal_cost_krw)
    )
    recoverable_amount = _round_won(max(fair_value_less_disposal, bridge_input.value_in_use_krw))
    impairment_loss = (
        _round_won(max(Decimal("0"), adjusted_carrying - recoverable_amount))
        if recoverable_amount > Decimal("0")
        else Decimal("0")
    )
    post_impairment_carrying = _round_won(adjusted_carrying - impairment_loss)

    rou_initial = _round_won(max(Decimal("0"), bridge_input.lease_liability_pv_krw))
    annual_rou_dep = (
        _round_won(rou_initial / Decimal(bridge_input.lease_remaining_years))
        if bridge_input.lease_remaining_years > 0
        else Decimal("0")
    )

    temporary_difference = _round_won(post_impairment_carrying - bridge_input.tax_base_amount_krw)
    tax_rate = bridge_input.statutory_tax_rate_percent / _HUNDRED
    deferred_tax_liability = _round_won(temporary_difference * tax_rate) if temporary_difference > Decimal("0") else Decimal("0")
    deferred_tax_asset = _round_won((-temporary_difference) * tax_rate) if temporary_difference < Decimal("0") else Decimal("0")

    reconciliation_lines = (
        KifrsMpmAdjustmentItem(
            adjustment_code="ADD_BACK_FFE_RESERVE",
            description="USALI FF&E 교체적립금(비현금 K-IFRS 비용 아님) 환입",
            amount_krw=_round_won(bridge_input.ffe_reserve_cash_setaside_krw),
        ),
        KifrsMpmAdjustmentItem(
            adjustment_code="LESS_DEPRECIATION_AND_ROU",
            description="K-IFRS 1016/1116 감가상각비 및 사용권자산 상각 차감",
            amount_krw=_round_won(-(bridge_input.annual_depreciation_and_amortization_krw + annual_rou_dep)),
        ),
        KifrsMpmAdjustmentItem(
            adjustment_code="LESS_KIFRS_1036_IMPAIRMENT",
            description="K-IFRS 1036 손상차손 반영",
            amount_krw=_round_won(-impairment_loss),
        ),
        KifrsMpmAdjustmentItem(
            adjustment_code="OTHER_OPERATING_ITEMS",
            description="기타 K-IFRS 1118 영업범주 비반복 항목 조정",
            amount_krw=_round_won(bridge_input.non_recurring_other_operating_delta_krw),
        ),
    )
    reconciled_operating_profit = _round_won(
        bridge_input.usali_adjusted_noi_mpm_krw + sum((line.amount_krw for line in reconciliation_lines), Decimal("0"))
    )

    digest = _compute_sha256({
        "entity_name": bridge_input.entity_name,
        "primary_standard": primary_standard,
        "impairment_loss": str(impairment_loss),
        "temporary_difference": str(temporary_difference),
        "reconciled_operating_profit": str(reconciled_operating_profit),
        "reconciliation_lines": [asdict(line) for line in reconciliation_lines],
    })
    return KifrsBridgeReport(
        entity_name=bridge_input.entity_name,
        primary_asset_standard=primary_standard,
        kifrs_1023_capitalized_borrowing_cost_krw=capitalized_borrowing,
        kifrs_1113_fair_value_reference_krw=_round_won(bridge_input.fair_value_level3_krw),
        kifrs_1036_recoverable_amount_krw=recoverable_amount,
        kifrs_1036_impairment_loss_krw=impairment_loss,
        kifrs_1116_rou_asset_initial_krw=rou_initial,
        kifrs_1116_annual_rou_depreciation_krw=annual_rou_dep,
        kifrs_1012_temporary_difference_krw=temporary_difference,
        kifrs_1012_deferred_tax_liability_krw=deferred_tax_liability,
        kifrs_1012_deferred_tax_asset_krw=deferred_tax_asset,
        kifrs_1012_is_undiscounted_enforced=True,
        kifrs_1118_mpm_label="USALI 12판 Adjusted NOI (경영진 정의 성과지표)",
        kifrs_1118_mpm_amount_krw=_round_won(bridge_input.usali_adjusted_noi_mpm_krw),
        kifrs_1118_reconciled_operating_profit_krw=reconciled_operating_profit,
        kifrs_1118_reconciliation_lines=reconciliation_lines,
        auditor_independence_warning=AUDITOR_INDEPENDENCE_WARNING,
        deterministic_hash_sha256=digest,
    )
