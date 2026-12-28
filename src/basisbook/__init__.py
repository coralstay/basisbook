# ---
# title: basisbook.__init__
# description: 'basisbook 패키지 메타데이터와 버전 상수를 노출하는 최상위 모듈'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 패키지 버전과 최상위 경계를 단일 정본으로 노출해 CLI·웹 서버·온보딩 동기화 빌더가 동일 버전을 참조하게 한다.
# [동작] 입력: 없음 -> 처리: 패키지 버전 상수 정의 -> 출력: PACKAGE_VERSION 문자열 제공.
# [확인] PYTHONPATH=src python3 -B -c "import basisbook; assert basisbook.PACKAGE_VERSION == '0.1.0'".
# [한계] 런타임 어댑터 초기화는 수행하지 않으며 bootstrap 계층에 위임한다.

"""Top-level package for basisbook."""

from __future__ import annotations

PACKAGE_VERSION = "0.1.0"
