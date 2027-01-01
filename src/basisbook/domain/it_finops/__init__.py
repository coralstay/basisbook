# ---
# title: basisbook.domain.it_finops
# description: '클라우드·AI 토큰·SaaS 구독 FinOps 유휴 절감(UC-38) 및 ISMS-P·도메인·SSL·법정 필수교육 P0 바닥원가(UC-40) 순수 도메인 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 클라우드·SaaS 유휴 좌석 절감과 정보보호·도메인·SSL·법정 필수교육의 P0 바닥원가 만기 통제를 한 패키지에서 결정론적으로 제공한다.
# [동작] engine 모듈의 FinOps 감사 및 보안·교육 바닥원가 캘린더 함수를 공개한다.
# [확인] tests/unit/test_stage1_ops_and_analytics.py.
# [한계] 실제 SaaS 라이선스 해지나 인증서 자동 갱신은 외곽 운영 자동화 계층 영역이다.

"""Pure stdlib IT FinOps subscription optimizer (UC-38) and security/training P0 baseline (UC-40)."""

from basisbook.domain.it_finops.engine import (
    FinopsSubscriptionAuditReport,
    SecurityBaselineItem,
    SecurityBaselineReport,
    SubscriptionLineInput,
    SubscriptionLineResult,
    audit_it_subscriptions,
    evaluate_security_and_training_baseline,
)

__all__ = [
    "FinopsSubscriptionAuditReport",
    "SecurityBaselineItem",
    "SecurityBaselineReport",
    "SubscriptionLineInput",
    "SubscriptionLineResult",
    "audit_it_subscriptions",
    "evaluate_security_and_training_baseline",
]
