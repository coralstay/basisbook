# ---
# title: basisbook.domain.acquisition_dd
# description: '기존 호텔 인수·전환 종합 실사(건축·설비·노무·세무·가치평가 단방향 DAG 통합, UC-52) 순수 도메인 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 기존 호텔 인수·브랜드 전환 시 건축 위반 이행강제금, 설비 교체비, 노무 승계, 리모델링 휴업 손실, 취득세 중과가
#   개별적으로 흩어져 있어 총인수원가와 순수익률 왜곡이 반복된다.
# [동작] 입력: 매입가·위반/안전 보강·설비/리모델링·노무 승계·취득세율·안정화 NOI ->
#   처리: 단방향 DAG 통합 원가·수익률·적신호(Red Flag)·15개 전문자격사 실사 체크리스트 산출 -> 출력: SHA-256 실사 패키지.
# [확인] tests/unit/test_stage3_finance_and_audit.py 및 POST /api/v1/acquisition/due-diligence.
# [한계] 매수 확정 권고가 아닌 사전 실사 참고 패키지이며, 최종 계약은 변호사·공인회계사·세무사·감정평가사·건축사 검토를 전제한다.

"""Pure stdlib unidirectional DAG acquisition due-diligence synthesizer (UC-52)."""

from basisbook.domain.acquisition_dd.engine import (
    AcquisitionDueDiligenceInput,
    AcquisitionDueDiligenceReport,
    DueDiligenceDecisionBand,
    evaluate_acquisition_due_diligence,
)

__all__ = [
    "AcquisitionDueDiligenceInput",
    "AcquisitionDueDiligenceReport",
    "DueDiligenceDecisionBand",
    "evaluate_acquisition_due_diligence",
]
