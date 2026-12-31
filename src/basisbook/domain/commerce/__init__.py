# ---
# title: basisbook.domain.commerce
# description: '전 품목 상품 판매(CM-01~08) 및 연계 장소(VN-01~08 × 4대 직교 속성) 순수 결정론적 도메인 엔진 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 호텔 숙박에 한정하지 않고 일반 소비자·방문객·기업 대상 전 품목 상품 판매와 연계 장소 번들의
#   원가·판매가·마진·K-IFRS 1115 매출 인식·법규 경계를 외부 의존성 0개 순수 코어로 계산한다.
# [동작] models, catalog, engine 공개 심볼을 내보낸다.
# [확인] tests/unit/test_commerce_and_venue_engine.py 및 formal/alloy/CommerceAndVenueModel.als.
# [한계] 실시간 결제 대행(PG)·재고(POS)·배송 추적 연동은 외부 어댑터 경계로 분리한다.

"""Pure stdlib omnichannel commerce and linked-venue bundle estimation domain package."""

from __future__ import annotations

from basisbook.domain.commerce.catalog import (
    COMMERCE_PRODUCT_CATALOG,
    LINKED_VENUE_CATALOG,
    get_commerce_category_definition,
    get_venue_category_definition,
)
from basisbook.domain.commerce.engine import (
    evaluate_merchandise_quote,
    evaluate_venue_bundle_estimate,
    render_commerce_bundle_markdown,
)
from basisbook.domain.commerce.models import (
    CommerceProductCategory,
    CommerceProductDefinition,
    CommerceTrack,
    ComplianceBlockCode,
    MerchandiseQuoteRequest,
    MerchandiseQuoteResult,
    RevenueRecognitionBasis,
    SettlementAccountingModel,
    SpatialChannel,
    TargetAudience,
    VenueBundleEstimateRequest,
    VenueBundleEstimateResult,
    VenueBundleItemRequest,
    VenueBundleItemResult,
    VenueCategory,
    VenueCategoryDefinition,
    VenueOwnership,
    WeatherExposure,
)

__all__ = [
    "COMMERCE_PRODUCT_CATALOG",
    "LINKED_VENUE_CATALOG",
    "CommerceProductCategory",
    "CommerceProductDefinition",
    "CommerceTrack",
    "ComplianceBlockCode",
    "MerchandiseQuoteRequest",
    "MerchandiseQuoteResult",
    "RevenueRecognitionBasis",
    "SettlementAccountingModel",
    "SpatialChannel",
    "TargetAudience",
    "VenueBundleEstimateRequest",
    "VenueBundleEstimateResult",
    "VenueBundleItemRequest",
    "VenueBundleItemResult",
    "VenueCategory",
    "VenueCategoryDefinition",
    "VenueOwnership",
    "WeatherExposure",
    "evaluate_merchandise_quote",
    "evaluate_venue_bundle_estimate",
    "get_commerce_category_definition",
    "get_venue_category_definition",
    "render_commerce_bundle_markdown",
]
