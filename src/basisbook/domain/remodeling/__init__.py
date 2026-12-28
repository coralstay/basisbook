# ---
# title: basisbook.domain.remodeling.__init__
# description: '호텔 리모델링(건축·실내건축) 표준품셈 일위대가 및 조달청 제비율 순수 도메인 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 호텔 리모델링 건축·실내건축 공종의 일위대가와 대한건설협회 시중노임단가·조달청 제비율 계산을
#   외부 의존성 0개 순수 Decimal 도메인 경계로 격리한다.
# [동작] 입력: 없음 -> 처리: korea_public_rates와 composite_unit_price 모듈 선언 -> 출력: 호텔 리모델링 적산 코어.
# [확인] tests/unit/test_hotel_budget_and_remodeling.py 및 AST 외부 import 0개 테스트.
# [한계] 한국건설기술연구원 표준품셈 정형(CSV/TSV/JSON/YAML) 단가표 일괄 적재는 2단계 어댑터에서 연결하며 PDF 변환은 제외한다.

"""Hotel remodeling (architecture and interior) composite unit price domain package."""

from __future__ import annotations
