# ---
# title: basisbook.domain.budget_optimizer.__init__
# description: '증빙 기반 P0/P1 분리 및 다중 선택 배낭 예산 최적화 순수 도메인 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 주어진 가용 예산 안에서 필수(P0) 운영 보호와 잔여 예산 가치 최대화(P1/P2)를
#   외부 의존성 0개 순수 파이썬 동적 계획법으로 분리해 제공한다.
# [동작] 입력: 없음 -> 처리: budget_optimizer 하위 모듈(models, optimizer) 네임스페이스 선언 -> 출력: 순수 최적화 패키지.
# [확인] tests/unit/test_hotel_budget_and_remodeling.py 및 AST 외부 import 0개 테스트.
# [한계] 최종 구매 집행과 예산 전용 승인 결재는 사람이 수행한다.

"""Evidence-based P0/P1 partitioning and Multiple-Choice Knapsack budget optimizer."""

from __future__ import annotations
