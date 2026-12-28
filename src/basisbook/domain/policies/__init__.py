# ---
# title: basisbook.domain.policies.__init__
# description: '수치 비교 가능성·주장 근거 검증·예산/소유권 제어 순수 정책 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 부수효과가 없는 순수 도메인 규칙만 모아 단위 테스트와 반증 실험을 밀리초 단위로 실행할 수 있게 한다.
# [동작] 입력: 없음 -> 처리: 순수 정책 모듈 네임스페이스 제공 -> 출력: 정책 함수 및 결과 모델 노출.
# [확인] tests/unit/test_domain_policies.py 실행으로 검증.
# [한계] 외부 환율 조회나 데이터베이스 저장은 어댑터 계층에서 수행한다.

"""Pure domain policies for basisbook."""

from __future__ import annotations
