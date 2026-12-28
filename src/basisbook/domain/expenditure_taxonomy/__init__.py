# ---
# title: basisbook.domain.expenditure_taxonomy
# description: '일상 운영(OPEX 4대 영역)과 실내건축·리모델링(CAPEX 10대 공종)을 완전 분리하고 P0/P1 자동 분류·증빙 판정·크롤링 경계 라우팅을 수행하는 순수 도메인 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 호텔 운영(USALI 12판·국내 기준)·사무/IT·주변 액티비티·금융상품(OPEX)과 실내건축·리모델링(CAPEX)을
#   혼재 없이 표준 코드로 분류하고 당사자 P0/P1 요청을 객관적으로 판정하는 단일 패키지를 노출한다.
# [동작] models, catalog, classifier, formatter의 공개 타입과 함수를 재노출한다.
# [확인] tests/unit/test_expenditure_taxonomy.py 및 tests/unit/test_domain_policies.py(외부 import 0건 AST 검증).
# [한계] 비정형 웹 수집 자체는 외부 격리 크롤러 경계로 위임하며 본 패키지는 라우팅 판정만 담당한다.

"""Pure-domain expenditure taxonomy, OPEX/CAPEX separation, and P0/P1 request classification."""

from basisbook.domain.expenditure_taxonomy.catalog import (
    STANDARD_EXPENDITURE_CATALOG,
    get_taxonomy_item,
    list_taxonomy_by_domain,
    list_taxonomy_by_track,
)
from basisbook.domain.expenditure_taxonomy.classifier import (
    classified_request_to_budget_item,
    classify_and_split_requests,
    classify_purchase_request,
)
from basisbook.domain.expenditure_taxonomy.formatter import render_classification_report_markdown
from basisbook.domain.expenditure_taxonomy.models import (
    ApprovalLane,
    ClassifiedPurchaseRequest,
    ExpenditureDomain,
    ExpenditureTrack,
    IntakeChannelRoute,
    PlaceRelation,
    PricingMechanics,
    PriorityAdjudicationVerdict,
    RawPurchaseRequest,
    TaxonomyItemDefinition,
    TrackSplitClassificationReport,
)

__all__ = [
    "STANDARD_EXPENDITURE_CATALOG",
    "ApprovalLane",
    "ClassifiedPurchaseRequest",
    "ExpenditureDomain",
    "ExpenditureTrack",
    "IntakeChannelRoute",
    "PlaceRelation",
    "PricingMechanics",
    "PriorityAdjudicationVerdict",
    "RawPurchaseRequest",
    "TaxonomyItemDefinition",
    "TrackSplitClassificationReport",
    "classified_request_to_budget_item",
    "classify_and_split_requests",
    "classify_purchase_request",
    "get_taxonomy_item",
    "list_taxonomy_by_domain",
    "list_taxonomy_by_track",
    "render_classification_report_markdown",
]
