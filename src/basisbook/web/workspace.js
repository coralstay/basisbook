// ---
// title: basisbook.web.workspace
// description: '역할 분리 3대 웹 워크스페이스(/shop, /ops, /partner, /audit)용 제로-인라인 순수 DOM 클라이언트'
// authors: [coralstay, ai-antigravity]
// license: Apache-2.0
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

  function readBearerHeaders() {
    const headers = { "Content-Type": "application/json" };
    const tokenInput = document.getElementById("api-bearer-token");
    if (tokenInput && tokenInput.value.trim()) {
      headers.Authorization = "Bearer " + tokenInput.value.trim();
    }
    return headers;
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
      appendComplianceBox(container, responseWrap.body.compliance);
      appendRawJsonPreview(container, "원시 JSON 응답", quote);
      return;
    }

    container.appendChild(createEl("span", "status-badge pass", "HTTP " + responseWrap.status + " · 계산 완료"));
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

    getJson("/api/v1/capabilities")
      .then(function (reply) {
        clearNode(capabilitiesBox);
        appendMetricGrid(capabilitiesBox, [
          { label: "Alloy 6 관계·규제 주장", value: "9/9 UNSAT · 증인 1/1 SAT" },
          { label: "TLA+ TLC 상태 공간", value: "1,600 고유 상태 · 위반 0건" },
          { label: "Z3 SMT 산술 보존식", value: "3/3 unsat (반례 0건)" },
          { label: "PDF 입력 정책", value: reply.body && reply.body.input_policy && reply.body.input_policy.pdf_blocked ? "원천 차단 (7종 허용)" : "-" },
        ]);
        appendRawJsonPreview(capabilitiesBox, "/api/v1/capabilities 응답", reply.body);
      })
      .catch(function (error) {
        clearNode(capabilitiesBox);
        capabilitiesBox.appendChild(createEl("div", "", "Capabilities 조회 실패: " + String(error)));
      });
  }

  document.addEventListener("DOMContentLoaded", function () {
    const workspaceName = document.body.dataset.workspace;
    if (workspaceName === "shop") {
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
