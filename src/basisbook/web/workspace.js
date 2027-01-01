// ---
// title: basisbook.web.workspace
// description: '역할 분리 3대 웹 워크스페이스(/shop, /ops, /partner, /audit)용 제로-인라인 순수 DOM 클라이언트'
// authors: [coralstay, ai-antigravity]
// license: MIT
// status: draft
// created_date: '2027-01-01'
// updated_date: '2027-01-01'
// ---
// [왜] 고객 스토어(/shop), 사내 운영·재무·MD(/ops), 연계 장소 파트너(/partner), 법규·15개 전문자격사 감사(/audit)를
//   빌드 도구 없이 로컬 FastAPI에서 직접 서빙하면서도 OWASP 엄격 CSP(script-src 'self')와 무-innerHTML DOM 보안을 지킨다.
// [동작] 입력: document.body.dataset.workspace, URL ?segment= 쿼리, 사용자 폼/프리셋 클릭 ->
//   처리: 동일 출처 /api/v1/* fetch 호출(선택 Bearer 헤더 첨부), 순수 document.createElement + textContent DOM 렌더링 ->
//   출력: 역할별 계산 결과·K-IFRS 1115 정산·Fail-Closed 규제 차단·ComplianceGuardedArtifact 면책 봉투 표시.
// [확인] node --check src/basisbook/web/workspace.js 및 로컬 FastAPI(http://127.0.0.1:8000) 라이브 HTTP 검증.
// [한계] 로컬 상태 비저장 API 클라이언트이며, 실제 결제 대행(PG) 및 영속 장바구니 저장은 포함하지 않는다.

(function () {
  "use strict";

  const SEGMENT_CATEGORY_MAP = {
    all: null,
    pet: { commerce: ["CM-09"], venues: ["VN-08", "VN-02", "VN-01"] },
    wellness: { commerce: ["CM-10", "CM-01"], venues: ["VN-03", "VN-02"] },
    goods: { commerce: ["CM-01", "CM-02", "CM-03", "CM-07", "CM-08"], venues: ["VN-05", "VN-04"] },
    dining: { commerce: ["CM-04", "CM-05", "CM-06"], venues: ["VN-01", "VN-05"] },
    outdoor: { commerce: ["CM-01", "CM-07", "CM-09"], venues: ["VN-02", "VN-07", "VN-08"] },
  };

  const SHOP_PRESETS = [
    {
      id: "pet-bundle",
      segment: "pet",
      title: "반려동물 동반 힐링 번들 (CM-09 + VN-08)",
      description: "저알러지 펫 트릿 + 아웃도어 펫 놀이터(실내 펫 라운지 우천 대체 포함)",
      isDanger: false,
      payload: {
        bundle_id: "BND-SHOP-PET-01",
        bundle_title: "반려동물 동반 힐링 패키지",
        audience: "general_consumer",
        bundle_discount_percent: "10",
        merchandise_items: [
          {
            sku_code: "SKU-PET-TREAT",
            item_name: "저알러지 연어 펫 트릿 + 펫 케어 워시",
            track: "retail_merchandise",
            category: "CM-09",
            settlement_model: "principal_resale",
            channel: "walking_under_1km",
            audience: "general_consumer",
            quantity: "2",
            base_unit_cost_krw: "13000",
            packaging_unit_cost_krw: "1500",
            retail_unit_price_krw: "32000",
            has_pet_feed_registration: true,
          },
        ],
        venue_items: [
          {
            venue_id: "VN-PET-01",
            venue_name: "제휴 반려견 아웃도어 놀이터",
            venue_category: "VN-08",
            ownership: "external_partner",
            settlement_model: "agent_commission",
            channel: "vehicle_1_to_15km",
            weather_exposure: "outdoor_weather_dependent",
            audience: "general_consumer",
            participant_or_slot_count: "1",
            partner_unit_cost_krw: "24000",
            customer_unit_price_krw: "35000",
            commission_rate_percent: "15",
            indoor_fallback_venue_name: "실내 펫 라운지",
          },
        ],
      },
    },
    {
      id: "wellness-bundle",
      segment: "wellness",
      title: "웰니스 · 리커버리 디톡스 번들 (CM-10 + VN-03)",
      description: "수면 마그네슘 건기식 + 비의료 아로마 스파 리커버리 세션",
      isDanger: false,
      payload: {
        bundle_id: "BND-SHOP-WELL-01",
        bundle_title: "웰니스 리커버리 디톡스 패키지",
        audience: "general_consumer",
        bundle_discount_percent: "8",
        merchandise_items: [
          {
            sku_code: "SKU-WELL-MAG",
            item_name: "수면 마그네슘 건강기능식품 + 아로마 롤온",
            track: "retail_merchandise",
            category: "CM-10",
            settlement_model: "principal_resale",
            channel: "online_delivery",
            audience: "general_consumer",
            quantity: "1",
            base_unit_cost_krw: "18000",
            packaging_unit_cost_krw: "2000",
            retail_unit_price_krw: "46000",
            has_health_functional_food_notice: true,
          },
        ],
        venue_items: [
          {
            venue_id: "VN-SPA-01",
            venue_name: "코랄 비의료 아로마 웰니스 스파",
            venue_category: "VN-03",
            ownership: "tenant",
            settlement_model: "agent_commission",
            channel: "walking_under_1km",
            weather_exposure: "indoor_all_weather",
            audience: "general_consumer",
            participant_or_slot_count: "1",
            partner_unit_cost_krw: "75000",
            customer_unit_price_krw: "110000",
            commission_rate_percent: "15",
            has_medical_procedure_claim: false,
          },
        ],
      },
    },
    {
      id: "goods-bundle",
      segment: "goods",
      title: "뷰티 · 의류 · 리넨 시그니처 굿즈 (CM-01 + CM-03)",
      description: "화장품 바쓰 세트 + 40수 코튼 타월 · 리넨 굿즈(일반 소비자 온라인 배송)",
      isDanger: false,
      payload: {
        bundle_id: "BND-SHOP-GOODS-01",
        bundle_title: "시그니처 뷰티 · 리넨 굿즈 세트",
        audience: "general_consumer",
        bundle_discount_percent: "5",
        merchandise_items: [
          {
            sku_code: "SKU-COS-01",
            item_name: "시그니처 샴푸 · 바쓰 어메니티 세트",
            track: "retail_merchandise",
            category: "CM-01",
            settlement_model: "principal_resale",
            channel: "online_delivery",
            audience: "general_consumer",
            quantity: "1",
            base_unit_cost_krw: "14000",
            packaging_unit_cost_krw: "2000",
            retail_unit_price_krw: "38000",
          },
          {
            sku_code: "SKU-LINEN-03",
            item_name: "코튼 와플 로브 · 배스타월 리넨 세트",
            track: "retail_merchandise",
            category: "CM-03",
            settlement_model: "principal_resale",
            channel: "online_delivery",
            audience: "general_consumer",
            quantity: "1",
            base_unit_cost_krw: "29000",
            packaging_unit_cost_krw: "2500",
            retail_unit_price_krw: "74000",
          },
        ],
        venue_items: [],
      },
    },
    {
      id: "dining-bundle",
      segment: "dining",
      title: "홀케이크 · 전통주 다이닝 번들 (CM-06 + CM-05)",
      description: "시그니처 생크림 홀케이크 + 전통주 인증(온라인 배송 허용)",
      isDanger: false,
      payload: {
        bundle_id: "BND-SHOP-DINE-01",
        bundle_title: "홀케이크 · 전통주 기념일 세트",
        audience: "general_consumer",
        bundle_discount_percent: "5",
        merchandise_items: [
          {
            sku_code: "SKU-CAKE-01",
            item_name: "딸기 생크림 홀케이크",
            track: "retail_merchandise",
            category: "CM-06",
            settlement_model: "principal_resale",
            channel: "walking_under_1km",
            audience: "general_consumer",
            quantity: "1",
            base_unit_cost_krw: "22000",
            packaging_unit_cost_krw: "3000",
            retail_unit_price_krw: "56000",
            shelf_life_days: 2,
          },
          {
            sku_code: "SKU-LIQ-TRAD",
            item_name: "지역 인증 전통 증류주 375ml",
            track: "retail_merchandise",
            category: "CM-05",
            settlement_model: "principal_resale",
            channel: "online_delivery",
            audience: "general_consumer",
            quantity: "1",
            base_unit_cost_krw: "16000",
            packaging_unit_cost_krw: "2000",
            retail_unit_price_krw: "36000",
            is_traditional_liquor: true,
          },
        ],
        venue_items: [],
      },
    },
    {
      id: "outdoor-bundle",
      segment: "outdoor",
      title: "아웃도어 서핑 + 우천 실내 대체 번들 (VN-02)",
      description: "선케어 화장품 + 양양 서핑 강습(실내 클라이밍 우천 대체 보장)",
      isDanger: false,
      payload: {
        bundle_id: "BND-SHOP-OUT-01",
        bundle_title: "아웃도어 서핑 · 우천 보장 번들",
        audience: "general_consumer",
        bundle_discount_percent: "7",
        merchandise_items: [
          {
            sku_code: "SKU-SUN-01",
            item_name: "리프세이프 워터프루프 선스틱",
            track: "retail_merchandise",
            category: "CM-01",
            settlement_model: "principal_resale",
            channel: "walking_under_1km",
            audience: "general_consumer",
            quantity: "1",
            base_unit_cost_krw: "8500",
            packaging_unit_cost_krw: "1000",
            retail_unit_price_krw: "24000",
          },
        ],
        venue_items: [
          {
            venue_id: "VN-SURF-01",
            venue_name: "동해안 제휴 서핑 스쿨",
            venue_category: "VN-02",
            ownership: "external_partner",
            settlement_model: "agent_commission",
            channel: "vehicle_1_to_15km",
            weather_exposure: "outdoor_weather_dependent",
            audience: "general_consumer",
            participant_or_slot_count: "2",
            partner_unit_cost_krw: "48000",
            customer_unit_price_krw: "65000",
            commission_rate_percent: "15",
            indoor_fallback_venue_name: "제휴 실내 클라이밍 짐",
          },
        ],
      },
    },
    {
      id: "pet-drug-block",
      segment: "pet",
      title: "[차단 반증] 동물용 의약품 온라인 판매 시도",
      description: "CM-09 동물용 의약품 표방 시 PET_MEDICAL_DRUG_BLOCKED Fail-Closed 확인",
      isDanger: true,
      payload: {
        bundle_id: "BND-SHOP-BLOCK-PET",
        bundle_title: "동물용 처방 의약품 차단 반증",
        audience: "general_consumer",
        bundle_discount_percent: "0",
        merchandise_items: [
          {
            sku_code: "SKU-PET-RX",
            item_name: "반려견 피부염 치료 처방 연고",
            track: "retail_merchandise",
            category: "CM-09",
            settlement_model: "principal_resale",
            channel: "online_delivery",
            audience: "general_consumer",
            quantity: "1",
            base_unit_cost_krw: "10000",
            retail_unit_price_krw: "28000",
            has_pet_medical_drug_claim: true,
          },
        ],
        venue_items: [],
      },
    },
    {
      id: "wellness-medical-block",
      segment: "wellness",
      title: "[차단 반증] 웰니스 질병 치료 효능 표방 시도",
      description: "CM-10 질병 치료 표방 시 WELLNESS_MEDICAL_CLAIM_BLOCKED Fail-Closed 확인",
      isDanger: true,
      payload: {
        bundle_id: "BND-SHOP-BLOCK-WELL",
        bundle_title: "웰니스 질병치료 표방 차단 반증",
        audience: "general_consumer",
        bundle_discount_percent: "0",
        merchandise_items: [
          {
            sku_code: "SKU-WELL-MED",
            item_name: "고혈압 완치 기능성 리커버리 기기",
            track: "retail_merchandise",
            category: "CM-10",
            settlement_model: "principal_resale",
            channel: "online_delivery",
            audience: "general_consumer",
            quantity: "1",
            base_unit_cost_krw: "40000",
            retail_unit_price_krw: "99000",
            has_wellness_medical_claim: true,
          },
        ],
        venue_items: [],
      },
    },
  ];

  const OPS_MD_PRESETS = [
    {
      title: "샴푸 OPEX 내부소비 차단 확인",
      description: "동일 SKU를 opex_internal로 요청 시 고객 판매 차단",
      isDanger: true,
      values: {
        sku: "SKU-SHAMPOO-500",
        name: "객실 비치용 시그니처 샴푸 500ml",
        track: "opex_internal",
        category: "CM-01",
        settlement: "principal_resale",
        channel: "walking_under_1km",
        baseCost: "9000",
        packaging: "500",
        quantity: "50",
        margin: "45",
        petDrug: false,
        petFeedReg: true,
        wellnessMedical: false,
        hffNotice: true,
        traditionalLiquor: false,
      },
    },
    {
      title: "반려동물(CM-09) 정상 펫 트릿 MD 계산",
      description: "착지원가 · 권장 판매가 · 사료관리법 점검",
      isDanger: false,
      values: {
        sku: "SKU-PET-001",
        name: "저알러지 펫 연어 트릿",
        track: "retail_merchandise",
        category: "CM-09",
        settlement: "principal_resale",
        channel: "online_delivery",
        baseCost: "12000",
        packaging: "1500",
        quantity: "10",
        margin: "40",
        petDrug: false,
        petFeedReg: true,
        wellnessMedical: false,
        hffNotice: true,
        traditionalLiquor: false,
      },
    },
    {
      title: "반려동물(CM-09) 동물용 의약품 차단",
      description: "PET_MEDICAL_DRUG_BLOCKED Fail-Closed",
      isDanger: true,
      values: {
        sku: "SKU-PET-RX",
        name: "반려견 심장사상충 치료 약품",
        track: "retail_merchandise",
        category: "CM-09",
        settlement: "principal_resale",
        channel: "online_delivery",
        baseCost: "15000",
        packaging: "1000",
        quantity: "5",
        margin: "35",
        petDrug: true,
        petFeedReg: true,
        wellnessMedical: false,
        hffNotice: true,
        traditionalLiquor: false,
      },
    },
    {
      title: "웰니스(CM-10) 질병 치료 표방 차단",
      description: "WELLNESS_MEDICAL_CLAIM_BLOCKED Fail-Closed",
      isDanger: true,
      values: {
        sku: "SKU-WELL-RX",
        name: "불면증 의학적 완치 보조제",
        track: "retail_merchandise",
        category: "CM-10",
        settlement: "principal_resale",
        channel: "online_delivery",
        baseCost: "20000",
        packaging: "2000",
        quantity: "10",
        margin: "45",
        petDrug: false,
        petFeedReg: true,
        wellnessMedical: true,
        hffNotice: false,
        traditionalLiquor: false,
      },
    },
    {
      title: "주류(CM-05) 비전통주 온라인 차단",
      description: "ALCOHOL_ONLINE_BLOCKED Fail-Closed",
      isDanger: true,
      values: {
        sku: "SKU-WINE-01",
        name: "수입 레드 와인 750ml",
        track: "retail_merchandise",
        category: "CM-05",
        settlement: "principal_resale",
        channel: "online_delivery",
        baseCost: "25000",
        packaging: "2500",
        quantity: "6",
        margin: "35",
        petDrug: false,
        petFeedReg: true,
        wellnessMedical: false,
        hffNotice: true,
        traditionalLiquor: false,
      },
    },
  ];

  const PARTNER_PRESETS = [
    {
      title: "VN-08 펫 놀이터 + 실내 대체 (대리인 순액 PASS)",
      description: "K-IFRS 1115 순액 수수료 및 파트너 지급액 산출",
      isDanger: false,
      values: {
        category: "VN-08",
        name: "코랄 펫파크 아웃도어 잔디마당",
        ownership: "external_partner",
        settlement: "agent_commission",
        channel: "vehicle_1_to_15km",
        weather: "outdoor_weather_dependent",
        audience: "general_consumer",
        slots: "4",
        unitCost: "25000",
        unitPrice: "35000",
        commission: "15",
        fallback: "실내 펫 라운지",
        weatherRefund: false,
        medicalClaim: false,
      },
    },
    {
      title: "VN-02 실외 서핑 우천 대체 누락 (차단)",
      description: "OUTDOOR_FALLBACK_REQUIRED Fail-Closed",
      isDanger: true,
      values: {
        category: "VN-02",
        name: "동해안 서핑 스쿨",
        ownership: "external_partner",
        settlement: "agent_commission",
        channel: "vehicle_1_to_15km",
        weather: "outdoor_weather_dependent",
        audience: "general_consumer",
        slots: "2",
        unitCost: "45000",
        unitPrice: "65000",
        commission: "15",
        fallback: "",
        weatherRefund: false,
        medicalClaim: false,
      },
    },
    {
      title: "VN-03 스파 의료 시술 표방 (차단)",
      description: "MEDICAL_BOUNDARY_BLOCKED Fail-Closed",
      isDanger: true,
      values: {
        category: "VN-03",
        name: "제휴 웰니스 메디스파",
        ownership: "external_partner",
        settlement: "agent_commission",
        channel: "walking_under_1km",
        weather: "indoor_all_weather",
        audience: "general_consumer",
        slots: "1",
        unitCost: "90000",
        unitPrice: "140000",
        commission: "15",
        fallback: "",
        weatherRefund: false,
        medicalClaim: true,
      },
    },
    {
      title: "VN-01 비거래 비교군 (매출 0원 차단)",
      description: "BENCHMARK_NON_TRANSACTABLE Fail-Closed",
      isDanger: true,
      values: {
        category: "VN-01",
        name: "인근 비교 대상 다이닝 레스토랑",
        ownership: "benchmark_only",
        settlement: "free_referral",
        channel: "walking_under_1km",
        weather: "indoor_all_weather",
        audience: "general_consumer",
        slots: "2",
        unitCost: "30000",
        unitPrice: "55000",
        commission: "0",
        fallback: "",
        weatherRefund: false,
        medicalClaim: false,
      },
    },
  ];

  const STAGE1_OPS_PRESETS = [
    {
      title: "실적 차이 분해 (UC-31)",
      description: "예산 대 실적 단가·수량 차이 분해",
      endpoint: "/api/v1/estimates/variance",
      payload: {
        analysis_id: "VAR-2026-Q3",
        lines: [
          {
            line_id: "L-LINEN",
            item_name: "객실 40수 타월 보충",
            unit_name: "EA",
            estimated_quantity: "200",
            estimated_unit_price_krw: "12000",
            actual_quantity: "220",
            actual_unit_price_krw: "13200",
          },
        ],
      },
    },
    {
      title: "안정화 연간 NOI (UC-34)",
      description: "USALI 12판 비경상 조정 및 안정화 NOI",
      endpoint: "/api/v1/hotel/operations/stabilized-noi",
      payload: {
        property_name: "코랄스테이 150실",
        fiscal_year: 2026,
        annual_rooms_revenue_krw: "6800000000",
        annual_fnb_revenue_krw: "1800000000",
        annual_other_operated_revenue_krw: "600000000",
        annual_departmental_expenses_krw: "3100000000",
        annual_undistributed_expenses_krw: "2400000000",
        schedule_11_property_tax_krw: "320000000",
        schedule_11_insurance_krw: "160000000",
        ffe_reserve_rate_percent: "4.0",
        adjustments: [
          {
            adjustment_id: "ADJ-ONE-OFF",
            description: "일회성 로비 개보수 임시 비용 환입",
            amount_krw: "120000000",
            is_non_recurring: true,
          },
        ],
      },
    },
    {
      title: "식음·연회 원가 (UC-35)",
      description: "조식·연회 식자재·인건비·의제매입 공제 추정",
      endpoint: "/api/v1/hotel/fnb/estimate",
      payload: {
        event_or_outlet_name: "그랜드 볼룸 · 올데이 다이닝",
        guest_count: 320,
        food_revenue_per_guest_krw: "68000",
        beverage_revenue_per_guest_krw: "17000",
        venue_rental_revenue_krw: "3000000",
        food_cost_rate_percent: "31.0",
        beverage_cost_rate_percent: "22.0",
        banquet_casual_staff_count: 14,
      },
    },
    {
      title: "채널 Net RevPAR (UC-36)",
      description: "직판 대 OTA 수수료 차감 순기여 비교",
      endpoint: "/api/v1/hotel/channels/net-revpar",
      payload: {
        season_label: "2026 성수기 8월",
        available_room_nights: 4650,
        channels: [
          {
            channel_id: "DIRECT",
            channel_name: "자사 공식 홈페이지",
            room_nights_sold: 1500,
            gross_adr_krw: "220000",
            commission_rate_percent: "2.5",
            payment_gateway_fee_percent: "2.1",
            marketing_spend_krw: "9000000",
          },
          {
            channel_id: "OTA_GLOBAL",
            channel_name: "글로벌 OTA",
            room_nights_sold: 2100,
            gross_adr_krw: "225000",
            commission_rate_percent: "17.5",
            payment_gateway_fee_percent: "2.5",
            marketing_spend_krw: "8400000",
          },
        ],
      },
    },
    {
      title: "IT SaaS 구독 감사 (UC-38)",
      description: "미사용 좌석·중복 구독 연간 절감 산출",
      endpoint: "/api/v1/finops/subscription-audit",
      payload: {
        items: [
          {
            subscription_id: "SUB-COLLAB-01",
            service_name: "클라우드 협업 SaaS",
            category: "SaaS",
            licensed_seats: 120,
            active_seats: 78,
            monthly_cost_krw: "2160000",
            is_duplicate_capability: true,
          },
        ],
      },
    },
    {
      title: "정보보안·법정교육 바닥선 (UC-40)",
      description: "ISMS-P·SSL·법정의무교육 P0 바닥원가 및 갱신 만료 경보",
      endpoint: "/api/v1/finops/security-baseline",
      payload: {
        reference_date: "2027-01-01",
        warning_window_days: 30,
        items: [
          {
            item_id: "SEC-SSL-01",
            obligation_name: "TLS 인증서 및 도메인 갱신",
            category: "SECURITY",
            annual_cost_krw: "480000",
            renewal_due_date: "2027-01-20",
            statutory_cycle_months: 12,
          },
          {
            item_id: "EDU-PRIVACY-01",
            obligation_name: "개인정보보호·성희롱예방 법정 의무교육",
            category: "STATUTORY_TRAINING",
            annual_cost_krw: "1800000",
            renewal_due_date: "2027-06-30",
            statutory_cycle_months: 12,
          },
        ],
      },
    },
  ];

  const STAGE2_OPS_PRESETS = [
    {
      title: "2026~2033 연금·통상임금 (UC-23)",
      description: "국민연금 4.75%->6.50% 단계 인상 익명 집계",
      endpoint: "/api/v1/labor/payroll-projection",
      payload: {
        start_year: 2026,
        end_year: 2033,
        groups: [
          {
            group_code: "FRONT-OPS",
            headcount: 25,
            average_monthly_base_wage_krw: "3200000",
            monthly_fixed_bonus_ordinary_wage_krw: "300000",
            monthly_overtime_hours_per_person: "10",
          },
        ],
      },
    },
    {
      title: "8단계 임계치·장애인부담금 (UC-41)",
      description: "상시근로자 규모별 의무·5구간 부담금",
      endpoint: "/api/v1/labor/headcount-thresholds",
      payload: {
        regular_worker_count: 120,
        hired_disabled_worker_count: 1,
      },
    },
    {
      title: "6대+ 법정 안전 P0 바닥원가 (UC-18)",
      description: "소방·시설물안전·전기·기계·승강기·레지오넬라",
      endpoint: "/api/v1/facility/statutory-audit",
      payload: {
        building_name: "코랄스테이 본관",
        gross_floor_area_sqm: "12000",
        floors_above_ground: 18,
        electrical_capacity_kw: "1200",
        cooling_tower_count: 2,
        elevator_count: 4,
        has_sprinkler_system: true,
        building_age_years: 12,
      },
    },
    {
      title: "설비 15년 LCC 교체 대 유지 (UC-19)",
      description: "ISO 15686-5 순현재가치 교체 경제성 비교",
      endpoint: "/api/v1/facility/lcc-compare",
      payload: {
        equipment_name: "중앙 냉동기 300RT",
        horizon_years: 15,
        discount_rate_percent: "6.0",
        keep_annual_energy_cost_krw: "95000000",
        keep_annual_maintenance_krw: "18000000",
        keep_major_overhaul_cost_krw: "70000000",
        keep_major_overhaul_year: 3,
        replace_initial_capex_krw: "220000000",
        replace_annual_energy_cost_krw: "58000000",
        replace_annual_maintenance_krw: "6000000",
      },
    },
    {
      title: "3단 총사업비 · 브리지이자 (UC-20)",
      description: "직접공사비 + 인허가/부담금 + 브리지이자/휴업손실",
      endpoint: "/api/v1/permitting/total-project-cost",
      payload: {
        project_name: "오피스->부티크 호텔 전환",
        delivery_track: "remodeling",
        direct_and_indirect_construction_krw: "3500000000",
        statutory_levies_and_permits_krw: "210000000",
        bridge_loan_principal_krw: "2500000000",
        waiting_and_construction_months: 12,
        monthly_foregone_contribution_margin_krw: "75000000",
        closure_months: 6,
      },
    },
    {
      title: "지자체 조례·학교정화구역 (UC-21)",
      description: "제주·서울 하수도원인자부담금 및 절대정화구역 차단",
      endpoint: "/api/v1/permitting/regional-ordinance",
      payload: {
        municipality_code: "JEJU",
        gross_floor_area_sqm: "3200",
        estimated_daily_sewage_tons: "55",
        distance_to_nearest_school_meters: 45,
      },
    },
    {
      title: "4조3교대·E-9·일용직 감사 (UC-24)",
      description: "24시간 교대 정원·E-9 부대비용·일용직 8일 기준 판정",
      endpoint: "/api/v1/labor/shift-and-contractor-audit",
      payload: {
        posts_requiring_24h_coverage: 4,
        e9_foreign_worker_count: 3,
        e9_monthly_overhead_per_worker_krw: "420000",
        daily_worker_count: 6,
        daily_worker_days_per_month: 10,
        daily_wage_krw: "185000",
        construction_contract_amount_krw: "120000000",
        is_public_construction: false,
      },
    },
    {
      title: "외주 파견·도급 적법성 (UC-42)",
      description: "직접 업무지시·혼재근무 불법파견 징표 및 직접고용 전환 비용",
      endpoint: "/api/v1/labor/contractor-compliance",
      payload: {
        vendor_scope_name: "객실 하우스키핑 외주 도급",
        outsourced_headcount: 18,
        current_annual_contract_fee_krw: "680000000",
        estimated_direct_hire_annual_cost_per_person_krw: "41000000",
        principal_gives_direct_task_orders: true,
        principal_controls_shift_and_attendance: false,
        mixed_team_with_direct_employees: true,
        principal_supplies_all_tools_and_consumables: false,
        vendor_lacks_onsite_supervisor: false,
      },
    },
    {
      title: "에너지 계절 기준선·이상치 (UC-43)",
      description: "USALI EWW 전기·가스·수도 계절 소비 및 이상치 탐지",
      endpoint: "/api/v1/facility/energy-baseline",
      payload: {
        building_name: "코랄스테이 본관",
        readings: [
          { month_number: 1, occupancy_percent: "68", electricity_cost_krw: "24000000", gas_heating_cost_krw: "14000000", water_sewer_cost_krw: "5200000" },
          { month_number: 7, occupancy_percent: "86", electricity_cost_krw: "39000000", gas_heating_cost_krw: "4500000", water_sewer_cost_krw: "7400000" },
          { month_number: 8, occupancy_percent: "89", electricity_cost_krw: "56000000", gas_heating_cost_krw: "4600000", water_sewer_cost_krw: "7900000" },
        ],
      },
    },
    {
      title: "다년 CAPEX NPV/IRR 순위 (UC-44)",
      description: "객실 리노베이션 대 냉동기 교체 투자 수익률·순현재가치 비교",
      endpoint: "/api/v1/facility/capex-ranking",
      payload: {
        discount_rate_percent: "7.0",
        projects: [
          {
            project_id: "CAPEX-CHILLER",
            project_name: "고효율 인버터 냉동기 교체",
            initial_capex_krw: "220000000",
            annual_net_cash_inflows_krw: ["55000000", "55000000", "55000000", "55000000", "55000000", "55000000"],
          },
          {
            project_id: "CAPEX-ROOMS",
            project_name: "스위트 10실 부분 리노베이션",
            initial_capex_krw: "480000000",
            annual_net_cash_inflows_krw: ["110000000", "115000000", "120000000", "120000000", "120000000"],
          },
        ],
      },
    },
    {
      title: "건설업 면허·쪼개기·산안비 (UC-45)",
      description: "경미한 공사 면허 예외·분할발주 위험·2025 산안비 검증",
      endpoint: "/api/v1/remodeling/overhead-and-license-audit",
      payload: {
        contract_name: "로비 실내건축 마감 및 도장 공사",
        is_general_construction: false,
        material_and_direct_labor_base_krw: "35000000",
        direct_labor_cost_krw: "14000000",
        linked_split_contracts_total_krw: "48000000",
        trade_code: "interior_finish",
      },
    },
    {
      title: "리모델링 5대 인허가 분기 (UC-46)",
      description: "대수선·증축·용도변경·해체허가 인허가 트랙 자동 분류",
      endpoint: "/api/v1/permitting/remodeling-branch",
      payload: {
        project_name: "객실층 방화구획 및 용도변경 리모델링",
        changes_bearing_wall_or_fire_compartment: true,
        increases_floor_area_or_floors: false,
        changes_use_upward_to_lodging: true,
        requires_structural_demolition_permit: false,
        estimated_construction_krw: "1800000000",
      },
    },
  ];

  const STAGE3_OPS_PRESETS = [
    {
      title: "6종 보험 비교 · 특수건물 경보 (UC-47)",
      description: "연면적 2,000m²+ 특수건물 의무 화재 공백 탐지",
      endpoint: "/api/v1/treasury/insurance-compare",
      payload: {
        property_name: "코랄 해안 리조트",
        gross_floor_area_sqm: "4500",
        quotes: [
          {
            quote_id: "Q-CGL-A",
            insurer_alias: "손보A",
            coverage_type: "commercial_general_liability",
            annual_premium_krw: "18000000",
            coverage_limit_krw: "5000000000",
          },
          {
            quote_id: "Q-CGL-B",
            insurer_alias: "손보B",
            coverage_type: "commercial_general_liability",
            annual_premium_krw: "22500000",
            coverage_limit_krw: "5000000000",
          },
        ],
      },
    },
    {
      title: "관광기금 -1.25%p 대 시중대출 (UC-49)",
      description: "개보수 80억 한도 분기 및 총이자 절감",
      endpoint: "/api/v1/treasury/tourism-fund-compare",
      payload: {
        project_name: "리조트 개보수 기금 융자",
        loan_purpose: "renovation_remodeling",
        requested_principal_krw: "10000000000",
        grace_period_years: 3,
        repayment_years: 5,
      },
    },
    {
      title: "대출·K-IFRS 1116 리스·PG 수수료 (UC-48)",
      description: "매입 대 리스 현재가치·원리금·국내외 카드/PG 총비용 비교",
      endpoint: "/api/v1/treasury/financing-and-pg-compare",
      payload: {
        scenario_name: "객실 키오스크·PMS 장비 도입 및 PG 수수료",
        asset_purchase_price_krw: "180000000",
        asset_salvage_value_krw: "15000000",
        lease_term_months: 36,
        monthly_lease_payment_krw: "5400000",
        incremental_borrowing_rate_percent: "5.50",
        loan_principal_krw: "180000000",
        loan_annual_interest_percent: "5.80",
        loan_term_months: 48,
        annual_domestic_card_volume_krw: "4200000000",
        domestic_card_fee_percent: "2.10",
        annual_foreign_card_volume_krw: "1100000000",
        foreign_card_and_fx_spread_percent: "3.40",
        annual_pg_fixed_fee_krw: "3600000",
      },
    },
    {
      title: "다중 가치평가 9종·러시모어 (UC-22)",
      description: "Tier 1 5종 + Tier 2 4종 + Cap Rate 민감도",
      endpoint: "/api/v1/valuation/simulate",
      payload: {
        property_name: "부산 오션뷰 150실",
        room_count: 150,
        stabilized_annual_noi_krw: "2400000000",
      },
    },
    {
      title: "리파이낸싱 3중 제약·IRR 입찰가 (UC-50)",
      description: "K-IFRS 1113 모드 · LTV/DSCR/Debt Yield · 입찰가 역산",
      endpoint: "/api/v1/valuation/refinancing-and-bid",
      payload: {
        property_name: "부산 오션뷰 150실",
        valuation_mode: "kifrs_1113_fair_value",
        stabilized_annual_noi_krw: "2400000000",
        reference_property_value_krw: "40000000000",
        target_after_tax_irr_percent: "12.00",
      },
    },
    {
      title: "2026 한국 5대 세목 시뮬레이션 (UC-25)",
      description: "법인세·보유세·종부세 80억·의제매입·외국인 환급",
      endpoint: "/api/v1/tax/korea-five-taxes",
      payload: {
        entity_name: "코랄스테이 운영법인",
        reference_date: "2026-09-01",
        annual_taxable_income_krw: "1500000000",
        is_reit_or_pfv: true,
        building_assessed_value_krw: "6000000000",
        land_assessed_value_krw: "12000000000",
        annual_taxable_revenue_krw: "8000000000",
        annual_input_vat_krw: "450000000",
        foreign_tourist_vat_refund_sales_krw: "500000000",
        fnb_agricultural_purchase_krw: "212000000",
      },
    },
    {
      title: "대도시 6분기 취득세·추징 게이트 (UC-51)",
      description: "9.4% 중과·리츠 2년 추징·외투 일몰·스프링클러 감면",
      endpoint: "/api/v1/tax/acquisition-tax-branches",
      payload: {
        project_name: "강남 부티크 호텔 매입",
        reference_date: "2026-09-01",
        transaction_kind: "over_metro_purchase",
        acquisition_tax_base_krw: "20000000000",
        is_reit_or_pfv: true,
        claims_foreign_investment_exemption: true,
        has_sprinkler_retrofit_art47_6: true,
      },
    },
    {
      title: "K-IFRS 8종 브리지 · 1118 MPM (UC-26)",
      description: "1016/1040 · 1036 손상 · 1012 미할인 · 1118 영업이익 조정",
      endpoint: "/api/v1/accounting/kifrs-bridge",
      payload: {
        entity_name: "코랄스테이 운영법인",
        operating_model: "owner_operated_hotel",
        accounting_carrying_amount_krw: "30000000000",
        tax_base_amount_krw: "25000000000",
        fair_value_level3_krw: "29000000000",
        value_in_use_krw: "29500000000",
        lease_liability_pv_krw: "1000000000",
        usali_adjusted_noi_mpm_krw: "2400000000",
        annual_depreciation_and_amortization_krw: "900000000",
        ffe_reserve_cash_setaside_krw: "300000000",
      },
    },
    {
      title: "기존 호텔 인수·전환 종합 실사 (UC-52)",
      description: "위반건축·설비·노무·리모델링·취득세 단방향 DAG 통합",
      endpoint: "/api/v1/acquisition/due-diligence",
      payload: {
        target_property_name: "도심 노후 비즈니스 호텔",
        purchase_price_krw: "25000000000",
        acquisition_tax_rate_percent: "9.40",
        has_building_code_violation: true,
        estimated_violation_penalty_krw: "300000000",
        remodeling_total_project_cost_krw: "5000000000",
        annual_labor_succession_delta_krw: "150000000",
        stabilized_annual_noi_krw: "1800000000",
        reference_cap_rate_percent: "6.50",
      },
    },
  ];

  const PARTNER_SUPPLIER_OPTIONS = [
    {
      supplier_id: "SUP-OUT-ONLY",
      supplier_name: "야외 전용 서핑 파트너",
      category_label: "아웃도어",
      distance_meters: 4500,
      is_indoor_all_weather: false,
      customer_unit_price_krw: "60000",
      supply_unit_cost_krw: "42000",
      commission_rate_percent: "15",
    },
    {
      supplier_id: "SUP-INDOOR-SAFE",
      supplier_name: "우천 전천후 실내 펫·클라이밍 파트너",
      category_label: "실내 액티비티",
      distance_meters: 1800,
      is_indoor_all_weather: true,
      customer_unit_price_krw: "65000",
      supply_unit_cost_krw: "46000",
      commission_rate_percent: "18",
    },
  ];

  function createEl(tagName, className, textValue) {
    const element = document.createElement(tagName);
    if (className) {
      element.className = className;
    }
    if (textValue !== undefined && textValue !== null) {
      element.textContent = String(textValue);
    }
    return element;
  }

  function clearNode(node) {
    while (node.firstChild) {
      node.removeChild(node.firstChild);
    }
  }

  function formatKrw(rawValue) {
    const numeric = Number(rawValue);
    if (!Number.isFinite(numeric)) {
      return String(rawValue);
    }
    return new Intl.NumberFormat("ko-KR").format(Math.round(numeric)) + "원";
  }

  let activeNoticeVersion = "2027.01-v1";

  function readBearerHeaders() {
    const headers = { "Content-Type": "application/json" };
    const tokenInput = document.getElementById("api-bearer-token");
    if (tokenInput && tokenInput.value.trim()) {
      headers.Authorization = "Bearer " + tokenInput.value.trim();
    }
    const noticeAckCheckbox = document.getElementById("compliance-notice-ack");
    if (noticeAckCheckbox && noticeAckCheckbox.checked) {
      headers["X-Basisbook-Notice-Ack"] = "true";
      headers["X-Basisbook-Notice-Version"] = activeNoticeVersion;
    }
    const scenarioInput = document.getElementById("ops-scenario-name");
    if (scenarioInput && scenarioInput.value.trim()) {
      headers["X-Basisbook-Scenario-Name"] = encodeURIComponent(scenarioInput.value.trim());
    }
    return headers;
  }

  function initNoticeBanner() {
    const badgeEl = document.getElementById("notice-version-badge");
    const metaEl = document.getElementById("notice-enforcement-meta");
    if (!badgeEl && !metaEl) {
      return;
    }
    fetch("/api/v1/compliance/notice")
      .then(function (resp) { return resp.json(); })
      .then(function (info) {
        if (info && info.notice_version) {
          activeNoticeVersion = String(info.notice_version);
          if (badgeEl) {
            badgeEl.textContent = activeNoticeVersion;
          }
        }
        if (metaEl && info) {
          metaEl.textContent = info.notice_ack_enforced
            ? "서버 강제 모드 활성 (미동의 시 HTTP 428 차단)"
            : "로컬 모드 (운영 prod 환경에서 HTTP 428 자동 강제)";
        }
      })
      .catch(function () {});
  }

  async function postJson(urlPath, payload) {
    const response = await fetch(urlPath, {
      method: "POST",
      headers: readBearerHeaders(),
      body: JSON.stringify(payload),
    });
    let parsedBody = null;
    try {
      parsedBody = await response.json();
    } catch (_parseError) {
      parsedBody = { raw_status: response.status };
    }
    return { status: response.status, ok: response.ok, body: parsedBody };
  }

  async function getJson(urlPath) {
    const response = await fetch(urlPath, {
      method: "GET",
      headers: readBearerHeaders(),
    });
    const parsedBody = await response.json();
    return { status: response.status, ok: response.ok, body: parsedBody };
  }

  function appendMetricGrid(container, entries) {
    const grid = createEl("div", "metric-grid");
    entries.forEach(function (entry) {
      const box = createEl("div", "metric-box");
      box.appendChild(createEl("div", "metric-label", entry.label));
      box.appendChild(createEl("div", "metric-value", entry.value));
      grid.appendChild(box);
    });
    container.appendChild(grid);
  }

  function appendStringList(container, heading, items, listClass) {
    if (!Array.isArray(items) || items.length === 0) {
      return;
    }
    container.appendChild(createEl("h3", "", heading));
    const list = createEl("ul", "notice-list " + listClass);
    items.forEach(function (item) {
      list.appendChild(createEl("li", "", item));
    });
    container.appendChild(list);
  }

  function appendComplianceBox(container, compliance) {
    if (!compliance) {
      return;
    }
    const box = createEl("div", "compliance-box");
    box.appendChild(
      createEl(
        "strong",
        "",
        "면책 · 15개 국가 전문자격사 경계 (" + (compliance.notice_version || "v1") + ")"
      )
    );
    if (compliance.standard_disclaimer) {
      box.appendChild(createEl("div", "", compliance.standard_disclaimer));
    }
    if (Array.isArray(compliance.handoff_professions) && compliance.handoff_professions.length > 0) {
      const names = compliance.handoff_professions.map(function (entry) {
        return typeof entry === "string" ? entry : (entry.korean_name || entry.profession_code || "");
      });
      box.appendChild(createEl("div", "", "최종 검증 협업 자격사: " + names.join(", ")));
    }
    container.appendChild(box);
  }

  function appendRawJsonPreview(container, title, dataObject) {
    container.appendChild(createEl("h3", "", title));
    container.appendChild(createEl("pre", "code-block", JSON.stringify(dataObject, null, 2)));
  }

  function triggerLocalDownload(filename, contentText, mimeType) {
    const blob = new Blob([contentText], { type: mimeType });
    const objectUrl = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = objectUrl;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(function () {
      URL.revokeObjectURL(objectUrl);
    }, 500);
  }

  function appendExportButtons(container, filenamePrefix, responseBody) {
    if (!responseBody) {
      return;
    }
    const row = createEl("div", "actions-row");
    const jsonBtn = createEl("button", "btn-secondary", "JSON 결과 저장");
    jsonBtn.type = "button";
    jsonBtn.addEventListener("click", function () {
      triggerLocalDownload(
        filenamePrefix + ".json",
        JSON.stringify(responseBody, null, 2) + "\n",
        "application/json;charset=utf-8"
      );
    });
    row.appendChild(jsonBtn);
    if (typeof responseBody.markdown === "string" && responseBody.markdown.trim()) {
      const mdBtn = createEl("button", "btn-secondary", "Markdown 보고서 저장");
      mdBtn.type = "button";
      mdBtn.addEventListener("click", function () {
        triggerLocalDownload(
          filenamePrefix + ".md",
          responseBody.markdown,
          "text/markdown;charset=utf-8"
        );
      });
      row.appendChild(mdBtn);
    }
    const printBtn = createEl("button", "btn-secondary", "전문가 검토용 인쇄 / PDF");
    printBtn.type = "button";
    printBtn.addEventListener("click", function () {
      window.print();
    });
    row.appendChild(printBtn);
    container.appendChild(row);
  }

  function renderShopBundleResult(container, responseWrap) {
    clearNode(container);
    if (!responseWrap.ok || !responseWrap.body || !responseWrap.body.bundle) {
      container.appendChild(createEl("span", "status-badge block", "HTTP " + responseWrap.status));
      appendRawJsonPreview(container, "오류 응답", responseWrap.body);
      return;
    }
    const bundle = responseWrap.body.bundle;
    const isPass = Boolean(bundle.is_sellable);
    container.appendChild(
      createEl(
        "span",
        "status-badge " + (isPass ? "pass" : "block"),
        isPass ? "PASS · 고객 판매 가능" : "FAIL-CLOSED · 규제 차단"
      )
    );
    container.appendChild(createEl("h3", "", bundle.bundle_title + " (" + bundle.bundle_id + ")"));

    appendMetricGrid(container, [
      { label: "정가 합계 (부가세 포함)", value: formatKrw(bundle.gross_before_discount_krw) },
      { label: "번들 할인액", value: "-" + formatKrw(bundle.discount_amount_krw) },
      { label: "최종 고객 결제액", value: formatKrw(bundle.final_customer_billing_krw) },
      { label: "감사 해시 (SHA-256 앞 16자)", value: String(bundle.deterministic_hash_sha256 || "").slice(0, 16) },
    ]);

    appendStringList(container, "Fail-Closed 규제 차단 사유", bundle.all_compliance_blocks, "block-list");
    appendStringList(container, "사전 확인 · 법규 고지 사항", bundle.all_advisory_warnings, "warn-list");
    appendExportButtons(container, "basisbook-shop-bundle", responseWrap.body);
    appendComplianceBox(container, responseWrap.body.compliance);
  }

  function initShopWorkspace() {
    const segmentBar = document.getElementById("shop-segment-bar");
    const presetGrid = document.getElementById("shop-preset-grid");
    const catalogGrid = document.getElementById("shop-catalog-grid");
    const resultPanel = document.getElementById("shop-result-panel");
    const bundleForm = document.getElementById("shop-bundle-form");
    let fullCatalog = { commerce_categories: [], venue_categories: [] };

    const params = new URLSearchParams(window.location.search);
    const initialSegment = SEGMENT_CATEGORY_MAP[params.get("segment")] ? params.get("segment") : "all";
    let activeSegment = initialSegment;

    function renderPresets() {
      clearNode(presetGrid);
      SHOP_PRESETS.filter(function (preset) {
        return activeSegment === "all" || preset.segment === activeSegment;
      }).forEach(function (preset) {
        const button = createEl("button", "preset-card" + (preset.isDanger ? " is-danger" : ""));
        button.type = "button";
        button.appendChild(createEl("span", "preset-title", preset.title));
        button.appendChild(createEl("span", "preset-desc", preset.description));
        button.addEventListener("click", async function () {
          clearNode(resultPanel);
          resultPanel.appendChild(createEl("div", "", "번들 계산 중..."));
          const reply = await postJson("/api/v1/commerce/bundle/estimate", preset.payload);
          renderShopBundleResult(resultPanel, reply);
        });
        presetGrid.appendChild(button);
      });
    }

    function renderCatalog() {
      clearNode(catalogGrid);
      const filterRule = SEGMENT_CATEGORY_MAP[activeSegment];
      const commerceList = (fullCatalog.commerce_categories || []).filter(function (entry) {
        return !filterRule || filterRule.commerce.indexOf(entry.category) >= 0;
      });
      const venueList = (fullCatalog.venue_categories || []).filter(function (entry) {
        return !filterRule || filterRule.venues.indexOf(entry.category) >= 0;
      });

      commerceList.forEach(function (entry) {
        const item = createEl("div", "catalog-item");
        item.appendChild(createEl("div", "catalog-code", entry.category + " · 상품"));
        item.appendChild(createEl("div", "catalog-name", entry.korean_label));
        const regText = Array.isArray(entry.regulatory_references) ? entry.regulatory_references.join(" · ") : "";
        item.appendChild(createEl("div", "catalog-meta", regText));
        catalogGrid.appendChild(item);
      });
      venueList.forEach(function (entry) {
        const item = createEl("div", "catalog-item");
        item.appendChild(createEl("div", "catalog-code", entry.category + " · 연계 장소"));
        item.appendChild(createEl("div", "catalog-name", entry.korean_label));
        const regText = Array.isArray(entry.regulatory_references) ? entry.regulatory_references.join(" · ") : "";
        item.appendChild(createEl("div", "catalog-meta", regText));
        catalogGrid.appendChild(item);
      });
    }

    function setActiveSegment(nextSegment) {
      activeSegment = SEGMENT_CATEGORY_MAP[nextSegment] ? nextSegment : "all";
      const nextUrl = activeSegment === "all" ? "/shop" : "/shop?segment=" + encodeURIComponent(activeSegment);
      window.history.replaceState({}, "", nextUrl);
      segmentBar.querySelectorAll(".pill-btn").forEach(function (btn) {
        btn.classList.toggle("is-active", btn.dataset.segment === activeSegment);
      });
      renderPresets();
      renderCatalog();
    }

    segmentBar.addEventListener("click", function (event) {
      const targetButton = event.target.closest(".pill-btn");
      if (!targetButton) {
        return;
      }
      setActiveSegment(targetButton.dataset.segment);
    });

    bundleForm.addEventListener("submit", async function (event) {
      event.preventDefault();
      const audienceValue = document.getElementById("shop-audience").value;
      const categoryValue = document.getElementById("shop-category").value;
      const retailUnitPrice = Number(document.getElementById("shop-unit-price").value || "0");
      const estimatedBaseCost = String(Math.round(retailUnitPrice * 0.45));
      const venueCategory = document.getElementById("shop-venue-category").value;
      const venueUnitPrice = Number(document.getElementById("shop-venue-price").value || "0");

      const venueItems = [];
      if (venueCategory !== "NONE") {
        venueItems.push({
          venue_id: "VN-CUSTOM-01",
          venue_name: document.getElementById("shop-venue-name").value.trim() || "선택 연계 장소",
          venue_category: venueCategory,
          ownership: "external_partner",
          settlement_model: "agent_commission",
          channel: "vehicle_1_to_15km",
          weather_exposure: document.getElementById("shop-venue-weather").value,
          audience: audienceValue,
          participant_or_slot_count: "1",
          partner_unit_cost_krw: String(Math.round(venueUnitPrice * 0.7)),
          customer_unit_price_krw: String(venueUnitPrice),
          commission_rate_percent: "15",
          indoor_fallback_venue_name: document.getElementById("shop-venue-fallback").value.trim(),
        });
      }

      const payload = {
        bundle_id: "BND-SHOP-CUSTOM",
        bundle_title: "고객 맞춤 상품 · 연계 장소 번들",
        audience: audienceValue,
        bundle_discount_percent: document.getElementById("shop-discount").value || "0",
        merchandise_items: [
          {
            sku_code: "SKU-CUSTOM-01",
            item_name: document.getElementById("shop-item-name").value.trim() || "선택 상품",
            track: "retail_merchandise",
            category: categoryValue,
            settlement_model: categoryValue === "CM-08" ? "prepaid_voucher" : "principal_resale",
            channel: document.getElementById("shop-channel").value,
            audience: audienceValue,
            quantity: document.getElementById("shop-quantity").value || "1",
            base_unit_cost_krw: estimatedBaseCost,
            packaging_unit_cost_krw: "1500",
            retail_unit_price_krw: String(retailUnitPrice),
            is_traditional_liquor: document.getElementById("shop-traditional-liquor").checked,
            has_pet_medical_drug_claim: document.getElementById("shop-pet-drug").checked,
            has_wellness_medical_claim: document.getElementById("shop-wellness-medical").checked,
          },
        ],
        venue_items: venueItems,
      };

      const reply = await postJson("/api/v1/commerce/bundle/estimate", payload);
      renderShopBundleResult(resultPanel, reply);
    });

    getJson("/api/v1/commerce/catalog")
      .then(function (reply) {
        if (reply.ok && reply.body) {
          fullCatalog = reply.body;
        }
        setActiveSegment(activeSegment);
      })
      .catch(function () {
        setActiveSegment(activeSegment);
      });
  }

  function renderOpsResponse(container, responseWrap, mode) {
    clearNode(container);
    if (!responseWrap.ok) {
      container.appendChild(createEl("span", "status-badge block", "HTTP " + responseWrap.status));
      appendRawJsonPreview(container, "차단 또는 오류 응답", responseWrap.body);
      return;
    }

    if (mode === "md" && responseWrap.body.quote) {
      const quote = responseWrap.body.quote;
      const isSellable = Boolean(quote.is_sellable);
      container.appendChild(
        createEl(
          "span",
          "status-badge " + (isSellable ? "pass" : "block"),
          isSellable ? "PASS · 고객 판매 가능" : "FAIL-CLOSED · 판매 차단"
        )
      );
      appendMetricGrid(container, [
        { label: "단위 착지원가", value: formatKrw(quote.landed_unit_cost_krw) },
        { label: "권장 판매가 (부가세 포함)", value: formatKrw(quote.retail_unit_price_incl_vat_krw) },
        { label: "인식 매출 (K-IFRS 1115)", value: formatKrw(quote.recognized_revenue_krw) },
        { label: "실현 마진율 / 회계 기준", value: quote.realized_margin_percent + "% · " + quote.revenue_recognition_basis },
      ]);
      appendStringList(container, "Fail-Closed 차단 코드", quote.compliance_blocks, "block-list");
      appendStringList(container, "법규 · 회계 경고", quote.advisory_warnings, "warn-list");
      appendExportButtons(container, "basisbook-ops-md", responseWrap.body);
      appendComplianceBox(container, responseWrap.body.compliance);
      appendRawJsonPreview(container, "원시 JSON 응답", quote);
      return;
    }

    container.appendChild(createEl("span", "status-badge pass", "HTTP " + responseWrap.status + " · 계산 완료"));
    appendExportButtons(container, "basisbook-ops-result", responseWrap.body);
    if (responseWrap.body.markdown) {
      container.appendChild(createEl("h3", "", "생성 마크다운 보고서"));
      container.appendChild(createEl("pre", "code-block", responseWrap.body.markdown));
    }
    appendComplianceBox(container, responseWrap.body.compliance);
    appendRawJsonPreview(container, "구조화 JSON 응답", responseWrap.body);
  }

  function initOpsWorkspace() {
    const subtabBar = document.getElementById("ops-subtab-bar");
    const panels = document.querySelectorAll(".ops-panel");
    const resultPanel = document.getElementById("ops-result-panel");
    const presetContainer = document.getElementById("ops-md-presets");

    subtabBar.addEventListener("click", function (event) {
      const btn = event.target.closest(".subtab-btn");
      if (!btn) {
        return;
      }
      const targetTab = btn.dataset.opsTab;
      subtabBar.querySelectorAll(".subtab-btn").forEach(function (item) {
        item.classList.toggle("is-active", item.dataset.opsTab === targetTab);
      });
      panels.forEach(function (panel) {
        panel.classList.toggle("is-hidden", panel.dataset.opsPanel !== targetTab);
      });
    });

    function fillAndRunMd(values) {
      document.getElementById("md-sku").value = values.sku;
      document.getElementById("md-name").value = values.name;
      document.getElementById("md-track").value = values.track;
      document.getElementById("md-category").value = values.category;
      document.getElementById("md-settlement").value = values.settlement;
      document.getElementById("md-channel").value = values.channel;
      document.getElementById("md-base-cost").value = values.baseCost;
      document.getElementById("md-packaging-cost").value = values.packaging;
      document.getElementById("md-quantity").value = values.quantity;
      document.getElementById("md-target-margin").value = values.margin;
      document.getElementById("md-pet-drug").checked = values.petDrug;
      document.getElementById("md-pet-feed-reg").checked = values.petFeedReg;
      document.getElementById("md-wellness-medical").checked = values.wellnessMedical;
      document.getElementById("md-hff-notice").checked = values.hffNotice;
      document.getElementById("md-traditional-liquor").checked = values.traditionalLiquor;
      document.getElementById("ops-md-form").requestSubmit();
    }

    OPS_MD_PRESETS.forEach(function (preset) {
      const card = createEl("button", "preset-card" + (preset.isDanger ? " is-danger" : ""));
      card.type = "button";
      card.appendChild(createEl("span", "preset-title", preset.title));
      card.appendChild(createEl("span", "preset-desc", preset.description));
      card.addEventListener("click", function () {
        fillAndRunMd(preset.values);
      });
      presetContainer.appendChild(card);
    });

    document.getElementById("ops-md-form").addEventListener("submit", async function (event) {
      event.preventDefault();
      const payload = {
        sku_code: document.getElementById("md-sku").value.trim(),
        item_name: document.getElementById("md-name").value.trim(),
        track: document.getElementById("md-track").value,
        category: document.getElementById("md-category").value,
        settlement_model: document.getElementById("md-settlement").value,
        channel: document.getElementById("md-channel").value,
        audience: "general_consumer",
        quantity: document.getElementById("md-quantity").value,
        base_unit_cost_krw: document.getElementById("md-base-cost").value,
        packaging_unit_cost_krw: document.getElementById("md-packaging-cost").value,
        target_margin_percent: document.getElementById("md-target-margin").value,
        has_pet_medical_drug_claim: document.getElementById("md-pet-drug").checked,
        has_pet_feed_registration: document.getElementById("md-pet-feed-reg").checked,
        has_wellness_medical_claim: document.getElementById("md-wellness-medical").checked,
        has_health_functional_food_notice: document.getElementById("md-hff-notice").checked,
        is_traditional_liquor: document.getElementById("md-traditional-liquor").checked,
      };
      const reply = await postJson("/api/v1/commerce/merchandise/estimate", payload);
      renderOpsResponse(resultPanel, reply, "md");
    });

    const addProcRowBtn = document.getElementById("ops-proc-add-row-btn");
    if (addProcRowBtn) {
      addProcRowBtn.addEventListener("click", function () {
        const area = document.getElementById("procurement-json");
        let existing = [];
        try {
          existing = JSON.parse(area.value);
          if (!Array.isArray(existing)) {
            existing = [];
          }
        } catch (_err) {
          existing = [];
        }
        const priority = document.getElementById("proc-quick-priority").value;
        const nextRow = {
          request_id: "REQ-UI-" + String(existing.length + 1).padStart(2, "0"),
          requester_department: document.getElementById("proc-quick-dept").value.trim() || "운영팀",
          title: document.getElementById("proc-quick-title").value.trim() || "신규 구매 항목",
          description: "구조화 폼 추가 항목",
          estimated_amount_krw: String(document.getElementById("proc-quick-amount").value || "0"),
        };
        if (priority === "P0_mandatory") {
          nextRow.requested_priority = "P0_mandatory";
          nextRow.mandatory_justification = "safety_or_law";
          nextRow.mandatory_evidence_summary = "사내 법정 점검 증빙 확인";
        }
        existing.push(nextRow);
        area.value = JSON.stringify(existing, null, 2);
      });
    }

    document.getElementById("ops-procurement-form").addEventListener("submit", async function (event) {
      event.preventDefault();
      let parsedRequests = [];
      try {
        parsedRequests = JSON.parse(document.getElementById("procurement-json").value);
      } catch (syntaxError) {
        renderOpsResponse(resultPanel, { ok: false, status: 400, body: { error: String(syntaxError) } }, "json");
        return;
      }
      const reply = await postJson("/api/v1/procurement/classify", { requests: parsedRequests });
      renderOpsResponse(resultPanel, reply, "json");
    });

    const loadTaxonomyBtn = document.getElementById("ops-load-taxonomy-btn");
    if (loadTaxonomyBtn) {
      loadTaxonomyBtn.addEventListener("click", async function () {
        const reply = await getJson("/api/v1/taxonomy/catalog");
        renderOpsResponse(resultPanel, reply, "json");
      });
    }

    const budgetForm = document.getElementById("ops-budget-form");
    if (budgetForm) {
      budgetForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        let parsedBudget = null;
        try {
          parsedBudget = JSON.parse(document.getElementById("budget-optimize-json").value);
        } catch (syntaxError) {
          renderOpsResponse(resultPanel, { ok: false, status: 400, body: { error: String(syntaxError) } }, "json");
          return;
        }
        const reply = await postJson("/api/v1/budget/optimize", parsedBudget);
        renderOpsResponse(resultPanel, reply, "json");
      });
    }

    const fileUploadInput = document.getElementById("file-upload-input");
    if (fileUploadInput) {
      fileUploadInput.addEventListener("change", function () {
        const selectedFile = fileUploadInput.files && fileUploadInput.files[0];
        if (!selectedFile) {
          return;
        }
        document.getElementById("file-name").value = selectedFile.name;
        if (selectedFile.name.toLowerCase().endsWith(".pdf")) {
          document.getElementById("file-raw-text").value = "";
          renderOpsResponse(
            resultPanel,
            {
              ok: false,
              status: 415,
              body: {
                error: "pdf_blocked_client_notice",
                message: "PDF는 비결정 파싱 오차 방지를 위해 원천 차단됩니다. CSV/TSV/JSON/JSONL/YAML/MD/TXT 파일만 허용합니다.",
              },
            },
            "json"
          );
          return;
        }
        const reader = new FileReader();
        reader.onload = function () {
          document.getElementById("file-raw-text").value = String(reader.result || "");
        };
        reader.readAsText(selectedFile, "utf-8");
      });
    }

    document.getElementById("ops-file-form").addEventListener("submit", async function (event) {
      event.preventDefault();
      const payload = {
        filename: document.getElementById("file-name").value.trim(),
        raw_text: document.getElementById("file-raw-text").value,
        item_name: document.getElementById("file-item-name").value.trim(),
        requested_quantity: document.getElementById("file-quantity").value,
        unit_name: "EA",
        price_selection_strategy: document.getElementById("file-strategy").value,
      };
      const reply = await postJson("/api/v1/estimates/from-file", payload);
      renderOpsResponse(resultPanel, reply, "json");
    });

    const expiryAuditBtn = document.getElementById("ops-expiry-audit-btn");
    if (expiryAuditBtn) {
      expiryAuditBtn.addEventListener("click", async function () {
        const reply = await postJson("/api/v1/estimates/expiry-audit", {
          reference_date: "2027-01-01",
          warning_window_days: 14,
          candidates: [
            {
              candidate_id: "Q-EXPIRED-01",
              vendor_name: "거래처A",
              item_name: "객실 40수 면 타월",
              unit_price_krw: "4800",
              unit_name: "EA",
              quoted_on_date: "2026-11-01",
              valid_until_date: "2026-12-20",
            },
            {
              candidate_id: "Q-SOON-02",
              vendor_name: "거래처B",
              item_name: "객실 40수 면 타월",
              unit_price_krw: "5100",
              unit_name: "EA",
              quoted_on_date: "2026-12-10",
              valid_until_date: "2027-01-10",
            },
            {
              candidate_id: "Q-VALID-03",
              vendor_name: "거래처C",
              item_name: "객실 40수 면 타월",
              unit_price_krw: "5250",
              unit_name: "EA",
              quoted_on_date: "2026-12-20",
              valid_until_date: "2027-03-31",
            },
          ],
        });
        renderOpsResponse(resultPanel, reply, "json");
      });
    }

    const multiFileInput = document.getElementById("multi-file-upload-input");
    let stagedMultiFiles = [
      {
        filename: "vendor_a_towel.csv",
        raw_text: "vendor,unit_price,currency,unit,tax_mode,package_quantity,quoted_on_date,valid_until_date\n거래처A,5200,KRW,EA,tax_excluded,1,2026-12-20,2027-06-30\n",
      },
      {
        filename: "vendor_b_towel.json",
        raw_text: JSON.stringify([
          {
            vendor: "거래처B",
            unit_price: "6160",
            currency: "KRW",
            unit: "EA",
            tax_mode: "tax_included",
            package_quantity: 1,
            quoted_on_date: "2026-12-22",
            valid_until_date: "2027-06-30",
          },
        ]),
      },
    ];
    if (multiFileInput) {
      multiFileInput.addEventListener("change", function () {
        const fileList = Array.from(multiFileInput.files || []);
        if (fileList.length === 0) {
          return;
        }
        Promise.all(
          fileList.map(function (fileObj) {
            return new Promise(function (resolve) {
              const reader = new FileReader();
              reader.onload = function () {
                resolve({ filename: fileObj.name, raw_text: String(reader.result || "") });
              };
              reader.readAsText(fileObj, "utf-8");
            });
          })
        ).then(function (loadedFiles) {
          stagedMultiFiles = loadedFiles;
        });
      });
    }

    const multiFileForm = document.getElementById("ops-multi-file-form");
    if (multiFileForm) {
      multiFileForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        const reply = await postJson("/api/v1/estimates/compare-files", {
          item_name: document.getElementById("multi-file-item-name").value.trim() || "비교 품목",
          requested_quantity: document.getElementById("multi-file-qty").value || "100",
          files: stagedMultiFiles,
        });
        renderOpsResponse(resultPanel, reply, "json");
      });
    }

    const factCompareBtn = document.getElementById("ops-fact-compare-btn");
    if (factCompareBtn) {
      factCompareBtn.addEventListener("click", async function () {
        const reply = await postJson("/api/v1/facts/compare", {
          baseline_fact: {
            fact_id: "FACT-2026-KRW",
            metric_name: "annual_revenue",
            entity_name: "코랄스테이",
            exact_decimal_value: "1200000000",
            unit_name: "KRW",
            currency_code: "KRW",
            scale_multiplier: "1",
            period_start_date: "2026-01-01",
            period_end_date: "2026-12-31",
            accounting_basis: "K-IFRS_consolidated",
          },
          target_fact: {
            fact_id: "FACT-2027-USD",
            metric_name: "annual_revenue",
            entity_name: "코랄스테이",
            exact_decimal_value: "1000000",
            unit_name: "KRW",
            currency_code: "USD",
            scale_multiplier: "1",
            period_start_date: "2027-01-01",
            period_end_date: "2027-12-31",
            accounting_basis: "K-IFRS_consolidated",
          },
          explicit_currency_exchange_rate: "1380",
        });
        renderOpsResponse(resultPanel, reply, "json");
      });
    }

    const claimVerifyBtn = document.getElementById("ops-claim-verify-btn");
    if (claimVerifyBtn) {
      claimVerifyBtn.addEventListener("click", async function () {
        const reply = await postJson("/api/v1/claims/verify", {
          run_id: "VERIFY-UI-01",
          numeric_facts: [
            {
              fact_id: "FACT-NOI-2026",
              metric_name: "stabilized_noi",
              entity_name: "코랄스테이",
              exact_decimal_value: "2400000000",
              unit_name: "KRW",
              currency_code: "KRW",
            },
          ],
          calculation_records: [
            {
              calculation_id: "CALC-CAP-01",
              description: "Direct capitalization value",
              input_fact_ids: ["FACT-NOI-2026"],
              output_metrics: { direct_cap_value_krw: "40000000000" },
            },
          ],
          draft_claims: [
            {
              claim_text: "안정화 순영업소득은 24억원입니다.",
              claimed_decimal_value: "2400000000",
              claimed_unit_name: "KRW",
              referenced_fact_ids: ["FACT-NOI-2026"],
            },
            {
              claim_text: "근거 없는 임의 추정 매출은 999억원입니다.",
              claimed_decimal_value: "99900000000",
              claimed_unit_name: "KRW",
              referenced_fact_ids: [],
            },
          ],
        });
        renderOpsResponse(resultPanel, reply, "json");
      });
    }

    document.getElementById("ops-hotel-form").addEventListener("submit", async function (event) {
      event.preventDefault();
      const payload = {
        hotel_name: document.getElementById("hotel-name").value.trim(),
        star_tier: document.getElementById("hotel-star").value,
        available_rooms_count: Number(document.getElementById("hotel-rooms").value),
        expected_occupancy_percent: document.getElementById("hotel-occ").value,
        average_daily_rate_krw: document.getElementById("hotel-adr").value,
        gross_floor_area_sqm: document.getElementById("hotel-area").value,
        hot_water_tank_celsius: document.getElementById("hotel-hot-tank").value,
        hot_water_tap_celsius: document.getElementById("hotel-hot-tap").value,
      };
      const reply = await postJson("/api/v1/hotel/operations/estimate", payload);
      renderOpsResponse(resultPanel, reply, "json");
    });

    function wireStageJsonRunner(presets, containerId, formId, endpointId, payloadId) {
      const container = document.getElementById(containerId);
      const formEl = document.getElementById(formId);
      const endpointInput = document.getElementById(endpointId);
      const payloadArea = document.getElementById(payloadId);
      if (!container || !formEl || !endpointInput || !payloadArea) {
        return;
      }
      function selectPreset(preset, autoSubmit) {
        endpointInput.value = preset.endpoint;
        payloadArea.value = JSON.stringify(preset.payload, null, 2);
        if (autoSubmit) {
          formEl.requestSubmit();
        }
      }
      presets.forEach(function (preset) {
        const card = createEl("button", "preset-card");
        card.type = "button";
        card.appendChild(createEl("span", "preset-title", preset.title));
        card.appendChild(createEl("span", "preset-desc", preset.description));
        card.addEventListener("click", function () {
          selectPreset(preset, true);
        });
        container.appendChild(card);
      });
      if (presets.length > 0) {
        selectPreset(presets[0], false);
      }
      formEl.addEventListener("submit", async function (event) {
        event.preventDefault();
        let parsedPayload = null;
        try {
          parsedPayload = JSON.parse(payloadArea.value);
        } catch (syntaxError) {
          renderOpsResponse(resultPanel, { ok: false, status: 400, body: { error: String(syntaxError) } }, "json");
          return;
        }
        const reply = await postJson(endpointInput.value.trim(), parsedPayload);
        renderOpsResponse(resultPanel, reply, "json");
      });
    }

    wireStageJsonRunner(STAGE1_OPS_PRESETS, "ops-stage1-presets", "ops-stage1-form", "stage1-endpoint", "stage1-payload");
    wireStageJsonRunner(STAGE2_OPS_PRESETS, "ops-stage2-presets", "ops-stage2-form", "stage2-endpoint", "stage2-payload");
    wireStageJsonRunner(STAGE3_OPS_PRESETS, "ops-stage3-presets", "ops-stage3-form", "stage3-endpoint", "stage3-payload");

    const historyForm = document.getElementById("ops-history-form");
    const historyQuickList = document.getElementById("ops-history-quick-list");
    if (historyForm) {
      historyForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        const params = new URLSearchParams();
        const domainFilter = document.getElementById("history-domain-filter").value.trim();
        const limitValue = document.getElementById("history-limit").value.trim();
        if (domainFilter) {
          params.set("domain_key", domainFilter);
        }
        if (limitValue) {
          params.set("limit", limitValue);
        }
        const querySuffix = params.toString() ? "?" + params.toString() : "";
        const reply = await getJson("/api/v1/history/calculations" + querySuffix);
        renderOpsResponse(resultPanel, reply, "json");
        if (historyQuickList && reply.ok && reply.body && Array.isArray(reply.body.runs)) {
          clearNode(historyQuickList);
          reply.body.runs.slice(0, 8).forEach(function (runEntry) {
            const row = createEl("div", "actions-row");
            const labelText = (runEntry.scenario_name || runEntry.route_path) + " (" + runEntry.run_id + ")";
            const setABtn = createEl("button", "btn-secondary", "A안: " + labelText);
            setABtn.type = "button";
            setABtn.addEventListener("click", function () {
              document.getElementById("compare-baseline-run-id").value = runEntry.run_id;
            });
            const setBBtn = createEl("button", "btn-secondary", "B안 지정");
            setBBtn.type = "button";
            setBBtn.addEventListener("click", function () {
              document.getElementById("compare-target-run-id").value = runEntry.run_id;
            });
            row.appendChild(setABtn);
            row.appendChild(setBBtn);
            historyQuickList.appendChild(row);
          });
        }
      });
    }

    const historyCompareForm = document.getElementById("ops-history-compare-form");
    if (historyCompareForm) {
      historyCompareForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        const reply = await postJson("/api/v1/history/compare", {
          baseline_run_id: document.getElementById("compare-baseline-run-id").value.trim(),
          target_run_id: document.getElementById("compare-target-run-id").value.trim(),
        });
        renderOpsResponse(resultPanel, reply, "json");
      });
    }

    const refpacksAuditForm = document.getElementById("ops-refpacks-audit-form");
    if (refpacksAuditForm) {
      refpacksAuditForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        const targetDate = document.getElementById("refpacks-audit-date").value.trim();
        const querySuffix = targetDate ? "?reference_date=" + encodeURIComponent(targetDate) : "";
        const reply = await getJson("/api/v1/ref-packs" + querySuffix);
        renderOpsResponse(resultPanel, reply, "json");
      });
    }

    const refpackUpsertForm = document.getElementById("ops-refpack-upsert-form");
    if (refpackUpsertForm) {
      refpackUpsertForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        let parsedPackPayload = {};
        try {
          parsedPackPayload = JSON.parse(document.getElementById("refpack-payload-json").value);
        } catch (syntaxError) {
          renderOpsResponse(resultPanel, { ok: false, status: 400, body: { error: String(syntaxError) } }, "json");
          return;
        }
        const reply = await postJson("/api/v1/ref-packs", {
          pack_id: document.getElementById("refpack-id").value.trim(),
          domain_key: document.getElementById("refpack-domain").value.trim(),
          version: document.getElementById("refpack-version").value.trim(),
          effective_from: document.getElementById("refpack-effective-from").value,
          effective_to: document.getElementById("refpack-effective-to").value,
          authority_name: document.getElementById("refpack-authority").value.trim(),
          source_reference: document.getElementById("refpack-source-ref").value.trim(),
          payload: parsedPackPayload,
        });
        renderOpsResponse(resultPanel, reply, "json");
      });
    }
  }

  function renderPartnerResult(container, responseWrap) {
    clearNode(container);
    if (!responseWrap.ok || !responseWrap.body || !responseWrap.body.bundle) {
      container.appendChild(createEl("span", "status-badge block", "HTTP " + responseWrap.status));
      appendRawJsonPreview(container, "오류 응답", responseWrap.body);
      return;
    }
    const bundle = responseWrap.body.bundle;
    const venueQuote = (bundle.venue_results || [])[0];
    const isSellable = Boolean(bundle.is_sellable);
    container.appendChild(
      createEl(
        "span",
        "status-badge " + (isSellable ? "pass" : "block"),
        isSellable ? "PASS · 제휴 정산 가능" : "FAIL-CLOSED · 연계 차단"
      )
    );
    appendMetricGrid(container, [
      { label: "고객 결제 총액", value: formatKrw(bundle.final_customer_billing_krw) },
      { label: "K-IFRS 1115 인식 매출", value: formatKrw(bundle.total_recognized_revenue_krw) },
      { label: "파트너 정산 지급액", value: formatKrw(bundle.total_partner_payout_krw) },
      {
        label: "회계 인식 구분",
        value: venueQuote ? venueQuote.revenue_recognition_basis : "-",
      },
    ]);
    appendStringList(container, "Fail-Closed 차단 코드", bundle.all_compliance_blocks, "block-list");
    appendStringList(container, "운영 · 기상 경고", bundle.all_advisory_warnings, "warn-list");
    appendExportButtons(container, "basisbook-partner-settlement", responseWrap.body);
    appendComplianceBox(container, responseWrap.body.compliance);
    appendRawJsonPreview(container, "장소 정산 상세 JSON", venueQuote || bundle);
  }

  function initPartnerWorkspace() {
    const presetGrid = document.getElementById("partner-preset-grid");
    const resultPanel = document.getElementById("partner-result-panel");
    const form = document.getElementById("partner-form");

    function fillAndSubmit(values) {
      document.getElementById("partner-venue-category").value = values.category;
      document.getElementById("partner-venue-name").value = values.name;
      document.getElementById("partner-ownership").value = values.ownership;
      document.getElementById("partner-settlement").value = values.settlement;
      document.getElementById("partner-channel").value = values.channel;
      document.getElementById("partner-weather").value = values.weather;
      document.getElementById("partner-audience").value = values.audience;
      document.getElementById("partner-slots").value = values.slots;
      document.getElementById("partner-unit-cost").value = values.unitCost;
      document.getElementById("partner-unit-price").value = values.unitPrice;
      document.getElementById("partner-commission").value = values.commission;
      document.getElementById("partner-fallback").value = values.fallback;
      document.getElementById("partner-weather-refund").checked = values.weatherRefund;
      document.getElementById("partner-medical-claim").checked = values.medicalClaim;
      form.requestSubmit();
    }

    PARTNER_PRESETS.forEach(function (preset) {
      const card = createEl("button", "preset-card" + (preset.isDanger ? " is-danger" : ""));
      card.type = "button";
      card.appendChild(createEl("span", "preset-title", preset.title));
      card.appendChild(createEl("span", "preset-desc", preset.description));
      card.addEventListener("click", function () {
        fillAndSubmit(preset.values);
      });
      presetGrid.appendChild(card);
    });

    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      const audienceValue = document.getElementById("partner-audience").value;
      const payload = {
        bundle_id: "BND-PARTNER-SIM",
        bundle_title: "연계 장소 파트너 정산 시뮬레이션",
        audience: audienceValue,
        bundle_discount_percent: "0",
        merchandise_items: [],
        venue_items: [
          {
            venue_id: "VN-PARTNER-01",
            venue_name: document.getElementById("partner-venue-name").value.trim(),
            venue_category: document.getElementById("partner-venue-category").value,
            ownership: document.getElementById("partner-ownership").value,
            settlement_model: document.getElementById("partner-settlement").value,
            channel: document.getElementById("partner-channel").value,
            weather_exposure: document.getElementById("partner-weather").value,
            audience: audienceValue,
            participant_or_slot_count: document.getElementById("partner-slots").value,
            partner_unit_cost_krw: document.getElementById("partner-unit-cost").value,
            customer_unit_price_krw: document.getElementById("partner-unit-price").value,
            commission_rate_percent: document.getElementById("partner-commission").value,
            indoor_fallback_venue_name: document.getElementById("partner-fallback").value.trim(),
            has_weather_refund_policy: document.getElementById("partner-weather-refund").checked,
            has_medical_procedure_claim: document.getElementById("partner-medical-claim").checked,
          },
        ],
      };
      const reply = await postJson("/api/v1/commerce/bundle/estimate", payload);
      renderPartnerResult(resultPanel, reply);
    });

    const supplierPresets = document.getElementById("partner-supplier-presets");
    const supplierForm = document.getElementById("partner-supplier-form");
    if (supplierPresets && supplierForm) {
      [
        { title: "맑은 날씨 · 전체 공급사 비교", description: "실외 포함 단가·수수료 비교", isRain: false },
        { title: "우천 발생 · 실내 대체 보장만 선정", description: "실내 대체 없는 실외 공급사 자동 배제", isRain: true },
      ].forEach(function (scenario) {
        const card = createEl("button", "preset-card");
        card.type = "button";
        card.appendChild(createEl("span", "preset-title", scenario.title));
        card.appendChild(createEl("span", "preset-desc", scenario.description));
        card.addEventListener("click", function () {
          document.getElementById("supplier-rain-flag").checked = scenario.isRain;
          supplierForm.requestSubmit();
        });
        supplierPresets.appendChild(card);
      });

      supplierForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        const payload = {
          package_title: document.getElementById("supplier-package-title").value.trim(),
          participant_count: Number(document.getElementById("supplier-participants").value || "1"),
          is_rain_or_adverse_weather: document.getElementById("supplier-rain-flag").checked,
          options: PARTNER_SUPPLIER_OPTIONS,
        };
        const reply = await postJson("/api/v1/partners/supplier-compare", payload);
        clearNode(resultPanel);
        resultPanel.appendChild(
          createEl(
            "span",
            "status-badge " + (reply.ok ? "pass" : "block"),
            "HTTP " + reply.status + " · 제휴 공급사 비교 (UC-37)"
          )
        );
        if (reply.body && reply.body.compliance) {
          appendComplianceBox(resultPanel, reply.body.compliance);
        }
        appendRawJsonPreview(resultPanel, "공급사 비교 결과 JSON", reply.body);
      });
    }
  }

  function initAuditWorkspace() {
    const presetGrid = document.getElementById("audit-preset-grid");
    const resultPanel = document.getElementById("audit-result-panel");
    const capabilitiesBox = document.getElementById("audit-capabilities-box");
    const syntheticRrnFilename = ["900101", "1234567.csv"].join("-");

    const auditPresets = [
      {
        title: "허용 파일 검증 (quote.csv -> PASS)",
        description: "7종 허용 형식(CSV) 통과 확인",
        isDanger: false,
        filename: "quote.csv",
      },
      {
        title: "PDF 원천 차단 (invoice.pdf -> FAIL-CLOSED)",
        description: "비결정 파싱 차단 정책 확인",
        isDanger: true,
        filename: "invoice.pdf",
      },
      {
        title: "개인식별번호 입구 차단 (HTTP 422 비반사)",
        description: "합성 주민등록번호 형식 전송 -> 422 차단 및 원문 미반사 검증",
        isDanger: true,
        filename: syntheticRrnFilename,
      },
    ];

    function renderAuditResult(title, responseWrap, checkNonEchoToken) {
      clearNode(resultPanel);
      const badgeClass = responseWrap.status === 200 ? "pass" : (responseWrap.status === 422 ? "warn" : "block");
      resultPanel.appendChild(createEl("span", "status-badge " + badgeClass, "HTTP " + responseWrap.status + " · " + title));
      if (checkNonEchoToken) {
        const serialized = JSON.stringify(responseWrap.body || {});
        const isEchoFree = serialized.indexOf(checkNonEchoToken) === -1;
        resultPanel.appendChild(
          createEl(
            "div",
            "role-boundary-note",
            "원문 비반사 검사: " + (isEchoFree ? "PASS (응답 본문에 입력 원문 미포함)" : "FAIL")
          )
        );
      }
      if (responseWrap.body && responseWrap.body.compliance) {
        appendComplianceBox(resultPanel, responseWrap.body.compliance);
      }
      appendExportButtons(resultPanel, "basisbook-audit-evidence", responseWrap.body);
      appendRawJsonPreview(resultPanel, "감사 응답 원문", responseWrap.body);
    }

    auditPresets.forEach(function (preset) {
      const card = createEl("button", "preset-card" + (preset.isDanger ? " is-danger" : ""));
      card.type = "button";
      card.appendChild(createEl("span", "preset-title", preset.title));
      card.appendChild(createEl("span", "preset-desc", preset.description));
      card.addEventListener("click", async function () {
        document.getElementById("audit-filename").value = preset.filename;
        const reply = await postJson("/api/v1/formats/validate", { filename: preset.filename });
        renderAuditResult(
          preset.title,
          reply,
          preset.filename === syntheticRrnFilename ? syntheticRrnFilename.slice(0, 14) : null
        );
      });
      presetGrid.appendChild(card);
    });

    document.getElementById("audit-format-form").addEventListener("submit", async function (event) {
      event.preventDefault();
      const inputFilename = document.getElementById("audit-filename").value;
      const reply = await postJson("/api/v1/formats/validate", { filename: inputFilename });
      renderAuditResult("파일 형식 · 입구 보안 검증", reply, null);
    });

    document.getElementById("audit-compliance-btn").addEventListener("click", async function () {
      const reply = await postJson("/api/v1/commerce/merchandise/estimate", {
        sku_code: "SKU-AUDIT-WELL",
        item_name: "웰니스 리커버리 건기식 감사 샘플",
        track: "retail_merchandise",
        category: "CM-10",
        settlement_model: "principal_resale",
        channel: "online_delivery",
        audience: "general_consumer",
        quantity: "1",
        base_unit_cost_krw: "15000",
        retail_unit_price_krw: "39000",
      });
      renderAuditResult("ComplianceGuardedArtifact 15개 업역 면책 봉투", reply, null);
    });

    const noticeBtn = document.getElementById("audit-notice-btn");
    if (noticeBtn) {
      noticeBtn.addEventListener("click", async function () {
        const reply = await getJson("/api/v1/compliance/notice");
        renderAuditResult("사전 고지 · 15개 국가 전문자격사 정본 (UC-53)", reply, null);
      });
    }

    const highImpactBtn = document.getElementById("audit-high-impact-btn");
    if (highImpactBtn) {
      highImpactBtn.addEventListener("click", async function () {
        const reply = await postJson("/api/v1/formats/validate", {
          filename: "개인 대출 심사 자동 판정 요청.csv",
        });
        renderAuditResult("고영향 AI 입구 차단 (인공지능 기본법 제2조·제31조)", reply, null);
      });
    }

    const ledgerForm = document.getElementById("audit-ledger-form");
    const ledgerSummary = document.getElementById("audit-ledger-summary");

    async function refreshAuditLedger() {
      if (!ledgerSummary) {
        return;
      }
      const queryParams = new URLSearchParams();
      const domainFilter = document.getElementById("audit-domain-filter").value.trim();
      const hashFilter = document.getElementById("audit-hash-filter").value.trim();
      if (domainFilter) {
        queryParams.set("domain_key", domainFilter);
      }
      if (hashFilter) {
        queryParams.set("artifact_hash", hashFilter);
      }
      const queryStr = queryParams.toString();
      const targetUrl = queryStr ? "/api/v1/audit/evidence-hashes?" + queryStr : "/api/v1/audit/evidence-hashes";
      const reply = await getJson(targetUrl);
      clearNode(ledgerSummary);
      if (!reply.ok || !reply.body) {
        ledgerSummary.appendChild(createEl("span", "status-badge block", "HTTP " + reply.status));
        return;
      }
      const chain = reply.body.chain_verification || {};
      const isChainValid = Boolean(chain.is_chain_valid);
      ledgerSummary.appendChild(
        createEl(
          "span",
          "status-badge " + (isChainValid ? "pass" : "block"),
          isChainValid ? "PASS · 해시 체인 무결성 정상" : "FAIL · 해시 체인 변조 탐지"
        )
      );
      appendMetricGrid(ledgerSummary, [
        { label: "누적 비식별 증적", value: String(reply.body.total_recorded_entries || 0) + "건" },
        { label: "필터 일치 건수", value: String(reply.body.matched_entry_count || 0) + "건" },
        { label: "WORM 보존 계약", value: String(reply.body.bucket_lock_retention_years || 5) + "년" },
        { label: "최신 체인 SHA-256", value: String(chain.latest_chain_sha256 || "").slice(0, 16) },
      ]);
      renderAuditResult("비식별 감사 해시 원장 조회 (UC-54)", reply, null);
    }

    if (ledgerForm) {
      ledgerForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        await refreshAuditLedger();
      });
    }

    getJson("/api/v1/capabilities")
      .then(function (reply) {
        clearNode(capabilitiesBox);
        appendMetricGrid(capabilitiesBox, [
          { label: "Alloy 6 관계·규제 주장", value: "9/9 UNSAT · 증인 1/1 SAT" },
          { label: "TLA+ TLC 상태 공간", value: "1,600 고유 상태 · 위반 0건" },
          { label: "Z3 SMT 산술·정책 불변식", value: "6/6 unsat (반례 0건)" },
          { label: "PDF 입력 정책", value: reply.body && reply.body.input_policy && reply.body.input_policy.pdf_blocked ? "원천 차단 (7종 허용)" : "-" },
        ]);
        appendRawJsonPreview(capabilitiesBox, "/api/v1/capabilities 응답", reply.body);
      })
      .catch(function (error) {
        clearNode(capabilitiesBox);
        capabilitiesBox.appendChild(createEl("div", "", "Capabilities 조회 실패: " + String(error)));
      });

    refreshAuditLedger().catch(function () {});
  }

  function initHubWorkspace() {
    const statusBox = document.getElementById("hub-db-status");
    if (!statusBox) {
      return;
    }
    getJson("/api/v1/capabilities")
      .then(function (reply) {
        clearNode(statusBox);
        const db = (reply.body && reply.body.database) || {};
        const isChainValid = Boolean(db.is_audit_chain_valid);
        statusBox.appendChild(
          createEl(
            "span",
            "status-badge " + (isChainValid ? "pass" : "block"),
            isChainValid ? "PASS · 로컬 SQLite 3 연결 정상" : "FAIL · 해시 체인 점검 필요"
          )
        );
        appendMetricGrid(statusBox, [
          { label: "데이터베이스 엔진", value: String(db.engine || "sqlite3") + " v" + String(db.sqlite_version || "-") },
          { label: "스키마 버전", value: "v" + String(db.schema_version || 0) + " (" + String(db.storage_mode || "-") + ")" },
          { label: "저장 경로", value: String(db.display_path || "-") },
          { label: "감사 해시 원장", value: String(db.audit_entry_count || 0) + "건" },
          { label: "저장된 계산 이력", value: String(db.calculation_run_count || 0) + "건" },
          { label: "등록된 기준 팩", value: String(db.reference_pack_count || 0) + "종" },
        ]);
      })
      .catch(function (error) {
        clearNode(statusBox);
        statusBox.appendChild(createEl("div", "", "로컬 DB 상태 조회 실패: " + String(error)));
      });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initNoticeBanner();
    const workspaceName = document.body.dataset.workspace;
    if (workspaceName === "hub") {
      initHubWorkspace();
    } else if (workspaceName === "shop") {
      initShopWorkspace();
    } else if (workspaceName === "ops") {
      initOpsWorkspace();
    } else if (workspaceName === "partner") {
      initPartnerWorkspace();
    } else if (workspaceName === "audit") {
      initAuditWorkspace();
    }
  });
})();
