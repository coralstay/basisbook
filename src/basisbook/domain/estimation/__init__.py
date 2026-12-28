# ---
# title: basisbook.domain.estimation.__init__
# description: '재료비·노무비·경비·물품 구매 근거 추적형 순수 Decimal 가견적 엔진 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 가견적 도메인 모델·가격 결정 기준·결정적 적산 엔진·마크다운 보고서 렌더러를 외부 의존성 0개 경계로 묶는다.
# [동작] 입력: 없음 -> 처리: estimation 하위 모듈(models, engine, formatter) 공개 심볼 재노출 -> 출력: 순수 가견적 API.
# [확인] tests/unit/test_estimation_engine.py 및 test_domain_policies.py AST 의존성 0개 테스트.
# [한계] 웹·DB 어댑터는 2~3단계에서 본 코어를 호출해 연결하며 PDF 변환은 지원하지 않는다.

"""Pure Decimal preliminary cost estimation domain package for basisbook."""

from __future__ import annotations
