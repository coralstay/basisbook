# ---
# title: basisbook.domain.__init__
# description: '외부 라이브러리 의존성이 0개인 basisbook 순수 함수형 도메인 코어 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 외부 프레임워크·데이터베이스·네트워크 의존성이 전혀 없는 순수 함수형 코어 경계를 고정한다.
# [동작] 입력: 없음 -> 처리: 도메인 하위 패키지(models, policies, ports) 네임스페이스 선언 -> 출력: 표준 라이브러리 전용 코어 경계.
# [확인] tests/unit/test_domain_policies.py의 도메인 외부 의존성 금지 테스트로 검증.
# [한계] 입출력 직렬화와 외부 시스템 호출은 adapters 계층에서 구현한다.

"""Zero-dependency pure functional domain core for basisbook."""

from __future__ import annotations
