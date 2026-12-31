# ---
# title: basisbook.domain.commerce.catalog
# description: '전 품목 판매 상품 10대 카테고리(CM-01~10, 반려동물·웰니스 포함) 및 연계 가능 장소 8대 기능군(VN-01~08) 표준 분류 사전'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 화장품·의류·리넨·음료·주류·케이크·제과·굿즈·이용권 등 전 품목 판매와 8대 연계 장소의
#   표준 법규 참조, 기본 로스율, 기본 마진, 우천 실내 대체 군을 단일 정본 사전으로 고정한다.
# [동작] COMMERCE_PRODUCT_CATALOG(8종) 및 LINKED_VENUE_CATALOG(8종) 조회 함수를 제공한다.
# [확인] tests/unit/test_commerce_and_venue_engine.py 및 formal/alloy/CommerceAndVenueModel.als.
# [한계] 개별 사업자의 실제 계약 수수료율·로스율이 입력되면 사전 기본값보다 입력값을 우선 적용한다.

"""Standard registries for 8 commerce merchandise categories and 8 linked venue categories."""

from __future__ import annotations

from decimal import Decimal

from basisbook.domain.commerce.models import (
    CommerceProductCategory,
    CommerceProductDefinition,
    VenueCategory,
    VenueCategoryDefinition,
    WeatherExposure,
)

COMMERCE_PRODUCT_CATALOG: tuple[CommerceProductDefinition, ...] = (
    CommerceProductDefinition(
        category=CommerceProductCategory.CM01_BEAUTY_BATH,
        korean_label="뷰티 · 화장품 · 바쓰 · 향수",
        example_items=("스킨케어", "샴푸·컨디셔너", "바디워시·입욕제", "디퓨저·향수"),
        regulatory_references=("화장품법(책임판매업 등록·전성분·사용기한 표시)", "생활화학제품 및 살생물제의 안전관리에 관한 법률"),
        default_wastage_rate_percent=Decimal("2.0"),
        default_return_loss_rate_percent=Decimal("1.5"),
        default_target_margin_percent=Decimal("55.0"),
        default_vat_rate_percent=Decimal("10.0"),
    ),
    CommerceProductDefinition(
        category=CommerceProductCategory.CM02_APPAREL_FASHION,
        korean_label="의류 · 패션 · 잡화",
        example_items=("티셔츠·아우터", "라운지웨어·로브", "슬리퍼", "가방·모자·액세서리"),
        regulatory_references=("전기용품 및 생활용품 안전관리법(KC 공급자적합성·안전기준준수)", "전자상거래법(청약철회)"),
        default_wastage_rate_percent=Decimal("1.5"),
        default_return_loss_rate_percent=Decimal("5.0"),
        default_target_margin_percent=Decimal("50.0"),
        default_vat_rate_percent=Decimal("10.0"),
    ),
    CommerceProductDefinition(
        category=CommerceProductCategory.CM03_LINEN_HOME_GOODS,
        korean_label="리넨 · 홈패브릭 · 리빙 · 굿즈",
        example_items=("침구·타월", "쿠션·블랭킷", "머그·식기·오브제", "브랜드 굿즈"),
        regulatory_references=("전기용품 및 생활용품 안전관리법", "식품위생법(식품용 기구·용기)"),
        default_wastage_rate_percent=Decimal("2.0"),
        default_return_loss_rate_percent=Decimal("2.0"),
        default_target_margin_percent=Decimal("48.0"),
        default_vat_rate_percent=Decimal("10.0"),
    ),
    CommerceProductDefinition(
        category=CommerceProductCategory.CM04_BEVERAGE_CAFE,
        korean_label="음료 · 카페 · 비알코올",
        example_items=("커피·원두", "차(Tea)", "생수", "주스·시그니처 병음료(RTD)"),
        regulatory_references=("식품위생법", "식품 등의 표시·광고에 관한 법률"),
        default_wastage_rate_percent=Decimal("4.0"),
        default_return_loss_rate_percent=Decimal("0.5"),
        default_target_margin_percent=Decimal("60.0"),
        default_vat_rate_percent=Decimal("10.0"),
    ),
    CommerceProductDefinition(
        category=CommerceProductCategory.CM05_ALCOHOL_WINE,
        korean_label="주류 · 와인 · 전통주",
        example_items=("와인", "크래프트 맥주", "위스키·증류주", "전통주·페어링 세트"),
        regulatory_references=("주세법 및 주류 면허 등에 관한 법률(전통주 외 통신판매 금지)", "청소년 보호법(성인 인증)"),
        default_wastage_rate_percent=Decimal("1.0"),
        default_return_loss_rate_percent=Decimal("0.5"),
        default_target_margin_percent=Decimal("45.0"),
        default_vat_rate_percent=Decimal("10.0"),
    ),
    CommerceProductDefinition(
        category=CommerceProductCategory.CM06_BAKERY_CONFECTIONERY,
        korean_label="케이크 · 베이커리 · 제과 · 식품",
        example_items=("홀케이크", "구움과자·초콜릿·기프트박스", "잼·소스", "밀키트·델리"),
        regulatory_references=("식품위생법(소비기한·콜드체인 관리)", "식품 등의 표시·광고에 관한 법률(알레르기 표시)"),
        default_wastage_rate_percent=Decimal("8.0"),
        default_return_loss_rate_percent=Decimal("1.0"),
        default_target_margin_percent=Decimal("52.0"),
        default_vat_rate_percent=Decimal("10.0"),
    ),
    CommerceProductDefinition(
        category=CommerceProductCategory.CM07_LIFESTYLE_KIDS_TRAVEL,
        korean_label="생활 · 편의 · 키즈 · 트래블",
        example_items=("트래블 키트", "유아·어린이 용품", "시즌·기념품", "우산·보조배터리·생활잡화"),
        regulatory_references=("어린이제품 안전 특별법(KC 안전확인)", "전기용품 및 생활용품 안전관리법"),
        default_wastage_rate_percent=Decimal("2.0"),
        default_return_loss_rate_percent=Decimal("2.0"),
        default_target_margin_percent=Decimal("42.0"),
        default_vat_rate_percent=Decimal("10.0"),
    ),
    CommerceProductDefinition(
        category=CommerceProductCategory.CM08_VOUCHER_SUBSCRIPTION,
        korean_label="이용권 · 기프트카드 · 멤버십 · 구독",
        example_items=("금액권", "기프트카드", "클래스·공간 패스", "정기 구독권"),
        regulatory_references=("신유형 상품권 표준약관(유효기간·환불)", "K-IFRS 1115(선수금 부채·미사용 낙전 인식)"),
        default_wastage_rate_percent=Decimal("0.0"),
        default_return_loss_rate_percent=Decimal("1.0"),
        default_target_margin_percent=Decimal("30.0"),
        default_vat_rate_percent=Decimal("0.0"),
    ),
    CommerceProductDefinition(
        category=CommerceProductCategory.CM09_PET_FOOD_CARE_GOODS,
        korean_label="반려동물 · 펫 푸드 · 케어 · 용품",
        example_items=("펫 사료·수제 간식·영양제", "펫 샴푸·바쓰·미스트", "펫 의류·하네스·유모차·쿠션", "펫 트래블 키트"),
        regulatory_references=(
            "사료관리법(단미·보조사료 성분 등록·유통기한 표시)",
            "동물용 의약품 등 취급규칙 경계(동물용 의약품·치료 효능 표방 차단)",
        ),
        default_wastage_rate_percent=Decimal("4.0"),
        default_return_loss_rate_percent=Decimal("2.5"),
        default_target_margin_percent=Decimal("48.0"),
        default_vat_rate_percent=Decimal("10.0"),
    ),
    CommerceProductDefinition(
        category=CommerceProductCategory.CM10_WELLNESS_SUPPLEMENT_RECOVERY,
        korean_label="웰니스 · 건강기능식품 · 아로마 · 리커버리",
        example_items=("건강기능식품·이너뷰티·허브티", "아로마 오일·수면·명상 키트", "요가매트·폼롤러·비의료 리커버리 용품"),
        regulatory_references=(
            "건강기능식품에 관한 법률(건강기능식품 일반판매업 신고·표시광고 심의)",
            "약사법·의료기기법 경계(질병 치료 효능 표방·미허가 의료기기 차단)",
        ),
        default_wastage_rate_percent=Decimal("2.5"),
        default_return_loss_rate_percent=Decimal("2.0"),
        default_target_margin_percent=Decimal("54.0"),
        default_vat_rate_percent=Decimal("10.0"),
    ),
)

LINKED_VENUE_CATALOG: tuple[VenueCategoryDefinition, ...] = (
    VenueCategoryDefinition(
        category=VenueCategory.VN01_DINING_NIGHTLIFE,
        korean_label="식음 · 미식 · 나이트라이프",
        example_venues=("레스토랑", "로컬 맛집", "카페·베이커리", "와인바·브루어리·펍"),
        default_pricing_unit="메뉴·코스·금액권",
        regulatory_references=("식품위생법", "주세법", "K-IFRS 1115(본인 대 대리인 구분)"),
        typical_weather_exposure=WeatherExposure.INDOOR_ALL_WEATHER,
        recommended_indoor_fallback_categories=(),
    ),
    VenueCategoryDefinition(
        category=VenueCategory.VN02_OUTDOOR_MARINE_SPORTS,
        korean_label="아웃도어 · 해양 · 산악 · 스포츠",
        example_venues=("서핑·요트·카약·다이빙", "골프·테니스·승마", "스키", "트레킹·글램핑"),
        default_pricing_unit="인원·회차·장비 대여",
        regulatory_references=("수상레저안전법", "체육시설의 설치·이용에 관한 법률", "관광진흥법"),
        typical_weather_exposure=WeatherExposure.OUTDOOR_WEATHER_DEPENDENT,
        recommended_indoor_fallback_categories=(
            VenueCategory.VN03_WELLNESS_SPA_BEAUTY,
            VenueCategory.VN04_CULTURE_ARTS_KIDS,
            VenueCategory.VN01_DINING_NIGHTLIFE,
        ),
    ),
    VenueCategoryDefinition(
        category=VenueCategory.VN03_WELLNESS_SPA_BEAUTY,
        korean_label="웰니스 · 스파 · 뷰티 · 리커버리",
        example_venues=("스파·마사지", "온천·사우나", "요가·필라테스·명상", "헤어·네일·비의료 에스테틱"),
        default_pricing_unit="세션·시간·베드",
        regulatory_references=("공중위생관리법", "의료법 경계(의료행위·치료 효능 표방 금지)"),
        typical_weather_exposure=WeatherExposure.INDOOR_ALL_WEATHER,
        recommended_indoor_fallback_categories=(),
    ),
    VenueCategoryDefinition(
        category=VenueCategory.VN04_CULTURE_ARTS_KIDS,
        korean_label="문화 · 예술 · 엔터테인먼트 · 키즈",
        example_venues=("미술관·박물관·전시", "공연장·극장", "테마파크·아쿠아리움", "공방·원데이클래스·키즈카페"),
        default_pricing_unit="입장권·좌석·회차",
        regulatory_references=("공연법", "관광진흥법(유원시설업)", "어린이놀이시설 안전관리법"),
        typical_weather_exposure=WeatherExposure.INDOOR_ALL_WEATHER,
        recommended_indoor_fallback_categories=(),
    ),
    VenueCategoryDefinition(
        category=VenueCategory.VN05_RETAIL_BOUTIQUE_POPUP,
        korean_label="리테일 · 편집숍 · 팝업 · 양조장",
        example_venues=("화장품·향수 플래그십", "의류 편집숍", "제과 기프트숍", "와인숍·전통주 양조장", "면세·편의점"),
        default_pricing_unit="품목(SKU)·위탁·할인권",
        regulatory_references=("유통산업발전법", "전자상거래법", "K-IFRS 1115(직매입 대 위탁 구분)"),
        typical_weather_exposure=WeatherExposure.INDOOR_ALL_WEATHER,
        recommended_indoor_fallback_categories=(),
    ),
    VenueCategoryDefinition(
        category=VenueCategory.VN06_SPACE_WORKATION_EVENT,
        korean_label="공간 대여 · 워케이션 · 이벤트",
        example_venues=("공유오피스·회의실", "촬영 스튜디오·파티룸", "연회·웨딩·전시장", "프라이빗 라운지"),
        default_pricing_unit="시간·반일·전일·수용인원",
        regulatory_references=("소방시설 설치 및 관리에 관한 법률", "다중이용업소의 안전관리에 관한 특별법"),
        typical_weather_exposure=WeatherExposure.INDOOR_ALL_WEATHER,
        recommended_indoor_fallback_categories=(),
    ),
    VenueCategoryDefinition(
        category=VenueCategory.VN07_MOBILITY_TOURS_TRANSFER,
        korean_label="모빌리티 · 투어 · 이동",
        example_venues=("공항 픽업·셔틀", "렌터카·카셰어링", "리무진·전세버스", "시티투어·도슨트·크루즈"),
        default_pricing_unit="구간·거리·차량·인원",
        regulatory_references=("여객자동차 운수사업법", "관광진흥법(여행업)", "유선 및 도선 사업법"),
        typical_weather_exposure=WeatherExposure.OUTDOOR_WEATHER_DEPENDENT,
        recommended_indoor_fallback_categories=(VenueCategory.VN01_DINING_NIGHTLIFE, VenueCategory.VN04_CULTURE_ARTS_KIDS),
    ),
    VenueCategoryDefinition(
        category=VenueCategory.VN08_CONVENIENCE_CARE_PET,
        korean_label="생활 편의 · 케어 · 반려동물",
        example_venues=("반려동물 호텔·유치원·미용", "키즈케어", "세탁·수선·짐보관·배송", "전기차 충전·발렛"),
        default_pricing_unit="시간·건·중량",
        regulatory_references=("동물보호법(동물위탁관리업)", "공중위생관리법(세탁업)", "상법(보관 책임)"),
        typical_weather_exposure=WeatherExposure.INDOOR_ALL_WEATHER,
        recommended_indoor_fallback_categories=(),
    ),
)

_COMMERCE_BY_CATEGORY = {item.category: item for item in COMMERCE_PRODUCT_CATALOG}
_VENUE_BY_CATEGORY = {item.category: item for item in LINKED_VENUE_CATALOG}


def get_commerce_category_definition(category: CommerceProductCategory) -> CommerceProductDefinition:
    """Return canonical definition for one CM-01..CM-08 product category."""
    return _COMMERCE_BY_CATEGORY[category]


def get_venue_category_definition(category: VenueCategory) -> VenueCategoryDefinition:
    """Return canonical definition for one VN-01..VN-08 linked venue category."""
    return _VENUE_BY_CATEGORY[category]
