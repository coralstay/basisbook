# ---
# title: basisbook.domain.tax_accounting_kr
# description: '2026 한국 5대 세목(UC-25)·대도시 6분기 취득세(UC-51)·K-IFRS 8종 브리지 및 1118 MPM(UC-26) 순수 도메인 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 한국 호텔·상업 부동산의 2026년 5대 세목(법인세·취득세·보유세·부가세·특례), 대도시 6분기 취득세 중과 및
#   일몰·추징 게이트, K-IFRS 8개 기준서 이중 원장 브리지와 2027 K-IFRS 1118 MPM 차이조정을 결정론적으로 시뮬레이션한다.
# [동작] 입력: 과세표준·취득 유형·공시가격·매출/매입·회계/세무 장부가액 ->
#   처리: Decimal 세목별 적산·일몰/최소납부세제 게이트·K-IFRS 8종 조정표 산출 -> 출력: SHA-256 참고 시뮬레이션 보고서.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 POST /api/v1/tax/*, /api/v1/accounting/kifrs-bridge.
# [한계] 세무 신고서나 법정 회계 결산 문서가 아니며, 세무사·공인회계사 최종 검토를 전제한다.

"""Pure stdlib Korean 5-tax simulator (UC-25), 6-branch acquisition tax (UC-51), and K-IFRS 8-standard bridge (UC-26)."""

from basisbook.domain.tax_accounting_kr.kifrs_bridge import (
    AssetOperatingModel,
    KifrsBridgeInput,
    KifrsBridgeReport,
    KifrsMpmAdjustmentItem,
    build_kifrs_eight_standards_bridge,
)
from basisbook.domain.tax_accounting_kr.taxes import (
    AcquisitionTaxBranchInput,
    AcquisitionTaxBranchReport,
    AcquisitionTransactionKind,
    KoreaFiveTaxesInput,
    KoreaFiveTaxesReport,
    evaluate_acquisition_tax_six_branches,
    simulate_korea_five_taxes,
)

__all__ = [
    "AcquisitionTaxBranchInput",
    "AcquisitionTaxBranchReport",
    "AcquisitionTransactionKind",
    "AssetOperatingModel",
    "KifrsBridgeInput",
    "KifrsBridgeReport",
    "KifrsMpmAdjustmentItem",
    "KoreaFiveTaxesInput",
    "KoreaFiveTaxesReport",
    "build_kifrs_eight_standards_bridge",
    "evaluate_acquisition_tax_six_branches",
    "simulate_korea_five_taxes",
]
