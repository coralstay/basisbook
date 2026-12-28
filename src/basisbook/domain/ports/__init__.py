# ---
# title: basisbook.domain.ports.__init__
# description: 'basisbook 12계층 아키텍처의 포트(Protocol) 경계 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 외부 어댑터 구현체를 도메인 코어에서 격리하기 위한 포트 패키지를 선언한다.
# [동작] 입력: 없음 -> 처리: control_ports 네임스페이스 제공 -> 출력: 추상 Protocol 집합.
# [확인] tests/unit/test_domain_policies.py 및 pyright 정적 타입 검사.
# [한계] 실제 어댑터 조립은 bootstrap/container.py에서 수행한다.

"""Hexagonal port definitions for basisbook."""

from __future__ import annotations
