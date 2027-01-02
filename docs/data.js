"use strict";
window.BASISBOOK_SHOWCASE_DATA = {
  "schema_version": 2,
  "project_name": "basisbook",
  "package_version": "0.1.0",
  "license": "MIT",
  "repo_url": "https://github.com/coralstay/basisbook",
  "pages_url": "https://coralstay.github.io/basisbook/",
  "counts": {
    "domain_python_files": 71,
    "src_python_files": 86,
    "test_python_files": 15,
    "script_python_files": 55,
    "adr_files": 4,
    "onboarding_slices": 11,
    "actor_handbooks": 17,
    "openapi_paths": 55,
    "openapi_operations": 56,
    "fitness_functions": 15,
    "chaos_experiments": 12,
    "use_cases": 69,
    "references_official_docs": 15,
    "control_layers": 12,
    "port_contracts": 14,
    "experiments": 13,
    "anatomy_chapters": 6,
    "reference_pillars": 14,
    "tech_domains": 5,
    "tech_stack_total": 18
  },
  "verification_summary": {
    "overall_status": "PASS",
    "tests_passed": 119,
    "tests_total": 119,
    "test_suites": 3,
    "ruff_violations": 0,
    "gitleaks_findings": 0,
    "source_header_exit_code": 0,
    "tech_stack_exit_code": 0,
    "coverage_line_percent": 0.0,
    "coverage_branch_percent": 0.0,
    "coverage_combined_percent": 88.91,
    "alloy_checks_passed": 9,
    "tla_distinct_states": 31277,
    "z3_properties_checked": 6,
    "verification_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/docsync/VERIFICATION.md"
  },
  "onboarding": {
    "reader_personas": [
      {
        "id": "backend-domain",
        "title": "신규 백엔드 · 도메인 개발자",
        "badge": "5분 코드 진입",
        "goal": "순수 표준 라이브러리 코어, 7종 파서, 가견적·배낭·호텔·커머스 엔진, SQLite 3 영속 저장, FastAPI 5단계 미들웨어까지 핵심 경로를 파악한다.",
        "recommended_slices": [
          "B1",
          "B2",
          "B4",
          "R1",
          "R2",
          "P2"
        ]
      },
      {
        "id": "commerce-md-partner",
        "title": "상품 기획(MD) · 커머스 · 파트너 담당자",
        "badge": "10군 상품 · 8군 장소",
        "goal": "일반 소비재·반려동물(CM-09)·웰니스(CM-10)와 8대 연계 장소의 원가·마진·K-IFRS 1115 매출 인식·우천 대체 차단 경계를 확인한다.",
        "recommended_slices": [
          "B4",
          "B3",
          "R2",
          "P1"
        ]
      },
      {
        "id": "finance-audit-pro",
        "title": "재무 · 보안 · 15개 국가 전문자격사 리뷰어",
        "badge": "법규 · 감사 증적",
        "goal": "15개 업역 면책 봉투, 개인정보·고영향 AI HTTP 422 비반사 차단, 비식별 SHA-256 해시 원장 및 Alloy/TLA+/Z3 정형 증명을 점검한다.",
        "recommended_slices": [
          "P1",
          "B5",
          "R1",
          "R2",
          "O1"
        ]
      },
      {
        "id": "ops-sre-release",
        "title": "운영 · SRE · 릴리스 담당자",
        "badge": "CI/CD · $0/$10 가드",
        "goal": "무우회 CI, OpenAPI 3.1 호환·번들 예산·Headless Chrome E2E, 로컬 SQLite 백업·복원, 이중 태그 롤백 및 $10 비용 가드레일을 파악한다.",
        "recommended_slices": [
          "O1",
          "O2",
          "R1",
          "P2"
        ]
      },
      {
        "id": "ai-agent-router",
        "title": "AI 코딩 에이전트 컨텍스트 라우터",
        "badge": "최소 문맥 직행",
        "goal": "전체 문서를 읽지 않고 수정 대상 도메인·API·워크플로가 속한 1~2개 수직 슬라이스 정본과 검증 명령으로 직행한다.",
        "recommended_slices": [
          "R1",
          "B1",
          "B4",
          "B5",
          "O1",
          "O2"
        ]
      }
    ],
    "actors": [
      {
        "id": "ops-procurement",
        "code": "A01~A05",
        "name": "일상 운영 · 조달 · 매출 (A01~A05)",
        "token": "ROLE_OPS_PROCUREMENT",
        "auth_boundary": "로컬 127.0.0.1 / 선택 Bearer + HTTP 428 사전 고지",
        "summary": "구매·자재(A01), 총지배인·결재자(A02), 식음·연회·OTA(A03), 컨시어지·제휴(A04), 사무·IT·FinOps(A05).",
        "slices": [
          "B1",
          "B2",
          "B3",
          "B5",
          "R2"
        ]
      },
      {
        "id": "field-facility",
        "code": "A06~A08",
        "name": "현장 인력 · 시설 · 건축 (A06~A08)",
        "token": "ROLE_FIELD_FACILITY",
        "auth_boundary": "로컬 127.0.0.1 / 동적 2027 SQLite 기준 팩 주입",
        "summary": "인사·노무(A06), 시설관리·법정안전(A07), 신축·리모델링·인허가·조례(A08).",
        "slices": [
          "B2",
          "B3",
          "B5",
          "P2"
        ]
      },
      {
        "id": "finance-owner",
        "code": "A09~A10",
        "name": "자금 · 투자 · 세무 · 회계 (A09~A10)",
        "token": "ROLE_FINANCE_TREASURY",
        "auth_boundary": "Decimal 결정론 + K-IFRS 1115 + 15개 업역 면책",
        "summary": "자금·보험·리스·관광기금(A09), 소유주·가치평가·한국 5대 세목·인수실사(A10).",
        "slices": [
          "B4",
          "B5",
          "P1",
          "P2"
        ]
      },
      {
        "id": "audit-professionals",
        "code": "A11~A12",
        "name": "보안 · 감사 · 15개 국가 전문자격사 (A11~A12)",
        "token": "ROLE_AUDIT_COMPLIANCE",
        "auth_boundary": "HTTP 422 비반사 차단 + 비식별 SHA-256 체인 원장",
        "summary": "내부 보안·개인정보 감사자(A11), 15개 법정 업역 외부 전문가 최종 검토자(A12).",
        "slices": [
          "R1",
          "R2",
          "P1",
          "B5"
        ]
      },
      {
        "id": "commerce-consumers",
        "code": "A15~A17",
        "name": "일반 소비자 · MD · 연계 장소 파트너 (A15~A17)",
        "token": "ROLE_COMMERCE_PARTNER",
        "auth_boundary": "/shop·/ops·/partner 역할 분리 (원가 비노출)",
        "summary": "일반 소비자·반려인·웰니스 고객(A15), 전 품목 MD·소싱(A16), 연계 장소 파트너(A17).",
        "slices": [
          "B4",
          "R1",
          "R2",
          "P1"
        ]
      },
      {
        "id": "platform-ops-sre",
        "code": "A13~A14",
        "name": "기준 데이터 · 플랫폼 SRE 운영자 (A13~A14)",
        "token": "ROLE_PLATFORM_SRE",
        "auth_boundary": "서명 커밋(-S) · 무우회 규칙셋 · WIF 3계정 최소 권한",
        "summary": "외곽 사전 정제·기준 팩·저작권 4등급 운영(A13), CI/CD·롤백·비용·거버넌스 운영(A14).",
        "slices": [
          "O1",
          "O2",
          "P2"
        ]
      }
    ],
    "actor_handbooks": [
      {
        "id": "A01",
        "slug": "a01-procurement-and-rooms",
        "cluster_code": "A01~A05",
        "title": "A01. 호텔 구매 · 객실 · 자재 담당자",
        "label": "호텔 구매 · 객실 · 자재 담당자",
        "scope": "business",
        "jwt_role": "ops",
        "workspace_path": "/ops",
        "role_summary": "거래처 견적 정규화, 4종 단가 비교, 손실률·MOQ 가견적, 7종 파일 파싱, 실적 차이 분석",
        "auth_boundary": "로컬 127.0.0.1 / 선택 Bearer + HTTP 428 사전 고지",
        "use_case_count": 9,
        "use_case_ids": [
          "UC-01",
          "UC-02",
          "UC-03",
          "UC-04",
          "UC-06",
          "UC-15",
          "UC-29",
          "UC-30",
          "UC-31"
        ],
        "api_route_count": 9,
        "slices": [
          "B1",
          "B2",
          "B3",
          "B5",
          "R2"
        ],
        "path": "docs/specs/actors/a01-procurement-and-rooms.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a01-procurement-and-rooms.md",
        "markdown": "# A01. 호텔 구매 · 객실 · 자재 담당자\n\n<\!-- [왜] A01(호텔 구매 · 객실 · 자재 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 9건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A01의 역할 메타데이터, 유즈케이스(UC-01, UC-02, UC-03, UC-04, UC-06, UC-15, UC-29, UC-30, UC-31), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A01 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B1`](../slices/b1-parsers-estimation-and-variance.md) · [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A01` · 비즈니스 액터 · 클러스터 `A01~A05` (`ROLE_OPS_PROCUREMENT`) |\n| **핵심 책임** | 거래처 견적 정규화, 4종 단가 비교, 손실률·MOQ 가견적, 7종 파일 파싱, 실적 차이 분석 |\n| **진입 워크스페이스** | `/ops` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` · 기준 팩 `ETag`/`If-Match` |\n| **담당 규모** | 유즈케이스 `9`건 (`UC-01, UC-02, UC-03, UC-04, UC-06, UC-15, UC-29, UC-30, UC-31`) · 직접 연결 API `9`건 |\n\n## 2. A01 담당 유즈케이스 (9건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-01` | 서로 다른 조건의 거래처 견적서(박스 · 부가세 포함 · 외화)를 한 기준으로 통일하기 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |\n| `UC-02` | 4가지 가격 결정 기준(최저가 · 절사평균 · 최근 실거래가 · 표준단가표)으로 가견적 비교하기 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |\n| `UC-03` | 자재 손실률과 최소 발주 수량(MOQ)을 반영해 3구간(하한·기준·상한) 가견적 뽑기 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |\n| `UC-04` | 성수기 객실 점유율에 맞춘 하우스키핑 외주 인력과 운영 경비 산출하기 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |\n| `UC-06` | 타월 500장 요청을 '최소 필수 200장(P0)'과 '여유분 300장(P1)'으로 쪼개 배정하기 | [`src/basisbook/domain/budget_optimizer`](../../../src/basisbook/domain/budget_optimizer) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-15` | 변환 오차가 나는 PDF·XML·HTML을 차단하고 정형(CSV/TSV)·반정형 3종(JSON/JSONL/YAML)·비정형 2종(MD/TXT)만 파싱하기 | [`src/basisbook/domain/ingestion`](../../../src/basisbook/domain/ingestion) | [`tests/unit/test_input_format_and_parsers.py`](../../../tests/unit/test_input_format_and_parsers.py) |\n| `UC-29` | 가견적서 다중 포맷(Markdown · JSON) 내보내기 및 10회 결정론 해시 재현 검증 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |\n| `UC-30` | 거래처 단가 유효기간 만료 임박·경과 추적 및 재견적 경보 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-31` | 가견적 대 실제 발주·집행 실적 차이 분석 (Budget-vs-Actual Variance) | [`src/basisbook/domain/variance_analytics`](../../../src/basisbook/domain/variance_analytics) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |\n\n## 3. A01 호출 API 엔드포인트 (9건)\n\n- `GET /api/v1/ref-packs`\n- `POST /api/v1/budget/optimize`\n- `POST /api/v1/estimates/compare-files`\n- `POST /api/v1/estimates/expiry-audit`\n- `POST /api/v1/estimates/from-file`\n- `POST /api/v1/estimates/variance`\n- `POST /api/v1/facts/compare`\n- `POST /api/v1/formats/validate`\n- `POST /api/v1/ref-packs`\n\n## 4. A01 연결 수직 슬라이스 및 검증 명령\n\n- [`B1` · B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이](../slices/b1-parsers-estimation-and-variance.md)\n- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)\n- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_002_normalizes_vat_package_unit_and_foreign_currency -v\nPYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_004_computes_exact_decimal_rollup_loss_moq_and_three_band_totals -v\nPYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_008_renders_markdown_report_matching_exact_totals_and_sources -v\n```\n\n## 5. A01 Fail-Closed 금지 경계\n\n- PDF·XML·HTML 원본 파일을 코어 파서에 직접 반입 금지 (`HTTP 415` Fail-Closed 차단).\n- 공급처 견적 파일 내 담당자 실명·휴대전화·이메일·계좌번호 반입 금지 (`HTTP 422` 비반사 차단).\n- 유효기간 만료 견적 단가나 증빙 누락 항목을 사람 승인 없이 확정 단가로 채택 금지.\n\n- [전체 17대 액터 색인](README.md) · 다음 액터: [`A02` 총지배인 · 전사 예산 결재자](a02-general-manager-and-budget-approver.md)"
      },
      {
        "id": "A02",
        "slug": "a02-general-manager-and-budget-approver",
        "cluster_code": "A01~A05",
        "title": "A02. 총지배인 · 전사 예산 결재자",
        "label": "총지배인 · 전사 예산 결재자",
        "scope": "business",
        "jwt_role": "ops",
        "workspace_path": "/ops",
        "role_summary": "무증빙 P0 차단, P0 적자 비상 통제, 다중 선택 배낭 최적화, USALI 12판 월간 운영·3트랙 자본화",
        "auth_boundary": "로컬 127.0.0.1 / 선택 Bearer + HTTP 428 사전 고지",
        "use_case_count": 9,
        "use_case_ids": [
          "UC-05",
          "UC-07",
          "UC-08",
          "UC-13",
          "UC-14",
          "UC-16",
          "UC-32",
          "UC-33",
          "UC-34"
        ],
        "api_route_count": 6,
        "slices": [
          "B1",
          "B2",
          "B3",
          "B5",
          "R2"
        ],
        "path": "docs/specs/actors/a02-general-manager-and-budget-approver.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a02-general-manager-and-budget-approver.md",
        "markdown": "# A02. 총지배인 · 전사 예산 결재자\n\n<\!-- [왜] A02(총지배인 · 전사 예산 결재자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 9건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A02의 역할 메타데이터, 유즈케이스(UC-05, UC-07, UC-08, UC-13, UC-14, UC-16, UC-32, UC-33, UC-34), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A02 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B1`](../slices/b1-parsers-estimation-and-variance.md) · [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A02` · 비즈니스 액터 · 클러스터 `A01~A05` (`ROLE_OPS_PROCUREMENT`) |\n| **핵심 책임** | 무증빙 P0 차단, P0 적자 비상 통제, 다중 선택 배낭 최적화, USALI 12판 월간 운영·3트랙 자본화 |\n| **진입 워크스페이스** | `/ops` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Scenario-Name` · `X-Basisbook-Notice-Ack` |\n| **담당 규모** | 유즈케이스 `9`건 (`UC-05, UC-07, UC-08, UC-13, UC-14, UC-16, UC-32, UC-33, UC-34`) · 직접 연결 API `6`건 |\n\n## 2. A02 담당 유즈케이스 (9건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-05` | 증빙 없이 P0(필수)로 올라온 구매 요청을 자동으로 P1로 강등해 남발 막기 | [`src/basisbook/domain/budget_optimizer`](../../../src/basisbook/domain/budget_optimizer) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-07` | 긴급 보일러 수선 등 필수 P0 합계가 월 예산을 초과하는 적자 비상 상황 처리하기 | [`src/basisbook/domain/budget_optimizer`](../../../src/basisbook/domain/budget_optimizer) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-08` | 남은 예산 안에서 대체 옵션(표준 대 프리미엄)을 조합해 총 가치가 최대인 구매안 찾기 | [`src/basisbook/domain/budget_optimizer`](../../../src/basisbook/domain/budget_optimizer) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-13` | 성급(1~5성)·객실 수·점유율만 넣어 USALI 12판 월간 운영 가견적 뽑기 (2026 노무·4대보험·린넨 PAR) | [`src/basisbook/domain/hotel_operations`](../../../src/basisbook/domain/hotel_operations) | [`tests/unit/test_hotel_operations_engine.py`](../../../tests/unit/test_hotel_operations_engine.py) |\n| `UC-14` | 2026 관광호텔업 등급보류 필수 항목·레지오넬라 수온·공정위 내용연수 자동 감사 및 배낭 예산 연계 | [`src/basisbook/domain/hotel_operations`](../../../src/basisbook/domain/hotel_operations) | [`tests/unit/test_hotel_operations_engine.py`](../../../tests/unit/test_hotel_operations_engine.py) |\n| `UC-16` | 일상 운영(호텔·사무/IT·주변 액티비티·금융상품 OPEX)과 실내건축 10대 공종(CAPEX) 자동 분리 및 P0/P1 증빙 판정 | [`src/basisbook/domain/expenditure_taxonomy`](../../../src/basisbook/domain/expenditure_taxonomy) | [`tests/unit/test_expenditure_taxonomy.py`](../../../tests/unit/test_expenditure_taxonomy.py) |\n| `UC-32` | 근거 누락·유효기간 경과·임계 초과 가견적 사람 승인 대기 및 테넌트 제어 | [`src/basisbook/domain/estimation`](../../../src/basisbook/domain/estimation) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |\n| `UC-33` | OPEX · FF&E Reserve · CAPEX 3트랙 자본화 분리 및 구조화 P0 증빙 검증 | [`src/basisbook/domain/expenditure_taxonomy`](../../../src/basisbook/domain/expenditure_taxonomy) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-34` | USALI 12판 Schedule 10·11·1-1·15·16 완전 반영 및 안정화 연간 NOI 변환 | [`src/basisbook/domain/hotel_operations`](../../../src/basisbook/domain/hotel_operations) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |\n\n## 3. A02 호출 API 엔드포인트 (6건)\n\n- `GET /api/v1/taxonomy/catalog`\n- `POST /api/v1/budget/optimize`\n- `POST /api/v1/estimates/from-file`\n- `POST /api/v1/hotel/operations/estimate`\n- `POST /api/v1/hotel/operations/stabilized-noi`\n- `POST /api/v1/procurement/classify`\n\n## 4. A02 연결 수직 슬라이스 및 검증 명령\n\n- [`B1` · B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이](../slices/b1-parsers-estimation-and-variance.md)\n- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)\n- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_007_flags_human_approval_on_fallback_expired_or_threshold_exceeded -v\nPYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_101_demotes_p0_request_without_objective_evidence -v\nPYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_103_flags_mandatory_budget_deficit_and_blocks_discretionary -v\n```\n\n## 5. A02 Fail-Closed 금지 경계\n\n- 법정 증빙 없는 희망 구매 항목을 `P0` 필수 예산으로 위장 등록 금지 (자동 `P1` 강등).\n- 예산 상한 초과 또는 미근거 경고가 포함된 가견적을 사람 검토 기록 없이 실행 승인 금지.\n- 타 테넌트 계산 이력(`run_id`) 비교·열람 금지 (`JWT tid` 격리 `HTTP 404` 차단).\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A01` 호텔 구매 · 객실 · 자재 담당자](a01-procurement-and-rooms.md) · 다음 액터: [`A03` 식음료(F&B) · 연회 · 세일즈(OTA) 담당자](a03-fnb-banquet-and-ota-sales.md)"
      },
      {
        "id": "A03",
        "slug": "a03-fnb-banquet-and-ota-sales",
        "cluster_code": "A01~A05",
        "title": "A03. 식음료(F&B) · 연회 · 세일즈(OTA) 담당자",
        "label": "식음료(F&B) · 연회 · 세일즈(OTA) 담당자",
        "scope": "business",
        "jwt_role": "ops",
        "workspace_path": "/ops",
        "role_summary": "식자재·음료 원가율·연회 가견적, OTA 수수료·채널별 순기여 객실수익(Net RevPAR) 비교",
        "auth_boundary": "로컬 127.0.0.1 / 선택 Bearer + HTTP 428 사전 고지",
        "use_case_count": 2,
        "use_case_ids": [
          "UC-35",
          "UC-36"
        ],
        "api_route_count": 2,
        "slices": [
          "B1",
          "B2",
          "B3",
          "B5",
          "R2"
        ],
        "path": "docs/specs/actors/a03-fnb-banquet-and-ota-sales.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a03-fnb-banquet-and-ota-sales.md",
        "markdown": "# A03. 식음료(F&B) · 연회 · 세일즈(OTA) 담당자\n\n<\!-- [왜] A03(식음료(F&B) · 연회 · 세일즈(OTA) 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 2건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A03의 역할 메타데이터, 유즈케이스(UC-35, UC-36), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A03 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B1`](../slices/b1-parsers-estimation-and-variance.md) · [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A03` · 비즈니스 액터 · 클러스터 `A01~A05` (`ROLE_OPS_PROCUREMENT`) |\n| **핵심 책임** | 식자재·음료 원가율·연회 가견적, OTA 수수료·채널별 순기여 객실수익(Net RevPAR) 비교 |\n| **진입 워크스페이스** | `/ops` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |\n| **담당 규모** | 유즈케이스 `2`건 (`UC-35, UC-36`) · 직접 연결 API `2`건 |\n\n## 2. A03 담당 유즈케이스 (2건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-35` | 식자재·음료 원가율(F&B Cost %)·연회 행사 가견적 및 면세농산물 의제매입 연계 | [`src/basisbook/domain/fnb_banquet`](../../../src/basisbook/domain/fnb_banquet) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-36` | OTA 수수료·마케팅 채널 원가 및 순기여 객실수익(Net RevPAR) 비교 | [`src/basisbook/domain/channel_revenue`](../../../src/basisbook/domain/channel_revenue) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |\n\n## 3. A03 호출 API 엔드포인트 (2건)\n\n- `POST /api/v1/hotel/channels/net-revpar`\n- `POST /api/v1/hotel/fnb/estimate`\n\n## 4. A03 연결 수직 슬라이스 및 검증 명령\n\n- [`B1` · B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이](../slices/b1-parsers-estimation-and-variance.md)\n- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)\n- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v\n```\n\n## 5. A03 Fail-Closed 금지 경계\n\n- 식자재 손실률(로스율)과 OTA 수수료·할인 정산 비용을 누락한 총액 기준 마진 과대계상 금지.\n- 고객 예약자 개인정보(성명·연락처·카드번호)를 연회·채널 실적 입력 본문에 포함 금지 (`HTTP 422`).\n- 주류 판매 시 전통주 외 온라인 통신판매 배송 허용으로 오판정 금지.\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A02` 총지배인 · 전사 예산 결재자](a02-general-manager-and-budget-approver.md) · 다음 액터: [`A04` 컨시어지 · 제휴 상품 기획자](a04-concierge-and-partner-planner.md)"
      },
      {
        "id": "A04",
        "slug": "a04-concierge-and-partner-planner",
        "cluster_code": "A01~A05",
        "title": "A04. 컨시어지 · 제휴 상품 기획자",
        "label": "컨시어지 · 제휴 상품 기획자",
        "scope": "business",
        "jwt_role": "ops",
        "workspace_path": "/partner",
        "role_summary": "주변 식당·액티비티 제휴 패키지 원가·마진, 대체 공급자 비교, 비정형 웹 수집 경계 라우팅",
        "auth_boundary": "로컬 127.0.0.1 / 선택 Bearer + HTTP 428 사전 고지",
        "use_case_count": 3,
        "use_case_ids": [
          "UC-12",
          "UC-17",
          "UC-37"
        ],
        "api_route_count": 3,
        "slices": [
          "B1",
          "B2",
          "B3",
          "B5",
          "R2"
        ],
        "path": "docs/specs/actors/a04-concierge-and-partner-planner.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a04-concierge-and-partner-planner.md",
        "markdown": "# A04. 컨시어지 · 제휴 상품 기획자\n\n<\!-- [왜] A04(컨시어지 · 제휴 상품 기획자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A04의 역할 메타데이터, 유즈케이스(UC-12, UC-17, UC-37), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A04 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B1`](../slices/b1-parsers-estimation-and-variance.md) · [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A04` · 비즈니스 액터 · 클러스터 `A01~A05` (`ROLE_OPS_PROCUREMENT`) |\n| **핵심 책임** | 주변 식당·액티비티 제휴 패키지 원가·마진, 대체 공급자 비교, 비정형 웹 수집 경계 라우팅 |\n| **진입 워크스페이스** | `/partner` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |\n| **담당 규모** | 유즈케이스 `3`건 (`UC-12, UC-17, UC-37`) · 직접 연결 API `3`건 |\n\n## 2. A04 담당 유즈케이스 (3건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-12` | 고객군별(일반 소비자·투숙·기업·특수) 상품·연계 장소 8대 기능군 번들 원가·마진·K-IFRS 1115 가견적 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-17` | 비정형 웹 가격 출처(주변 상점·액티비티 URL)를 격리 크롤링 경계로 분리 라우팅하기 | [`src/basisbook/domain/expenditure_taxonomy`](../../../src/basisbook/domain/expenditure_taxonomy) | [`tests/unit/test_expenditure_taxonomy.py`](../../../tests/unit/test_expenditure_taxonomy.py) |\n| `UC-37` | 주변 상점·액티비티 거리·시즌·날씨 조건별 대체 공급자 비교 및 수수료 정산 | [`src/basisbook/domain/partner_packages`](../../../src/basisbook/domain/partner_packages) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |\n\n## 3. A04 호출 API 엔드포인트 (3건)\n\n- `POST /api/v1/commerce/bundle/estimate`\n- `POST /api/v1/partners/supplier-compare`\n- `POST /api/v1/procurement/classify`\n\n## 4. A04 연결 수직 슬라이스 및 검증 명령\n\n- [`B1` · B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이](../slices/b1-parsers-estimation-and-variance.md)\n- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)\n- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py -v\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v\n```\n\n## 5. A04 Fail-Closed 금지 경계\n\n- 외부 제휴사 수수료형(`agent_commission`) 판매 금액을 당사 총매출로 오인식 금지 (`K-IFRS 1115`).\n- 유료 고객 알선·소개 수수료를 15개 국가 전문자격사 영역으로 확장 금지 (`paid_referral_prohibited`).\n- 우천 취약 실외 제휴 상품을 실내 대체 장소나 환불 규칙 없이 확정 판매 금지.\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A03` 식음료(F&B) · 연회 · 세일즈(OTA) 담당자](a03-fnb-banquet-and-ota-sales.md) · 다음 액터: [`A05` 사무 · 경영지원 · IT · FinOps 담당자](a05-office-it-and-finops.md)"
      },
      {
        "id": "A05",
        "slug": "a05-office-it-and-finops",
        "cluster_code": "A01~A05",
        "title": "A05. 사무 · 경영지원 · IT · FinOps 담당자",
        "label": "사무 · 경영지원 · IT · FinOps 담당자",
        "scope": "business",
        "jwt_role": "ops",
        "workspace_path": "/ops",
        "role_summary": "클라우드·AI 토큰·SaaS 구독 FinOps, 전산장비·사무용품 OPEX 분류, ISMS-P·도메인·SSL P0 관리",
        "auth_boundary": "로컬 127.0.0.1 / 선택 Bearer + HTTP 428 사전 고지",
        "use_case_count": 3,
        "use_case_ids": [
          "UC-38",
          "UC-39",
          "UC-40"
        ],
        "api_route_count": 4,
        "slices": [
          "B1",
          "B2",
          "B3",
          "B5",
          "R2"
        ],
        "path": "docs/specs/actors/a05-office-it-and-finops.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a05-office-it-and-finops.md",
        "markdown": "# A05. 사무 · 경영지원 · IT · FinOps 담당자\n\n<\!-- [왜] A05(사무 · 경영지원 · IT · FinOps 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A05의 역할 메타데이터, 유즈케이스(UC-38, UC-39, UC-40), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A05 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B1`](../slices/b1-parsers-estimation-and-variance.md) · [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A05` · 비즈니스 액터 · 클러스터 `A01~A05` (`ROLE_OPS_PROCUREMENT`) |\n| **핵심 책임** | 클라우드·AI 토큰·SaaS 구독 FinOps, 전산장비·사무용품 OPEX 분류, ISMS-P·도메인·SSL P0 관리 |\n| **진입 워크스페이스** | `/ops` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |\n| **담당 규모** | 유즈케이스 `3`건 (`UC-38, UC-39, UC-40`) · 직접 연결 API `4`건 |\n\n## 2. A05 담당 유즈케이스 (3건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-38` | 클라우드·AI API 토큰·SaaS/ERP 구독 FinOps 가견적 및 중복·유휴 절감 비교 | [`src/basisbook/domain/it_finops`](../../../src/basisbook/domain/it_finops) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-39` | 전산장비·사무용품·복리후생·법무/세무 자문 OPEX 7종 자동 분류 및 결재선 편성 | [`src/basisbook/domain/expenditure_taxonomy`](../../../src/basisbook/domain/expenditure_taxonomy) | [`tests/unit/test_expenditure_taxonomy.py`](../../../tests/unit/test_expenditure_taxonomy.py) |\n| `UC-40` | ISMS-P·도메인·SSL 인증서·법정 필수교육 P0 유지 원가 관리 | [`src/basisbook/domain/it_finops`](../../../src/basisbook/domain/it_finops) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |\n\n## 3. A05 호출 API 엔드포인트 (4건)\n\n- `GET /api/v1/taxonomy/catalog`\n- `POST /api/v1/finops/security-baseline`\n- `POST /api/v1/finops/subscription-audit`\n- `POST /api/v1/procurement/classify`\n\n## 4. A05 연결 수직 슬라이스 및 검증 명령\n\n- [`B1` · B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이](../slices/b1-parsers-estimation-and-variance.md)\n- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)\n- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py -v\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v\n```\n\n## 5. A05 Fail-Closed 금지 경계\n\n- 구독 과금 비교·정보보호 점검 입력에 실제 API 키·시크릿·계정 비밀번호 포함 금지 (`gitleaks` 및 비반사 차단).\n- 정보보호 필수 법정 항목을 단순 선택 비용(`P1`)으로 하향 분류 금지.\n- 클라우드 유휴 비용 가드레일(월 15,000 KRW)을 초과하는 상시 리소스 구성을 승인 없이 적용 금지.\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A04` 컨시어지 · 제휴 상품 기획자](a04-concierge-and-partner-planner.md) · 다음 액터: [`A06` 인사 · 노무 · 현장 인력 관리자](a06-hr-and-labor-manager.md)"
      },
      {
        "id": "A06",
        "slug": "a06-hr-and-labor-manager",
        "cluster_code": "A06~A08",
        "title": "A06. 인사 · 노무 · 현장 인력 관리자",
        "label": "인사 · 노무 · 현장 인력 관리자",
        "scope": "business",
        "jwt_role": "ops",
        "workspace_path": "/ops",
        "role_summary": "2026~33 연금·통상임금 익명 집계, 8단계 규모 임계치·장애인부담금, 4조3교대·E-9·일용직·불법파견 점검",
        "auth_boundary": "로컬 127.0.0.1 / 동적 2027 SQLite 기준 팩 주입",
        "use_case_count": 4,
        "use_case_ids": [
          "UC-23",
          "UC-24",
          "UC-41",
          "UC-42"
        ],
        "api_route_count": 4,
        "slices": [
          "B2",
          "B3",
          "B5",
          "P2"
        ],
        "path": "docs/specs/actors/a06-hr-and-labor-manager.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a06-hr-and-labor-manager.md",
        "markdown": "# A06. 인사 · 노무 · 현장 인력 관리자\n\n<\!-- [왜] A06(인사 · 노무 · 현장 인력 관리자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 4건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A06의 역할 메타데이터, 유즈케이스(UC-23, UC-24, UC-41, UC-42), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A06 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A06` · 비즈니스 액터 · 클러스터 `A06~A08` (`ROLE_FIELD_FACILITY`) |\n| **핵심 책임** | 2026~33 연금·통상임금 익명 집계, 8단계 규모 임계치·장애인부담금, 4조3교대·E-9·일용직·불법파견 점검 |\n| **진입 워크스페이스** | `/ops` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` · 2027 사회보험 기준 팩 연동 |\n| **담당 규모** | 유즈케이스 `4`건 (`UC-23, UC-24, UC-41, UC-42`) · 직접 연결 API `4`건 |\n\n## 2. A06 담당 유즈케이스 (4건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-23` | 2026~2033 국민연금 단계 인상·통상임금·8단계 규모 임계치 반영 익명 집계 노무비 시뮬레이션 | [`src/basisbook/domain/labor_hr_kr`](../../../src/basisbook/domain/labor_hr_kr) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n| `UC-24` | 4조3교대(4.75명)·E-9 외국인근로자·건설일용(월 8일/원천징수 2.97%/퇴직공제)·불법파견 점검 | [`src/basisbook/domain/labor_hr_kr`](../../../src/basisbook/domain/labor_hr_kr) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n| `UC-41` | 8단계 상시근로자 임계치(5~300인)·장애인고용부담금 5구간·안전보건 선임 의무 판정 | [`src/basisbook/domain/labor_hr_kr`](../../../src/basisbook/domain/labor_hr_kr) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n| `UC-42` | 외주 하우스키핑·시설 도급의 파견법 위장도급·불법파견 사전 점검 | [`src/basisbook/domain/labor_hr_kr`](../../../src/basisbook/domain/labor_hr_kr) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n\n## 3. A06 호출 API 엔드포인트 (4건)\n\n- `POST /api/v1/labor/contractor-compliance`\n- `POST /api/v1/labor/headcount-thresholds`\n- `POST /api/v1/labor/payroll-projection`\n- `POST /api/v1/labor/shift-and-contractor-audit`\n\n## 4. A06 연결 수직 슬라이스 및 검증 명령\n\n- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)\n- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v\n```\n\n## 5. A06 Fail-Closed 금지 경계\n\n- 개별 근로자의 채용·승진·징계·해고·인사평가 판정에 API 사용 영구 금지 (AI 기본법 고영향 AI `HTTP 422`).\n- 근로자 실명·주민등록번호·급여 계좌번호 반입 금지 (직군·인원수 단위 익명 집계만 허용).\n- 산출 결과를 공인노무사 법정 의견서나 근로계약서 대체 문서로 발행 금지 (`ComplianceGuardedArtifact` 면책 필수).\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A05` 사무 · 경영지원 · IT · FinOps 담당자](a05-office-it-and-finops.md) · 다음 액터: [`A07` 시설관리(FM) · 안전 · 에너지 관리자](a07-facility-safety-and-energy.md)"
      },
      {
        "id": "A07",
        "slug": "a07-facility-safety-and-energy",
        "cluster_code": "A06~A08",
        "title": "A07. 시설관리(FM) · 안전 · 에너지 관리자",
        "label": "시설관리(FM) · 안전 · 에너지 관리자",
        "scope": "business",
        "jwt_role": "ops",
        "workspace_path": "/ops",
        "role_summary": "6대+ 법정 안전점검 P0 바닥원가, ISO 55001 15~30년 LCC, 에너지·CMMS 연동, 다년 CAPEX 투자 순위",
        "auth_boundary": "로컬 127.0.0.1 / 동적 2027 SQLite 기준 팩 주입",
        "use_case_count": 4,
        "use_case_ids": [
          "UC-18",
          "UC-19",
          "UC-43",
          "UC-44"
        ],
        "api_route_count": 4,
        "slices": [
          "B2",
          "B3",
          "B5",
          "P2"
        ],
        "path": "docs/specs/actors/a07-facility-safety-and-energy.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a07-facility-safety-and-energy.md",
        "markdown": "# A07. 시설관리(FM) · 안전 · 에너지 관리자\n\n<\!-- [왜] A07(시설관리(FM) · 안전 · 에너지 관리자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 4건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A07의 역할 메타데이터, 유즈케이스(UC-18, UC-19, UC-43, UC-44), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A07 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A07` · 비즈니스 액터 · 클러스터 `A06~A08` (`ROLE_FIELD_FACILITY`) |\n| **핵심 책임** | 6대+ 법정 안전점검 P0 바닥원가, ISO 55001 15~30년 LCC, 에너지·CMMS 연동, 다년 CAPEX 투자 순위 |\n| **진입 워크스페이스** | `/ops` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |\n| **담당 규모** | 유즈케이스 `4`건 (`UC-18, UC-19, UC-43, UC-44`) · 직접 연결 API `4`건 |\n\n## 2. A07 담당 유즈케이스 (4건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-18` | 연면적·층수·설비 기반 6대+ 법정 안전점검 의무 자동 판정 및 P0 바닥원가 산출 | [`src/basisbook/domain/facility_mgmt`](../../../src/basisbook/domain/facility_mgmt) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n| `UC-19` | ISO 41001/55001/15686-5 기반 설비 대장 및 15~30년 생애주기비용(LCC) 수리 대 교체 비교 | [`src/basisbook/domain/facility_mgmt`](../../../src/basisbook/domain/facility_mgmt) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n| `UC-43` | 에너지·수도·광열(EWW) 계절 변동 추정 및 CMMS/BEMS 7종 집계 파일 읽기 연동 | [`src/basisbook/domain/facility_mgmt`](../../../src/basisbook/domain/facility_mgmt) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n| `UC-44` | 다년 설비·리모델링 CAPEX 투자 순위(NPV · IRR · Yield on Cost) 산출 | [`src/basisbook/domain/facility_mgmt`](../../../src/basisbook/domain/facility_mgmt) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n\n## 3. A07 호출 API 엔드포인트 (4건)\n\n- `POST /api/v1/facility/capex-ranking`\n- `POST /api/v1/facility/energy-baseline`\n- `POST /api/v1/facility/lcc-compare`\n- `POST /api/v1/facility/statutory-audit`\n\n## 4. A07 연결 수직 슬라이스 및 검증 명령\n\n- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)\n- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v\n```\n\n## 5. A07 Fail-Closed 금지 경계\n\n- 6대+ 법정 안전점검(소방·승강기·전기·기계설비·레지오넬라 수질·실내공기질)의 `P0` 바닥원가 삭감 금지.\n- 생애주기비용(LCC) 시뮬레이션에서 초기 공사비만 반영해 유지·교체·에너지 비용 누락 금지.\n- 법정 안전진단 결과서·소방점검표 등 국가 자격사 고유 서류 명칭 사용 금지.\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A06` 인사 · 노무 · 현장 인력 관리자](a06-hr-and-labor-manager.md) · 다음 액터: [`A08` 신축 · 리모델링 · 실내건축 담당자](a08-construction-and-remodeling.md)"
      },
      {
        "id": "A08",
        "slug": "a08-construction-and-remodeling",
        "cluster_code": "A06~A08",
        "title": "A08. 신축 · 리모델링 · 실내건축 담당자",
        "label": "신축 · 리모델링 · 실내건축 담당자",
        "scope": "business",
        "jwt_role": "ops",
        "workspace_path": "/ops",
        "role_summary": "공표 노임 일위대가, 조달청 2025/2026 제비율·면허 예외, 신축10/리모5 인허가·3단 총사업비·지자체 조례",
        "auth_boundary": "로컬 127.0.0.1 / 동적 2027 SQLite 기준 팩 주입",
        "use_case_count": 6,
        "use_case_ids": [
          "UC-09",
          "UC-10",
          "UC-20",
          "UC-21",
          "UC-45",
          "UC-46"
        ],
        "api_route_count": 4,
        "slices": [
          "B2",
          "B3",
          "B5",
          "P2"
        ],
        "path": "docs/specs/actors/a08-construction-and-remodeling.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a08-construction-and-remodeling.md",
        "markdown": "# A08. 신축 · 리모델링 · 실내건축 담당자\n\n<\!-- [왜] A08(신축 · 리모델링 · 실내건축 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 6건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A08의 역할 메타데이터, 유즈케이스(UC-09, UC-10, UC-20, UC-21, UC-45, UC-46), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A08 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B2`](../slices/b2-taxonomy-and-knapsack-budget.md) · [`B3`](../slices/b3-hotel-operations-and-remodeling.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A08` · 비즈니스 액터 · 클러스터 `A06~A08` (`ROLE_FIELD_FACILITY`) |\n| **핵심 책임** | 공표 노임 일위대가, 조달청 2025/2026 제비율·면허 예외, 신축10/리모5 인허가·3단 총사업비·지자체 조례 |\n| **진입 워크스페이스** | `/ops` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` · 지자체 조례 기준 팩 연동 |\n| **담당 규모** | 유즈케이스 `6`건 (`UC-09, UC-10, UC-20, UC-21, UC-45, UC-46`) · 직접 연결 API `4`건 |\n\n## 2. A08 담당 유즈케이스 (6건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-09` | 객실·욕실 실내건축 공종의 m2당 일위대가 산출하기 (2026 공표 노임 + 영업중 할증) | [`src/basisbook/domain/remodeling`](../../../src/basisbook/domain/remodeling) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-10` | 조달청 2026 제비율 · 휴업 객실 매출 손실까지 합쳐 리모델링과 운영 구매를 함께 비교하기 | [`src/basisbook/domain/remodeling`](../../../src/basisbook/domain/remodeling) | [`tests/unit/test_hotel_budget_and_remodeling.py`](../../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-20` | 신축 10단계 · 리모델링 5분기 인허가 절차 및 3단 총사업비(공사·부담금·공기이자) 산출 | [`src/basisbook/domain/remodeling_permit`](../../../src/basisbook/domain/remodeling_permit) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n| `UC-21` | 지자체 연도 고시 조례 팩 적용 + 위반건축·생활숙박시설·관광진흥개발기금·상가 환산보증금 실사 | [`src/basisbook/domain/remodeling_permit`](../../../src/basisbook/domain/remodeling_permit) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n| `UC-45` | 경미한 공사 면허 예외(5,000만/1,500만·6대 안전공종)·2025 산안비·건설 산재 제비율 감사 | [`src/basisbook/domain/remodeling_permit`](../../../src/basisbook/domain/remodeling_permit) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n| `UC-46` | 리모델링 5분기(단순/대수선/증축/상위군 용도변경 내진·소방 소급/해체허가) 판정 | [`src/basisbook/domain/remodeling_permit`](../../../src/basisbook/domain/remodeling_permit) | [`tests/unit/test_stage2_field_domains.py`](../../../tests/unit/test_stage2_field_domains.py) |\n\n## 3. A08 호출 API 엔드포인트 (4건)\n\n- `POST /api/v1/permitting/regional-ordinance`\n- `POST /api/v1/permitting/remodeling-branch`\n- `POST /api/v1/permitting/total-project-cost`\n- `POST /api/v1/remodeling/overhead-and-license-audit`\n\n## 4. A08 연결 수직 슬라이스 및 검증 명령\n\n- [`B2` · B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화](../slices/b2-taxonomy-and-knapsack-budget.md)\n- [`B3` · B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가](../slices/b3-hotel-operations-and-remodeling.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_105_and_106_remodeling_composite_rate_and_2026_pps_overhead -v\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v\nmake demo-hotel-budget-knapsack\n```\n\n## 5. A08 Fail-Closed 금지 경계\n\n- 건축사 설계도서·구조안전확인서·감정평가서 등 법정 금지 명칭을 출력 제목에 삽입 금지 (`HTTP 422`).\n- 지자체 조례 미검증 지역의 하수도원인자부담금·부설주차장 산정치를 전문가 확인 없이 확정 사업비로 사용 금지.\n- 경미한 공사 면허 예외 기준(5,000만/1,500만·6대 안전공종)을 초과하는 공사를 무면허 시공 대상으로 분류 금지.\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A07` 시설관리(FM) · 안전 · 에너지 관리자](a07-facility-safety-and-energy.md) · 다음 액터: [`A09` 자금 · 보험 · 리스 · 결제(Treasury) 담당자](a09-treasury-insurance-and-payments.md)"
      },
      {
        "id": "A09",
        "slug": "a09-treasury-insurance-and-payments",
        "cluster_code": "A09~A10",
        "title": "A09. 자금 · 보험 · 리스 · 결제(Treasury) 담당자",
        "label": "자금 · 보험 · 리스 · 결제(Treasury) 담당자",
        "scope": "business",
        "jwt_role": "ops",
        "workspace_path": "/ops",
        "role_summary": "화재·배상·사이버 보험 비교, 대출·리스·PG/환전 수수료 총비용, 관광진흥개발기금 우대융자 비교",
        "auth_boundary": "Decimal 결정론 + K-IFRS 1115 + 15개 업역 면책",
        "use_case_count": 3,
        "use_case_ids": [
          "UC-47",
          "UC-48",
          "UC-49"
        ],
        "api_route_count": 3,
        "slices": [
          "B4",
          "B5",
          "P1",
          "P2"
        ],
        "path": "docs/specs/actors/a09-treasury-insurance-and-payments.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a09-treasury-insurance-and-payments.md",
        "markdown": "# A09. 자금 · 보험 · 리스 · 결제(Treasury) 담당자\n\n<\!-- [왜] A09(자금 · 보험 · 리스 · 결제(Treasury) 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A09의 역할 메타데이터, 유즈케이스(UC-47, UC-48, UC-49), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A09 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B4`](../slices/b4-commerce-pet-wellness-and-venues.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A09` · 비즈니스 액터 · 클러스터 `A09~A10` (`ROLE_FINANCE_TREASURY`) |\n| **핵심 책임** | 화재·배상·사이버 보험 비교, 대출·리스·PG/환전 수수료 총비용, 관광진흥개발기금 우대융자 비교 |\n| **진입 워크스페이스** | `/ops` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |\n| **담당 규모** | 유즈케이스 `3`건 (`UC-47, UC-48, UC-49`) · 직접 연결 API `3`건 |\n\n## 2. A09 담당 유즈케이스 (3건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-47` | 화재·재산종합·영업배상·사이버·D&O·보증보험 조건 및 보험료 비교 | [`src/basisbook/domain/treasury_insurance`](../../../src/basisbook/domain/treasury_insurance) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-48` | 대출 이자·장비/차량 리스(K-IFRS 1116 연계)·PG/카드/환전 수수료 총비용 비교 | [`src/basisbook/domain/treasury_insurance`](../../../src/basisbook/domain/treasury_insurance) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-49` | 관광진흥개발기금 우대융자(1.25%p) 대 시중 브리지·시설 대출 금융비용 비교 | [`src/basisbook/domain/treasury_insurance`](../../../src/basisbook/domain/treasury_insurance) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |\n\n## 3. A09 호출 API 엔드포인트 (3건)\n\n- `POST /api/v1/treasury/financing-and-pg-compare`\n- `POST /api/v1/treasury/insurance-compare`\n- `POST /api/v1/treasury/tourism-fund-compare`\n\n## 4. A09 연결 수직 슬라이스 및 검증 명령\n\n- [`B4` · B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들](../slices/b4-commerce-pet-wellness-and-venues.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)\n- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v\n```\n\n## 5. A09 Fail-Closed 금지 경계\n\n- 개인 신용정보·개인 대출 심사 목적 호출 영구 금지 (법인·사업자 시뮬레이션 전용, 고영향 AI `HTTP 422`).\n- 금융상품 비교 출력을 보험설계사·금융투자업자 청약 권유나 확정 대출 승인으로 표시 금지.\n- 실제 카드번호·계좌번호·결제 정산 원장 내 고객 개인정보 반입 금지.\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A08` 신축 · 리모델링 · 실내건축 담당자](a08-construction-and-remodeling.md) · 다음 액터: [`A10` 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자](a10-owner-valuation-tax-and-accounting.md)"
      },
      {
        "id": "A10",
        "slug": "a10-owner-valuation-tax-and-accounting",
        "cluster_code": "A09~A10",
        "title": "A10. 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자",
        "label": "소유주 · 자산운용 · 재무 · 세무 · 회계 담당자",
        "scope": "business",
        "jwt_role": "ops",
        "workspace_path": "/ops",
        "role_summary": "다중 가치평가 9종·리파이낸싱·입찰가 역산, 한국 5대 세목·취득세 6분기, K-IFRS 8종 브리지·인수 실사",
        "auth_boundary": "Decimal 결정론 + K-IFRS 1115 + 15개 업역 면책",
        "use_case_count": 6,
        "use_case_ids": [
          "UC-22",
          "UC-25",
          "UC-26",
          "UC-50",
          "UC-51",
          "UC-52"
        ],
        "api_route_count": 6,
        "slices": [
          "B4",
          "B5",
          "P1",
          "P2"
        ],
        "path": "docs/specs/actors/a10-owner-valuation-tax-and-accounting.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a10-owner-valuation-tax-and-accounting.md",
        "markdown": "# A10. 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자\n\n<\!-- [왜] A10(소유주 · 자산운용 · 재무 · 세무 · 회계 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 6건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A10의 역할 메타데이터, 유즈케이스(UC-22, UC-25, UC-26, UC-50, UC-51, UC-52), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A10 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B4`](../slices/b4-commerce-pet-wellness-and-venues.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A10` · 비즈니스 액터 · 클러스터 `A09~A10` (`ROLE_FINANCE_TREASURY`) |\n| **핵심 책임** | 다중 가치평가 9종·리파이낸싱·입찰가 역산, 한국 5대 세목·취득세 6분기, K-IFRS 8종 브리지·인수 실사 |\n| **진입 워크스페이스** | `/ops` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |\n| **담당 규모** | 유즈케이스 `6`건 (`UC-22, UC-25, UC-26, UC-50, UC-51, UC-52`) · 직접 연결 API `6`건 |\n\n## 2. A10 담당 유즈케이스 (6건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-22` | 다중 가치평가 시뮬레이션(Tier 1 5종 + Tier 2 4종) · 러시모어 가치분리 · 리파이낸싱 3중 제약 | [`src/basisbook/domain/valuation`](../../../src/basisbook/domain/valuation) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-25` | 2026 한국 5대 세목 시뮬레이션 (법인세·대도시 6분기 취득세·보유세·부가세·특례) | [`src/basisbook/domain/tax_accounting_kr`](../../../src/basisbook/domain/tax_accounting_kr) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-26` | K-IFRS 8개 기준서 이중 원장 요약 브리지 및 2027 K-IFRS 1118 MPM 차이조정표 | [`src/basisbook/domain/tax_accounting_kr`](../../../src/basisbook/domain/tax_accounting_kr) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-50` | 평가 목적 3모드(시장가치/K-IFRS 1113/1036)·리파이낸싱 3중 제약·목표 IRR 입찰가 역산 | [`src/basisbook/domain/valuation`](../../../src/basisbook/domain/valuation) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-51` | 대도시 6분기 취득세·리츠/PFV 2년 추징·스프링클러·창업감면·사치성 중과 특례 분기 | [`src/basisbook/domain/tax_accounting_kr`](../../../src/basisbook/domain/tax_accounting_kr) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-52` | 기존 호텔 인수·전환 종합 실사(Due Diligence: 건축·설비·노무·세무·가치평가 통합) | [`src/basisbook/domain/acquisition_dd`](../../../src/basisbook/domain/acquisition_dd) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |\n\n## 3. A10 호출 API 엔드포인트 (6건)\n\n- `POST /api/v1/accounting/kifrs-bridge`\n- `POST /api/v1/acquisition/due-diligence`\n- `POST /api/v1/tax/acquisition-tax-branches`\n- `POST /api/v1/tax/korea-five-taxes`\n- `POST /api/v1/valuation/refinancing-and-bid`\n- `POST /api/v1/valuation/simulate`\n\n## 4. A10 연결 수직 슬라이스 및 검증 명령\n\n- [`B4` · B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들](../slices/b4-commerce-pet-wellness-and-venues.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)\n- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v\n```\n\n## 5. A10 Fail-Closed 금지 경계\n\n- 가치평가·세무·K-IFRS 브리지 결과를 감정평가서·세무조정계산서·감사보고서 명칭으로 발행 금지 (`HTTP 422`).\n- 이진 부동소수점(`float`) 반올림을 이용한 세액·리파이낸싱 한도 산출 금지 (`Decimal` 및 Z3 보존식 준수).\n- 공인회계사·세무사·감정평가사·변호사 최종 검토 전 단계의 참고 시뮬레이션을 법정 신고서로 제출 금지.\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A09` 자금 · 보험 · 리스 · 결제(Treasury) 담당자](a09-treasury-insurance-and-payments.md) · 다음 액터: [`A11` 보안 · 개인정보 보호 책임자 · 내부 감사자](a11-security-privacy-and-internal-audit.md)"
      },
      {
        "id": "A11",
        "slug": "a11-security-privacy-and-internal-audit",
        "cluster_code": "A11~A12",
        "title": "A11. 보안 · 개인정보 보호 책임자 · 내부 감사자",
        "label": "보안 · 개인정보 보호 책임자 · 내부 감사자",
        "scope": "business",
        "jwt_role": "audit",
        "workspace_path": "/audit",
        "role_summary": "환각·만료·타테넌트 차단, 개인·신용정보 HTTP 422 차단·국외이전 통제, 사전고지 HTTP 428·증적 해시 감사",
        "auth_boundary": "HTTP 422 비반사 차단 + 비식별 SHA-256 체인 원장",
        "use_case_count": 4,
        "use_case_ids": [
          "UC-11",
          "UC-27",
          "UC-53",
          "UC-54"
        ],
        "api_route_count": 9,
        "slices": [
          "R1",
          "R2",
          "P1",
          "B5"
        ],
        "path": "docs/specs/actors/a11-security-privacy-and-internal-audit.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a11-security-privacy-and-internal-audit.md",
        "markdown": "# A11. 보안 · 개인정보 보호 책임자 · 내부 감사자\n\n<\!-- [왜] A11(보안 · 개인정보 보호 책임자 · 내부 감사자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 4건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A11의 역할 메타데이터, 유즈케이스(UC-11, UC-27, UC-53, UC-54), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A11 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`R1`](../slices/r1-fastapi-defense-sqlite-and-openapi.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A11` · 비즈니스 액터 · 클러스터 `A11~A12` (`ROLE_AUDIT_COMPLIANCE`) |\n| **핵심 책임** | 환각·만료·타테넌트 차단, 개인·신용정보 HTTP 422 차단·국외이전 통제, 사전고지 HTTP 428·증적 해시 감사 |\n| **진입 워크스페이스** | `/audit` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `audit` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(audit)` · 읽기 전용 커서 조회(`limit<=100`, `cursor`, `Link: rel=\"next\"`) |\n| **담당 규모** | 유즈케이스 `4`건 (`UC-11, UC-27, UC-53, UC-54`) · 직접 연결 API `9`건 |\n\n## 2. A11 담당 유즈케이스 (4건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-11` | 환각 수치 · 만료 견적 · 예산 폭주 · 타 테넌트 무단 승인 차단하기 | [`src/basisbook/domain/policies`](../../../src/basisbook/domain/policies) | [`tests/unit/test_domain_policies.py`](../../../tests/unit/test_domain_policies.py) |\n| `UC-27` | 개인정보 보호법·신용정보법 입구 HTTP 422 차단, 원문 비반사 및 국외이전(제28조의8) 게이트 | [`src/basisbook/api/privacy_guard.py`](../../../src/basisbook/api/privacy_guard.py) | [`tests/unit/test_privacy_and_compliance.py`](../../../tests/unit/test_privacy_and_compliance.py) |\n| `UC-53` | 이용자 사전 고지 확인(HTTP 428) 및 인공지능 기본법 제31조 표시·고영향 AI 차단 통제 | [`src/basisbook/domain/compliance`](../../../src/basisbook/domain/compliance) | [`tests/unit/test_privacy_and_compliance.py`](../../../tests/unit/test_privacy_and_compliance.py) |\n| `UC-54` | GCS Bucket Lock(3~5년) 비식별 검토·승인 증적 해시 원장 조회 및 감사 추적 | [`src/basisbook/domain/audit_ledger`](../../../src/basisbook/domain/audit_ledger) | [`tests/unit/test_stage3_finance_and_audit.py`](../../../tests/unit/test_stage3_finance_and_audit.py) |\n\n## 3. A11 호출 API 엔드포인트 (9건)\n\n- `GET /api/v1/audit/evidence-hashes`\n- `GET /api/v1/compliance/notice`\n- `GET /api/v1/history/calculations`\n- `POST /api/v1/budget/optimize`\n- `POST /api/v1/claims/verify`\n- `POST /api/v1/estimates/from-file`\n- `POST /api/v1/history/compare`\n- `POST /api/v1/hotel/operations/estimate`\n- `POST /api/v1/procurement/classify`\n\n## 4. A11 연결 수직 슬라이스 및 검증 명령\n\n- [`R1` · R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약](../slices/r1-fastapi-defense-sqlite-and-openapi.md)\n- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)\n- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v\nmake test-unit-domain\n```\n\n## 5. A11 Fail-Closed 금지 경계\n\n- 추가 전용 감사 해시 원장(`audit_evidence_entries`)의 수정·삭제 요청 영구 금지 (무결성 체인 불변).\n- 타 테넌트(`tid`)의 감사 해시나 계산 이력 교차 조회 금지 (`JWT tid` 격리 `HTTP 404`).\n- 감사 로그·오류 응답(`application/problem+json`)에 원시 개인정보·토큰·비밀값 반사 허용 금지.\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A10` 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자](a10-owner-valuation-tax-and-accounting.md) · 다음 액터: [`A12` 외부 협업 15개 국가 전문자격사](a12-statutory-regulated-professionals.md)"
      },
      {
        "id": "A12",
        "slug": "a12-statutory-regulated-professionals",
        "cluster_code": "A11~A12",
        "title": "A12. 외부 협업 15개 국가 전문자격사",
        "label": "외부 협업 15개 국가 전문자격사",
        "scope": "business",
        "jwt_role": "audit",
        "workspace_path": "/audit",
        "role_summary": "ComplianceGuardedArtifact 면책 봉투·15개 업역 핸드오프 수령 및 원본 SHA-256·좌표·수식 역검증",
        "auth_boundary": "HTTP 422 비반사 차단 + 비식별 SHA-256 체인 원장",
        "use_case_count": 3,
        "use_case_ids": [
          "UC-28",
          "UC-55",
          "UC-69"
        ],
        "api_route_count": 5,
        "slices": [
          "R1",
          "R2",
          "P1",
          "B5"
        ],
        "path": "docs/specs/actors/a12-statutory-regulated-professionals.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a12-statutory-regulated-professionals.md",
        "markdown": "# A12. 외부 협업 15개 국가 전문자격사\n\n<\!-- [왜] A12(외부 협업 15개 국가 전문자격사)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A12의 역할 메타데이터, 유즈케이스(UC-28, UC-55, UC-69), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A12 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`R1`](../slices/r1-fastapi-defense-sqlite-and-openapi.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md) · [`B5`](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A12` · 비즈니스 액터 · 클러스터 `A11~A12` (`ROLE_AUDIT_COMPLIANCE`) |\n| **핵심 책임** | ComplianceGuardedArtifact 면책 봉투·15개 업역 핸드오프 수령 및 원본 SHA-256·좌표·수식 역검증 |\n| **진입 워크스페이스** | `/audit` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `audit` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(audit)` · `GET /api/v1/compliance/notice` · 해시 원장 및 인쇄(`@media print`) 검토 |\n| **담당 규모** | 유즈케이스 `3`건 (`UC-28, UC-55, UC-69`) · 직접 연결 API `5`건 |\n\n## 2. A12 담당 유즈케이스 (3건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-28` | ComplianceGuardedArtifact 비우회 면책 봉투 · 금지명칭 차단 · 15개 국가 전문자격사 핸드오프 | [`src/basisbook/domain/compliance`](../../../src/basisbook/domain/compliance) | [`tests/unit/test_privacy_and_compliance.py`](../../../tests/unit/test_privacy_and_compliance.py) |\n| `UC-55` | 핸드오프 패키지의 모든 수치에 대해 원본 SHA-256·행/줄 좌표·수식·기준일 역검증 | [`src/basisbook/domain/policies`](../../../src/basisbook/domain/policies) | [`tests/unit/test_estimation_engine.py`](../../../tests/unit/test_estimation_engine.py) |\n| `UC-69` | 법규 · 개인정보 HTTP 422 차단 · 15개 국가 전문자격사 면책 봉투 · 정형 증명 감사 포털(/audit) | [`src/basisbook/api`](../../../src/basisbook/api) | [`tests/unit/test_api_security.py`](../../../tests/unit/test_api_security.py) |\n\n## 3. A12 호출 API 엔드포인트 (5건)\n\n- `GET /audit`\n- `POST /api/v1/budget/optimize`\n- `POST /api/v1/estimates/from-file`\n- `POST /api/v1/hotel/operations/estimate`\n- `POST /api/v1/procurement/classify`\n\n## 4. A12 연결 수직 슬라이스 및 검증 명령\n\n- [`R1` · R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약](../slices/r1-fastapi-defense-sqlite-and-openapi.md)\n- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)\n- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)\n- [`B5` · B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장](../slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_006_records_formula_source_locations_and_deterministic_hash -v\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v\n```\n\n## 5. A12 Fail-Closed 금지 경계\n\n- 15개 국가 전문자격사 법정 고유 업무를 `basisbook` 자동 출력으로 대체 금지 (검토용 참고 산출물 한정).\n- 유료 고객 알선·소개 수수료 수취 연계 금지 (`paid_referral_prohibited=true`).\n- 기준 데이터 시행일 만료(`EXPIRED_BLOCKED`) 상태에서 사전 승인 없이 검토 종결 금지.\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A11` 보안 · 개인정보 보호 책임자 · 내부 감사자](a11-security-privacy-and-internal-audit.md) · 다음 액터: [`A13` 기준 데이터 팩 · 외곽 전처리 운영자](a13-data-pack-and-prestaging-operator.md)"
      },
      {
        "id": "A13",
        "slug": "a13-data-pack-and-prestaging-operator",
        "cluster_code": "A13~A14",
        "title": "A13. 기준 데이터 팩 · 외곽 전처리 운영자",
        "label": "기준 데이터 팩 · 외곽 전처리 운영자",
        "scope": "operations",
        "jwt_role": "admin",
        "workspace_path": "/ops · CLI",
        "role_summary": "외곽 사람 서명 Document Pre-Staging Gate, 시행일 버전 기준 팩 관리·만료 승인, 공공 Open API·저작권 4등급 위생 검증",
        "auth_boundary": "서명 커밋(-S) · 무우회 규칙셋 · WIF 3계정 최소 권한",
        "use_case_count": 3,
        "use_case_ids": [
          "OPS-01",
          "OPS-02",
          "OPS-03"
        ],
        "api_route_count": 0,
        "slices": [
          "O1",
          "O2",
          "P2"
        ],
        "path": "docs/specs/actors/a13-data-pack-and-prestaging-operator.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a13-data-pack-and-prestaging-operator.md",
        "markdown": "# A13. 기준 데이터 팩 · 외곽 전처리 운영자\n\n<\!-- [왜] A13(기준 데이터 팩 · 외곽 전처리 운영자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A13의 역할 메타데이터, 유즈케이스(OPS-01, OPS-02, OPS-03), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A13 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`O1`](../slices/o1-ci-ssot-security-and-formal-gates.md) · [`O2`](../slices/o2-terraform-cost-guard-and-dual-tag-rollback.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A13` · 운영 · 플랫폼 액터 · 클러스터 `A13~A14` (`ROLE_PLATFORM_SRE`) |\n| **핵심 책임** | 외곽 사람 서명 Document Pre-Staging Gate, 시행일 버전 기준 팩 관리·만료 승인, 공공 Open API·저작권 4등급 위생 검증 |\n| **진입 워크스페이스** | `/ops · CLI` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `admin` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(admin)` · `POST /api/v1/ref-packs` · `PATCH /api/v1/ref-packs/{pack_id}` (`ETag`/`If-Match` `412`) |\n| **담당 규모** | 유즈케이스 `3`건 (`OPS-01, OPS-02, OPS-03`) · 직접 연결 API `0`건 |\n\n## 2. A13 담당 유즈케이스 (3건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `OPS-01` | 외곽 사람 서명 Document Pre-Staging Gate (PDF·비정형 -> 7종 계약 파일 + SHA-256 봉투 정제 반입) | [`scripts/pre_staging_gate.py`](../../../scripts/pre_staging_gate.py) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `OPS-02` | 시행일 버전 기준 팩(effective_from/effective_to: 법령·노임·제비율·세율·조례) 등록·갱신 및 만료 경고 | [`src/basisbook/ref_packs`](../../../src/basisbook/ref_packs) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `OPS-03` | 공공 Open API 기준 데이터 동기화 및 references/ 저작권 4등급(저작권법 제7조·공공누리 제1유형) 위생 검증 | [`references/sync_references.py`](../../../references/sync_references.py) | [`references/test_sync_references.py`](../../../references/test_sync_references.py) |\n\n## 3. A13 관장 GitHub Actions 워크플로 (2건)\n\n- [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml)\n- [`.github/workflows/pages.yml`](../../../.github/workflows/pages.yml)\n\n## 4. A13 연결 수직 슬라이스 및 검증 명령\n\n- [`O1` · O1. 무우회 CI · Code-as-SSOT 양방향 잠금 · 보안 · 정형 검증 게이트](../slices/o1-ci-ssot-security-and-formal-gates.md)\n- [`O2` · O2. 로컬 전용 런처 · Tier 0 $10 비용 가드 · 이중 서명 태그 롤백](../slices/o2-terraform-cost-guard-and-dual-tag-rollback.md)\n- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)\n\n```bash\nPYTHONDONTWRITEBYTECODE=1 python3 -B references/sync_references.py --check --json && PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest references/test_sync_references.py -v\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v\n```\n\n## 5. A13 Fail-Closed 금지 경계\n\n- 외부 웹사이트 HTML 무단 스크래핑(`--docs`) 및 저작권 4등급 외 비허용 원문 커밋 금지 (`ADR-0002 D25`).\n- 사람 서명 검수(`pre_staging_gate.py`) 없이 PDF·비정형 문서를 코어 저장소로 직접 반입 금지.\n- 기준 팩 동시 갱신 시 구버전 `ETag`로 최신 기준 팩을 무단 덮어쓰기 금지 (`HTTP 412 Precondition Failed`).\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A12` 외부 협업 15개 국가 전문자격사](a12-statutory-regulated-professionals.md) · 다음 액터: [`A14` 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자](a14-platform-sre-and-release-operator.md)"
      },
      {
        "id": "A14",
        "slug": "a14-platform-sre-and-release-operator",
        "cluster_code": "A13~A14",
        "title": "A14. 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자",
        "label": "플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자",
        "scope": "operations",
        "jwt_role": "admin",
        "workspace_path": "/hub · CLI · GitHub Actions",
        "role_summary": "Tier 0 Cloud Run 카나리/블루-그린 배포, 이중 서명 Git 태그 롤백(app-prod-*/infra-prod-*), 고아 과금 자원·비용 가드·거버넌스 감사",
        "auth_boundary": "서명 커밋(-S) · 무우회 규칙셋 · WIF 3계정 최소 권한",
        "use_case_count": 5,
        "use_case_ids": [
          "OPS-04",
          "OPS-05",
          "OPS-06",
          "OPS-07",
          "OPS-08"
        ],
        "api_route_count": 0,
        "slices": [
          "O1",
          "O2",
          "P2"
        ],
        "path": "docs/specs/actors/a14-platform-sre-and-release-operator.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a14-platform-sre-and-release-operator.md",
        "markdown": "# A14. 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자\n\n<\!-- [왜] A14(플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 5건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A14의 역할 메타데이터, 유즈케이스(OPS-04, OPS-05, OPS-06, OPS-07, OPS-08), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A14 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`O1`](../slices/o1-ci-ssot-security-and-formal-gates.md) · [`O2`](../slices/o2-terraform-cost-guard-and-dual-tag-rollback.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A14` · 운영 · 플랫폼 액터 · 클러스터 `A13~A14` (`ROLE_PLATFORM_SRE`) |\n| **핵심 책임** | Tier 0 Cloud Run 카나리/블루-그린 배포, 이중 서명 Git 태그 롤백(app-prod-*/infra-prod-*), 고아 과금 자원·비용 가드·거버넌스 감사 |\n| **진입 워크스페이스** | `/hub · CLI · GitHub Actions` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `admin` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | 서명 커밋(`-S`) · 무우회 규칙셋(`bypass_actors: []`) · WIF 3계정 최소 권한 · TLA+/Z3 CI 게이트 |\n| **담당 규모** | 유즈케이스 `5`건 (`OPS-04, OPS-05, OPS-06, OPS-07, OPS-08`) · 직접 연결 API `0`건 |\n\n## 2. A14 담당 유즈케이스 (5건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `OPS-04` | Tier 0 Cloud Run 카나리(1->5->25->50->100%)·블루-그린(0% green) 배포 승격 및 장애 보고 | [`scripts/report_workflow_incident.py`](../../../scripts/report_workflow_incident.py) | [`scripts/test_ops_and_rollback.py`](../../../scripts/test_ops_and_rollback.py) |\n| `OPS-05` | 서명 앱 태그(app-prod-*) 봉인, 10~20초 즉시 롤백 및 30분 카나리 워치독 자동 롤백 | [`scripts/app_tag_rollback.py`](../../../scripts/app_tag_rollback.py) | [`scripts/test_ops_and_rollback.py`](../../../scripts/test_ops_and_rollback.py) |\n| `OPS-06` | 서명 인프라 태그(infra-prod-*) 봉인 및 격리 워크트리 terraform plan/apply 안전 롤백 | [`scripts/terraform_tag_rollback.py`](../../../scripts/terraform_tag_rollback.py) | [`scripts/test_ops_and_rollback.py`](../../../scripts/test_ops_and_rollback.py) |\n| `OPS-07` | 라이브 Cloud Run 프로브·보안 헤더·고아 과금 자원 5종·월 $10 비용 가드 일간 감사 | [`scripts/check_deploy_status.py`](../../../scripts/check_deploy_status.py) | [`scripts/test_ops_and_rollback.py`](../../../scripts/test_ops_and_rollback.py) |\n| `OPS-08` | 브랜치 보호·SPDX 라이선스/공급망·코드-유즈케이스 양방향 드리프트·온보딩 허브 거버넌스 검증 | [`scripts/sync_use_cases.py`](../../../scripts/sync_use_cases.py) | [`scripts/test_sync_use_cases.py`](../../../scripts/test_sync_use_cases.py) |\n\n## 3. A14 관장 GitHub Actions 워크플로 (9건)\n\n- [`.github/workflows/canary-watchdog.yml`](../../../.github/workflows/canary-watchdog.yml)\n- [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml)\n- [`.github/workflows/cost.yml`](../../../.github/workflows/cost.yml)\n- [`.github/workflows/deploy-cloudrun.yml`](../../../.github/workflows/deploy-cloudrun.yml)\n- [`.github/workflows/drift-check.yml`](../../../.github/workflows/drift-check.yml)\n- [`.github/workflows/pages.yml`](../../../.github/workflows/pages.yml)\n- [`.github/workflows/rollout-control.yml`](../../../.github/workflows/rollout-control.yml)\n- [`.github/workflows/security.yml`](../../../.github/workflows/security.yml)\n- [`.github/workflows/terraform-ref-rollback.yml`](../../../.github/workflows/terraform-ref-rollback.yml)\n\n## 4. A14 연결 수직 슬라이스 및 검증 명령\n\n- [`O1` · O1. 무우회 CI · Code-as-SSOT 양방향 잠금 · 보안 · 정형 검증 게이트](../slices/o1-ci-ssot-security-and-formal-gates.md)\n- [`O2` · O2. 로컬 전용 런처 · Tier 0 $10 비용 가드 · 이중 서명 태그 롤백](../slices/o2-terraform-cost-guard-and-dual-tag-rollback.md)\n- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)\n\n```bash\nPYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_ops_and_rollback.py -v\nPYTHONDONTWRITEBYTECODE=1 python3 -B infra/terraform/check_cost_guardrails.py && PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_ops_and_rollback.py -v\nmake verify-gates-and-tests\n```\n\n## 5. A14 Fail-Closed 금지 경계\n\n- `gh pr merge --admin`, `main` 직접 푸시, `--force` 푸시, 필수 CI 검사 우회 영구 금지.\n- `google_vpc_access_connector`, GPU, GKE 노드풀 등 월 `$10` 비용 가드레일 위반 리소스 추가 금지.\n- CI 비정상 종료 감지 시 로컬 로그 아카이브(`~/.local/bin/ci-log-archive`) 선행 저장 없이 원인 분석·재실행 금지.\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A13` 기준 데이터 팩 · 외곽 전처리 운영자](a13-data-pack-and-prestaging-operator.md) · 다음 액터: [`A15` 일반 소비자 · 워크인·온라인 구매 고객](a15-general-consumer-and-guest.md)"
      },
      {
        "id": "A15",
        "slug": "a15-general-consumer-and-guest",
        "cluster_code": "A15~A17",
        "title": "A15. 일반 소비자 · 워크인·온라인 구매 고객",
        "label": "일반 소비자 · 워크인·온라인 구매 고객",
        "scope": "business",
        "jwt_role": "shop",
        "workspace_path": "/shop",
        "role_summary": "숙박 여부와 무관하게 화장품·의류·리넨·음료·주류·케이크·반려동물(CM-09)·웰니스(CM-10)·굿즈·이용권 및 연계 장소 번들 견적·구매(/shop)",
        "auth_boundary": "/shop·/ops·/partner 역할 분리 (원가 비노출)",
        "use_case_count": 5,
        "use_case_ids": [
          "UC-56",
          "UC-57",
          "UC-62",
          "UC-64",
          "UC-66"
        ],
        "api_route_count": 3,
        "slices": [
          "B4",
          "R1",
          "R2",
          "P1"
        ],
        "path": "docs/specs/actors/a15-general-consumer-and-guest.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a15-general-consumer-and-guest.md",
        "markdown": "# A15. 일반 소비자 · 워크인·온라인 구매 고객\n\n<\!-- [왜] A15(일반 소비자 · 워크인·온라인 구매 고객)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 5건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A15의 역할 메타데이터, 유즈케이스(UC-56, UC-57, UC-62, UC-64, UC-66), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A15 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B4`](../slices/b4-commerce-pet-wellness-and-venues.md) · [`R1`](../slices/r1-fastapi-defense-sqlite-and-openapi.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A15` · 비즈니스 액터 · 클러스터 `A15~A17` (`ROLE_COMMERCE_PARTNER`) |\n| **핵심 책임** | 숙박 여부와 무관하게 화장품·의류·리넨·음료·주류·케이크·반려동물(CM-09)·웰니스(CM-10)·굿즈·이용권 및 연계 장소 번들 견적·구매(/shop) |\n| **진입 워크스페이스** | `/shop` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `shop` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(shop)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` (원가·사내 마진 비노출) |\n| **담당 규모** | 유즈케이스 `5`건 (`UC-56, UC-57, UC-62, UC-64, UC-66`) · 직접 연결 API `3`건 |\n\n## 2. A15 담당 유즈케이스 (5건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-56` | 전 품목 상품 10대 카테고리(CM-01~10 · 반려동물 · 웰니스 포함) 및 연계 장소 8대 기능군(VN-01~08) × 4속성 표준 사전 조회 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-57` | 일반 소비자(워크인·온라인) 대상 화장품·의류·리넨·음료·케이크·굿즈 + 연계 장소 결합 번들 견적 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-62` | 반려동물 동반 고객 대상 펫 푸드·케어·용품(CM-09) + 펫 친화 연계 장소(VN-08/02) 우천 대체 번들 견적 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-64` | 웰니스 고객 대상 건강기능식품·아로마·리커버리(CM-10) + 비의료 웰니스 스파(VN-03) 번들 견적 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-66` | 고객 스토어 · 번들 웹 워크스페이스(/shop) 및 세그먼트 URL 프리셋(?segment=pet/wellness/goods/dining/outdoor) | [`src/basisbook/api`](../../../src/basisbook/api) | [`tests/unit/test_api_security.py`](../../../tests/unit/test_api_security.py) |\n\n## 3. A15 호출 API 엔드포인트 (3건)\n\n- `GET /api/v1/commerce/catalog`\n- `GET /shop`\n- `POST /api/v1/commerce/bundle/estimate`\n\n## 4. A15 연결 수직 슬라이스 및 검증 명령\n\n- [`B4` · B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들](../slices/b4-commerce-pet-wellness-and-venues.md)\n- [`R1` · R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약](../slices/r1-fastapi-defense-sqlite-and-openapi.md)\n- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)\n- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v\n```\n\n## 5. A15 Fail-Closed 금지 경계\n\n- 사내 운영(`/ops`), 감사 원장(`/audit`), 기준 팩 수정(`POST/PATCH /api/v1/ref-packs`) 호출 차단 (`HTTP 403`).\n- 비전통주 온라인 통신판매 배송, 동물용 의약품, 질병 치료 표방 웰니스·의료 스파 결제 시나리오 차단 (Alloy 6 9/9 증명).\n- 결제·예약 입력에 개인식별정보(주민번호·카드번호·휴대전화·이메일) 전송 금지 (`HTTP 422` 비반사 차단).\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A14` 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자](a14-platform-sre-and-release-operator.md) · 다음 액터: [`A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자](a16-commerce-md-and-sourcing.md)"
      },
      {
        "id": "A16",
        "slug": "a16-commerce-md-and-sourcing",
        "cluster_code": "A15~A17",
        "title": "A16. 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자",
        "label": "전 품목 커머스 · 상품 기획(MD) · 소싱 담당자",
        "scope": "business",
        "jwt_role": "ops",
        "workspace_path": "/ops",
        "role_summary": "OPEX 내부소비 대 고객판매 재고 분리, 10대 상품군 착지원가·권장 판매가·마진·주류/화장품/식품/동물용의약품/웰니스 규제 검증(/ops)",
        "auth_boundary": "/shop·/ops·/partner 역할 분리 (원가 비노출)",
        "use_case_count": 5,
        "use_case_ids": [
          "UC-58",
          "UC-59",
          "UC-63",
          "UC-65",
          "UC-67"
        ],
        "api_route_count": 3,
        "slices": [
          "B4",
          "R1",
          "R2",
          "P1"
        ],
        "path": "docs/specs/actors/a16-commerce-md-and-sourcing.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a16-commerce-md-and-sourcing.md",
        "markdown": "# A16. 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자\n\n<\!-- [왜] A16(전 품목 커머스 · 상품 기획(MD) · 소싱 담당자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 5건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A16의 역할 메타데이터, 유즈케이스(UC-58, UC-59, UC-63, UC-65, UC-67), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A16 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B4`](../slices/b4-commerce-pet-wellness-and-venues.md) · [`R1`](../slices/r1-fastapi-defense-sqlite-and-openapi.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A16` · 비즈니스 액터 · 클러스터 `A15~A17` (`ROLE_COMMERCE_PARTNER`) |\n| **핵심 책임** | OPEX 내부소비 대 고객판매 재고 분리, 10대 상품군 착지원가·권장 판매가·마진·주류/화장품/식품/동물용의약품/웰니스 규제 검증(/ops) |\n| **진입 워크스페이스** | `/ops` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `ops` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(ops)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |\n| **담당 규모** | 유즈케이스 `5`건 (`UC-58, UC-59, UC-63, UC-65, UC-67`) · 직접 연결 API `3`건 |\n\n## 2. A16 담당 유즈케이스 (5건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-58` | 동일 품목(샴푸·리넨·음료·케이크)의 내부 운영 소비(OPEX) 대 고객 판매(RETAIL_MERCHANDISE) 트랙 분리 및 착지원가·마진 계산 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-59` | 주류(CM-05) 온라인 통신판매 금지(전통주 예외)·화장품 책임판매·제과 소비기한 및 이용권(CM-08) 선수금 부채 자동 판정 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-63` | 반려동물 상품(CM-09) 사료관리법 등록 확인 및 동물용 의약품 표방(PET_MEDICAL_DRUG_BLOCKED) Fail-Closed 차단 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-65` | 웰니스 상품(CM-10) 건강기능식품법 표시 확인 및 질병 치료·미허가 의료기기 표방(WELLNESS_MEDICAL_CLAIM_BLOCKED) 차단 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-67` | 사내 운영 · 재무 · MD 통합 웹 워크스페이스(/ops: CM-01~10 원가·36종 분류·7종 파일 가견적·USALI 12판) | [`src/basisbook/api`](../../../src/basisbook/api) | [`tests/unit/test_api_security.py`](../../../tests/unit/test_api_security.py) |\n\n## 3. A16 호출 API 엔드포인트 (3건)\n\n- `GET /hub`\n- `GET /ops`\n- `POST /api/v1/commerce/merchandise/estimate`\n\n## 4. A16 연결 수직 슬라이스 및 검증 명령\n\n- [`B4` · B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들](../slices/b4-commerce-pet-wellness-and-venues.md)\n- [`R1` · R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약](../slices/r1-fastapi-defense-sqlite-and-openapi.md)\n- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)\n- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v\n```\n\n## 5. A16 Fail-Closed 금지 경계\n\n- 내부 소모품(`OPEX`)과 판매용 재고 상품(`retail_merchandise`)을 동일 원가 트랙에 이중 계상 금지 (Alloy 6 불변식).\n- 반려동물 사료 등록(`CM-09`)·건강기능식품 표시(`CM-10`) 누락 상품의 일반 소비자 판매 통과 금지.\n- 부가가치세 포함/별도·포장 단위·로스율을 혼합한 비정규화 단가 비교 금지.\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A15` 일반 소비자 · 워크인·온라인 구매 고객](a15-general-consumer-and-guest.md) · 다음 액터: [`A17` 연계 장소(VN-01~08) 파트너 · 입점 운영자](a17-linked-venue-partner.md)"
      },
      {
        "id": "A17",
        "slug": "a17-linked-venue-partner",
        "cluster_code": "A15~A17",
        "title": "A17. 연계 장소(VN-01~08) 파트너 · 입점 운영자",
        "label": "연계 장소(VN-01~08) 파트너 · 입점 운영자",
        "scope": "business",
        "jwt_role": "partner",
        "workspace_path": "/partner",
        "role_summary": "8대 장소 기능군 × 4대 직교 속성(운영주체·K-IFRS 1115 정산·기상/우천 대체·고객군) 등록 및 번들 정산 검증(/partner)",
        "auth_boundary": "/shop·/ops·/partner 역할 분리 (원가 비노출)",
        "use_case_count": 3,
        "use_case_ids": [
          "UC-60",
          "UC-61",
          "UC-68"
        ],
        "api_route_count": 2,
        "slices": [
          "B4",
          "R1",
          "R2",
          "P1"
        ],
        "path": "docs/specs/actors/a17-linked-venue-partner.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/a17-linked-venue-partner.md",
        "markdown": "# A17. 연계 장소(VN-01~08) 파트너 · 입점 운영자\n\n<\!-- [왜] A17(연계 장소(VN-01~08) 파트너 · 입점 운영자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->\n<\!-- [동작] A17의 역할 메타데이터, 유즈케이스(UC-60, UC-61, UC-68), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->\n<\!-- [한계] 본 문서는 A17 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->\n\n> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`B4`](../slices/b4-commerce-pet-wellness-and-venues.md) · [`R1`](../slices/r1-fastapi-defense-sqlite-and-openapi.md) · [`R2`](../slices/r2-role-workspaces-and-chrome-e2e.md) · [`P1`](../slices/p1-compliance-privacy-and-regulated-professions.md)\n\n## 1. 역할 개요 · 인증 경계 · 워크스페이스\n\n| 항목 | 확정 기준 |\n| :--- | :--- |\n| **액터 식별자 · 분류** | `A17` · 비즈니스 액터 · 클러스터 `A15~A17` (`ROLE_COMMERCE_PARTNER`) |\n| **핵심 책임** | 8대 장소 기능군 × 4대 직교 속성(운영주체·K-IFRS 1115 정산·기상/우천 대체·고객군) 등록 및 번들 정산 검증(/partner) |\n| **진입 워크스페이스** | `/partner` |\n| **JWT RBAC 역할 (`ADR-0003 D34`)** | `partner` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |\n| **HTTP · 헤더 계약** | `Bearer JWT(partner)` · `Idempotency-Key` · `X-Basisbook-Notice-Ack` |\n| **담당 규모** | 유즈케이스 `3`건 (`UC-60, UC-61, UC-68`) · 직접 연결 API `2`건 |\n\n## 2. A17 담당 유즈케이스 (3건)\n\n| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :--- |\n| `UC-60` | 연계 장소 4대 직교 속성(운영주체·K-IFRS 1115 정산·실외 우천 대체·고객군) 4,096조합 불변식 검증 및 정산 산출 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-61` | 실외 기상 의존 장소(VN-02/07) 우천 실내 대체·환불 정책 강제 및 웰니스(VN-03) 의료행위 경계 차단 | [`src/basisbook/domain/commerce`](../../../src/basisbook/domain/commerce) | [`tests/unit/test_commerce_and_venue_engine.py`](../../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-68` | 연계 장소 파트너 정산 · 4대 직교 속성 · 우천 대체 시뮬레이션 포털(/partner) | [`src/basisbook/api`](../../../src/basisbook/api) | [`tests/unit/test_api_security.py`](../../../tests/unit/test_api_security.py) |\n\n## 3. A17 호출 API 엔드포인트 (2건)\n\n- `GET /partner`\n- `POST /api/v1/commerce/bundle/estimate`\n\n## 4. A17 연결 수직 슬라이스 및 검증 명령\n\n- [`B4` · B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들](../slices/b4-commerce-pet-wellness-and-venues.md)\n- [`R1` · R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약](../slices/r1-fastapi-defense-sqlite-and-openapi.md)\n- [`R2` · R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E](../slices/r2-role-workspaces-and-chrome-e2e.md)\n- [`P1` · P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단](../slices/p1-compliance-privacy-and-regulated-professions.md)\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v\n```\n\n## 5. A17 Fail-Closed 금지 경계\n\n- 비교 벤치마크 전용(`BenchmarkOnly`) 외부 장소를 실제 예약·정산 번들로 편입 금지 (Alloy 6 증명).\n- 실외 날씨 의존 장소(`VN-02`/`VN-07`/`VN-08`)를 실내 우천 대체 장소나 자동 환불 조건 없이 번들 확정 금지.\n- 타 파트너·사내 재무/인사/감사 API 경로 호출 차단 (`HTTP 403 insufficient_role`).\n\n- [전체 17대 액터 색인](README.md) · 이전 액터: [`A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자](a16-commerce-md-and-sourcing.md)"
      }
    ],
    "viewpoints": [
      {
        "id": "business",
        "label": "1. 비즈니스 도메인 (B1~B5)"
      },
      {
        "id": "runtime_data",
        "label": "2. 런타임 · SQLite · 웹 UI (R1~R2)"
      },
      {
        "id": "operations_cicd",
        "label": "3. 운영 · CI/CD · 롤백 (O1~O2)"
      },
      {
        "id": "cross_cutting_policies",
        "label": "4. 법규 · 순수 코어 정책 (P1~P2)"
      }
    ],
    "slices": [
      {
        "id": "B1",
        "slug": "b1-parsers-estimation-and-variance",
        "viewpoint": "business",
        "title": "B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이",
        "summary": "PDF·바이너리·XML·HTML을 입구에서 차단하고 CSV/TSV·JSON/JSONL/YAML·MD/TXT 7종 파일에서 좌표를 보존해 4종 단가 전략·Decimal 적산·사실 비교·주장 검증을 수행한다.",
        "actors": [
          "A01~A05",
          "A11~A12"
        ],
        "use_cases": [
          "UC-01",
          "UC-02",
          "UC-03",
          "UC-04",
          "UC-05",
          "UC-11",
          "UC-15",
          "UC-31",
          "UC-55"
        ],
        "routes": [
          "/api/v1/formats/validate",
          "/api/v1/estimates/from-file",
          "/api/v1/estimates/compare-files",
          "/api/v1/facts/compare",
          "/api/v1/claims/verify",
          "/api/v1/estimates/variance"
        ],
        "code_files": [
          {
            "path": "src/basisbook/domain/policies/input_format_policy.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/input_format_policy.py"
          },
          {
            "path": "src/basisbook/domain/ingestion/deterministic_parsers.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ingestion/deterministic_parsers.py"
          },
          {
            "path": "src/basisbook/domain/estimation/engine.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py"
          },
          {
            "path": "src/basisbook/domain/policies/comparison_policy.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/comparison_policy.py"
          },
          {
            "path": "src/basisbook/domain/policies/claim_verification_policy.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/claim_verification_policy.py"
          }
        ],
        "formal_checks": [
          "Z3:VatRoundTrip",
          "test_input_format_and_parsers.py",
          "test_estimation_engine.py"
        ],
        "flow_steps": [
          "7종 파일 검증(PDF 422 차단)",
          "SHA-256 · SourceLocation 파싱",
          "부가세·단위·환율 정규화",
          "4종 단가 채택 · Decimal 적산",
          "주장-근거 1:1 검증 · 마크다운 출력"
        ],
        "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_input_format_and_parsers.py tests/unit/test_estimation_engine.py -v",
        "path": "docs/specs/slices/b1-parsers-estimation-and-variance.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/slices/b1-parsers-estimation-and-variance.md",
        "markdown": "# B1. 7종 결정론적 파일 파싱 · 가견적 · 다중 파일 비교 · 실적 차이\n\n<\!-- [왜] PDF·바이너리·XML·HTML을 입구에서 차단하고 CSV/TSV·JSON/JSONL/YAML·MD/TXT 7종 파일에서 좌표를 보존해 4종 단가 전략·Decimal 적산·사실 비교·주장 검증을 수행한다. -->\n<\!-- [동작] 액터(A01~A05, A11~A12)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->\n<\!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_input_format_and_parsers.py tests/unit/test_estimation_engine.py -v. -->\n<\!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->\n\n> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)\n\n## 1. 슬라이스 요약 및 경계\n\n- **슬라이스 ID · 관점**: `B1` (`business`)\n- **관여 액터**: `A01~A05`, `A11~A12`\n- **연관 유즈케이스**: `UC-01`, `UC-02`, `UC-03`, `UC-04`, `UC-05`, `UC-11`, `UC-15`, `UC-31`, `UC-55`\n- **API / 진입 경로**: `/api/v1/formats/validate`, `/api/v1/estimates/from-file`, `/api/v1/estimates/compare-files`, `/api/v1/facts/compare`, `/api/v1/claims/verify`, `/api/v1/estimates/variance`\n- **핵심 요약**: PDF·바이너리·XML·HTML을 입구에서 차단하고 CSV/TSV·JSON/JSONL/YAML·MD/TXT 7종 파일에서 좌표를 보존해 4종 단가 전략·Decimal 적산·사실 비교·주장 검증을 수행한다.\n\n## 2. 5단계 실행 흐름\n\n1. 7종 파일 검증(PDF 422 차단)\n2. SHA-256 · SourceLocation 파싱\n3. 부가세·단위·환율 정규화\n4. 4종 단가 채택 · Decimal 적산\n5. 주장-근거 1:1 검증 · 마크다운 출력\n\n## 3. 핵심 진입 코드 파일\n\n- [`src/basisbook/domain/policies/input_format_policy.py`](../../../src/basisbook/domain/policies/input_format_policy.py)\n- [`src/basisbook/domain/ingestion/deterministic_parsers.py`](../../../src/basisbook/domain/ingestion/deterministic_parsers.py)\n- [`src/basisbook/domain/estimation/engine.py`](../../../src/basisbook/domain/estimation/engine.py)\n- [`src/basisbook/domain/policies/comparison_policy.py`](../../../src/basisbook/domain/policies/comparison_policy.py)\n- [`src/basisbook/domain/policies/claim_verification_policy.py`](../../../src/basisbook/domain/policies/claim_verification_policy.py)\n\n## 4. 정형 검증 · 테스트 근거 및 재현 명령\n\n- `Z3:VatRoundTrip`\n- `test_input_format_and_parsers.py`\n- `test_estimation_engine.py`\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_input_format_and_parsers.py tests/unit/test_estimation_engine.py -v\n```",
        "mermaid_svg_paths": []
      },
      {
        "id": "B2",
        "slug": "b2-taxonomy-and-knapsack-budget",
        "viewpoint": "business",
        "title": "B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화",
        "summary": "호텔·사무/IT·액티비티·금융(OPEX 26종)과 실내건축 10대 공종(CAPEX)을 분리하고 증빙 없는 P0 요청을 자동 강등한 뒤 다중 선택 배낭 DP로 전역 최적 예산을 도출한다.",
        "actors": [
          "A01~A05",
          "A06~A08"
        ],
        "use_cases": [
          "UC-06",
          "UC-07",
          "UC-08",
          "UC-16",
          "UC-17",
          "UC-34",
          "UC-38",
          "UC-39",
          "UC-40"
        ],
        "routes": [
          "/api/v1/taxonomy/catalog",
          "/api/v1/procurement/classify",
          "/api/v1/budget/optimize"
        ],
        "code_files": [
          {
            "path": "src/basisbook/domain/expenditure_taxonomy/catalog.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/expenditure_taxonomy/catalog.py"
          },
          {
            "path": "src/basisbook/domain/expenditure_taxonomy/classifier.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/expenditure_taxonomy/classifier.py"
          },
          {
            "path": "src/basisbook/domain/budget_optimizer/optimizer.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/budget_optimizer/optimizer.py"
          }
        ],
        "formal_checks": [
          "Brute-Force MCKP Global Optimum Parity",
          "test_expenditure_taxonomy.py"
        ],
        "flow_steps": [
          "구매 요청 수신",
          "36종 사전 OPEX/CAPEX 분리",
          "P0 증빙 심사 · 미증빙 P1 강등",
          "P0 바닥 예산 선배정",
          "잔여 예산 다중 선택 배낭 DP 최적화"
        ],
        "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py tests/unit/test_hotel_budget_and_remodeling.py -v",
        "path": "docs/specs/slices/b2-taxonomy-and-knapsack-budget.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/slices/b2-taxonomy-and-knapsack-budget.md",
        "markdown": "# B2. 전사 36종 지출 분류(OPEX/CAPEX) · P0/P1 다중 선택 배낭 최적화\n\n<\!-- [왜] 호텔·사무/IT·액티비티·금융(OPEX 26종)과 실내건축 10대 공종(CAPEX)을 분리하고 증빙 없는 P0 요청을 자동 강등한 뒤 다중 선택 배낭 DP로 전역 최적 예산을 도출한다. -->\n<\!-- [동작] 액터(A01~A05, A06~A08)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->\n<\!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py tests/unit/test_hotel_budget_and_remodeling.py -v. -->\n<\!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->\n\n> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)\n\n## 1. 슬라이스 요약 및 경계\n\n- **슬라이스 ID · 관점**: `B2` (`business`)\n- **관여 액터**: `A01~A05`, `A06~A08`\n- **연관 유즈케이스**: `UC-06`, `UC-07`, `UC-08`, `UC-16`, `UC-17`, `UC-34`, `UC-38`, `UC-39`, `UC-40`\n- **API / 진입 경로**: `/api/v1/taxonomy/catalog`, `/api/v1/procurement/classify`, `/api/v1/budget/optimize`\n- **핵심 요약**: 호텔·사무/IT·액티비티·금융(OPEX 26종)과 실내건축 10대 공종(CAPEX)을 분리하고 증빙 없는 P0 요청을 자동 강등한 뒤 다중 선택 배낭 DP로 전역 최적 예산을 도출한다.\n\n## 2. 5단계 실행 흐름\n\n1. 구매 요청 수신\n2. 36종 사전 OPEX/CAPEX 분리\n3. P0 증빙 심사 · 미증빙 P1 강등\n4. P0 바닥 예산 선배정\n5. 잔여 예산 다중 선택 배낭 DP 최적화\n\n## 3. 핵심 진입 코드 파일\n\n- [`src/basisbook/domain/expenditure_taxonomy/catalog.py`](../../../src/basisbook/domain/expenditure_taxonomy/catalog.py)\n- [`src/basisbook/domain/expenditure_taxonomy/classifier.py`](../../../src/basisbook/domain/expenditure_taxonomy/classifier.py)\n- [`src/basisbook/domain/budget_optimizer/optimizer.py`](../../../src/basisbook/domain/budget_optimizer/optimizer.py)\n\n## 4. 정형 검증 · 테스트 근거 및 재현 명령\n\n- `Brute-Force MCKP Global Optimum Parity`\n- `test_expenditure_taxonomy.py`\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py tests/unit/test_hotel_budget_and_remodeling.py -v\n```",
        "mermaid_svg_paths": []
      },
      {
        "id": "B3",
        "slug": "b3-hotel-operations-and-remodeling",
        "viewpoint": "business",
        "title": "B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가",
        "summary": "USALI 12판 기준 월간 호텔 운영 가견적, 동적 SQLite 4대보험 요율 주입, 야간 50% 가산, 린넨 3~5 PAR, 등급보류·레지오넬라 감사 및 리모델링 일위대가를 산출한다.",
        "actors": [
          "A01~A05",
          "A06~A08"
        ],
        "use_cases": [
          "UC-09",
          "UC-10",
          "UC-13",
          "UC-14",
          "UC-32",
          "UC-33",
          "UC-35",
          "UC-36",
          "UC-37"
        ],
        "routes": [
          "/api/v1/hotel/operations/estimate",
          "/api/v1/hotel/operations/stabilized-noi",
          "/api/v1/remodeling/overhead-and-license-audit"
        ],
        "code_files": [
          {
            "path": "src/basisbook/domain/hotel_operations/engine.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/hotel_operations/engine.py"
          },
          {
            "path": "src/basisbook/domain/hotel_operations/standards_2026.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/hotel_operations/standards_2026.py"
          },
          {
            "path": "src/basisbook/domain/remodeling/composite_unit_price.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling/composite_unit_price.py"
          },
          {
            "path": "src/basisbook/domain/remodeling/korea_public_rates.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling/korea_public_rates.py"
          }
        ],
        "formal_checks": [
          "test_hotel_operations_engine.py",
          "test_hotel_budget_and_remodeling.py"
        ],
        "flow_steps": [
          "활성 SQLite 기준 팩 조회",
          "최저임금·4대보험·야간 50% 산출",
          "USALI 12판 부서별 손익 집계",
          "등급보류·레지오넬라 P0 경보",
          "리모델링 일위대가·휴업 기회비용 산출"
        ],
        "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_hotel_operations_engine.py -v",
        "path": "docs/specs/slices/b3-hotel-operations-and-remodeling.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/slices/b3-hotel-operations-and-remodeling.md",
        "markdown": "# B3. 호텔 월간 운영(USALI 12판 · 2027 기준 팩) · 실내건축 일위대가\n\n<\!-- [왜] USALI 12판 기준 월간 호텔 운영 가견적, 동적 SQLite 4대보험 요율 주입, 야간 50% 가산, 린넨 3~5 PAR, 등급보류·레지오넬라 감사 및 리모델링 일위대가를 산출한다. -->\n<\!-- [동작] 액터(A01~A05, A06~A08)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->\n<\!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_hotel_operations_engine.py -v. -->\n<\!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->\n\n> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)\n\n## 1. 슬라이스 요약 및 경계\n\n- **슬라이스 ID · 관점**: `B3` (`business`)\n- **관여 액터**: `A01~A05`, `A06~A08`\n- **연관 유즈케이스**: `UC-09`, `UC-10`, `UC-13`, `UC-14`, `UC-32`, `UC-33`, `UC-35`, `UC-36`, `UC-37`\n- **API / 진입 경로**: `/api/v1/hotel/operations/estimate`, `/api/v1/hotel/operations/stabilized-noi`, `/api/v1/remodeling/overhead-and-license-audit`\n- **핵심 요약**: USALI 12판 기준 월간 호텔 운영 가견적, 동적 SQLite 4대보험 요율 주입, 야간 50% 가산, 린넨 3~5 PAR, 등급보류·레지오넬라 감사 및 리모델링 일위대가를 산출한다.\n\n## 2. 5단계 실행 흐름\n\n1. 활성 SQLite 기준 팩 조회\n2. 최저임금·4대보험·야간 50% 산출\n3. USALI 12판 부서별 손익 집계\n4. 등급보류·레지오넬라 P0 경보\n5. 리모델링 일위대가·휴업 기회비용 산출\n\n## 3. 핵심 진입 코드 파일\n\n- [`src/basisbook/domain/hotel_operations/engine.py`](../../../src/basisbook/domain/hotel_operations/engine.py)\n- [`src/basisbook/domain/hotel_operations/standards_2026.py`](../../../src/basisbook/domain/hotel_operations/standards_2026.py)\n- [`src/basisbook/domain/remodeling/composite_unit_price.py`](../../../src/basisbook/domain/remodeling/composite_unit_price.py)\n- [`src/basisbook/domain/remodeling/korea_public_rates.py`](../../../src/basisbook/domain/remodeling/korea_public_rates.py)\n\n## 4. 정형 검증 · 테스트 근거 및 재현 명령\n\n- `test_hotel_operations_engine.py`\n- `test_hotel_budget_and_remodeling.py`\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_hotel_operations_engine.py -v\n```",
        "mermaid_svg_paths": []
      },
      {
        "id": "B4",
        "slug": "b4-commerce-pet-wellness-and-venues",
        "viewpoint": "business",
        "title": "B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들",
        "summary": "화장품·의류·음료·주류·케이크·반려동물·웰니스 10군 상품과 연계 장소 8군 × 4속성의 K-IFRS 1115 매출 인식, 동물용 의약품·의료 표방·비전통주 배송·우천 대체 차단을 판정한다.",
        "actors": [
          "A15~A17",
          "A09~A10"
        ],
        "use_cases": [
          "UC-12",
          "UC-56",
          "UC-57",
          "UC-58",
          "UC-59",
          "UC-60",
          "UC-61",
          "UC-62",
          "UC-63",
          "UC-64",
          "UC-65"
        ],
        "routes": [
          "/api/v1/commerce/catalog",
          "/api/v1/commerce/merchandise/estimate",
          "/api/v1/commerce/bundle/estimate",
          "/api/v1/partners/supplier-compare"
        ],
        "code_files": [
          {
            "path": "src/basisbook/domain/commerce/catalog.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/catalog.py"
          },
          {
            "path": "src/basisbook/domain/commerce/engine.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py"
          },
          {
            "path": "src/basisbook/domain/partner_packages/engine.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/partner_packages/engine.py"
          }
        ],
        "formal_checks": [
          "Alloy 6 (9/9 UNSAT + 1/1 SAT)",
          "TLA+ TLC (1,600 states)",
          "Z3 (AgentConservation/LandedCost)",
          "4,096 Exhaustive Matrix"
        ],
        "flow_steps": [
          "상품 10군·장소 8군 입력",
          "주류·동물약·의료표방 Fail-Closed",
          "실외 기상·우천 대체 검증",
          "K-IFRS 1115 본인/대리인 정산",
          "고객 번들·파트너 지급액 산출"
        ],
        "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
        "path": "docs/specs/slices/b4-commerce-pet-wellness-and-venues.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/slices/b4-commerce-pet-wellness-and-venues.md",
        "markdown": "# B4. 전 품목 커머스(반려동물 CM-09 · 웰니스 CM-10) · 연계 장소 8군 × 4속성 번들\n\n<\!-- [왜] 화장품·의류·음료·주류·케이크·반려동물·웰니스 10군 상품과 연계 장소 8군 × 4속성의 K-IFRS 1115 매출 인식, 동물용 의약품·의료 표방·비전통주 배송·우천 대체 차단을 판정한다. -->\n<\!-- [동작] 액터(A15~A17, A09~A10)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->\n<\!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v. -->\n<\!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->\n\n> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)\n\n## 1. 슬라이스 요약 및 경계\n\n- **슬라이스 ID · 관점**: `B4` (`business`)\n- **관여 액터**: `A15~A17`, `A09~A10`\n- **연관 유즈케이스**: `UC-12`, `UC-56`, `UC-57`, `UC-58`, `UC-59`, `UC-60`, `UC-61`, `UC-62`, `UC-63`, `UC-64`, `UC-65`\n- **API / 진입 경로**: `/api/v1/commerce/catalog`, `/api/v1/commerce/merchandise/estimate`, `/api/v1/commerce/bundle/estimate`, `/api/v1/partners/supplier-compare`\n- **핵심 요약**: 화장품·의류·음료·주류·케이크·반려동물·웰니스 10군 상품과 연계 장소 8군 × 4속성의 K-IFRS 1115 매출 인식, 동물용 의약품·의료 표방·비전통주 배송·우천 대체 차단을 판정한다.\n\n## 2. 5단계 실행 흐름\n\n1. 상품 10군·장소 8군 입력\n2. 주류·동물약·의료표방 Fail-Closed\n3. 실외 기상·우천 대체 검증\n4. K-IFRS 1115 본인/대리인 정산\n5. 고객 번들·파트너 지급액 산출\n\n## 3. 핵심 진입 코드 파일\n\n- [`src/basisbook/domain/commerce/catalog.py`](../../../src/basisbook/domain/commerce/catalog.py)\n- [`src/basisbook/domain/commerce/engine.py`](../../../src/basisbook/domain/commerce/engine.py)\n- [`src/basisbook/domain/partner_packages/engine.py`](../../../src/basisbook/domain/partner_packages/engine.py)\n\n## 4. 정형 검증 · 테스트 근거 및 재현 명령\n\n- `Alloy 6 (9/9 UNSAT + 1/1 SAT)`\n- `TLA+ TLC (1,600 states)`\n- `Z3 (AgentConservation/LandedCost)`\n- `4,096 Exhaustive Matrix`\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v\n```",
        "mermaid_svg_paths": []
      },
      {
        "id": "B5",
        "slug": "b5-enterprise-hr-facility-permit-finance-tax-dd",
        "viewpoint": "business",
        "title": "B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장",
        "summary": "2026~33 연금·통상임금, 6대 법정안전·ISO 55001, 신축/리모델링 인허가·동적 지자체 조례, 보험·관광기금, 9종 가치평가, 한국 5대 세목·K-IFRS 8종 브리지, 인수실사 및 감사 원장을 통합 제공한다.",
        "actors": [
          "A06~A08",
          "A09~A10",
          "A11~A12"
        ],
        "use_cases": [
          "UC-18",
          "UC-26",
          "UC-41",
          "UC-48",
          "UC-50",
          "UC-52",
          "UC-54"
        ],
        "routes": [
          "/api/v1/labor/payroll-projection",
          "/api/v1/facility/lifecycle-cost",
          "/api/v1/permitting/regional-ordinance",
          "/api/v1/treasury/tourism-fund",
          "/api/v1/valuation/simulate",
          "/api/v1/tax/five-taxes",
          "/api/v1/acquisition/due-diligence",
          "/api/v1/audit/evidence-hashes"
        ],
        "code_files": [
          {
            "path": "src/basisbook/domain/labor_hr_kr/payroll.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/labor_hr_kr/payroll.py"
          },
          {
            "path": "src/basisbook/domain/facility_mgmt/statutory_and_energy.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/facility_mgmt/statutory_and_energy.py"
          },
          {
            "path": "src/basisbook/domain/remodeling_permit/ordinance_and_audit.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling_permit/ordinance_and_audit.py"
          },
          {
            "path": "src/basisbook/domain/valuation/engine.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/valuation/engine.py"
          },
          {
            "path": "src/basisbook/domain/tax_accounting_kr/taxes.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/tax_accounting_kr/taxes.py"
          },
          {
            "path": "src/basisbook/domain/acquisition_dd/engine.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/acquisition_dd/engine.py"
          },
          {
            "path": "src/basisbook/domain/audit_ledger/engine.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/audit_ledger/engine.py"
          }
        ],
        "formal_checks": [
          "Z3 (RefinancingTripleConstraint/MinimumTaxGate/TourismFundCapSplit)",
          "test_stage2_field_domains.py",
          "test_stage3_finance_and_audit.py"
        ],
        "flow_steps": [
          "도메인별 2027 기준 팩 로드",
          "노무·시설·인허가·조례 산출",
          "자금·가치평가·5대 세목·K-IFRS 계산",
          "인수실사 종합 패키지 집계",
          "비식별 SHA-256 감사 해시 원장 기록"
        ],
        "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py tests/unit/test_stage3_finance_and_audit.py -v",
        "path": "docs/specs/slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/slices/b5-enterprise-hr-facility-permit-finance-tax-dd.md",
        "markdown": "# B5. 현장 노무·시설·인허가/조례 · 자금·가치평가·한국 5대 세목·인수실사·감사원장\n\n<\!-- [왜] 2026~33 연금·통상임금, 6대 법정안전·ISO 55001, 신축/리모델링 인허가·동적 지자체 조례, 보험·관광기금, 9종 가치평가, 한국 5대 세목·K-IFRS 8종 브리지, 인수실사 및 감사 원장을 통합 제공한다. -->\n<\!-- [동작] 액터(A06~A08, A09~A10, A11~A12)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->\n<\!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py tests/unit/test_stage3_finance_and_audit.py -v. -->\n<\!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->\n\n> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)\n\n## 1. 슬라이스 요약 및 경계\n\n- **슬라이스 ID · 관점**: `B5` (`business`)\n- **관여 액터**: `A06~A08`, `A09~A10`, `A11~A12`\n- **연관 유즈케이스**: `UC-18`, `UC-26`, `UC-41`, `UC-48`, `UC-50`, `UC-52`, `UC-54`\n- **API / 진입 경로**: `/api/v1/labor/payroll-projection`, `/api/v1/facility/lifecycle-cost`, `/api/v1/permitting/regional-ordinance`, `/api/v1/treasury/tourism-fund`, `/api/v1/valuation/simulate`, `/api/v1/tax/five-taxes`, `/api/v1/acquisition/due-diligence`, `/api/v1/audit/evidence-hashes`\n- **핵심 요약**: 2026~33 연금·통상임금, 6대 법정안전·ISO 55001, 신축/리모델링 인허가·동적 지자체 조례, 보험·관광기금, 9종 가치평가, 한국 5대 세목·K-IFRS 8종 브리지, 인수실사 및 감사 원장을 통합 제공한다.\n\n## 2. 5단계 실행 흐름\n\n1. 도메인별 2027 기준 팩 로드\n2. 노무·시설·인허가·조례 산출\n3. 자금·가치평가·5대 세목·K-IFRS 계산\n4. 인수실사 종합 패키지 집계\n5. 비식별 SHA-256 감사 해시 원장 기록\n\n## 3. 핵심 진입 코드 파일\n\n- [`src/basisbook/domain/labor_hr_kr/payroll.py`](../../../src/basisbook/domain/labor_hr_kr/payroll.py)\n- [`src/basisbook/domain/facility_mgmt/statutory_and_energy.py`](../../../src/basisbook/domain/facility_mgmt/statutory_and_energy.py)\n- [`src/basisbook/domain/remodeling_permit/ordinance_and_audit.py`](../../../src/basisbook/domain/remodeling_permit/ordinance_and_audit.py)\n- [`src/basisbook/domain/valuation/engine.py`](../../../src/basisbook/domain/valuation/engine.py)\n- [`src/basisbook/domain/tax_accounting_kr/taxes.py`](../../../src/basisbook/domain/tax_accounting_kr/taxes.py)\n- [`src/basisbook/domain/acquisition_dd/engine.py`](../../../src/basisbook/domain/acquisition_dd/engine.py)\n- [`src/basisbook/domain/audit_ledger/engine.py`](../../../src/basisbook/domain/audit_ledger/engine.py)\n\n## 4. 정형 검증 · 테스트 근거 및 재현 명령\n\n- `Z3 (RefinancingTripleConstraint/MinimumTaxGate/TourismFundCapSplit)`\n- `test_stage2_field_domains.py`\n- `test_stage3_finance_and_audit.py`\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py tests/unit/test_stage3_finance_and_audit.py -v\n```",
        "mermaid_svg_paths": []
      },
      {
        "id": "R1",
        "slug": "r1-fastapi-defense-sqlite-and-openapi",
        "viewpoint": "runtime_data",
        "title": "R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약",
        "summary": "413 본문 상한 -> 429 3등급 속도 제한 -> 401 선택 Bearer -> 428 사전 고지 -> 422 개인정보·PDF 비반사 차단 미들웨어와 SQLite WAL v1->v2 마이그레이션, 시나리오 A/B 비교, OpenAPI 3.1 호환 게이트를 통합한다.",
        "actors": [
          "A01~A05",
          "A11~A12",
          "A15~A17"
        ],
        "use_cases": [
          "UC-27",
          "UC-28",
          "UC-53",
          "UC-54"
        ],
        "routes": [
          "/health",
          "/api/v1/capabilities",
          "/api/v1/history/calculations",
          "/api/v1/history/compare",
          "/api/v1/ref-packs"
        ],
        "code_files": [
          {
            "path": "src/basisbook/api/app.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/api/app.py"
          },
          {
            "path": "src/basisbook/api/security.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/api/security.py"
          },
          {
            "path": "src/basisbook/storage/sqlite_store.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/storage/sqlite_store.py"
          },
          {
            "path": "src/basisbook/cli.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/cli.py"
          },
          {
            "path": "contracts/openapi/basisbook-v1.openapi.json",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/contracts/openapi/basisbook-v1.openapi.json"
          }
        ],
        "formal_checks": [
          "check_openapi_compat.py (55 paths)",
          "test_api_security.py",
          "test_local_sqlite_storage.py",
          "test_api_http_integration.py"
        ],
        "flow_steps": [
          "HTTP 413/429/401/428/422 방어 필터",
          "활성 SQLite 기준 팩 조회",
          "순수 도메인 Decimal 계산",
          "ComplianceGuardedArtifact 포장",
          "SQLite 이력·SHA-256 해시 체인 영속 저장"
        ],
        "verify_command": "make test-integration-api && make check-openapi-compat",
        "path": "docs/specs/slices/r1-fastapi-defense-sqlite-and-openapi.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/slices/r1-fastapi-defense-sqlite-and-openapi.md",
        "markdown": "# R1. FastAPI 5단계 입구 방어선 · 로컬 SQLite 3 (v2) · OpenAPI 3.1 계약\n\n<\!-- [왜] 413 본문 상한 -> 429 3등급 속도 제한 -> 401 선택 Bearer -> 428 사전 고지 -> 422 개인정보·PDF 비반사 차단 미들웨어와 SQLite WAL v1->v2 마이그레이션, 시나리오 A/B 비교, OpenAPI 3.1 호환 게이트를 통합한다. -->\n<\!-- [동작] 액터(A01~A05, A11~A12, A15~A17)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->\n<\!-- [확인] make test-integration-api && make check-openapi-compat. -->\n<\!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->\n\n> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)\n\n## 1. 슬라이스 요약 및 경계\n\n- **슬라이스 ID · 관점**: `R1` (`runtime_data`)\n- **관여 액터**: `A01~A05`, `A11~A12`, `A15~A17`\n- **연관 유즈케이스**: `UC-27`, `UC-28`, `UC-53`, `UC-54`\n- **API / 진입 경로**: `/health`, `/api/v1/capabilities`, `/api/v1/history/calculations`, `/api/v1/history/compare`, `/api/v1/ref-packs`\n- **핵심 요약**: 413 본문 상한 -> 429 3등급 속도 제한 -> 401 선택 Bearer -> 428 사전 고지 -> 422 개인정보·PDF 비반사 차단 미들웨어와 SQLite WAL v1->v2 마이그레이션, 시나리오 A/B 비교, OpenAPI 3.1 호환 게이트를 통합한다.\n\n## 2. 5단계 실행 흐름\n\n1. HTTP 413/429/401/428/422 방어 필터\n2. 활성 SQLite 기준 팩 조회\n3. 순수 도메인 Decimal 계산\n4. ComplianceGuardedArtifact 포장\n5. SQLite 이력·SHA-256 해시 체인 영속 저장\n\n## 3. 핵심 진입 코드 파일\n\n- [`src/basisbook/api/app.py`](../../../src/basisbook/api/app.py)\n- [`src/basisbook/api/security.py`](../../../src/basisbook/api/security.py)\n- [`src/basisbook/storage/sqlite_store.py`](../../../src/basisbook/storage/sqlite_store.py)\n- [`src/basisbook/cli.py`](../../../src/basisbook/cli.py)\n- [`contracts/openapi/basisbook-v1.openapi.json`](../../../contracts/openapi/basisbook-v1.openapi.json)\n\n## 4. 정형 검증 · 테스트 근거 및 재현 명령\n\n- `check_openapi_compat.py (55 paths)`\n- `test_api_security.py`\n- `test_local_sqlite_storage.py`\n- `test_api_http_integration.py`\n\n```bash\nmake test-integration-api && make check-openapi-compat\n```",
        "mermaid_svg_paths": []
      },
      {
        "id": "R2",
        "slug": "r2-role-workspaces-and-chrome-e2e",
        "viewpoint": "runtime_data",
        "title": "R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E",
        "summary": "빌드 도구와 외부 CDN 없이 로컬 FastAPI가 직접 서빙하는 5개 역할 분리 워크스페이스(제로-인라인 CSP, 구조화 입력 행 빌더, 다중 파일 업로드, 시나리오 A/B 비교, 전문가 검토용 인쇄)와 실제 Headless Chrome CDP E2E를 연결한다.",
        "actors": [
          "A15~A17",
          "A01~A05",
          "A11~A12"
        ],
        "use_cases": [
          "UC-66",
          "UC-67",
          "UC-68",
          "UC-69"
        ],
        "routes": [
          "/hub",
          "/shop",
          "/ops",
          "/partner",
          "/audit"
        ],
        "code_files": [
          {
            "path": "src/basisbook/web/hub.html",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/web/hub.html"
          },
          {
            "path": "src/basisbook/web/shop.html",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/web/shop.html"
          },
          {
            "path": "src/basisbook/web/ops.html",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/web/ops.html"
          },
          {
            "path": "src/basisbook/web/partner.html",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/web/partner.html"
          },
          {
            "path": "src/basisbook/web/audit.html",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/web/audit.html"
          },
          {
            "path": "src/basisbook/web/workspace.js",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/web/workspace.js"
          },
          {
            "path": "src/basisbook/web/styles.css",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/web/styles.css"
          },
          {
            "path": "tests/e2e/test_workspaces_browser_e2e.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/tests/e2e/test_workspaces_browser_e2e.py"
          }
        ],
        "formal_checks": [
          "test_workspaces_browser_e2e.py (0 console/HTTP errors)",
          "check_web_bundle_budget.py (<= 70 KiB)"
        ],
        "flow_steps": [
          "/hub 로컬 SQLite 상태 대시보드",
          "역할 분리 진입(/shop·/ops·/partner·/audit)",
          "구조화 폼·다중 파일·한글 시나리오명 전송",
          "무-innerHTML 순수 DOM 렌더링 · JSON/MD 내보내기",
          "전문가 검토용 @media print · Chrome E2E 검증"
        ],
        "verify_command": "make check-web-bundle-budget && make test-e2e-browser",
        "path": "docs/specs/slices/r2-role-workspaces-and-chrome-e2e.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/slices/r2-role-workspaces-and-chrome-e2e.md",
        "markdown": "# R2. 5대 역할별 로컬 웹 워크스페이스 (/hub·/shop·/ops·/partner·/audit) · Chrome E2E\n\n<\!-- [왜] 빌드 도구와 외부 CDN 없이 로컬 FastAPI가 직접 서빙하는 5개 역할 분리 워크스페이스(제로-인라인 CSP, 구조화 입력 행 빌더, 다중 파일 업로드, 시나리오 A/B 비교, 전문가 검토용 인쇄)와 실제 Headless Chrome CDP E2E를 연결한다. -->\n<\!-- [동작] 액터(A15~A17, A01~A05, A11~A12)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->\n<\!-- [확인] make check-web-bundle-budget && make test-e2e-browser. -->\n<\!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->\n\n> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)\n\n## 1. 슬라이스 요약 및 경계\n\n- **슬라이스 ID · 관점**: `R2` (`runtime_data`)\n- **관여 액터**: `A15~A17`, `A01~A05`, `A11~A12`\n- **연관 유즈케이스**: `UC-66`, `UC-67`, `UC-68`, `UC-69`\n- **API / 진입 경로**: `/hub`, `/shop`, `/ops`, `/partner`, `/audit`\n- **핵심 요약**: 빌드 도구와 외부 CDN 없이 로컬 FastAPI가 직접 서빙하는 5개 역할 분리 워크스페이스(제로-인라인 CSP, 구조화 입력 행 빌더, 다중 파일 업로드, 시나리오 A/B 비교, 전문가 검토용 인쇄)와 실제 Headless Chrome CDP E2E를 연결한다.\n\n## 2. 5단계 실행 흐름\n\n1. /hub 로컬 SQLite 상태 대시보드\n2. 역할 분리 진입(/shop·/ops·/partner·/audit)\n3. 구조화 폼·다중 파일·한글 시나리오명 전송\n4. 무-innerHTML 순수 DOM 렌더링 · JSON/MD 내보내기\n5. 전문가 검토용 @media print · Chrome E2E 검증\n\n## 3. 핵심 진입 코드 파일\n\n- [`src/basisbook/web/hub.html`](../../../src/basisbook/web/hub.html)\n- [`src/basisbook/web/shop.html`](../../../src/basisbook/web/shop.html)\n- [`src/basisbook/web/ops.html`](../../../src/basisbook/web/ops.html)\n- [`src/basisbook/web/partner.html`](../../../src/basisbook/web/partner.html)\n- [`src/basisbook/web/audit.html`](../../../src/basisbook/web/audit.html)\n- [`src/basisbook/web/workspace.js`](../../../src/basisbook/web/workspace.js)\n- [`src/basisbook/web/styles.css`](../../../src/basisbook/web/styles.css)\n- [`tests/e2e/test_workspaces_browser_e2e.py`](../../../tests/e2e/test_workspaces_browser_e2e.py)\n\n## 4. 정형 검증 · 테스트 근거 및 재현 명령\n\n- `test_workspaces_browser_e2e.py (0 console/HTTP errors)`\n- `check_web_bundle_budget.py (<= 70 KiB)`\n\n```bash\nmake check-web-bundle-budget && make test-e2e-browser\n```",
        "mermaid_svg_paths": []
      },
      {
        "id": "O1",
        "slug": "o1-ci-ssot-security-and-formal-gates",
        "viewpoint": "operations_cicd",
        "title": "O1. 무우회 CI · Code-as-SSOT 양방향 잠금 · 보안 · 정형 검증 게이트",
        "summary": "source-header, ruff, pyright, coverage(>=80%), OpenAPI 3.1 호환, 번들 예산, Headless Chrome E2E, 69+8 유즈케이스 AST 잠금, 25장 Mermaid SVG, 저작권 4등급, MIT SPDX, Gitleaks/Trivy/Checkov/CodeQL을 무우회로 강제한다.",
        "actors": [
          "A13~A14",
          "A11~A12"
        ],
        "use_cases": [
          "OPS-01",
          "OPS-02",
          "OPS-03",
          "OPS-08"
        ],
        "routes": [],
        "code_files": [
          {
            "path": ".github/workflows/ci.yml",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/.github/workflows/ci.yml"
          },
          {
            "path": ".github/workflows/security.yml",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/.github/workflows/security.yml"
          },
          {
            "path": "scripts/sync_use_cases.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/scripts/sync_use_cases.py"
          },
          {
            "path": "scripts/render_mermaid_diagrams.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/scripts/render_mermaid_diagrams.py"
          },
          {
            "path": "scripts/verify_formal_specs.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/scripts/verify_formal_specs.py"
          },
          {
            "path": "scripts/check_license_policy.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/scripts/check_license_policy.py"
          }
        ],
        "formal_checks": [
          "docsync check --strict",
          "build_site.py --check --strict",
          "pyright 0 errors",
          "ruff 0 errors"
        ],
        "flow_steps": [
          "pre-commit source-header · pre-push 검증",
          "ruff · pyright · coverage >= 80%",
          "OpenAPI · 번들 예산 · Chrome E2E",
          "유즈케이스 AST · Mermaid · docsync · 사이트",
          "Gitleaks · Trivy · Checkov · MIT SPDX 통과"
        ],
        "verify_command": "make verify-gates-and-tests && make lint-typecheck-pyright && make scan-secrets-gitleaks",
        "path": "docs/specs/slices/o1-ci-ssot-security-and-formal-gates.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/slices/o1-ci-ssot-security-and-formal-gates.md",
        "markdown": "# O1. 무우회 CI · Code-as-SSOT 양방향 잠금 · 보안 · 정형 검증 게이트\n\n<\!-- [왜] source-header, ruff, pyright, coverage(>=80%), OpenAPI 3.1 호환, 번들 예산, Headless Chrome E2E, 69+8 유즈케이스 AST 잠금, 25장 Mermaid SVG, 저작권 4등급, MIT SPDX, Gitleaks/Trivy/Checkov/CodeQL을 무우회로 강제한다. -->\n<\!-- [동작] 액터(A13~A14, A11~A12)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->\n<\!-- [확인] make verify-gates-and-tests && make lint-typecheck-pyright && make scan-secrets-gitleaks. -->\n<\!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->\n\n> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)\n\n## 1. 슬라이스 요약 및 경계\n\n- **슬라이스 ID · 관점**: `O1` (`operations_cicd`)\n- **관여 액터**: `A13~A14`, `A11~A12`\n- **연관 유즈케이스**: `OPS-01`, `OPS-02`, `OPS-03`, `OPS-08`\n- **API / 진입 경로**: 백엔드·운영 CLI 및 워크플로 전용 (HTTP 라우트 없음)\n- **핵심 요약**: source-header, ruff, pyright, coverage(>=80%), OpenAPI 3.1 호환, 번들 예산, Headless Chrome E2E, 69+8 유즈케이스 AST 잠금, 25장 Mermaid SVG, 저작권 4등급, MIT SPDX, Gitleaks/Trivy/Checkov/CodeQL을 무우회로 강제한다.\n\n## 2. 5단계 실행 흐름\n\n1. pre-commit source-header · pre-push 검증\n2. ruff · pyright · coverage >= 80%\n3. OpenAPI · 번들 예산 · Chrome E2E\n4. 유즈케이스 AST · Mermaid · docsync · 사이트\n5. Gitleaks · Trivy · Checkov · MIT SPDX 통과\n\n## 3. 핵심 진입 코드 파일\n\n- [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml)\n- [`.github/workflows/security.yml`](../../../.github/workflows/security.yml)\n- [`scripts/sync_use_cases.py`](../../../scripts/sync_use_cases.py)\n- [`scripts/render_mermaid_diagrams.py`](../../../scripts/render_mermaid_diagrams.py)\n- [`scripts/verify_formal_specs.py`](../../../scripts/verify_formal_specs.py)\n- [`scripts/check_license_policy.py`](../../../scripts/check_license_policy.py)\n\n## 4. 정형 검증 · 테스트 근거 및 재현 명령\n\n- `docsync check --strict`\n- `build_site.py --check --strict`\n- `pyright 0 errors`\n- `ruff 0 errors`\n\n```bash\nmake verify-gates-and-tests && make lint-typecheck-pyright && make scan-secrets-gitleaks\n```",
        "mermaid_svg_paths": []
      },
      {
        "id": "O2",
        "slug": "o2-terraform-cost-guard-and-dual-tag-rollback",
        "viewpoint": "operations_cicd",
        "title": "O2. 로컬 전용 런처 · Tier 0 $10 비용 가드 · 이중 서명 태그 롤백",
        "summary": "기본 실행은 로컬 127.0.0.1:8000($0) 및 옵트인 macOS LaunchAgent로 유지하고, 클라우드 Terraform 구성은 월 $10 가드레일·tflint·terraform test·app-prod/infra-prod 이중 서명 태그 롤백으로 상시 무결성을 검증한다.",
        "actors": [
          "A13~A14"
        ],
        "use_cases": [
          "OPS-04",
          "OPS-05",
          "OPS-06",
          "OPS-07"
        ],
        "routes": [],
        "code_files": [
          {
            "path": "infra/terraform/check_cost_guardrails.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/infra/terraform/check_cost_guardrails.py"
          },
          {
            "path": "scripts/app_tag_rollback.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/scripts/app_tag_rollback.py"
          },
          {
            "path": "scripts/terraform_tag_rollback.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/scripts/terraform_tag_rollback.py"
          },
          {
            "path": "scripts/check_terraform_plan_safety.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/scripts/check_terraform_plan_safety.py"
          },
          {
            "path": "scripts/manage_local_launchagent.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/scripts/manage_local_launchagent.py"
          }
        ],
        "formal_checks": [
          "check_cost_guardrails.py",
          "test_ops_and_rollback.py",
          "test_manage_local_launchagent.py"
        ],
        "flow_steps": [
          "로컬 127.0.0.1:8000 기본 실행(클라우드 $0 유휴)",
          "Terraform fmt · validate · test · tflint",
          "오프라인 $10 서버리스 비용 가드",
          "app-prod-* / infra-prod-* 이중 태그 분리",
          "보호 자원 삭제 차단 · 10~20초 롤백"
        ],
        "verify_command": "make check-terraform-cost && make check-terraform-format && python3 -B -m unittest scripts/test_ops_and_rollback.py -v",
        "path": "docs/specs/slices/o2-terraform-cost-guard-and-dual-tag-rollback.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/slices/o2-terraform-cost-guard-and-dual-tag-rollback.md",
        "markdown": "# O2. 로컬 전용 런처 · Tier 0 $10 비용 가드 · 이중 서명 태그 롤백\n\n<\!-- [왜] 기본 실행은 로컬 127.0.0.1:8000($0) 및 옵트인 macOS LaunchAgent로 유지하고, 클라우드 Terraform 구성은 월 $10 가드레일·tflint·terraform test·app-prod/infra-prod 이중 서명 태그 롤백으로 상시 무결성을 검증한다. -->\n<\!-- [동작] 액터(A13~A14)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->\n<\!-- [확인] make check-terraform-cost && make check-terraform-format && python3 -B -m unittest scripts/test_ops_and_rollback.py -v. -->\n<\!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->\n\n> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)\n\n## 1. 슬라이스 요약 및 경계\n\n- **슬라이스 ID · 관점**: `O2` (`operations_cicd`)\n- **관여 액터**: `A13~A14`\n- **연관 유즈케이스**: `OPS-04`, `OPS-05`, `OPS-06`, `OPS-07`\n- **API / 진입 경로**: 백엔드·운영 CLI 및 워크플로 전용 (HTTP 라우트 없음)\n- **핵심 요약**: 기본 실행은 로컬 127.0.0.1:8000($0) 및 옵트인 macOS LaunchAgent로 유지하고, 클라우드 Terraform 구성은 월 $10 가드레일·tflint·terraform test·app-prod/infra-prod 이중 서명 태그 롤백으로 상시 무결성을 검증한다.\n\n## 2. 5단계 실행 흐름\n\n1. 로컬 127.0.0.1:8000 기본 실행(클라우드 $0 유휴)\n2. Terraform fmt · validate · test · tflint\n3. 오프라인 $10 서버리스 비용 가드\n4. app-prod-* / infra-prod-* 이중 태그 분리\n5. 보호 자원 삭제 차단 · 10~20초 롤백\n\n## 3. 핵심 진입 코드 파일\n\n- [`infra/terraform/check_cost_guardrails.py`](../../../infra/terraform/check_cost_guardrails.py)\n- [`scripts/app_tag_rollback.py`](../../../scripts/app_tag_rollback.py)\n- [`scripts/terraform_tag_rollback.py`](../../../scripts/terraform_tag_rollback.py)\n- [`scripts/check_terraform_plan_safety.py`](../../../scripts/check_terraform_plan_safety.py)\n- [`scripts/manage_local_launchagent.py`](../../../scripts/manage_local_launchagent.py)\n\n## 4. 정형 검증 · 테스트 근거 및 재현 명령\n\n- `check_cost_guardrails.py`\n- `test_ops_and_rollback.py`\n- `test_manage_local_launchagent.py`\n\n```bash\nmake check-terraform-cost && make check-terraform-format && python3 -B -m unittest scripts/test_ops_and_rollback.py -v\n```",
        "mermaid_svg_paths": []
      },
      {
        "id": "P1",
        "slug": "p1-compliance-privacy-and-regulated-professions",
        "viewpoint": "cross_cutting_policies",
        "title": "P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단",
        "summary": "감정평가·세무·회계·노무·건축·변호·수의·의료 등 15개 국가 전문자격사 법정 업역 침해를 구조적으로 차단하고 개인·신용정보와 고영향 AI 입력을 원문 비반사 HTTP 422로 거절한다.",
        "actors": [
          "A11~A12",
          "A15~A17",
          "A09~A10"
        ],
        "use_cases": [
          "UC-27",
          "UC-28",
          "UC-53"
        ],
        "routes": [
          "/api/v1/compliance/notice"
        ],
        "code_files": [
          {
            "path": "src/basisbook/domain/compliance/guard.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/compliance/guard.py"
          },
          {
            "path": "docs/legal/README.md",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/legal/README.md"
          },
          {
            "path": "docs/reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md"
          }
        ],
        "formal_checks": [
          "test_privacy_and_compliance.py",
          "Alloy:CommerceAndVenueModel"
        ],
        "flow_steps": [
          "요청 입구 개인·신용정보·고영향 AI 스캔",
          "탐지 시 원문 비반사 HTTP 422 차단",
          "X-Basisbook-Notice-Ack HTTP 428 검증",
          "15개 업역 금지명칭·면책 봉투 포장",
          "비식별 SHA-256 감사 해시 체인 기록"
        ],
        "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v",
        "path": "docs/specs/slices/p1-compliance-privacy-and-regulated-professions.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/slices/p1-compliance-privacy-and-regulated-professions.md",
        "markdown": "# P1. 15개 국가 전문자격사 면책 · 개인정보·고영향 AI HTTP 422 비반사 차단\n\n<\!-- [왜] 감정평가·세무·회계·노무·건축·변호·수의·의료 등 15개 국가 전문자격사 법정 업역 침해를 구조적으로 차단하고 개인·신용정보와 고영향 AI 입력을 원문 비반사 HTTP 422로 거절한다. -->\n<\!-- [동작] 액터(A11~A12, A15~A17, A09~A10)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->\n<\!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v. -->\n<\!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->\n\n> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)\n\n## 1. 슬라이스 요약 및 경계\n\n- **슬라이스 ID · 관점**: `P1` (`cross_cutting_policies`)\n- **관여 액터**: `A11~A12`, `A15~A17`, `A09~A10`\n- **연관 유즈케이스**: `UC-27`, `UC-28`, `UC-53`\n- **API / 진입 경로**: `/api/v1/compliance/notice`\n- **핵심 요약**: 감정평가·세무·회계·노무·건축·변호·수의·의료 등 15개 국가 전문자격사 법정 업역 침해를 구조적으로 차단하고 개인·신용정보와 고영향 AI 입력을 원문 비반사 HTTP 422로 거절한다.\n\n## 2. 5단계 실행 흐름\n\n1. 요청 입구 개인·신용정보·고영향 AI 스캔\n2. 탐지 시 원문 비반사 HTTP 422 차단\n3. X-Basisbook-Notice-Ack HTTP 428 검증\n4. 15개 업역 금지명칭·면책 봉투 포장\n5. 비식별 SHA-256 감사 해시 체인 기록\n\n## 3. 핵심 진입 코드 파일\n\n- [`src/basisbook/domain/compliance/guard.py`](../../../src/basisbook/domain/compliance/guard.py)\n- [`docs/legal/README.md`](../../../docs/legal/README.md)\n- [`docs/reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md`](../../../docs/reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md)\n\n## 4. 정형 검증 · 테스트 근거 및 재현 명령\n\n- `test_privacy_and_compliance.py`\n- `Alloy:CommerceAndVenueModel`\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v\n```",
        "mermaid_svg_paths": []
      },
      {
        "id": "P2",
        "slug": "p2-pure-core-determinism-and-python314",
        "viewpoint": "cross_cutting_policies",
        "title": "P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임",
        "summary": "src/basisbook/domain/* 22개 패키지의 외부 라이브러리 0건·형제 도메인 무교차·Decimal 고정 정밀도·64자 SHA-256 재현성과 Python 3.14(.tool-versions 3.14.11) 기준을 AST 테스트로 강제한다.",
        "actors": [
          "A13~A14",
          "A06~A08",
          "A09~A10"
        ],
        "use_cases": [
          "UC-01",
          "UC-02",
          "OPS-08"
        ],
        "routes": [],
        "code_files": [
          {
            "path": "src/basisbook/domain/models.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/models.py"
          },
          {
            "path": "src/basisbook/domain/ports/control_ports.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
          },
          {
            "path": "tests/unit/test_domain_policies.py",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_domain_policies.py"
          },
          {
            "path": "pyproject.toml",
            "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
          }
        ],
        "formal_checks": [
          "AST Pure-Core Gate (0 external imports)",
          "pyright 0 errors",
          "ruff CC <= 10"
        ],
        "flow_steps": [
          "Python 3.14 단일 런타임(.tool-versions)",
          "22개 순수 도메인 stdlib 전용 경계",
          "14개 Protocol 포트 단방향 의존성",
          "Decimal·ROUND_HALF_UP·SHA-256 결정론",
          "pyright 0오류 · 커버리지 88.91% 통과"
        ],
        "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_domain_policies.py -v && make lint-typecheck-pyright",
        "path": "docs/specs/slices/p2-pure-core-determinism-and-python314.md",
        "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/slices/p2-pure-core-determinism-and-python314.md",
        "markdown": "# P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임\n\n<\!-- [왜] src/basisbook/domain/* 22개 패키지의 외부 라이브러리 0건·형제 도메인 무교차·Decimal 고정 정밀도·64자 SHA-256 재현성과 Python 3.14(.tool-versions 3.14.11) 기준을 AST 테스트로 강제한다. -->\n<\!-- [동작] 액터(A13~A14, A06~A08, A09~A10)가 사용하는 엔드포인트·핵심 코드 파일·실행 흐름·정형 검증 및 로컬 재현 명령을 단일 수직 슬라이스 문서로 제공한다. -->\n<\!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_domain_policies.py -v && make lint-typecheck-pyright. -->\n<\!-- [한계] 본 문서는 docs/specs/slices/catalog.json 단일 정본에서 투영되며, 세부 구현 변경 시 catalog.json과 함께 갱신한다. -->\n\n> 상위 허브: [`docs/specs/slices/README.md`](README.md) · 슬라이스 정본: [`catalog.json`](catalog.json) · 전체 색인: [`docs/README.md`](../../README.md)\n\n## 1. 슬라이스 요약 및 경계\n\n- **슬라이스 ID · 관점**: `P2` (`cross_cutting_policies`)\n- **관여 액터**: `A13~A14`, `A06~A08`, `A09~A10`\n- **연관 유즈케이스**: `UC-01`, `UC-02`, `OPS-08`\n- **API / 진입 경로**: 백엔드·운영 CLI 및 워크플로 전용 (HTTP 라우트 없음)\n- **핵심 요약**: src/basisbook/domain/* 22개 패키지의 외부 라이브러리 0건·형제 도메인 무교차·Decimal 고정 정밀도·64자 SHA-256 재현성과 Python 3.14(.tool-versions 3.14.11) 기준을 AST 테스트로 강제한다.\n\n## 2. 5단계 실행 흐름\n\n1. Python 3.14 단일 런타임(.tool-versions)\n2. 22개 순수 도메인 stdlib 전용 경계\n3. 14개 Protocol 포트 단방향 의존성\n4. Decimal·ROUND_HALF_UP·SHA-256 결정론\n5. pyright 0오류 · 커버리지 88.91% 통과\n\n## 3. 핵심 진입 코드 파일\n\n- [`src/basisbook/domain/models.py`](../../../src/basisbook/domain/models.py)\n- [`src/basisbook/domain/ports/control_ports.py`](../../../src/basisbook/domain/ports/control_ports.py)\n- [`tests/unit/test_domain_policies.py`](../../../tests/unit/test_domain_policies.py)\n- [`pyproject.toml`](../../../pyproject.toml)\n\n## 4. 정형 검증 · 테스트 근거 및 재현 명령\n\n- `AST Pure-Core Gate (0 external imports)`\n- `pyright 0 errors`\n- `ruff CC <= 10`\n\n```bash\nPYTHONPATH=src python3 -B -m unittest tests/unit/test_domain_policies.py -v && make lint-typecheck-pyright\n```",
        "mermaid_svg_paths": []
      }
    ],
    "formal_guarantees": [
      {
        "id": "reverse-ast-coverage",
        "badge": "AST 양방향 100%",
        "title": "69 비즈니스 + 8 운영 유즈케이스 AST 잠금",
        "metric": "69/69 + 8/8 IMPLEMENTED · 0 drift",
        "detail": "도메인 패키지·FastAPI 라우트 역방향 100% 커버리지 및 Python 3.9/3.14 버전 무관 정규화 지문 잠금.",
        "verify_command": "make check-use-cases-and-ast"
      },
      {
        "id": "alloy-formal",
        "badge": "Alloy 6 관계 모델",
        "title": "상품 10군 × 연계 장소 8군 규제 불변식",
        "metric": "Checks 9/9 UNSAT · 0 반례",
        "detail": "비전통주 온라인 배송·동물용 의약품·의료 표방·우천 미대체 조합을 관계 논리로 전수 반증.",
        "verify_command": "make verify-formal-specs"
      },
      {
        "id": "tla-tlc-formal",
        "badge": "TLA+ TLC 3종 상태 머신",
        "title": "승인·정산 · API 멱등성 · VPC JWT 키 회전 검증",
        "metric": "31,277 고유 상태 · 0 위반",
        "detail": "승인 우회·이중 정산, Idempotency 3상태(TLC 8단계 Dirty-Read 반례 교정), VPC JWT/JWKS 3단계 회전을 TLC로 전수 검증.",
        "verify_command": "make verify-formal-specs"
      },
      {
        "id": "z3-smt-formal",
        "badge": "Z3 SMT · CI 상시 실행",
        "title": "K-IFRS 1115 · 리파이낸싱 · 취득세 산술 보존",
        "metric": "6/6 unsat · 커버리지 88.91%",
        "detail": "매 PR CI에서 Z3 SMT 6대 산술 보존식과 pyright 0오류·커버리지 80%+ 게이트를 자동 강제.",
        "verify_command": "python3 -B scripts/verify_formal_specs.py --z3-only"
      }
    ]
  },
  "openapi_operations": [
    {
      "method": "GET",
      "path": "/",
      "tag": "basisbook",
      "operation_id": "get_root__get",
      "summary": "Get Root",
      "auth_scope": "로컬 공개 · 프로브"
    },
    {
      "method": "POST",
      "path": "/api/v1/accounting/kifrs-bridge",
      "tag": "basisbook",
      "operation_id": "post_accounting_kifrs_bridge_api_v1_accounting_kifrs_bridge_post",
      "summary": "Post Accounting Kifrs Bridge",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/acquisition/due-diligence",
      "tag": "basisbook",
      "operation_id": "post_acquisition_due_diligence_api_v1_acquisition_due_diligence_post",
      "summary": "Post Acquisition Due Diligence",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "GET",
      "path": "/api/v1/audit/evidence-hashes",
      "tag": "basisbook",
      "operation_id": "get_audit_evidence_hashes_api_v1_audit_evidence_hashes_get",
      "summary": "Get Audit Evidence Hashes",
      "auth_scope": "감사 경계 (선택 Bearer · 428)"
    },
    {
      "method": "POST",
      "path": "/api/v1/budget/optimize",
      "tag": "basisbook",
      "operation_id": "post_budget_optimize_api_v1_budget_optimize_post",
      "summary": "Post Budget Optimize",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "GET",
      "path": "/api/v1/capabilities",
      "tag": "basisbook",
      "operation_id": "get_capabilities_api_v1_capabilities_get",
      "summary": "Get Capabilities",
      "auth_scope": "로컬 공개 · 프로브"
    },
    {
      "method": "POST",
      "path": "/api/v1/claims/verify",
      "tag": "basisbook",
      "operation_id": "post_verify_numeric_claims_api_v1_claims_verify_post",
      "summary": "Post Verify Numeric Claims",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/commerce/bundle/estimate",
      "tag": "basisbook",
      "operation_id": "post_commerce_bundle_estimate_api_v1_commerce_bundle_estimate_post",
      "summary": "Post Commerce Bundle Estimate",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "GET",
      "path": "/api/v1/commerce/catalog",
      "tag": "basisbook",
      "operation_id": "get_commerce_catalog_api_v1_commerce_catalog_get",
      "summary": "Get Commerce Catalog",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/commerce/merchandise/estimate",
      "tag": "basisbook",
      "operation_id": "post_commerce_merchandise_estimate_api_v1_commerce_merchandise_estimate_post",
      "summary": "Post Commerce Merchandise Estimate",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "GET",
      "path": "/api/v1/compliance/notice",
      "tag": "basisbook",
      "operation_id": "get_compliance_notice_api_v1_compliance_notice_get",
      "summary": "Get Compliance Notice",
      "auth_scope": "로컬 공개 · 프로브"
    },
    {
      "method": "POST",
      "path": "/api/v1/estimates/compare-files",
      "tag": "basisbook",
      "operation_id": "post_compare_multi_file_estimates_api_v1_estimates_compare_files_post",
      "summary": "Post Compare Multi File Estimates",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/estimates/expiry-audit",
      "tag": "basisbook",
      "operation_id": "post_estimates_expiry_audit_api_v1_estimates_expiry_audit_post",
      "summary": "Post Estimates Expiry Audit",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/estimates/from-file",
      "tag": "basisbook",
      "operation_id": "post_estimate_from_file_api_v1_estimates_from_file_post",
      "summary": "Post Estimate From File",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/estimates/variance",
      "tag": "basisbook",
      "operation_id": "post_estimates_variance_api_v1_estimates_variance_post",
      "summary": "Post Estimates Variance",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/facility/capex-ranking",
      "tag": "basisbook",
      "operation_id": "post_facility_capex_ranking_api_v1_facility_capex_ranking_post",
      "summary": "Post Facility Capex Ranking",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/facility/energy-baseline",
      "tag": "basisbook",
      "operation_id": "post_facility_energy_baseline_api_v1_facility_energy_baseline_post",
      "summary": "Post Facility Energy Baseline",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/facility/lcc-compare",
      "tag": "basisbook",
      "operation_id": "post_facility_lcc_compare_api_v1_facility_lcc_compare_post",
      "summary": "Post Facility Lcc Compare",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/facility/statutory-audit",
      "tag": "basisbook",
      "operation_id": "post_facility_statutory_audit_api_v1_facility_statutory_audit_post",
      "summary": "Post Facility Statutory Audit",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/facts/compare",
      "tag": "basisbook",
      "operation_id": "post_compare_numeric_facts_api_v1_facts_compare_post",
      "summary": "Post Compare Numeric Facts",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/finops/security-baseline",
      "tag": "basisbook",
      "operation_id": "post_finops_security_baseline_api_v1_finops_security_baseline_post",
      "summary": "Post Finops Security Baseline",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/finops/subscription-audit",
      "tag": "basisbook",
      "operation_id": "post_finops_subscription_audit_api_v1_finops_subscription_audit_post",
      "summary": "Post Finops Subscription Audit",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/formats/validate",
      "tag": "basisbook",
      "operation_id": "post_validate_format_api_v1_formats_validate_post",
      "summary": "Post Validate Format",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "GET",
      "path": "/api/v1/history/calculations",
      "tag": "basisbook",
      "operation_id": "get_calculation_history_api_v1_history_calculations_get",
      "summary": "Get Calculation History",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/history/compare",
      "tag": "basisbook",
      "operation_id": "post_compare_calculation_history_api_v1_history_compare_post",
      "summary": "Post Compare Calculation History",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/hotel/channels/net-revpar",
      "tag": "basisbook",
      "operation_id": "post_hotel_channels_net_revpar_api_v1_hotel_channels_net_revpar_post",
      "summary": "Post Hotel Channels Net Revpar",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/hotel/fnb/estimate",
      "tag": "basisbook",
      "operation_id": "post_hotel_fnb_estimate_api_v1_hotel_fnb_estimate_post",
      "summary": "Post Hotel Fnb Estimate",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/hotel/operations/estimate",
      "tag": "basisbook",
      "operation_id": "post_hotel_operations_estimate_api_v1_hotel_operations_estimate_post",
      "summary": "Post Hotel Operations Estimate",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/hotel/operations/stabilized-noi",
      "tag": "basisbook",
      "operation_id": "post_hotel_stabilized_noi_api_v1_hotel_operations_stabilized_noi_post",
      "summary": "Post Hotel Stabilized Noi",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/labor/contractor-compliance",
      "tag": "basisbook",
      "operation_id": "post_labor_contractor_compliance_api_v1_labor_contractor_compliance_post",
      "summary": "Post Labor Contractor Compliance",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/labor/headcount-thresholds",
      "tag": "basisbook",
      "operation_id": "post_labor_headcount_thresholds_api_v1_labor_headcount_thresholds_post",
      "summary": "Post Labor Headcount Thresholds",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/labor/payroll-projection",
      "tag": "basisbook",
      "operation_id": "post_labor_payroll_projection_api_v1_labor_payroll_projection_post",
      "summary": "Post Labor Payroll Projection",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/labor/shift-and-contractor-audit",
      "tag": "basisbook",
      "operation_id": "post_labor_shift_audit_api_v1_labor_shift_and_contractor_audit_post",
      "summary": "Post Labor Shift Audit",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/partners/supplier-compare",
      "tag": "basisbook",
      "operation_id": "post_partners_supplier_compare_api_v1_partners_supplier_compare_post",
      "summary": "Post Partners Supplier Compare",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/permitting/regional-ordinance",
      "tag": "basisbook",
      "operation_id": "post_permitting_regional_ordinance_api_v1_permitting_regional_ordinance_post",
      "summary": "Post Permitting Regional Ordinance",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/permitting/remodeling-branch",
      "tag": "basisbook",
      "operation_id": "post_permitting_remodeling_branch_api_v1_permitting_remodeling_branch_post",
      "summary": "Post Permitting Remodeling Branch",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/permitting/total-project-cost",
      "tag": "basisbook",
      "operation_id": "post_permitting_total_project_cost_api_v1_permitting_total_project_cost_post",
      "summary": "Post Permitting Total Project Cost",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/procurement/classify",
      "tag": "basisbook",
      "operation_id": "post_classify_procurement_api_v1_procurement_classify_post",
      "summary": "Post Classify Procurement",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "GET",
      "path": "/api/v1/ref-packs",
      "tag": "basisbook",
      "operation_id": "get_reference_packs_api_v1_ref_packs_get",
      "summary": "Get Reference Packs",
      "auth_scope": "기준 팩 관리 (선택 Bearer · 428)"
    },
    {
      "method": "POST",
      "path": "/api/v1/ref-packs",
      "tag": "basisbook",
      "operation_id": "post_upsert_reference_pack_api_v1_ref_packs_post",
      "summary": "Post Upsert Reference Pack",
      "auth_scope": "기준 팩 관리 (선택 Bearer · 428)"
    },
    {
      "method": "POST",
      "path": "/api/v1/remodeling/overhead-and-license-audit",
      "tag": "basisbook",
      "operation_id": "post_remodeling_overhead_and_license_audit_api_v1_remodeling_overhead_and_license_audit_post",
      "summary": "Post Remodeling Overhead And License Audit",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/tax/acquisition-tax-branches",
      "tag": "basisbook",
      "operation_id": "post_tax_acquisition_tax_branches_api_v1_tax_acquisition_tax_branches_post",
      "summary": "Post Tax Acquisition Tax Branches",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/tax/korea-five-taxes",
      "tag": "basisbook",
      "operation_id": "post_tax_korea_five_taxes_api_v1_tax_korea_five_taxes_post",
      "summary": "Post Tax Korea Five Taxes",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "GET",
      "path": "/api/v1/taxonomy/catalog",
      "tag": "basisbook",
      "operation_id": "get_taxonomy_catalog_api_v1_taxonomy_catalog_get",
      "summary": "Get Taxonomy Catalog",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/treasury/financing-and-pg-compare",
      "tag": "basisbook",
      "operation_id": "post_treasury_financing_and_pg_compare_api_v1_treasury_financing_and_pg_compare_post",
      "summary": "Post Treasury Financing And Pg Compare",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/treasury/insurance-compare",
      "tag": "basisbook",
      "operation_id": "post_treasury_insurance_compare_api_v1_treasury_insurance_compare_post",
      "summary": "Post Treasury Insurance Compare",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/treasury/tourism-fund-compare",
      "tag": "basisbook",
      "operation_id": "post_treasury_tourism_fund_compare_api_v1_treasury_tourism_fund_compare_post",
      "summary": "Post Treasury Tourism Fund Compare",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/valuation/refinancing-and-bid",
      "tag": "basisbook",
      "operation_id": "post_valuation_refinancing_and_bid_api_v1_valuation_refinancing_and_bid_post",
      "summary": "Post Valuation Refinancing And Bid",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "POST",
      "path": "/api/v1/valuation/simulate",
      "tag": "basisbook",
      "operation_id": "post_valuation_simulate_api_v1_valuation_simulate_post",
      "summary": "Post Valuation Simulate",
      "auth_scope": "계산 · 영속 API (선택 Bearer · 428 · 422)"
    },
    {
      "method": "GET",
      "path": "/audit",
      "tag": "basisbook",
      "operation_id": "get_compliance_audit_workspace_audit_get",
      "summary": "Get Compliance Audit Workspace",
      "auth_scope": "로컬 공개 · 프로브"
    },
    {
      "method": "GET",
      "path": "/health",
      "tag": "basisbook",
      "operation_id": "get_health_health_get",
      "summary": "Get Health",
      "auth_scope": "로컬 공개 · 프로브"
    },
    {
      "method": "GET",
      "path": "/hub",
      "tag": "basisbook",
      "operation_id": "get_local_hub_workspace_hub_get",
      "summary": "Get Local Hub Workspace",
      "auth_scope": "로컬 공개 · 프로브"
    },
    {
      "method": "GET",
      "path": "/ops",
      "tag": "basisbook",
      "operation_id": "get_internal_ops_workspace_ops_get",
      "summary": "Get Internal Ops Workspace",
      "auth_scope": "로컬 공개 · 프로브"
    },
    {
      "method": "GET",
      "path": "/partner",
      "tag": "basisbook",
      "operation_id": "get_linked_venue_partner_workspace_partner_get",
      "summary": "Get Linked Venue Partner Workspace",
      "auth_scope": "로컬 공개 · 프로브"
    },
    {
      "method": "GET",
      "path": "/ready",
      "tag": "basisbook",
      "operation_id": "get_ready_ready_get",
      "summary": "Get Ready",
      "auth_scope": "로컬 공개 · 프로브"
    },
    {
      "method": "GET",
      "path": "/shop",
      "tag": "basisbook",
      "operation_id": "get_customer_shop_workspace_shop_get",
      "summary": "Get Customer Shop Workspace",
      "auth_scope": "로컬 공개 · 프로브"
    }
  ],
  "use_case_categories": [
    {
      "id": "hotel-procurement",
      "label": "호텔 조달 · 운영 · 매출"
    },
    {
      "id": "budget-knapsack",
      "label": "전사 36종 · P0/P1 배낭"
    },
    {
      "id": "facility-and-labor",
      "label": "시설관리(FM) · 고용·노무"
    },
    {
      "id": "hotel-remodeling",
      "label": "실내건축 · 인허가 · 조례"
    },
    {
      "id": "valuation-tax-accounting",
      "label": "자금·보험 · 가치평가 · 세무·회계"
    },
    {
      "id": "safety-and-partners",
      "label": "보안 · 개인정보 · 제휴 · 자격사"
    },
    {
      "id": "commerce-and-venues",
      "label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)"
    }
  ],
  "use_cases": [
    {
      "id": "UC-01",
      "order": 1,
      "actor_id": "A01",
      "category": "hotel-procurement",
      "category_label": "호텔 조달 · 인력 · 경비 가견적",
      "status": "구현·검증 완료",
      "actor": "호텔 구매 담당자",
      "title": "서로 다른 조건의 거래처 견적서(박스 · 부가세 포함 · 외화)를 한 기준으로 통일하기",
      "situation": "A업체는 '1박스(10개입) 부가세 포함 264,000원', B업체는 '낱개 부가세 별도 25,500원', 해외 업체는 '180달러'로 견적을 보냈다. 그대로 비교하면 어느 쪽이 싼지 잘못 판단하게 된다.",
      "expected_outcome": "모든 견적을 '부가가치세 별도 · 낱개(EA) · 원화(KRW)' 한 기준으로 정확히 환산해 비교한다. 환율이나 단위 환산표가 빠진 견적은 추측하지 않고 경고와 함께 제외한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_002_normalizes_vat_package_unit_and_foreign_currency -v",
      "test_path": "tests/unit/test_estimation_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "정책 유효성 확인",
          "plain_explanation": "세율·할증률·환율 정책에 음수나 비정상 값이 없는지 먼저 확인한다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "validate_pricing_policy",
          "line_number": 61,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L61"
        },
        {
          "step": 2,
          "label": "박스 해체 · 부가세 제거 · 환율 환산",
          "plain_explanation": "박스 수량으로 나누고, 부가세 포함 단가는 1.1로 나누어 별도 단가로 맞추며, 외화는 기준 환율을 곱해 원화 낱개 단가로 통일한다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "normalize_unit_price_candidate",
          "line_number": 79,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L79"
        },
        {
          "step": 3,
          "label": "단위·통화 기준 불일치 검사",
          "plain_explanation": "환산 규칙이 없거나 기준이 어긋나는 후보는 암묵적으로 계산하지 않고 불일치 사유 코드를 남긴다.",
          "code_path": "src/basisbook/domain/policies/comparison_policy.py",
          "symbol_name": "evaluate_comparison_compatibility",
          "line_number": 56,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/comparison_policy.py#L56"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/estimation",
      "target_module": "src/basisbook/domain/estimation",
      "api_routes": [
        "POST /api/v1/estimates/from-file",
        "POST /api/v1/facts/compare"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_estimation_engine.py"
    },
    {
      "id": "UC-02",
      "order": 2,
      "actor_id": "A01",
      "category": "hotel-procurement",
      "category_label": "호텔 조달 · 인력 · 경비 가견적",
      "status": "구현·검증 완료",
      "actor": "구매 팀장 · 의사결정자",
      "title": "4가지 가격 결정 기준(최저가 · 절사평균 · 최근 실거래가 · 표준단가표)으로 가견적 비교하기",
      "situation": "같은 구매 목록이라도 '최저가 기준'으로 뽑은 예산과 '작년 실제 발주 단가 기준'으로 뽑은 예산이 얼마나 차이 나는지 나란히 보고 싶다.",
      "expected_outcome": "4가지 단가 채택 기준 중 원하는 두 기준의 가견적을 동시에 계산해 항목별 차액(원)과 증감률(%)을 비교표로 보여준다.",
      "verify_command": "make demo-preliminary-estimate",
      "test_path": "tests/unit/test_estimation_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "4종 전략에 따라 기준 단가 선택",
          "plain_explanation": "최저가, 양끝 극단값을 뺀 절사평균/중앙값, 가장 최근 실발주 단가, 또는 공식 기준 단가표 중 설정된 규칙으로 단가를 고른다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "_select_unit_price",
          "line_number": 154,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L154"
        },
        {
          "step": 2,
          "label": "기준안 · 비교안 가견적 각각 산출",
          "plain_explanation": "두 가지 가격 정책으로 전체 재료·노무·경비·부가가치세 총액을 독립적으로 계산한다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "compute_preliminary_estimate",
          "line_number": 361,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L361"
        },
        {
          "step": 3,
          "label": "항목별 차액 · 증감률 대조표 생성",
          "plain_explanation": "두 결과의 항목별 단가 차이, 소계 차액, 총액 증감률을 계산하고 마크다운 비교표로 출력한다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "compare_estimates",
          "line_number": 432,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L432"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/estimation",
      "target_module": "src/basisbook/domain/estimation",
      "api_routes": [
        "POST /api/v1/estimates/from-file",
        "POST /api/v1/estimates/compare-files"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_estimation_engine.py"
    },
    {
      "id": "UC-03",
      "order": 3,
      "actor_id": "A01",
      "category": "hotel-procurement",
      "category_label": "호텔 조달 · 인력 · 경비 가견적",
      "status": "구현·검증 완료",
      "actor": "객실 · 자재 담당자",
      "title": "자재 손실률과 최소 발주 수량(MOQ)을 반영해 3구간(하한·기준·상한) 가견적 뽑기",
      "situation": "현장에 꼭 필요한 수량은 40개지만 시공 파손 손실률 5%(42개)와 거래처 최소 발주 수량 50개 조건이 붙어 있다. 단가 변동 폭도 같이 파악해야 한다.",
      "expected_outcome": "적용 수량을 50개로 자동 올림 계산하고, 재료비·노무비·경비·간접비·이윤·부가가치세·천원 절사를 거쳐 하한/기준/상한 3구간 총액을 0원 오차로 제시한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_004_computes_exact_decimal_rollup_loss_moq_and_three_band_totals -v",
      "test_path": "tests/unit/test_estimation_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "손실률 · 최소 발주 수량 반영",
          "plain_explanation": "요청 수량에 손실률을 곱한 뒤 최소 발주 수량과 비교해 더 큰 값을 실제 발주 수량으로 확정한다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "_compute_effective_quantity",
          "line_number": 192,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L192"
        },
        {
          "step": 2,
          "label": "항목별 하한 · 기준 · 상한 소계 계산",
          "plain_explanation": "후보 단가 중 최솟값, 선택 단가, 최댓값에 적용 수량을 곱해 Decimal 원 단위로 반올림한다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "_estimate_single_line",
          "line_number": 201,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L201"
        },
        {
          "step": 3,
          "label": "간접비 · 이윤(재료비 제외) · 부가세 · 절사 합산",
          "plain_explanation": "직접원가에 간접노무비, 일반관리비, 이윤, 예비비, 부가가치세를 차례로 더한 뒤 천원 단위로 절사한다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "_compute_rollup_amounts",
          "line_number": 284,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L284"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/estimation",
      "target_module": "src/basisbook/domain/estimation",
      "api_routes": [
        "POST /api/v1/estimates/from-file"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_estimation_engine.py"
    },
    {
      "id": "UC-04",
      "order": 4,
      "actor_id": "A01",
      "category": "hotel-procurement",
      "category_label": "호텔 조달 · 인력 · 경비 가견적",
      "status": "구현·검증 완료",
      "actor": "객실팀 · 인사 담당자",
      "title": "성수기 객실 점유율에 맞춘 하우스키핑 외주 인력과 운영 경비 산출하기",
      "situation": "연말 객실 예약이 95%에 도달해 정규 인력만으로 체크인 시간 내 객실 정비가 불가능하다. 추가 외주 인력(인·일)과 세탁·운반 경비를 가견적하고 근거 보고서를 뽑아야 한다.",
      "expected_outcome": "투입 공수(노무)와 운반·세탁(경비)을 기준 노임·견적과 연결해 원가표와 출처 부록이 담긴 마크다운 가견적서로 출력한다.",
      "verify_command": "make demo-preliminary-estimate",
      "test_path": "tests/unit/test_estimation_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "재료 · 노무 · 경비 혼합 내역 입력",
          "plain_explanation": "품목(재료), 기술자·하우스키핑 공수(노무), 운반·장비(경비)를 하나의 가견적 요청으로 묶는다.",
          "code_path": "scripts/run_estimate_demo.py",
          "symbol_name": "build_sample_requests",
          "line_number": 60,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/scripts/run_estimate_demo.py#L60"
        },
        {
          "step": 2,
          "label": "원가 합계 및 계산 해시 봉인",
          "plain_explanation": "항목별 금액을 합산하고 입력·출력을 SHA-256 해시로 봉인해 같은 입력이면 항상 같은 결과가 나오게 보장한다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "compute_preliminary_estimate",
          "line_number": 361,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L361"
        },
        {
          "step": 3,
          "label": "원가표 · 출처 좌표 부록 문서 출력",
          "plain_explanation": "요약표, 항목별 상세표, 각 단가가 나온 원본 문서 페이지/시트/셀 부록을 마크다운으로 렌더링한다.",
          "code_path": "src/basisbook/domain/estimation/formatter.py",
          "symbol_name": "render_estimate_markdown",
          "line_number": 69,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/formatter.py#L69"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/estimation",
      "target_module": "src/basisbook/domain/estimation",
      "api_routes": [
        "POST /api/v1/estimates/from-file"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_estimation_engine.py"
    },
    {
      "id": "UC-05",
      "order": 5,
      "actor_id": "A02",
      "category": "budget-knapsack",
      "category_label": "P0/P1 분리 · 예산 배낭 최적화",
      "status": "구현·검증 완료",
      "actor": "총지배인 · 재무 승인자",
      "title": "증빙 없이 P0(필수)로 올라온 구매 요청을 자동으로 P1로 강등해 남발 막기",
      "situation": "식음팀에서 조식 커피머신 증설을 객실 중단 위험(P0)이라고 신청했지만, 고장 점검표나 재고 부족 같은 객관적 증빙을 적지 않았다.",
      "expected_outcome": "증빙이 비어 있으면 P0 선배정을 거부하고 자동으로 P1 경쟁 후보로 내리며, 'unverified_p0_demoted' 경고와 함께 사람 승인 대기로 올린다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_101_demotes_p0_request_without_objective_evidence -v",
      "test_path": "tests/unit/test_hotel_budget_and_remodeling.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "P0 필수 사유와 증빙 유무 검사",
          "plain_explanation": "안전·법규, 객실 중단 방지, 확정 예약 이행 사유가 있더라도 증빙 설명이 비어 있으면 P0로 인정하지 않는다.",
          "code_path": "src/basisbook/domain/budget_optimizer/optimizer.py",
          "symbol_name": "_partition_requests",
          "line_number": 86,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/budget_optimizer/optimizer.py#L86"
        },
        {
          "step": 2,
          "label": "P1 경쟁 후보로 자동 이동 및 경고 기록",
          "plain_explanation": "강등된 요청은 버리지 않고 P1 배낭 최적화 후보로 넘기되, 승인 검토자가 바로 알아볼 수 있게 경고 사유를 남긴다.",
          "code_path": "src/basisbook/domain/budget_optimizer/optimizer.py",
          "symbol_name": "_collect_plan_approval_reasons",
          "line_number": 260,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/budget_optimizer/optimizer.py#L260"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/budget_optimizer",
      "target_module": "src/basisbook/domain/budget_optimizer",
      "api_routes": [
        "POST /api/v1/budget/optimize"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_hotel_budget_and_remodeling.py"
    },
    {
      "id": "UC-06",
      "order": 6,
      "actor_id": "A01",
      "category": "budget-knapsack",
      "category_label": "P0/P1 분리 · 예산 배낭 최적화",
      "status": "구현·검증 완료",
      "actor": "객실팀 · 구매 담당자",
      "title": "타월 500장 요청을 '최소 필수 200장(P0)'과 '여유분 300장(P1)'으로 쪼개 배정하기",
      "situation": "예산이 350만 원 남았는데 타월 500장(500만 원)을 한 번에 요청하면 통째로 거절되거나 예산이 초과된다. 주말 체크인에 꼭 필요한 최소 200장(200만 원)만 먼저 확보해야 한다.",
      "expected_outcome": "최소 필수 200장(200만 원)은 P0로 즉시 확보하고, 여유분 300장(300만 원)은 잔여 예산 150만 원 안에서 경쟁시켜 부족 시 추가 필요 금액(150만 원)을 명시해 보류한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_102_splits_minimum_mandatory_p0_from_buffer_p1 -v",
      "test_path": "tests/unit/test_hotel_budget_and_remodeling.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "요청 1건을 최소 필수분과 여유분으로 분리",
          "plain_explanation": "minimum_mandatory_option은 P0 선배정 목록에, discretionary_options는 P1 경쟁 목록에 나누어 담는다.",
          "code_path": "src/basisbook/domain/budget_optimizer/optimizer.py",
          "symbol_name": "_partition_requests",
          "line_number": 86,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/budget_optimizer/optimizer.py#L86"
        },
        {
          "step": 2,
          "label": "선배정 후 잔여 예산 기준 보류 사유 계산",
          "plain_explanation": "필수 200장을 먼저 확보한 뒤 여유분이 잔여 예산을 넘으면 추가 필요 예산을 정확히 계산해 보류 표에 적는다.",
          "code_path": "src/basisbook/domain/budget_optimizer/optimizer.py",
          "symbol_name": "optimize_budget_allocation",
          "line_number": 277,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/budget_optimizer/optimizer.py#L277"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/budget_optimizer",
      "target_module": "src/basisbook/domain/budget_optimizer",
      "api_routes": [
        "POST /api/v1/budget/optimize"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_hotel_budget_and_remodeling.py"
    },
    {
      "id": "UC-07",
      "order": 7,
      "actor_id": "A02",
      "category": "budget-knapsack",
      "category_label": "P0/P1 분리 · 예산 배낭 최적화",
      "status": "구현·검증 완료",
      "actor": "시설팀 · 총지배인",
      "title": "긴급 보일러 수선 등 필수 P0 합계가 월 예산을 초과하는 적자 비상 상황 처리하기",
      "situation": "월 가용 예산은 1,000만 원인데 4~7층 온수 중단 위험으로 보일러 열교환기 긴급 교체(P0, 1,200만 원)가 발생했다.",
      "expected_outcome": "선택 항목(P1) 배정을 즉시 중단하고, 필수 예산 적자 상태(is_mandatory_budget_deficit=True)와 정확한 부족액 200만 원을 총지배인 승인 화면에 올린다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_103_flags_mandatory_budget_deficit_and_blocks_discretionary -v",
      "test_path": "tests/unit/test_hotel_budget_and_remodeling.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "검증된 P0 합계와 가용 예산 대조",
          "plain_explanation": "P0 필수 항목 금액 합계가 전체 가용 예산보다 크면 즉시 적자 분기로 진입한다.",
          "code_path": "src/basisbook/domain/budget_optimizer/optimizer.py",
          "symbol_name": "optimize_budget_allocation",
          "line_number": 277,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/budget_optimizer/optimizer.py#L277"
        },
        {
          "step": 2,
          "label": "P1 전체 보류 및 부족액·승인 사유 기록",
          "plain_explanation": "모든 P1 항목을 'mandatory_budget_deficit_blocked' 사유로 보류하고 부족액과 승인 필수 플래그를 반환한다.",
          "code_path": "src/basisbook/domain/budget_optimizer/optimizer.py",
          "symbol_name": "_collect_plan_approval_reasons",
          "line_number": 260,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/budget_optimizer/optimizer.py#L260"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/budget_optimizer",
      "target_module": "src/basisbook/domain/budget_optimizer",
      "api_routes": [
        "POST /api/v1/budget/optimize"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_hotel_budget_and_remodeling.py"
    },
    {
      "id": "UC-08",
      "order": 8,
      "actor_id": "A02",
      "category": "budget-knapsack",
      "category_label": "P0/P1 분리 · 예산 배낭 최적화",
      "status": "구현·검증 완료",
      "actor": "총지배인 · 운영 총괄",
      "title": "남은 예산 안에서 대체 옵션(표준 대 프리미엄)을 조합해 총 가치가 최대인 구매안 찾기",
      "situation": "잔여 예산 1,000만 원에서 복도 리모델링 프리미엄(700만 원)을 고르면 다른 개선을 1개밖에 못 하지만, 표준 등급(400만 원)으로 낮추면 LED 절전(300만 원)과 욕실 보수(300만 원)를 함께 할 수 있다.",
      "expected_outcome": "4축 가중 가치 점수(재무·고객·성수기·공급위험)를 계산한 뒤 다중 선택 배낭 동적 계획법으로 전체 가치가 가장 높은 조합을 정확히 찾아내고 보고서를 출력한다.",
      "verify_command": "make demo-hotel-budget-knapsack",
      "test_path": "tests/unit/test_hotel_budget_and_remodeling.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "4축 객관 가치 점수 계산",
          "plain_explanation": "재무 기여(35%), 고객 만족(30%), 성수기 임박도(20%), 공급 위험(15%) 가중합에서 불확실성 패널티를 뺀다.",
          "code_path": "src/basisbook/domain/budget_optimizer/optimizer.py",
          "symbol_name": "compute_option_value_score",
          "line_number": 61,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/budget_optimizer/optimizer.py#L61"
        },
        {
          "step": 2,
          "label": "다중 선택 배낭 동적 계획법(MCKP DP) 실행",
          "plain_explanation": "각 요청마다 최대 1개 옵션을 골라 예산 이하에서 총 가치 점수가 정확히 최대가 되는 조합을 찾는다.",
          "code_path": "src/basisbook/domain/budget_optimizer/optimizer.py",
          "symbol_name": "_solve_multiple_choice_knapsack",
          "line_number": 190,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/budget_optimizer/optimizer.py#L190"
        },
        {
          "step": 3,
          "label": "승인용 배분안 · 보류 항목 보고서 생성",
          "plain_explanation": "P0 선배정 표, P1 최적 조합 표, 보류 항목과 추가 필요 예산을 한눈에 보는 마크다운 보고서로 정리한다.",
          "code_path": "src/basisbook/domain/budget_optimizer/optimizer.py",
          "symbol_name": "render_budget_plan_markdown",
          "line_number": 408,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/budget_optimizer/optimizer.py#L408"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/budget_optimizer",
      "target_module": "src/basisbook/domain/budget_optimizer",
      "api_routes": [
        "POST /api/v1/budget/optimize"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_hotel_budget_and_remodeling.py"
    },
    {
      "id": "UC-09",
      "order": 9,
      "actor_id": "A08",
      "category": "hotel-remodeling",
      "category_label": "호텔 리모델링 (건축 · 실내건축)",
      "status": "구현·검증 완료",
      "actor": "시설 · 리모델링 담당자",
      "title": "객실·욕실 실내건축 공종의 m2당 일위대가 산출하기 (2026 공표 노임 + 영업중 할증)",
      "situation": "호텔 영업을 유지하면서 3층 객실 욕실 타일·방수와 벽체 도장을 리모델링하려 한다. 자재 할증, 2026년 하반기 공표 일당, 영업중 소음·양중 할증(10%)을 반영한 단위 면적당 원가가 필요하다.",
      "expected_outcome": "대한건설협회 2026 하반기 시중노임단가(타일공 294,379원 · 도장공 268,225원 · 내장공 258,904원 · 방수공 233,163원 · 보통인부 172,698원)를 적용해 1m2당 재료·노무·경비 일위대가를 산출한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_105_and_106_remodeling_composite_rate_and_2026_pps_overhead -v",
      "test_path": "tests/unit/test_hotel_budget_and_remodeling.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "2026 하반기 공표 시중노임단가 조회",
          "plain_explanation": "직종 코드로 대한건설협회 2026년 9월 1일 시행 1일 8시간 기준 일당을 불러온다.",
          "code_path": "src/basisbook/domain/remodeling/composite_unit_price.py",
          "symbol_name": "compute_composite_unit_price",
          "line_number": 170,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling/composite_unit_price.py#L170"
        },
        {
          "step": 2,
          "label": "자재 할증 · 영업중 노무 할증 · 경비 합산",
          "plain_explanation": "1m2당 자재비(할증 반영), 노무비(투입 품 × 일당 × 영업중 할증), 공구손료·폐기물 반출비를 Decimal로 합산한다.",
          "code_path": "src/basisbook/domain/remodeling/composite_unit_price.py",
          "symbol_name": "compute_composite_unit_price",
          "line_number": 170,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling/composite_unit_price.py#L170"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/remodeling",
      "target_module": "src/basisbook/domain/remodeling",
      "api_routes": [],
      "target_api_routes": [
        "POST /api/v1/remodeling/estimate"
      ],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_hotel_budget_and_remodeling.py"
    },
    {
      "id": "UC-10",
      "order": 10,
      "actor_id": "A08",
      "category": "hotel-remodeling",
      "category_label": "호텔 리모델링 (건축 · 실내건축)",
      "status": "구현·검증 완료",
      "actor": "호텔 대표 · 시설 총괄",
      "title": "조달청 2026 제비율 · 휴업 객실 매출 손실까지 합쳐 리모델링과 운영 구매를 함께 비교하기",
      "situation": "5층 6실 리모델링은 공사비만 드는 것이 아니라 공사 기간 7일 동안 객실을 못 팔아 생기는 휴업 기회비용(6실 × 16만 원 × 7일)도 발생한다. 이 리모델링을 다른 운영 구매 요청과 같은 월 예산 안에서 비교하고 싶다.",
      "expected_outcome": "2026 조달청 제비율(건강보험 3.595% · 국민연금 4.75% · 장기요양 13.14% · 재료비 제외 이윤 · 부가가치세)로 공사비를 계산하고, 휴업 기회비용과 미검증 품셈 승인 경고를 붙여 배낭 최적화 옵션으로 변환한다.",
      "verify_command": "make demo-hotel-budget-knapsack",
      "test_path": "tests/unit/test_hotel_budget_and_remodeling.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "조달청 2026 제비율 및 재료비 제외 이윤 계산",
          "plain_explanation": "직접원가에 간접노무비, 4대 사회보험, 산업안전보건관리비, 일반관리비, 그리고 재료비를 제외한 이윤과 부가가치세를 차례로 적산한다.",
          "code_path": "src/basisbook/domain/remodeling/composite_unit_price.py",
          "symbol_name": "compute_remodeling_estimate",
          "line_number": 212,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling/composite_unit_price.py#L212"
        },
        {
          "step": 2,
          "label": "예산 배낭 최적화 옵션으로 변환",
          "plain_explanation": "산출된 리모델링 공사비(또는 휴업 기회비용 포함 총액)를 ProcurementOption으로 감싸 운영 구매 요청들과 한 예산에서 비교한다.",
          "code_path": "src/basisbook/domain/remodeling/composite_unit_price.py",
          "symbol_name": "remodeling_summary_to_procurement_option",
          "line_number": 327,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling/composite_unit_price.py#L327"
        },
        {
          "step": 3,
          "label": "호텔 운영 구매 + 리모델링 통합 예산 최적화",
          "plain_explanation": "부분 리프레시 대 전체 리모델링 중 어떤 선택이 월간 전체 호텔 가치를 최대화하는지 결정한다.",
          "code_path": "scripts/run_hotel_budget_demo.py",
          "symbol_name": "main",
          "line_number": 127,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/scripts/run_hotel_budget_demo.py#L127"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/remodeling",
      "target_module": "src/basisbook/domain/remodeling",
      "api_routes": [],
      "target_api_routes": [
        "POST /api/v1/remodeling/estimate"
      ],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_hotel_budget_and_remodeling.py"
    },
    {
      "id": "UC-11",
      "order": 11,
      "actor_id": "A11",
      "category": "safety-and-partners",
      "category_label": "예외 방어 · 근거 검증 · 제휴 확장",
      "status": "구현·검증 완료",
      "actor": "감사 담당자 · 시스템 가드레일",
      "title": "환각 수치 · 만료 견적 · 예산 폭주 · 타 테넌트 무단 승인 차단하기",
      "situation": "대규모 언어 모델이 문서에 없는 숫자를 지어내거나, 유효기간이 지난 견적이 섞이거나, 무한 루프로 토큰 예산을 넘기거나, 다른 호텔(타 테넌트) 사용자가 승인 신호를 보내는 사고를 막아야 한다.",
      "expected_outcome": "출처·계산 기록이 없는 수치는 출력을 차단하고, 만료 견적·미검증 품셈은 승인 대기로 멈추며, 예산 초과 및 타 테넌트 제어 요청은 즉시 BLOCK한다.",
      "verify_command": "make test-unit-domain",
      "test_path": "tests/unit/test_domain_policies.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "보고서 초안의 모든 수치와 원장·계산 1:1 대조",
          "plain_explanation": "초안에 등장한 모든 숫자가 numeric_facts 또는 calculation_records와 일치하지 않으면 VALUE_MISMATCH 또는 UNVERIFIED_MISSING_SOURCE로 차단한다.",
          "code_path": "src/basisbook/domain/policies/claim_verification_policy.py",
          "symbol_name": "verify_numeric_claims",
          "line_number": 143,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/claim_verification_policy.py#L143"
        },
        {
          "step": 2,
          "label": "잠정치 대 확정치 상충 문서 자동 탐지",
          "plain_explanation": "같은 항목에 대해 서로 다른 숫자를 적은 문서가 공존하면 덮어쓰지 않고 상충 경고를 노출한다.",
          "code_path": "src/basisbook/domain/policies/comparison_policy.py",
          "symbol_name": "detect_conflicting_facts",
          "line_number": 112,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/comparison_policy.py#L112"
        },
        {
          "step": 3,
          "label": "토큰·비용 회로 차단 및 테넌트 소유권 인가",
          "plain_explanation": "단계·토큰·비용·시간 상한을 넘거나 타 테넌트·무권한 사용자가 승인/취소를 시도하면 즉시 차단한다.",
          "code_path": "src/basisbook/domain/policies/control_guard_policy.py",
          "symbol_name": "authorize_run_control_action",
          "line_number": 69,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/control_guard_policy.py#L69"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/policies",
      "target_module": "src/basisbook/domain/policies",
      "api_routes": [
        "POST /api/v1/claims/verify"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_domain_policies.py"
    },
    {
      "id": "UC-12",
      "order": 12,
      "actor_id": "A04",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "제휴 · 컨시어지 상품 기획자",
      "title": "고객군별(일반 소비자·투숙·기업·특수) 상품·연계 장소 8대 기능군 번들 원가·마진·K-IFRS 1115 가견적",
      "situation": "일반 소비자나 투숙·단체 고객용으로 화장품·케이크·리넨 등 상품(CM-01~08)과 주변 식당·서핑·스파·전시·셔틀 등 8대 연계 장소(VN-01~08)를 묶을 때 번들 할인·수수료·파트너 정산·우천 대체를 한 번에 계산해야 한다.",
      "expected_outcome": "evaluate_venue_bundle_estimate 엔진이 상품·장소 혼합 번들의 최종 결제액, K-IFRS 1115 인식 매출, 선수금 부채, 파트너 지급액, 총이익, 규제 차단 여부와 64자 SHA-256 해시를 산출한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
      "test_path": "tests/unit/test_commerce_and_venue_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "상품·연계 장소 번들 원가·할인·K-IFRS 1115 통합 계산",
          "plain_explanation": "상품 8군과 연계 장소 8군 × 4대 직교 속성을 결합해 본인 총액·대리인 순액·선수금 부채와 규제 차단을 결정론적으로 계산한다.",
          "code_path": "src/basisbook/domain/commerce/engine.py",
          "symbol_name": "evaluate_venue_bundle_estimate",
          "line_number": 354,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py#L354"
        },
        {
          "step": 2,
          "label": "번들 감사 마크다운 보고서 생성",
          "plain_explanation": "판정 결과, 결제액, K-IFRS 1115 인식 매출, 파트너 지급액, 차단 사유와 감사 해시를 마크다운으로 출력한다.",
          "code_path": "src/basisbook/domain/commerce/engine.py",
          "symbol_name": "render_commerce_bundle_markdown",
          "line_number": 462,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py#L462"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/commerce",
      "target_module": "src/basisbook/domain/commerce",
      "api_routes": [
        "POST /api/v1/commerce/bundle/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_commerce_and_venue_engine.py"
    },
    {
      "id": "UC-13",
      "order": 13,
      "actor_id": "A02",
      "category": "hotel-procurement",
      "category_label": "호텔 운영 조달 · 인력 · 경비 가견적",
      "status": "구현·검증 완료",
      "actor": "총지배인 · 재무·객실 팀장",
      "title": "성급(1~5성)·객실 수·점유율만 넣어 USALI 12판 월간 운영 가견적 뽑기 (2026 노무·4대보험·린넨 PAR)",
      "situation": "150실 4성급 호텔이 예상 점유율 82%, 평균객실단가 185,000원, 외주 24시간 세탁 조건으로 다음 달 인건비(프런트 3교대 야간 50% 가산 포함)·하우스키핑·어메니티·린넨 PAR·식음료·시설(POM)·에너지(EWW)·FF&E 적립금 가견적을 산출해야 한다.",
      "expected_outcome": "2026년 최저임금(10,320원)·4대보험 사업주 부담률(숙박업 산재 0.86% 포함)·성급별 하우스키핑 생산성·린넨 4 PAR 부족분 P0 분리·USALI 12판 GOP/CPOR/RevPAR 보고서를 자동 산출한다.",
      "verify_command": "make demo-hotel-usali-ops",
      "test_path": "tests/unit/test_hotel_operations_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "2026 대한민국 4대보험·퇴직급여 사업주 노무비 배수 계산",
          "plain_explanation": "국민연금 4.75%·건강보험 3.595%·장기요양 0.4724%·고용보험·숙박업 산재 0.86%와 퇴직급여 충당금을 Decimal로 합산하고, 최저시급 10,320원 미만 입력은 즉시 차단한다.",
          "code_path": "src/basisbook/domain/hotel_operations/engine.py",
          "symbol_name": "calculate_employer_payroll_breakdown",
          "line_number": 88,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/hotel_operations/engine.py#L88"
        },
        {
          "step": 2,
          "label": "세탁 방식·점유율 기준 린넨 목표 PAR(3~5 PAR) 결정",
          "plain_explanation": "자가 세탁 3 PAR(고점유 4 PAR), 외주 24시간 4 PAR, 외주 48시간 5 PAR 기준을 적용해 부족분은 P0 필수, 자연 마모(면 150회·타월 120회)는 월간 교체분으로 계산한다.",
          "code_path": "src/basisbook/domain/hotel_operations/engine.py",
          "symbol_name": "determine_target_linen_par",
          "line_number": 142,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/hotel_operations/engine.py#L142"
        },
        {
          "step": 3,
          "label": "USALI 12판 월간 손익·STR KPI·FF&E 적립 통합 산출",
          "plain_explanation": "하우스키핑·프런트 3교대(야간 50% 가산)·어메니티·식음료·POM·EWW·A&G·IT·S&M·FF&E(4%)를 집계해 RevPAR·CPOR·GOP·GOPPAR와 벤치마크 이탈 경고를 반환한다.",
          "code_path": "src/basisbook/domain/hotel_operations/engine.py",
          "symbol_name": "estimate_hotel_monthly_operations",
          "line_number": 764,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/hotel_operations/engine.py#L764"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/hotel_operations",
      "target_module": "src/basisbook/domain/hotel_operations",
      "api_routes": [
        "POST /api/v1/hotel/operations/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_hotel_operations_engine.py"
    },
    {
      "id": "UC-14",
      "order": 14,
      "actor_id": "A02",
      "category": "safety-and-partners",
      "category_label": "예외 방어 · 근거 검증 · 제휴 확장",
      "status": "구현·검증 완료",
      "actor": "총지배인 · 시설·안전 관리자",
      "title": "2026 관광호텔업 등급보류 필수 항목·레지오넬라 수온·공정위 내용연수 자동 감사 및 배낭 예산 연계",
      "situation": "4성급 등급 재심사를 앞두고 PMS·외국어 인력·식음료업장 수·연회 50인 기준·CCTV 30일 보관·질병관리청 2026 레지오넬라 수온 기준 위반 여부를 자동 점검하고 예산 배낭 최적화와 연결해야 한다.",
      "expected_outcome": "등급보류 위험(RATING_HOLD_RISK)과 법정 위생 위반(STATUTORY_RISK)을 P0 경보로 즉시 뽑아내고, 공정거래위원회 내용연수 기반 교체 주기와 배낭 최적화 요청 목록을 자동 생성한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_hotel_operations_engine.py -v",
      "test_path": "tests/unit/test_hotel_operations_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "2026 관광호텔업 1~5성급 등급보류·레지오넬라 자동 감사",
          "plain_explanation": "한국관광공사 2026 개정 평가지표와 질병관리청 2026 레지오넬라 지침(온수탱크 >=60℃, 말단 >=50℃, 냉수 <=20℃)에 어긋나는 항목을 ComplianceGapAlert로 수집한다.",
          "code_path": "src/basisbook/domain/hotel_operations/engine.py",
          "symbol_name": "audit_star_rating_and_statutory_compliance",
          "line_number": 667,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/hotel_operations/engine.py#L667"
        },
        {
          "step": 2,
          "label": "공정거래위원회 고시 내용연수 기반 객실 가전 연차 교체비 산정",
          "plain_explanation": "TV·냉장고 9년, 에어컨·보일러 8년, 세탁기·청소기 7년, 비데 6년, 드라이어 3년 고시 내용연수로 연간 정액 교체 적립액을 계산한다.",
          "code_path": "src/basisbook/domain/hotel_operations/engine.py",
          "symbol_name": "calculate_ffe_annual_depreciation_krw",
          "line_number": 127,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/hotel_operations/engine.py#L127"
        },
        {
          "step": 3,
          "label": "USALI 운영 가견적 항목을 배낭 예산 최적화 입력으로 변환",
          "plain_explanation": "산출된 운영 원가 항목을 P0 필수와 P1 재량·적립 BudgetRequestItem으로 변환해 다중 선택 배낭 최적화 엔진에 바로 연결한다.",
          "code_path": "src/basisbook/domain/hotel_operations/engine.py",
          "symbol_name": "build_budget_requests_from_hotel_estimate",
          "line_number": 845,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/hotel_operations/engine.py#L845"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/hotel_operations",
      "target_module": "src/basisbook/domain/hotel_operations",
      "api_routes": [
        "POST /api/v1/hotel/operations/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_hotel_operations_engine.py"
    },
    {
      "id": "UC-15",
      "order": 15,
      "actor_id": "A01",
      "category": "safety-and-partners",
      "category_label": "예외 방어 · 근거 검증 · 제휴 확장",
      "status": "구현·검증 완료",
      "actor": "견적 담당자 · 자동 파싱 게이트",
      "title": "변환 오차가 나는 PDF·XML·HTML을 차단하고 정형(CSV/TSV)·반정형 3종(JSON/JSONL/YAML)·비정형 2종(MD/TXT)만 파싱하기",
      "situation": "거래처가 PDF 견적서나 Excel·XML·HTML을 올리면 변환 과정에서 표나 숫자가 틀어질 수 있다. 파일로 직접 주어진 CSV·TSV, 반정형 3종(JSON·JSONL·YAML), 비정형 2종(Markdown·TXT)만 허용하고 나머지는 앞단에서 막아야 한다.",
      "expected_outcome": "PDF·바이너리 오피스·XML·HTML은 UnsupportedDocumentFormatError로 즉시 거부하고, 허용된 7종 파일은 SHA-256과 행·줄·JSON Pointer 좌표를 붙여 가견적 단가 후보로 바로 변환한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_input_format_and_parsers.py -v",
      "test_path": "tests/unit/test_input_format_and_parsers.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "허용 7종 확장자 검사 및 PDF·XML·HTML 즉시 차단",
          "plain_explanation": "파일 확장자를 검사해 CSV·TSV·JSON·JSONL·YAML·Markdown·TXT 외의 PDF·XLSX·XML·HTML은 사유 코드와 함께 즉시 거부한다.",
          "code_path": "src/basisbook/domain/policies/input_format_policy.py",
          "symbol_name": "validate_supported_document_format",
          "line_number": 127,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/input_format_policy.py#L127"
        },
        {
          "step": 2,
          "label": "원본 바이트 SHA-256 봉인 및 결정론적 단가 후보 추출",
          "plain_explanation": "허용된 CSV·TSV·JSON·JSONL·YAML·Markdown 표에서 Decimal 단가와 정확한 행·줄·JSON Pointer 좌표를 추출한다.",
          "code_path": "src/basisbook/domain/ingestion/deterministic_parsers.py",
          "symbol_name": "parse_unit_price_candidates_from_bytes",
          "line_number": 354,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ingestion/deterministic_parsers.py#L354"
        },
        {
          "step": 3,
          "label": "비정형 Markdown·TXT 줄 번호 색인 보존",
          "plain_explanation": "거래처 단가 메모나 지침 문서를 섹션 제목과 줄 번호 좌표(SourceLocation)로 색인해 인용 추적을 보장한다.",
          "code_path": "src/basisbook/domain/ingestion/deterministic_parsers.py",
          "symbol_name": "parse_markdown_or_text_lines",
          "line_number": 317,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ingestion/deterministic_parsers.py#L317"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/ingestion",
      "target_module": "src/basisbook/domain/ingestion",
      "api_routes": [
        "POST /api/v1/formats/validate",
        "POST /api/v1/estimates/from-file"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_input_format_and_parsers.py"
    },
    {
      "id": "UC-16",
      "order": 16,
      "actor_id": "A02",
      "category": "budget-knapsack",
      "category_label": "P0/P1 분리 · 예산 배낭 최적화",
      "status": "구현·검증 완료",
      "actor": "전사 구매요청 당사자 · 재무·시설 결재자",
      "title": "일상 운영(호텔·사무/IT·주변 액티비티·금융상품 OPEX)과 실내건축 10대 공종(CAPEX) 자동 분리 및 P0/P1 증빙 판정",
      "situation": "호텔 객실 타월, 개발팀 맥북·클라우드 API, 사무용품, 주변 서핑 액티비티, 화재보험 갱신, 객실 욕실 방수·타일 공사, 소방 스프링클러 공사가 한꺼번에 올라올 때 OPEX와 CAPEX를 분리하고 미증빙 P0 남발을 차단해야 한다.",
      "expected_outcome": "36종 표준 지출 사전(USALI 12판·K-IFRS·ITAM/FinOps·보험업법·KCS/조달청)으로 트랙·도메인·과금모형·결재선을 결정론적으로 자동 분류하고, 증빙 없는 P0는 P1로 강등해 필수 증빙 체크리스트와 마크다운 보고서를 출력한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py -v",
      "test_path": "tests/unit/test_expenditure_taxonomy.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "36종 표준 분류 사전 매칭 및 OPEX/CAPEX 트랙 분리",
          "plain_explanation": "일상 운영 4대 영역(26종)과 실내건축·리모델링 10대 공종(10종)을 회계·단가·결재선 기준으로 완벽히 분리한다.",
          "code_path": "src/basisbook/domain/expenditure_taxonomy/classifier.py",
          "symbol_name": "classify_purchase_request",
          "line_number": 165,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/expenditure_taxonomy/classifier.py#L165"
        },
        {
          "step": 2,
          "label": "배치 트랙 분리·미증빙 P0 자동 강등 집계",
          "plain_explanation": "혼합 요청 목록을 OPEX와 CAPEX로 나누어 합계, 강등 건수, 외부 크롤링 선행 건수를 결정론적으로 집계한다.",
          "code_path": "src/basisbook/domain/expenditure_taxonomy/classifier.py",
          "symbol_name": "classify_and_split_requests",
          "line_number": 205,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/expenditure_taxonomy/classifier.py#L205"
        },
        {
          "step": 3,
          "label": "다중 선택 배낭 최적화기 직결 브리지 및 보고서 생성",
          "plain_explanation": "분류 완료 항목을 BudgetRequestItem으로 변환해 트랙별 예산 배낭 최적화와 마크다운 보고서로 바로 연결한다.",
          "code_path": "src/basisbook/domain/expenditure_taxonomy/classifier.py",
          "symbol_name": "classified_request_to_budget_item",
          "line_number": 231,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/expenditure_taxonomy/classifier.py#L231"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/expenditure_taxonomy",
      "target_module": "src/basisbook/domain/expenditure_taxonomy",
      "api_routes": [
        "GET /api/v1/taxonomy/catalog",
        "POST /api/v1/procurement/classify"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_expenditure_taxonomy.py"
    },
    {
      "id": "UC-17",
      "order": 17,
      "actor_id": "A04",
      "category": "safety-and-partners",
      "category_label": "예외 방어 · 근거 검증 · 제휴 확장",
      "status": "구현·검증 완료",
      "actor": "컨시어지·조달 기획자 · 수집 경계 게이트",
      "title": "비정형 웹 가격 출처(주변 상점·액티비티 URL)를 격리 크롤링 경계로 분리 라우팅하기",
      "situation": "주변 서핑 업체나 로컬 식당 메뉴판처럼 파일이 아니라 비정형 웹페이지 URL로 들어온 가격 조사 요청은 basisbook 계산 코어에서 직접 크롤링하지 않고, 격리된 외부 수집 서비스에서 7종 정제 아티팩트로 변환한 뒤 받아야 한다.",
      "expected_outcome": "URL 또는 비정형 웹 플래그가 포함된 요청을 EXTERNAL_CRAWLER_NORMALIZATION_REQUIRED로 분류해 격리 크롤러 파이프라인(JSONL/Markdown + SHA-256) 경계로 라우팅하고 코어의 무네트워크 순수성을 지킨다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py -v",
      "test_path": "tests/unit/test_expenditure_taxonomy.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "입력 출처 URL·비정형 여부 탐지 및 크롤러 경계 라우팅",
          "plain_explanation": "http/https URL 또는 비정형 웹 플래그가 있으면 외부 격리 크롤링 선행 경로로 분류한다.",
          "code_path": "src/basisbook/domain/expenditure_taxonomy/classifier.py",
          "symbol_name": "_resolve_intake_route",
          "line_number": 102,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/expenditure_taxonomy/classifier.py#L102"
        },
        {
          "step": 2,
          "label": "정제된 7종 아티팩트만 basisbook 파서로 수용",
          "plain_explanation": "외부 크롤러가 생성한 JSONL/YAML/Markdown + SHA-256 결과물만 7종 허용 게이트를 통과해 가견적에 투입된다.",
          "code_path": "src/basisbook/domain/ingestion/deterministic_parsers.py",
          "symbol_name": "parse_unit_price_candidates_from_bytes",
          "line_number": 354,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ingestion/deterministic_parsers.py#L354"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/expenditure_taxonomy",
      "target_module": "src/basisbook/domain/expenditure_taxonomy",
      "api_routes": [
        "POST /api/v1/procurement/classify"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_expenditure_taxonomy.py"
    },
    {
      "id": "UC-18",
      "order": 18,
      "actor_id": "A07",
      "category": "facility-and-labor",
      "category_label": "시설관리(FM) · 고용·노무",
      "status": "구현·검증 완료",
      "actor": "시설관리(FM) · 안전·에너지 관리자",
      "title": "연면적·층수·설비 기반 6대+ 법정 안전점검 의무 자동 판정 및 P0 바닥원가 산출",
      "situation": "호텔 연면적, 층수, 수전용량, 냉각탑, 승강기, 소방 설비 제원에 따라 시설물안전법·소방시설법·전기안전관리법·기계설비법·승강기법·감염병예방법 의무 점검과 선임 비용을 누락 없이 P0 고정 바닥원가로 확보해야 한다.",
      "expected_outcome": "건물 제원 기반 법정 안전 의무 매트릭스와 연간 P0 고정 바닥원가·점검 캘린더를 자동 산출하고 소방시설관리사·안전진단전문기관·전기/기계/승강기 법정 관리자 검토용 체크리스트를 첨부한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "건물 제원 기반 6대+ 법정 안전의무 및 P0 바닥원가 산출",
          "plain_explanation": "소방·시설물안전·전기·기계설비·승강기·감염병예방법 의무를 판정하고 연간 P0 바닥원가와 전문가 점검 목록을 산출한다.",
          "code_path": "src/basisbook/domain/facility_mgmt/statutory_and_energy.py",
          "symbol_name": "audit_statutory_facility_obligations",
          "line_number": 100,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/facility_mgmt/statutory_and_energy.py#L100"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/facility_mgmt",
      "target_module": "src/basisbook/domain/facility_mgmt",
      "api_routes": [
        "POST /api/v1/facility/statutory-audit"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-19",
      "order": 19,
      "actor_id": "A07",
      "category": "facility-and-labor",
      "category_label": "시설관리(FM) · 고용·노무",
      "status": "구현·검증 완료",
      "actor": "시설관리(FM) · 자산운용 담당자",
      "title": "ISO 41001/55001/15686-5 기반 설비 대장 및 15~30년 생애주기비용(LCC) 수리 대 교체 비교",
      "situation": "노후 냉동기·보일러·승강기를 계속 수리하며 쓸지, 고효율 설비로 선제 교체할지 15~30년 에너지비·정비비·교체비 현재가치(NPV·EUAC)로 비교해야 한다.",
      "expected_outcome": "단기 OPEX 배낭과 분리된 다년 LCC 순현재가치(NPV)·연간등가비용(EUAC)·Yield on Cost 순위표를 산출해 기술사·공인회계사 검토 자료로 제공한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "ISO 15686-5 15~30년 수리 유지 대 교체 LCC(NPV·EUAC) 비교",
          "plain_explanation": "에너지·정비·대수선·교체 CAPEX·잔존가치의 현재가치와 연간등가비용(EUAC)·Yield on Cost를 비교한다.",
          "code_path": "src/basisbook/domain/facility_mgmt/lcc_and_capex.py",
          "symbol_name": "compare_equipment_lifecycle_cost",
          "line_number": 141,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/facility_mgmt/lcc_and_capex.py#L141"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/facility_mgmt",
      "target_module": "src/basisbook/domain/facility_mgmt",
      "api_routes": [
        "POST /api/v1/facility/lcc-compare"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-20",
      "order": 20,
      "actor_id": "A08",
      "category": "hotel-remodeling",
      "category_label": "실내건축 · 인허가 · 조례",
      "status": "구현·검증 완료",
      "actor": "신축 · 리모델링 · 개발 PM",
      "title": "신축 10단계 · 리모델링 5분기 인허가 절차 및 3단 총사업비(공사·부담금·공기이자) 산출",
      "situation": "호텔 신축이나 오피스에서 호텔로의 상위군 용도변경·대수선·증축을 검토할 때 직접 공사비만 보면 인허가 용역비, 법정 부담금, 6~18개월 착공 대기 브리지 대출 이자와 휴업 공헌이익 손실이 빠져 수억~수십억 오차가 난다.",
      "expected_outcome": "신축 10단계/리모델링 5분기 인허가 체크리스트와 3단 총사업비(직간접 공사비 + 인허가·부담금 + 공기이자·공헌이익 휴업손실)를 분리 산출해 건축사·기술사·행정사 검토 패키지를 생성한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "신축 10단계·리모델링 인허가 체크리스트 및 3단 총사업비 산출",
          "plain_explanation": "직간접 공사비, 설계·감리·부담금, 브리지 대출 공기이자 및 휴업 공헌이익 손실을 3단 분리 합산한다.",
          "code_path": "src/basisbook/domain/remodeling_permit/permitting.py",
          "symbol_name": "estimate_permitting_and_total_project_cost",
          "line_number": 123,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling_permit/permitting.py#L123"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/remodeling_permit",
      "target_module": "src/basisbook/domain/remodeling_permit",
      "api_routes": [
        "POST /api/v1/permitting/total-project-cost"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-21",
      "order": 21,
      "actor_id": "A08",
      "category": "hotel-remodeling",
      "category_label": "실내건축 · 인허가 · 조례",
      "status": "구현·검증 완료",
      "actor": "개발 PM · 소유주 · 인수 실사 담당자",
      "title": "지자체 연도 고시 조례 팩 적용 + 위반건축·생활숙박시설·관광진흥개발기금·상가 환산보증금 실사",
      "situation": "서울·부산·제주·강원·경기는 하수도원인자부담금이 최대 3.5배, 부설주차장 기준이 2배 차이 난다. 또한 인수·리모델링 시 위반건축물 이행강제금, 생활숙박시설 유예, 상가 환산보증금, 관광진흥개발기금 저리융자(1.25%p 우대)를 함께 따져야 한다.",
      "expected_outcome": "지자체 코드·연도 고시 외부 데이터팩으로 부담금·주차·교육환경보호구역(50m/200m)·ZEB 5등급(신축·증축)을 계산하고, 미등록 시·군은 타 지역 대체 없이 Fail-Closed 미검증 밴드로 차단한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "5대 권역 지자체 조례 팩 적용 및 미등록 시·군 Fail-Closed 차단",
          "plain_explanation": "하수도원인자부담금·부설주차장·교육환경보호구역(50m/200m)·ZEB 5등급·환산보증금을 산출하고 미등록 지자체는 Fail-Closed 차단한다.",
          "code_path": "src/basisbook/domain/remodeling_permit/ordinance_and_audit.py",
          "symbol_name": "evaluate_regional_ordinance_and_site_risks",
          "line_number": 154,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling_permit/ordinance_and_audit.py#L154"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/remodeling_permit",
      "target_module": "src/basisbook/domain/remodeling_permit",
      "api_routes": [
        "POST /api/v1/permitting/regional-ordinance"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-22",
      "order": 22,
      "actor_id": "A10",
      "category": "valuation-tax-accounting",
      "category_label": "가치평가 · 세무 · 회계",
      "status": "구현·검증 완료",
      "actor": "소유주 · 자산운용 · 투자심의 담당자",
      "title": "다중 가치평가 시뮬레이션(Tier 1 5종 + Tier 2 4종) · 러시모어 가치분리 · 리파이낸싱 3중 제약",
      "situation": "호텔 인수·매각·리파이낸싱·손상검사를 검토할 때 10년 DCF, 직접환원법, 거래사례비교법, 러시모어(계속기업 대 순수 부동산), 최유효이용 바닥가와 LTV·DSCR·Debt Yield 한도를 비교해야 한다.",
      "expected_outcome": "시장가치·K-IFRS 1113·K-IFRS 1036 3모드를 분리해 참고 가치 밴드와 민감도 표를 산출하며, 금지 명칭(감정평가서/감정평가액)을 차단하고 감정평가사 공동 검토 패키지를 제공한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v",
      "test_path": "tests/unit/test_stage3_finance_and_audit.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "Tier 1 5종·Tier 2 4종 다중 가치평가 및 러시모어 순수 부동산 분리",
          "plain_explanation": "10년 DCF·직접환원·거래사례·원가법·러시모어 가치분리 및 잔여토지·최유효이용·GIM·객실당 참고 범위와 자본환원율 민감도를 산출한다.",
          "code_path": "src/basisbook/domain/valuation/engine.py",
          "symbol_name": "simulate_multi_method_valuation",
          "line_number": 211,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/valuation/engine.py#L211"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/valuation",
      "target_module": "src/basisbook/domain/valuation",
      "api_routes": [
        "POST /api/v1/valuation/simulate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage3_finance_and_audit.py"
    },
    {
      "id": "UC-23",
      "order": 23,
      "actor_id": "A06",
      "category": "facility-and-labor",
      "category_label": "시설관리(FM) · 고용·노무",
      "status": "구현·검증 완료",
      "actor": "인사 · 노무 · 현장 인력 관리자",
      "title": "2026~2033 국민연금 단계 인상·통상임금·8단계 규모 임계치 반영 익명 집계 노무비 시뮬레이션",
      "situation": "국민연금 사업주 부담률은 2026년 4.75%에서 2033년 6.50%로 매년 인상되며, 2024.12 통상임금 판결과 상시근로자 5/10/30/50/100/150/200/300명 임계치(중대재해·장애인부담금 5구간·공휴일 15일)에 따라 총인건비가 급변한다.",
      "expected_outcome": "개인식별정보 없는 익명 집계 인력표만으로 2026~2033년 총노무비, 연금 상한(637만/659만) 반영분, 8단계 임계치 경보 및 장애인고용부담금을 산출하고 공인노무사 검토 자료를 생성한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "2026~2033 국민연금 단계 인상 및 통상임금 익명 집계 추정",
          "plain_explanation": "개인정보 없는 익명 임금군만으로 2026~2033년 연금 요율(4.75%->6.50%)·상한·통상임금 연장수당 영향을 산출한다.",
          "code_path": "src/basisbook/domain/labor_hr_kr/payroll.py",
          "symbol_name": "project_korea_payroll_2026_to_2033",
          "line_number": 172,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/labor_hr_kr/payroll.py#L172"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/labor_hr_kr",
      "target_module": "src/basisbook/domain/labor_hr_kr",
      "api_routes": [
        "POST /api/v1/labor/payroll-projection"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-24",
      "order": 24,
      "actor_id": "A06",
      "category": "facility-and-labor",
      "category_label": "시설관리(FM) · 고용·노무",
      "status": "구현·검증 완료",
      "actor": "인사 · 노무 · 현장 인력 관리자",
      "title": "4조3교대(4.75명)·E-9 외국인근로자·건설일용(월 8일/원천징수 2.97%/퇴직공제)·불법파견 점검",
      "situation": "24시간 프런트·시설 교대, 호텔 청소·주방보조·음식서비스 E-9 외국인근로자, 건설·연회 일용직 원천징수(1일 15만 공제, 지방 포함 2.97%) 및 민간 50억 이상 퇴직공제(8,700원/일), 하우스키핑 외주 파견 리스크를 점검해야 한다.",
      "expected_outcome": "교대 예비인력(4.75명)·야간 휴게 1시간·E-9 부대비용·일용직 4대보험/원천징수 분기 및 외주 위장도급 사전 점검표를 출력하고 공인노무사·변호사·특수건강진단기관 경계를 명시한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "4조3교대(4.75명)·E-9 부대비용·일용 원천징수(2.97%)·퇴직공제 산출",
          "plain_explanation": "교대 예비인력, 야간 휴게, E-9 부대비용, 월 8일 4대보험 분기, 일용 원천징수 및 퇴직공제(8,700원/일)를 계산한다.",
          "code_path": "src/basisbook/domain/labor_hr_kr/payroll.py",
          "symbol_name": "audit_shift_e9_and_daily_workers",
          "line_number": 219,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/labor_hr_kr/payroll.py#L219"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/labor_hr_kr",
      "target_module": "src/basisbook/domain/labor_hr_kr",
      "api_routes": [
        "POST /api/v1/labor/shift-and-contractor-audit"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-25",
      "order": 25,
      "actor_id": "A10",
      "category": "valuation-tax-accounting",
      "category_label": "가치평가 · 세무 · 회계",
      "status": "구현·검증 완료",
      "actor": "소유주 · 재무 · 세무 담당자",
      "title": "2026 한국 5대 세목 시뮬레이션 (법인세·대도시 6분기 취득세·보유세·부가세·특례)",
      "situation": "호텔 취득·리모델링·보유·운영 시 2026년 시행 법인세(10~25%, 리츠/PFV 소규모 제외), 과밀억제권역 5년 미만 6분기 취득세(9.4%/5.08%/9.08%/2.2%/6.6%/0%), 리츠/PFV 2년 추징, 스프링클러 감면(47조의6), 창업감면, 사치성 중과(13.4%/4.0%), 재산·종부세, 부가세(외국인 환급 2028-12-31·식음료 의제매입 6/106)를 시뮬레이션해야 한다.",
      "expected_outcome": "2026년 시행일 버전 세율 팩으로 5대 세목 참고 추정치와 세후 현금흐름을 산출하며, 금지 명칭(세무조정계산서·확정 환급액)을 차단하고 세무사 검토 명세를 제공한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v",
      "test_path": "tests/unit/test_stage3_finance_and_audit.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "2026 한국 5대 세목(법인·취득·보유·부가·특례) 통합 시뮬레이션",
          "plain_explanation": "법인세 4구간(REIT/PFV 소액구간 배제), 재산세·도시지역분 0.14%·교육세 20%·종부세 80억 기준, 부가세 의제매입(6/106)·외국인 환급 일몰(2028-12-31)을 적산한다.",
          "code_path": "src/basisbook/domain/tax_accounting_kr/taxes.py",
          "symbol_name": "simulate_korea_five_taxes",
          "line_number": 242,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/tax_accounting_kr/taxes.py#L242"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/tax_accounting_kr",
      "target_module": "src/basisbook/domain/tax_accounting_kr",
      "api_routes": [
        "POST /api/v1/tax/korea-five-taxes"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage3_finance_and_audit.py"
    },
    {
      "id": "UC-26",
      "order": 26,
      "actor_id": "A10",
      "category": "valuation-tax-accounting",
      "category_label": "가치평가 · 세무 · 회계",
      "status": "구현·검증 완료",
      "actor": "재무 · 회계 결산 담당자",
      "title": "K-IFRS 8개 기준서 이중 원장 요약 브리지 및 2027 K-IFRS 1118 MPM 차이조정표",
      "situation": "직영 호텔(K-IFRS 1016)과 통임대 부동산(1040)의 회계·세무 일시적 차이(1012 비할인 이연법인세), 리스부채(1116), 손상검사(1036), 2027년 시행 K-IFRS 1118 경영진 정의 성과측정치(MPM) 차이조정을 순환참조 없이 요약해야 한다.",
      "expected_outcome": "단방향 비순환 그래프(DAG)로 회계-세무 이중 원장 요약표와 K-IFRS 1118 MPM 차이조정 초안을 출력하고 공인회계사·외부감사인 독립성 자가점검 경고를 부착한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v",
      "test_path": "tests/unit/test_stage3_finance_and_audit.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "K-IFRS 8개 기준서 이중 원장 브리지 및 2027 1118 MPM 차이조정",
          "plain_explanation": "1016/1040 분류, 1023 차입원가, 1036 손상, 1113 공정가치, 1116 리스, 1012 미할인 이연법인세와 2027 K-IFRS 1118 MPM 영업이익 조정표를 산출한다.",
          "code_path": "src/basisbook/domain/tax_accounting_kr/kifrs_bridge.py",
          "symbol_name": "build_kifrs_eight_standards_bridge",
          "line_number": 106,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/tax_accounting_kr/kifrs_bridge.py#L106"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/tax_accounting_kr",
      "target_module": "src/basisbook/domain/tax_accounting_kr",
      "api_routes": [
        "POST /api/v1/accounting/kifrs-bridge"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage3_finance_and_audit.py"
    },
    {
      "id": "UC-27",
      "order": 27,
      "actor_id": "A11",
      "category": "safety-and-partners",
      "category_label": "보안 · 개인정보 · 제휴 · 자격사",
      "status": "구현·검증 완료",
      "actor": "보안 · 개인정보 보호 책임자 · 전 API 이용자",
      "title": "개인정보 보호법·신용정보법 입구 HTTP 422 차단, 원문 비반사 및 국외이전(제28조의8) 게이트",
      "situation": "급여·노무·금융 파일 업로드 중 주민등록번호(동의 있어도 금지), 외국인등록번호, 여권번호, 야간작업 특수건강진단 결과(민감정보), 개인신용정보가 유입되거나 해외 LLM·추적 서버로 국외이전되면 중대 법령 위반이 발생한다.",
      "expected_outcome": "파싱·로그·저장 전 순수 표준 라이브러리 입구 차단기(api/privacy_guard.py)가 HTTP 422로 즉시 거부하고 예외·로그 원문 반사를 금지하며, 해외 LLM 전송은 BASISBOOK_ALLOW_OVERSEAS_LLM=false 및 익명 증명 토큰으로 차단한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v",
      "test_path": "tests/unit/test_privacy_and_compliance.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "원시 HTTP 본문 입구 개인·신용·민감정보 스캔",
          "plain_explanation": "파싱·로깅 이전 단계에서 주민번호·외국인번호·여권·운전면허·카드번호·특수건강진단 결과·개인신용정보를 결정론적으로 스캔한다.",
          "code_path": "src/basisbook/api/privacy_guard.py",
          "symbol_name": "scan_raw_bytes_for_prohibited_data",
          "line_number": 211,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/api/privacy_guard.py#L211"
        },
        {
          "step": 2,
          "label": "원문 비반사 HTTP 422 차단 응답 생성",
          "plain_explanation": "위반 탐지 시 입력 원문은 한 글자도 반사하지 않고 위반 범주·경로·법령 근거 코드만 반환한다.",
          "code_path": "src/basisbook/api/privacy_guard.py",
          "symbol_name": "build_privacy_block_response",
          "line_number": 223,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/api/privacy_guard.py#L223"
        },
        {
          "step": 3,
          "label": "국외이전(개인정보 보호법 제28조의8) Fail-Closed 게이트",
          "plain_explanation": "BASISBOOK_ALLOW_OVERSEAS_LLM=false 기본값으로 해외 전송을 차단하고 국내 리전 우선·익명 증명 토큰·2차 재스캔을 강제한다.",
          "code_path": "src/basisbook/api/privacy_guard.py",
          "symbol_name": "evaluate_overseas_transfer_gate",
          "line_number": 254,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/api/privacy_guard.py#L254"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/api/privacy_guard.py",
      "target_module": "src/basisbook/api/privacy_guard.py",
      "api_routes": [
        "POST /api/v1/estimates/from-file",
        "POST /api/v1/hotel/operations/estimate",
        "POST /api/v1/budget/optimize",
        "POST /api/v1/procurement/classify"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_privacy_and_compliance.py"
    },
    {
      "id": "UC-28",
      "order": 28,
      "actor_id": "A12",
      "category": "safety-and-partners",
      "category_label": "보안 · 개인정보 · 제휴 · 자격사",
      "status": "구현·검증 완료",
      "actor": "감사 담당자 · 경영진 · 15개 국가 전문자격사 협업자",
      "title": "ComplianceGuardedArtifact 비우회 면책 봉투 · 금지명칭 차단 · 15개 국가 전문자격사 핸드오프",
      "situation": "참고용 시뮬레이션 결과가 법정 감정평가서·세무조정계산서·회계감사보고서·노무진단서·설계도서로 오인되거나, 약관법 제7조 무효 포괄면책·인공지능 기본법 제31조 미표시·고영향 AI(채용/대출심사) 위반이 발생하면 안 된다.",
      "expected_outcome": "모든 응답·마크다운·웹 UI에 비우회 면책 봉투(약관법 제7조·표시광고법 제10조·AI 기본법 제31조)와 15개 법정 업역 핸드오프 패키지를 주입하고, 금지 명칭 발견 시 Fail-Closed 차단 및 사전 고지 증적을 GCS Bucket Lock에 3~5년 보관한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v",
      "test_path": "tests/unit/test_privacy_and_compliance.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "법정 금지명칭 Fail-Closed 탐지",
          "plain_explanation": "감정평가서·세무조정계산서·회계감사보고서·법률의견서 등 금지 명칭이 출력에 포함되면 직렬화 직전 즉시 차단한다.",
          "code_path": "src/basisbook/domain/compliance/guard.py",
          "symbol_name": "detect_forbidden_statutory_titles",
          "line_number": 198,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/compliance/guard.py#L198"
        },
        {
          "step": 2,
          "label": "15개 국가 전문자격사·법정 등록업종 매핑",
          "plain_explanation": "유상 알선 금지 원칙 아래 도메인별 협업 대상 국가 전문자격사 및 법정 등록업종 목록을 자동 매핑한다.",
          "code_path": "src/basisbook/domain/compliance/guard.py",
          "symbol_name": "resolve_handoff_professions",
          "line_number": 181,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/compliance/guard.py#L181"
        },
        {
          "step": 3,
          "label": "ComplianceGuardedArtifact 비우회 면책 봉투 포장",
          "plain_explanation": "약관법 제7조 고의·중과실 유보, 표시광고법 제10조 산술 한정, AI 기본법 제31조 표시와 비식별 SHA-256 해시를 모든 계산 응답에 강제 부착한다.",
          "code_path": "src/basisbook/domain/compliance/guard.py",
          "symbol_name": "wrap_compliance_guarded_artifact",
          "line_number": 256,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/compliance/guard.py#L256"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/compliance",
      "target_module": "src/basisbook/domain/compliance",
      "api_routes": [
        "POST /api/v1/estimates/from-file",
        "POST /api/v1/hotel/operations/estimate",
        "POST /api/v1/budget/optimize",
        "POST /api/v1/procurement/classify"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_privacy_and_compliance.py"
    },
    {
      "id": "UC-29",
      "order": 29,
      "actor_id": "A01",
      "category": "hotel-procurement",
      "category_label": "호텔 조달 · 운영 · 매출",
      "status": "구현·검증 완료",
      "actor": "호텔 구매 · 객실 · 자재 담당자",
      "title": "가견적서 다중 포맷(Markdown · JSON) 내보내기 및 10회 결정론 해시 재현 검증",
      "situation": "산출된 가견적서와 원본 출처 부록을 보고서 문서(Markdown)와 시스템 연동 데이터(JSON)로 내보내야 하며, 같은 입력을 여러 번 실행해도 1원 오차 없이 동일한 해시가 재현되어야 한다.",
      "expected_outcome": "화면·API·명령줄 어디서 실행해도 동일한 calculation_hash_sha256과 원가 요약표·상세표·출처 좌표 부록 마크다운을 출력한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_008_renders_markdown_report_matching_exact_totals_and_sources -v",
      "test_path": "tests/unit/test_estimation_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "결정론적 가견적 산출 및 SHA-256 봉인",
          "plain_explanation": "동일 입력과 PricingPolicy에 대해 항상 동일한 Decimal 총액과 calculation_hash_sha256을 계산한다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "compute_preliminary_estimate",
          "line_number": 361,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L361"
        },
        {
          "step": 2,
          "label": "원가 요약표·출처 부록 마크다운 렌더링",
          "plain_explanation": "산출 수치와 100% 일치하는 원가 요약표, 항목별 수식, 원본 파일 좌표 부록 마크다운을 생성한다.",
          "code_path": "src/basisbook/domain/estimation/formatter.py",
          "symbol_name": "render_estimate_markdown",
          "line_number": 69,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/formatter.py#L69"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/estimation",
      "target_module": "src/basisbook/domain/estimation",
      "api_routes": [
        "POST /api/v1/estimates/from-file"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_estimation_engine.py"
    },
    {
      "id": "UC-30",
      "order": 30,
      "actor_id": "A01",
      "category": "hotel-procurement",
      "category_label": "호텔 조달 · 운영 · 매출",
      "status": "구현·검증 완료",
      "actor": "호텔 구매 · 객실 · 자재 담당자",
      "title": "거래처 단가 유효기간 만료 임박·경과 추적 및 재견적 경보",
      "situation": "거래처 견적서와 기준 단가표는 유효기간이 지나면 시세 변동으로 예산 오차를 유발하므로 만료 임박·경과 단가를 발주 전에 일괄 식별해야 한다.",
      "expected_outcome": "기준일 대비 만료 임박(D-14) 및 만료 경과 거래처 후보 목록을 분류하고 재견적 요청 체크리스트를 출력한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v",
      "test_path": "tests/unit/test_stage1_ops_and_analytics.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "거래처 단가 유효기간 일괄 감사 및 재견적 체크리스트 산출",
          "plain_explanation": "기준일 대비 만료 임박(D-14)·만료 경과·유효기간 미기재 견적을 분류하고 SHA-256 해시를 봉인한다.",
          "code_path": "src/basisbook/domain/estimation/expiry.py",
          "symbol_name": "audit_candidate_quote_expiry",
          "line_number": 129,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/expiry.py#L129"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/estimation",
      "target_module": "src/basisbook/domain/estimation",
      "api_routes": [
        "POST /api/v1/estimates/expiry-audit",
        "GET /api/v1/ref-packs",
        "POST /api/v1/ref-packs"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage1_ops_and_analytics.py"
    },
    {
      "id": "UC-31",
      "order": 31,
      "actor_id": "A01",
      "category": "hotel-procurement",
      "category_label": "호텔 조달 · 운영 · 매출",
      "status": "구현·검증 완료",
      "actor": "호텔 구매 · 객실 · 자재 담당자",
      "title": "가견적 대 실제 발주·집행 실적 차이 분석 (Budget-vs-Actual Variance)",
      "situation": "발주 완료 후 실제 세금계산서·집행 금액과 초기 가견적을 품목별·단가/수량 요인별로 분해해 다음 분기 기준 단가를 보정해야 한다.",
      "expected_outcome": "품목별 가격 차이(Price Variance)와 수량 차이(Quantity Variance)를 Decimal로 분해하고 오차 임계 초과 원인을 보고한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v",
      "test_path": "tests/unit/test_stage1_ops_and_analytics.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "가격 차이·수량 차이 정확 분해 및 다음 분기 기준 단가 보정",
          "plain_explanation": "가견적과 실적 간 총차이를 Price Variance와 Quantity Variance로 보존식 오차 0원으로 분해하고 허용 오차 초과를 탐지한다.",
          "code_path": "src/basisbook/domain/variance_analytics/engine.py",
          "symbol_name": "analyze_budget_vs_actual_variance",
          "line_number": 137,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/variance_analytics/engine.py#L137"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/variance_analytics",
      "target_module": "src/basisbook/domain/variance_analytics",
      "api_routes": [
        "POST /api/v1/estimates/variance"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage1_ops_and_analytics.py"
    },
    {
      "id": "UC-32",
      "order": 32,
      "actor_id": "A02",
      "category": "budget-knapsack",
      "category_label": "전사 36종 · P0/P1 배낭",
      "status": "구현·검증 완료",
      "actor": "총지배인 · 전사 예산 결재자",
      "title": "근거 누락·유효기간 경과·임계 초과 가견적 사람 승인 대기 및 테넌트 제어",
      "situation": "단가 근거가 없는 추정 항목, 만료 견적, 또는 승인 임계 금액을 넘은 가견적이 자동 확정되지 않고 정당한 소속 승인권자만 승인·반려할 수 있어야 한다.",
      "expected_outcome": "requires_human_approval=True와 사유 코드를 반환해 자동 확정을 차단하고, 타 테넌트 승인 요청은 제어 정책으로 거부한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_007_flags_human_approval_on_fallback_expired_or_threshold_exceeded -v",
      "test_path": "tests/unit/test_estimation_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "가견적 승인 대기 플래그 및 사유 코드 판정",
          "plain_explanation": "추정 폴백, 만료 단가, 임계 금액 초과 시 requires_human_approval=True와 구체 사유를 설정한다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "compute_preliminary_estimate",
          "line_number": 361,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L361"
        },
        {
          "step": 2,
          "label": "테넌트 소유권 기반 승인·취소 제어 인가",
          "plain_explanation": "승인권자가 동일 테넌트 권한을 보유한 경우에만 실행 승인·취소 제어 동작을 허용한다.",
          "code_path": "src/basisbook/domain/policies/control_guard_policy.py",
          "symbol_name": "authorize_run_control_action",
          "line_number": 69,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/control_guard_policy.py#L69"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/estimation",
      "target_module": "src/basisbook/domain/estimation",
      "api_routes": [
        "POST /api/v1/estimates/from-file",
        "POST /api/v1/budget/optimize"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_estimation_engine.py"
    },
    {
      "id": "UC-33",
      "order": 33,
      "actor_id": "A02",
      "category": "budget-knapsack",
      "category_label": "전사 36종 · P0/P1 배낭",
      "status": "구현·검증 완료",
      "actor": "총지배인 · 전사 예산 결재자",
      "title": "OPEX · FF&E Reserve · CAPEX 3트랙 자본화 분리 및 구조화 P0 증빙 검증",
      "situation": "호텔 계약 의무 FF&E Reserve(매출 4%) 지출이 일상 OPEX나 대형 CAPEX와 섞이면 자본화 기준과 결재선이 어긋나고 단순 텍스트 증빙만으로 P0가 통과될 위험이 있다.",
      "expected_outcome": "모든 지출을 OPEX / FF&E Reserve / CAPEX 3트랙으로 분리하고, P0 승격에는 SHA-256 문서 해시·만기일·계측값 기반 구조화 증빙을 강제한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v",
      "test_path": "tests/unit/test_stage1_ops_and_analytics.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "OPEX · FF&E Reserve · CAPEX 3트랙 분리 및 구조화 P0 증빙 검증",
          "plain_explanation": "3트랙 자본화 분리와 64자 SHA-256 문서 해시·만기일·계측값 기반 구조화 P0 증빙 미충족 시 P1 자동 강등을 강제한다.",
          "code_path": "src/basisbook/domain/expenditure_taxonomy/three_track.py",
          "symbol_name": "classify_three_track_and_structured_p0",
          "line_number": 121,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/expenditure_taxonomy/three_track.py#L121"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/expenditure_taxonomy",
      "target_module": "src/basisbook/domain/expenditure_taxonomy",
      "api_routes": [
        "POST /api/v1/procurement/classify"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage1_ops_and_analytics.py"
    },
    {
      "id": "UC-34",
      "order": 34,
      "actor_id": "A02",
      "category": "hotel-procurement",
      "category_label": "호텔 조달 · 운영 · 매출",
      "status": "구현·검증 완료",
      "actor": "총지배인 · 전사 예산 결재자",
      "title": "USALI 12판 Schedule 10·11·1-1·15·16 완전 반영 및 안정화 연간 NOI 변환",
      "situation": "월간 운영 GOP에서 위탁경영수수료(Schedule 10), 비운영 세금·보험·임차료(Schedule 11), 일회성 손익을 차감하지 않고 가치평가로 넘기면 순영업소득(NOI)이 과대계상된다.",
      "expected_outcome": "USALI 12판 전체 하위 스케줄과 일회성 표식(is_non_recurring)을 반영한 AnnualStabilizedNoiAdapter로 단방향 안정화 연간 NOI를 출력한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v",
      "test_path": "tests/unit/test_stage1_ops_and_analytics.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "USALI 12판 Schedule 10·11 차감 및 일회성 제외 안정화 연간 NOI 산출",
          "plain_explanation": "위탁경영수수료(Schedule 10)·비운영비용(Schedule 11)·FF&E Reserve·일회성 손익을 정규화해 단방향 안정화 NOI를 산출한다.",
          "code_path": "src/basisbook/domain/hotel_operations/stabilized_noi.py",
          "symbol_name": "compute_annual_stabilized_noi",
          "line_number": 95,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/hotel_operations/stabilized_noi.py#L95"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/hotel_operations",
      "target_module": "src/basisbook/domain/hotel_operations",
      "api_routes": [
        "POST /api/v1/hotel/operations/stabilized-noi"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage1_ops_and_analytics.py"
    },
    {
      "id": "UC-35",
      "order": 35,
      "actor_id": "A03",
      "category": "hotel-procurement",
      "category_label": "호텔 조달 · 운영 · 매출",
      "status": "구현·검증 완료",
      "actor": "식음료(F&B) · 연회 · 세일즈(OTA) 담당자",
      "title": "식자재·음료 원가율(F&B Cost %)·연회 행사 가견적 및 면세농산물 의제매입 연계",
      "situation": "조식 뷔페·레스토랑·대규모 연회 행사마다 식자재·음료 원가율, 단기 연회 도우미 인건비, 면세농산물 의제매입세액공제(6/106) 효과를 반영한 가견적이 필요하다.",
      "expected_outcome": "USALI Schedule 2 기준 식음료·연회 원가율과 행사별 공헌이익 가견적을 산출하고 세무 시뮬레이션(UC-25)에 면세농산물 매입 집계치를 단방향 전달한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v",
      "test_path": "tests/unit/test_stage1_ops_and_analytics.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "식음·연회 원가율·공헌이익 및 면세농산물 의제매입(6/106) 계산",
          "plain_explanation": "식자재·음료 원가율, 연회 단기 인건비, 6/106 의제매입세액공제 추정치와 행사 공헌이익을 산출한다.",
          "code_path": "src/basisbook/domain/fnb_banquet/engine.py",
          "symbol_name": "evaluate_fnb_and_banquet_estimate",
          "line_number": 83,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/fnb_banquet/engine.py#L83"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/fnb_banquet",
      "target_module": "src/basisbook/domain/fnb_banquet",
      "api_routes": [
        "POST /api/v1/hotel/fnb/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage1_ops_and_analytics.py"
    },
    {
      "id": "UC-36",
      "order": 36,
      "actor_id": "A03",
      "category": "hotel-procurement",
      "category_label": "호텔 조달 · 운영 · 매출",
      "status": "구현·검증 완료",
      "actor": "식음료(F&B) · 연회 · 세일즈(OTA) 담당자",
      "title": "OTA 수수료·마케팅 채널 원가 및 순기여 객실수익(Net RevPAR) 비교",
      "situation": "자사 웹사이트 직판, 글로벌 OTA(15~22% 수수료), 기업체·단체 특가 채널 간 판매 수수료와 광고비를 차감한 순기여 수익을 비교해 채널 믹스를 정해야 한다.",
      "expected_outcome": "채널별 총 ADR, OTA 수수료, 마케팅·결제 수수료를 차감한 Net ADR·Net RevPAR 비교표와 성수기/비수기 최적 채널 배분 참고안을 출력한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v",
      "test_path": "tests/unit/test_stage1_ops_and_analytics.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "채널별 수수료·마케팅 차감 Net ADR · Net RevPAR 비교 산출",
          "plain_explanation": "직판·OTA·기업체 채널의 수수료·결제비·광고비를 차감한 Net ADR과 혼합 Net RevPAR 순위를 산출한다.",
          "code_path": "src/basisbook/domain/channel_revenue/engine.py",
          "symbol_name": "compare_distribution_channels",
          "line_number": 117,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/channel_revenue/engine.py#L117"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/channel_revenue",
      "target_module": "src/basisbook/domain/channel_revenue",
      "api_routes": [
        "POST /api/v1/hotel/channels/net-revpar"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage1_ops_and_analytics.py"
    },
    {
      "id": "UC-37",
      "order": 37,
      "actor_id": "A04",
      "category": "safety-and-partners",
      "category_label": "보안 · 개인정보 · 제휴 · 자격사",
      "status": "구현·검증 완료",
      "actor": "컨시어지 · 제휴 상품 기획자",
      "title": "주변 상점·액티비티 거리·시즌·날씨 조건별 대체 공급자 비교 및 수수료 정산",
      "situation": "우천 시 해양 액티비티를 실내 스파·문화 바우처로 전환하거나 성수기 제휴 식당·셔틀 공급자를 비교할 때 거리·시즌·수수료율 차이를 반영해 마진을 계산해야 한다.",
      "expected_outcome": "정제된 제휴 단가(7종 파일) 기준으로 거리·날씨 대체 시나리오별 고객 판매가·공급 원가·제휴 수수료 정산 비교표를 출력한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v",
      "test_path": "tests/unit/test_stage1_ops_and_analytics.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "거리·시즌·우천 대체 조건별 제휴 공급자 마진·정산 비교",
          "plain_explanation": "우천 시 실내 대체 공급자 자동 선정, 시즌 할증 원가·제휴 수수료 정산 비교표를 산출한다.",
          "code_path": "src/basisbook/domain/partner_packages/engine.py",
          "symbol_name": "compare_partner_suppliers",
          "line_number": 116,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/partner_packages/engine.py#L116"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/partner_packages",
      "target_module": "src/basisbook/domain/partner_packages",
      "api_routes": [
        "POST /api/v1/partners/supplier-compare"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage1_ops_and_analytics.py"
    },
    {
      "id": "UC-38",
      "order": 38,
      "actor_id": "A05",
      "category": "budget-knapsack",
      "category_label": "전사 36종 · P0/P1 배낭",
      "status": "구현·검증 완료",
      "actor": "사무 · 경영지원 · IT · FinOps 담당자",
      "title": "클라우드·AI API 토큰·SaaS/ERP 구독 FinOps 가견적 및 중복·유휴 절감 비교",
      "situation": "클라우드 과금, 대규모 언어 모델 API 토큰, 부서별 SaaS·ERP·IDE 구독이 누적되면서 월간 고정비가 증가해 유휴·중복 좌석 절감 시나리오를 비교해야 한다.",
      "expected_outcome": "구독 좌석·사용량 파일(CSV/JSON)로 월·연간 총비용, 유휴 라이선스 절감액, P0 필수 인프라 대 P1 선택 구독 우선순위를 산출한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v",
      "test_path": "tests/unit/test_stage1_ops_and_analytics.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "클라우드·AI 토큰·SaaS 유휴/중복 절감 및 P0/P1 감사",
          "plain_explanation": "좌석 사용률과 중복 구독 여부를 계산해 연간 절감액과 P0 필수 인프라·P1 선택 구독 예산을 분리한다.",
          "code_path": "src/basisbook/domain/it_finops/engine.py",
          "symbol_name": "audit_it_subscriptions",
          "line_number": 160,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/it_finops/engine.py#L160"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/it_finops",
      "target_module": "src/basisbook/domain/it_finops",
      "api_routes": [
        "POST /api/v1/finops/subscription-audit"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage1_ops_and_analytics.py"
    },
    {
      "id": "UC-39",
      "order": 39,
      "actor_id": "A05",
      "category": "budget-knapsack",
      "category_label": "전사 36종 · P0/P1 배낭",
      "status": "구현·검증 완료",
      "actor": "사무 · 경영지원 · IT · FinOps 담당자",
      "title": "전산장비·사무용품·복리후생·법무/세무 자문 OPEX 7종 자동 분류 및 결재선 편성",
      "situation": "노트북·모니터·사무용품·탕비·복리후생·자문료 요청이 호텔 운영이나 공사 요청과 섞여 들어올 때 사무/IT 운영 트랙(7종)으로 분리해 IT/FinOps·경영지원 결재선으로 보내야 한다.",
      "expected_outcome": "36종 표준 사전 중 사무/전산/IT 영역 7종을 결정론적으로 매칭하고 미증빙 P0 강등 및 전담 결재선 보고서를 생성한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py -v",
      "test_path": "tests/unit/test_expenditure_taxonomy.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "사무·전산·IT 7종 표준 사전 조회",
          "plain_explanation": "OFFICE_IT_OPERATIONS 영역의 7개 표준 지출 정의와 기본 결재선·단가 구조를 조회한다.",
          "code_path": "src/basisbook/domain/expenditure_taxonomy/catalog.py",
          "symbol_name": "list_taxonomy_by_domain",
          "line_number": 604,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/expenditure_taxonomy/catalog.py#L604"
        },
        {
          "step": 2,
          "label": "요청 자동 분류 및 P0 증빙 판정",
          "plain_explanation": "자유 텍스트 구매 요청을 사무/IT 표준 코드로 분류하고 무증빙 P0 요청은 자동 P1 강등한다.",
          "code_path": "src/basisbook/domain/expenditure_taxonomy/classifier.py",
          "symbol_name": "classify_purchase_request",
          "line_number": 165,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/expenditure_taxonomy/classifier.py#L165"
        },
        {
          "step": 3,
          "label": "결재선·분류 리포트 마크다운 출력",
          "plain_explanation": "부서·IT FinOps 결재선과 강등 사유 체크리스트가 포함된 분류 리포트를 렌더링한다.",
          "code_path": "src/basisbook/domain/expenditure_taxonomy/formatter.py",
          "symbol_name": "render_classification_report_markdown",
          "line_number": 48,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/expenditure_taxonomy/formatter.py#L48"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/expenditure_taxonomy",
      "target_module": "src/basisbook/domain/expenditure_taxonomy",
      "api_routes": [
        "GET /api/v1/taxonomy/catalog",
        "POST /api/v1/procurement/classify"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_expenditure_taxonomy.py"
    },
    {
      "id": "UC-40",
      "order": 40,
      "actor_id": "A05",
      "category": "budget-knapsack",
      "category_label": "전사 36종 · P0/P1 배낭",
      "status": "구현·검증 완료",
      "actor": "사무 · 경영지원 · IT · FinOps 담당자",
      "title": "ISMS-P·도메인·SSL 인증서·법정 필수교육 P0 유지 원가 관리",
      "situation": "도메인·SSL 만료, ISMS-P 인증 심사, 개인정보·산업안전·성희롱 예방 등 법정 필수교육 누락은 서비스 중단 및 과태료 사유이므로 연간 P0 바닥원가로 고정 관리해야 한다.",
      "expected_outcome": "만기일과 법정 주기가 부착된 정보보호·교육 P0 바닥원가 캘린더와 누락 경보를 산출한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v",
      "test_path": "tests/unit/test_stage1_ops_and_analytics.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "정보보호·도메인·SSL·법정 필수교육 P0 바닥원가 및 만기 경보 산출",
          "plain_explanation": "ISMS-P·도메인·SSL·법정 필수교육의 연간 P0 바닥원가와 만료 경과·만료 임박 경보 캘린더를 산출한다.",
          "code_path": "src/basisbook/domain/it_finops/engine.py",
          "symbol_name": "evaluate_security_and_training_baseline",
          "line_number": 195,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/it_finops/engine.py#L195"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/it_finops",
      "target_module": "src/basisbook/domain/it_finops",
      "api_routes": [
        "POST /api/v1/finops/security-baseline"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage1_ops_and_analytics.py"
    },
    {
      "id": "UC-41",
      "order": 41,
      "actor_id": "A06",
      "category": "facility-and-labor",
      "category_label": "시설관리(FM) · 고용·노무",
      "status": "구현·검증 완료",
      "actor": "인사 · 노무 · 현장 인력 관리자",
      "title": "8단계 상시근로자 임계치(5~300인)·장애인고용부담금 5구간·안전보건 선임 의무 판정",
      "situation": "객실 증축이나 직영 전환으로 상시근로자 수가 5·10·30·50·100·150·200·300명을 넘을 때마다 취업규칙·노사협의회·안전보건관리자·장애인고용부담금(5구간)·고용보험료율 계단이 급변한다.",
      "expected_outcome": "익명 인원 수만으로 8단계 임계치 도달 경보, 장애인고용부담금(월 1,295,000~2,156,880원 5구간) 추정, 법정 선임 인건비 증가분을 산출하고 공인노무사 검토 경계를 안내한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "8단계 근로자 임계치 및 5구간 장애인고용부담금 판정",
          "plain_explanation": "익명 상시근로자 수만으로 8단계 법정 의무 도달 경보와 5구간 장애인고용부담금·법정 선임 원가를 산출한다.",
          "code_path": "src/basisbook/domain/labor_hr_kr/workforce_audit.py",
          "symbol_name": "evaluate_headcount_thresholds_and_levy",
          "line_number": 112,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/labor_hr_kr/workforce_audit.py#L112"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/labor_hr_kr",
      "target_module": "src/basisbook/domain/labor_hr_kr",
      "api_routes": [
        "POST /api/v1/labor/headcount-thresholds"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-42",
      "order": 42,
      "actor_id": "A06",
      "category": "facility-and-labor",
      "category_label": "시설관리(FM) · 고용·노무",
      "status": "구현·검증 완료",
      "actor": "인사 · 노무 · 현장 인력 관리자",
      "title": "외주 하우스키핑·시설 도급의 파견법 위장도급·불법파견 사전 점검",
      "situation": "호텔 객실 정비·시설·보안 외주 운영 시 원청 관리자가 직접 업무 지시·근태 통제를 하면 파견법상 불법파견·직접고용 의무 리스크가 발생한다.",
      "expected_outcome": "도급 계약·현장 지휘 구조 체크리스트로 위장도급 위험 항목과 직고용 전환 시 비용 영향 시뮬레이션을 제시하고 공인노무사·변호사 검토를 안내한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "외주 도급 5대 위장도급 지표 점수화 및 직고용 전환 비용 차액 산출",
          "plain_explanation": "원청 지휘명령·근태통제·혼재근무 등 5대 위험 지표를 점검하고 직고용 전환 시 연 비용 차액을 계산한다.",
          "code_path": "src/basisbook/domain/labor_hr_kr/workforce_audit.py",
          "symbol_name": "audit_outsourcing_dispatch_risk",
          "line_number": 163,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/labor_hr_kr/workforce_audit.py#L163"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/labor_hr_kr",
      "target_module": "src/basisbook/domain/labor_hr_kr",
      "api_routes": [
        "POST /api/v1/labor/contractor-compliance"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-43",
      "order": 43,
      "actor_id": "A07",
      "category": "facility-and-labor",
      "category_label": "시설관리(FM) · 고용·노무",
      "status": "구현·검증 완료",
      "actor": "시설관리(FM) · 안전 · 에너지 관리자",
      "title": "에너지·수도·광열(EWW) 계절 변동 추정 및 CMMS/BEMS 7종 집계 파일 읽기 연동",
      "situation": "하계 냉방·동계 난방·점유율 변동에 따라 전기·가스·수도(USALI EWW) 비용이 크게 달라지므로 기존 CMMS/BEMS 내보내기 파일(CSV/JSON)을 읽어 계절별 에너지 예산을 추정해야 한다.",
      "expected_outcome": "7종 파일 파서로 CMMS/BEMS 계측 집계를 읽어 계절별 에너지·수도 원가 예측과 이상 소비 경보를 산출한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "CMMS/BEMS 월별 계측 집계 기반 USALI EWW 계절 예측 및 이상 소비 탐지",
          "plain_explanation": "계절별 전기·가스·수도 소비를 집계해 연간 예측과 평균 대비 15% 초과 이상 소비월을 탐지한다.",
          "code_path": "src/basisbook/domain/facility_mgmt/statutory_and_energy.py",
          "symbol_name": "forecast_seasonal_energy_baseline",
          "line_number": 196,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/facility_mgmt/statutory_and_energy.py#L196"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/facility_mgmt",
      "target_module": "src/basisbook/domain/facility_mgmt",
      "api_routes": [
        "POST /api/v1/facility/energy-baseline"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-44",
      "order": 44,
      "actor_id": "A07",
      "category": "facility-and-labor",
      "category_label": "시설관리(FM) · 고용·노무",
      "status": "구현·검증 완료",
      "actor": "시설관리(FM) · 안전 · 에너지 관리자",
      "title": "다년 설비·리모델링 CAPEX 투자 순위(NPV · IRR · Yield on Cost) 산출",
      "situation": "고효율 냉동기 교체·LED 전환·객실 리모델링처럼 3~15년에 걸쳐 회수되는 다년 투자는 단기 1년 배낭 최적화(UC-08)로 풀면 수익성이 왜곡된다.",
      "expected_outcome": "단기 OPEX 배낭과 분리된 다년 CAPEX 전용 순위 모델로 투자안별 NPV·IRR·Yield on Cost·회수기간을 비교한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "다년 CAPEX 투자안 NPV·순수 이분법 IRR·Yield on Cost 순위화",
          "plain_explanation": "다년 현금흐름의 순현재가치(NPV)·내부수익률(IRR)·초년도 수익률·회수기간을 계산해 투자 순위를 정렬한다.",
          "code_path": "src/basisbook/domain/facility_mgmt/lcc_and_capex.py",
          "symbol_name": "rank_multiyear_capex_projects",
          "line_number": 198,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/facility_mgmt/lcc_and_capex.py#L198"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/facility_mgmt",
      "target_module": "src/basisbook/domain/facility_mgmt",
      "api_routes": [
        "POST /api/v1/facility/capex-ranking"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-45",
      "order": 45,
      "actor_id": "A08",
      "category": "hotel-remodeling",
      "category_label": "실내건축 · 인허가 · 조례",
      "status": "구현·검증 완료",
      "actor": "신축 · 리모델링 · 실내건축 담당자",
      "title": "경미한 공사 면허 예외(5,000만/1,500만·6대 안전공종)·2025 산안비·건설 산재 제비율 감사",
      "situation": "공사 예정금액별 건설업 등록 면허 예외(종합 5,000만/전문 1,500만 미만, 가스·철강·삭도·승강기·궤도·난방 6대 안전공종 제외, 분할발주 합산)와 2025 개정 산안비(2,000만 임계치·3.11%/2.28%+432.5만/2.37%)·건설 산재(3.56%)를 정확히 검증해야 한다.",
      "expected_outcome": "누락 6직종 포함 일위대가·2025 개정 산안비·건설 산재·면허 예외 및 분할발주 위반 경고를 산출하고 건축사·기술사 검토 경계를 안내한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "경미공사 면허 예외·6대 안전공종·분할발주 합산 및 2025 산안비/산재 감사",
          "plain_explanation": "종합 5천만·전문 1.5천만 면허 기준, 6대 안전공종 예외 불가, 분할발주 합산, 2025 산안비 3구간 및 건설 산재 3.56%를 검증한다.",
          "code_path": "src/basisbook/domain/remodeling_permit/ordinance_and_audit.py",
          "symbol_name": "audit_construction_overhead_and_license",
          "line_number": 231,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling_permit/ordinance_and_audit.py#L231"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/remodeling_permit",
      "target_module": "src/basisbook/domain/remodeling_permit",
      "api_routes": [
        "POST /api/v1/remodeling/overhead-and-license-audit"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-46",
      "order": 46,
      "actor_id": "A08",
      "category": "hotel-remodeling",
      "category_label": "실내건축 · 인허가 · 조례",
      "status": "구현·검증 완료",
      "actor": "신축 · 리모델링 · 실내건축 담당자",
      "title": "리모델링 5분기(단순/대수선/증축/상위군 용도변경 내진·소방 소급/해체허가) 판정",
      "situation": "단순 실내 마감 교체인지, 내력벽·방화구획 변경(대수선), 오피스->숙박 상위군 용도변경(내진·소방 소급 보강), 또는 건축물관리법 해체허가·감리 대상인지에 따라 인허가 비용과 기간이 수배 달라진다.",
      "expected_outcome": "공사 범위 입력만으로 리모델링 5분기 중 해당 트랙, 필수 소급 보강 항목, 인허가 용역비 및 건축사·기술사·행정사 핸드오프 체크리스트를 출력한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage2_field_domains.py -v",
      "test_path": "tests/unit/test_stage2_field_domains.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "리모델링 5분기 법정 인허가 트랙·소급 보강·소요기간 판정",
          "plain_explanation": "단순 마감/대수선/증축/상위군 용도변경/해체허가 5분기 중 해당 트랙과 필수 내진·소방 소급 보강 항목을 출력한다.",
          "code_path": "src/basisbook/domain/remodeling_permit/permitting.py",
          "symbol_name": "classify_remodeling_permit_branch",
          "line_number": 172,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling_permit/permitting.py#L172"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/remodeling_permit",
      "target_module": "src/basisbook/domain/remodeling_permit",
      "api_routes": [
        "POST /api/v1/permitting/remodeling-branch"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage2_field_domains.py"
    },
    {
      "id": "UC-47",
      "order": 47,
      "actor_id": "A09",
      "category": "valuation-tax-accounting",
      "category_label": "자금·보험 · 가치평가 · 세무·회계",
      "status": "구현·검증 완료",
      "actor": "자금 · 보험 · 리스 · 결제(Treasury) 담당자",
      "title": "화재·재산종합·영업배상·사이버·D&O·보증보험 조건 및 보험료 비교",
      "situation": "호텔 특수건물 의무 화재보험, 시설소유관리자 영업배상책임, 개인정보·사이버 배상, 임원배상(D&O), 계약·하자보증보험 갱신 시 보장 한도·자기부담금·보험료를 정량 비교해야 한다.",
      "expected_outcome": "보장 한도·면책금액·연간 보험료 비교표와 의무보험 누락 경고를 출력하고 보험 모집·설계 행위는 등록 보험 전문가 핸드오프로 경계를 고정한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v",
      "test_path": "tests/unit/test_stage3_finance_and_audit.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "화재·재산·배상·사이버·D&O·보증 6종 보험 견적 비교 및 의무 공백 판정",
          "plain_explanation": "복수 보험사 견적의 최저 보험료·편차와 연면적 2,000m2 이상 특수건물 의무 화재보험 공백을 탐지한다.",
          "code_path": "src/basisbook/domain/treasury_insurance/engine.py",
          "symbol_name": "compare_insurance_programs",
          "line_number": 218,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/treasury_insurance/engine.py#L218"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/treasury_insurance",
      "target_module": "src/basisbook/domain/treasury_insurance",
      "api_routes": [
        "POST /api/v1/treasury/insurance-compare"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage3_finance_and_audit.py"
    },
    {
      "id": "UC-48",
      "order": 48,
      "actor_id": "A09",
      "category": "valuation-tax-accounting",
      "category_label": "자금·보험 · 가치평가 · 세무·회계",
      "status": "구현·검증 완료",
      "actor": "자금 · 보험 · 리스 · 결제(Treasury) 담당자",
      "title": "대출 이자·장비/차량 리스(K-IFRS 1116 연계)·PG/카드/환전 수수료 총비용 비교",
      "situation": "객실 설비·셔틀 차량의 구매 대 리스, PG·신용카드 가맹점·외화 환전 수수료율, 여신 조달 조건을 총금융비용 관점에서 비교하고 K-IFRS 1116 리스부채 영향을 파악해야 한다.",
      "expected_outcome": "총조달비용(이자·수수료·보증료)과 현금흐름 비교표를 산출하고 등록 금융자문업자·공인회계사 검토 경계를 안내한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v",
      "test_path": "tests/unit/test_stage3_finance_and_audit.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "K-IFRS 1116 리스부채 현재가치·대출 이자·PG/카드/환전 수수료 총비용 비교",
          "plain_explanation": "자산 구매 대 리스 현재가치, 원리금균등 대출 이자, 국내·해외 카드·환전 수수료 총연간부담을 Decimal로 계산한다.",
          "code_path": "src/basisbook/domain/treasury_insurance/engine.py",
          "symbol_name": "compare_financing_lease_and_pg",
          "line_number": 321,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/treasury_insurance/engine.py#L321"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/treasury_insurance",
      "target_module": "src/basisbook/domain/treasury_insurance",
      "api_routes": [
        "POST /api/v1/treasury/financing-and-pg-compare"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage3_finance_and_audit.py"
    },
    {
      "id": "UC-49",
      "order": 49,
      "actor_id": "A09",
      "category": "valuation-tax-accounting",
      "category_label": "자금·보험 · 가치평가 · 세무·회계",
      "status": "구현·검증 완료",
      "actor": "자금 · 보험 · 리스 · 결제(Treasury) 담당자",
      "title": "관광진흥개발기금 우대융자(1.25%p) 대 시중 브리지·시설 대출 금융비용 비교",
      "situation": "호텔 신축(최대 150~300억)·개보수(최대 80억) 자금 조달 시 관광진흥개발기금 우대융자와 시중 PF/시설대출의 거치·상환 기간별 이자 절감 효과를 비교해야 한다.",
      "expected_outcome": "기금 융자 한도·우대금리 반영 상환 스케줄과 시중 대출 대비 총이자 절감액 참고 시뮬레이션을 산출하고 금융기관·행정사 확인 경계를 명시한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v",
      "test_path": "tests/unit/test_stage3_finance_and_audit.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "관광진흥개발기금 우대융자(-1.25%p) 대 시중 대출 총이자 절감 비교",
          "plain_explanation": "신축(150억/300억)·개보수(80억)·운영(30억) 한도 분기 및 거치·분할상환 기간별 금융비용 절감액을 산출한다.",
          "code_path": "src/basisbook/domain/treasury_insurance/engine.py",
          "symbol_name": "compare_tourism_fund_vs_market_loan",
          "line_number": 424,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/treasury_insurance/engine.py#L424"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/treasury_insurance",
      "target_module": "src/basisbook/domain/treasury_insurance",
      "api_routes": [
        "POST /api/v1/treasury/tourism-fund-compare"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage3_finance_and_audit.py"
    },
    {
      "id": "UC-50",
      "order": 50,
      "actor_id": "A10",
      "category": "valuation-tax-accounting",
      "category_label": "자금·보험 · 가치평가 · 세무·회계",
      "status": "구현·검증 완료",
      "actor": "소유주 · 자산운용 · 재무 · 세무 · 회계 담당자",
      "title": "평가 목적 3모드(시장가치/K-IFRS 1113/1036)·리파이낸싱 3중 제약·목표 IRR 입찰가 역산",
      "situation": "거래 가격 산정(시장가치), 공정가치 공시(K-IFRS 1113, 매도비용 0%), 손상검사(K-IFRS 1036, 5년·세전·성능향상 CAPEX 제외)는 전제가 서로 다르며, 목표 세후 IRR 기준 최대 입찰가와 리파이낸싱 한도(LTV·DSCR·Debt Yield)를 순환참조 없이 역산해야 한다.",
      "expected_outcome": "3개 평가 모드를 엄격 분리하고, 코어 외부 1차원 수치 탐색기(Brent)로 목표 세후 IRR 대응 입찰가와 3중 제약 대출 한도를 산출한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v",
      "test_path": "tests/unit/test_stage3_finance_and_audit.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "평가 목적 3모드 강제·리파이낸싱 3중 제약·목표 세후 IRR 입찰가 역산",
          "plain_explanation": "시장가치·K-IFRS 1113(매각비용 0%)·K-IFRS 1036(최대 5년 세전) 경계와 LTV·DSCR·Debt Yield 최솟값, 1차원 이분탐색 목표 IRR 입찰가를 산출한다.",
          "code_path": "src/basisbook/domain/valuation/engine.py",
          "symbol_name": "evaluate_refinancing_and_target_irr_bid",
          "line_number": 394,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/valuation/engine.py#L394"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/valuation",
      "target_module": "src/basisbook/domain/valuation",
      "api_routes": [
        "POST /api/v1/valuation/refinancing-and-bid"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage3_finance_and_audit.py"
    },
    {
      "id": "UC-51",
      "order": 51,
      "actor_id": "A10",
      "category": "valuation-tax-accounting",
      "category_label": "자금·보험 · 가치평가 · 세무·회계",
      "status": "구현·검증 완료",
      "actor": "소유주 · 자산운용 · 재무 · 세무 · 회계 담당자",
      "title": "대도시 6분기 취득세·리츠/PFV 2년 추징·스프링클러·창업감면·사치성 중과 특례 분기",
      "situation": "과밀억제권역 5년 미만 법인 호텔의 취득 유형(유상승계 9.4% / 신증축 5.08% / 본점 신증축 9.08% / 비본점 개수 2.2% / 본점 개수 6.6% / 단순 인테리어 0%)과 리츠/PFV 2년 내 지위 상실 추징, 스프링클러 자진 설치(제47조의6), 창업감면, 사치성 중과(13.4%) 조건을 빠짐없이 분기해야 한다.",
      "expected_outcome": "법인·지역·취득유형 조건표로 6분기 취득세율과 감면·추징 리스크 경보를 산출하고 세무사 확정 검토 명세를 생성한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v",
      "test_path": "tests/unit/test_stage3_finance_and_audit.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "대도시 6분기 취득세·리츠 2년 추징·스프링클러·사치성 중과·최소납부세제",
          "plain_explanation": "과밀억제권역 6분기 세율, 외투·리츠 일몰 게이트, 제47조의6 스프링클러 감면, 85% 최소납부세제 및 본세·교육세·농특세를 적산한다.",
          "code_path": "src/basisbook/domain/tax_accounting_kr/taxes.py",
          "symbol_name": "evaluate_acquisition_tax_six_branches",
          "line_number": 345,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/tax_accounting_kr/taxes.py#L345"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/tax_accounting_kr",
      "target_module": "src/basisbook/domain/tax_accounting_kr",
      "api_routes": [
        "POST /api/v1/tax/acquisition-tax-branches"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage3_finance_and_audit.py"
    },
    {
      "id": "UC-52",
      "order": 52,
      "actor_id": "A10",
      "category": "valuation-tax-accounting",
      "category_label": "자금·보험 · 가치평가 · 세무·회계",
      "status": "구현·검증 완료",
      "actor": "소유주 · 자산운용 · 재무 · 세무 · 회계 담당자",
      "title": "기존 호텔 인수·전환 종합 실사(Due Diligence: 건축·설비·노무·세무·가치평가 통합)",
      "situation": "기존 운영 중 호텔이나 생활숙박시설·오피스를 인수·전환할 때 위반건축물 이행강제금, 설비 교체 LCC, 고용 승계 노무비, 리모델링·인허가 총사업비, 6분기 취득세, 안정화 NOI 가치평가를 한 번에 종단 시뮬레이션해야 한다.",
      "expected_outcome": "단방향 비순환 그래프(DAG)로 인수 실사 위험 항목, 총투자비, 세후 현금흐름 요약 및 15개 전문자격사별 실사 체크리스트를 통합 출력한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v",
      "test_path": "tests/unit/test_stage3_finance_and_audit.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "기존 호텔 인수·전환 5단계 단방향 DAG 종합 실사 패키지 산출",
          "plain_explanation": "위반건축물·안전보강·설비교체·리모델링·노무승계·취득세를 단방향 DAG로 통합해 총인수원가·순수익률·적신호·전문자격사 실사 체크리스트를 출력한다.",
          "code_path": "src/basisbook/domain/acquisition_dd/engine.py",
          "symbol_name": "evaluate_acquisition_due_diligence",
          "line_number": 128,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/acquisition_dd/engine.py#L128"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/acquisition_dd",
      "target_module": "src/basisbook/domain/acquisition_dd",
      "api_routes": [
        "POST /api/v1/acquisition/due-diligence"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage3_finance_and_audit.py"
    },
    {
      "id": "UC-53",
      "order": 53,
      "actor_id": "A11",
      "category": "safety-and-partners",
      "category_label": "보안 · 개인정보 · 제휴 · 자격사",
      "status": "구현·검증 완료",
      "actor": "보안 · 개인정보 보호 책임자 · 내부 감사자",
      "title": "이용자 사전 고지 확인(HTTP 428) 및 인공지능 기본법 제31조 표시·고영향 AI 차단 통제",
      "situation": "면책·참고용 한계에 동의하지 않은 요청이나 인공지능 생성 요약 표시 누락, 개인 채용·인사평가·개인 대출 심사 같은 고영향 AI 용도 오남용을 시스템 레벨에서 원천 차단해야 한다.",
      "expected_outcome": "사전 고지 미확인 요청을 HTTP 428로 거부하고, AI 요약 출력에는 제31조 표시를 강제하며 고영향 AI 요청은 Fail-Closed 차단한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_privacy_and_compliance.py -v",
      "test_path": "tests/unit/test_privacy_and_compliance.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "사전 고지 확인 및 버전 일치 검증(HTTP 428)",
          "plain_explanation": "참고용 시뮬레이션 사전 고지 미확인 또는 구 버전 제출 시 HTTP 428 Precondition Required로 차단한다.",
          "code_path": "src/basisbook/domain/compliance/guard.py",
          "symbol_name": "verify_notice_acknowledgment",
          "line_number": 223,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/compliance/guard.py#L223"
        },
        {
          "step": 2,
          "label": "인공지능 기본법 고영향 AI 용도 차단",
          "plain_explanation": "개인 채용·인사평가·해고 판정·개인 대출 심사 같은 고영향 AI 용도를 Fail-Closed 예외로 차단한다.",
          "code_path": "src/basisbook/domain/compliance/guard.py",
          "symbol_name": "validate_non_high_impact_ai_usage",
          "line_number": 206,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/compliance/guard.py#L206"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/compliance",
      "target_module": "src/basisbook/domain/compliance",
      "api_routes": [
        "GET /api/v1/compliance/notice",
        "POST /api/v1/estimates/from-file",
        "POST /api/v1/hotel/operations/estimate",
        "POST /api/v1/budget/optimize",
        "POST /api/v1/procurement/classify"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_privacy_and_compliance.py"
    },
    {
      "id": "UC-54",
      "order": 54,
      "actor_id": "A11",
      "category": "safety-and-partners",
      "category_label": "보안 · 개인정보 · 제휴 · 자격사",
      "status": "구현·검증 완료",
      "actor": "보안 · 개인정보 보호 책임자 · 내부 감사자",
      "title": "GCS Bucket Lock(3~5년) 비식별 검토·승인 증적 해시 원장 조회 및 감사 추적",
      "situation": "사후 분쟁이나 내부 감사 시 언제 어떤 기준팩·가정·면책 버전으로 시뮬레이션과 승인이 이뤄졌는지 개인정보 없이 불변 해시로 입증할 수 있어야 한다.",
      "expected_outcome": "Tier 0 Cloud Logging Sink -> GCS Bucket Lock(3~5년)에 보관된 비식별 검토·승인 해시 증적을 요청 ID와 계산 해시로 역추적한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage3_finance_and_audit.py -v",
      "test_path": "tests/unit/test_stage3_finance_and_audit.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "비식별 검토·승인 증적 SHA-256 해시 체인 원장 기록·조회·무결성 검증",
          "plain_explanation": "개인정보 없는 계산 산출물 SHA-256 지문과 고지 버전·기준일을 해시 체인으로 기록하고 조회 시 제네시스부터 무결성을 재검증한다.",
          "code_path": "src/basisbook/domain/audit_ledger/engine.py",
          "symbol_name": "query_audit_evidence_hashes",
          "line_number": 229,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/audit_ledger/engine.py#L229"
        },
        {
          "step": 2,
          "label": "해시 체인 변조 탐지 재검증",
          "plain_explanation": "기록된 해시 체인의 순번·이전 체인 해시·현재 체인 해시 일치 여부를 전수 재계산해 변조 지점을 탐지한다.",
          "code_path": "src/basisbook/domain/audit_ledger/engine.py",
          "symbol_name": "verify_audit_hash_chain",
          "line_number": 199,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/audit_ledger/engine.py#L199"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/audit_ledger",
      "target_module": "src/basisbook/domain/audit_ledger",
      "api_routes": [
        "GET /api/v1/audit/evidence-hashes",
        "GET /api/v1/history/calculations",
        "POST /api/v1/history/compare"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_stage3_finance_and_audit.py"
    },
    {
      "id": "UC-55",
      "order": 55,
      "actor_id": "A12",
      "category": "safety-and-partners",
      "category_label": "보안 · 개인정보 · 제휴 · 자격사",
      "status": "구현·검증 완료",
      "actor": "외부 협업 15개 국가 전문자격사",
      "title": "핸드오프 패키지의 모든 수치에 대해 원본 SHA-256·행/줄 좌표·수식·기준일 역검증",
      "situation": "외부 감정평가사·공인회계사·세무사·공인노무사·건축사 등이 basisbook 참고 시뮬레이션 결과를 넘겨받아 최종 의견서를 작성하려면 모든 숫자의 출처 파일 해시·좌표·계산 수식을 직접 역추적할 수 있어야 한다.",
      "expected_outcome": "각 산출 항목의 적용 수식 문자열, 원본 파일 SHA-256·행/줄/JSON Pointer 좌표, 주장-근거 일치 검증 결과를 제공해 외부 전문가가 독립 재검증한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_006_records_formula_source_locations_and_deterministic_hash -v",
      "test_path": "tests/unit/test_estimation_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "산출 항목별 수식·원본 좌표·전체 해시 부착",
          "plain_explanation": "모든 확정 항목에 적용 수식, 선택된 SourceLocation 목록, calculation_hash_sha256을 기록한다.",
          "code_path": "src/basisbook/domain/estimation/engine.py",
          "symbol_name": "compute_preliminary_estimate",
          "line_number": 361,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py#L361"
        },
        {
          "step": 2,
          "label": "주장-원장 1:1 수치 대조 검증",
          "plain_explanation": "보고서 내 모든 수치 주장이 원장 사실 및 계산 기록과 1자리도 어긋나지 않음을 검증한다.",
          "code_path": "src/basisbook/domain/policies/claim_verification_policy.py",
          "symbol_name": "verify_numeric_claims",
          "line_number": 143,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/claim_verification_policy.py#L143"
        },
        {
          "step": 3,
          "label": "전문가 검토용 출처 부록 마크다운 출력",
          "plain_explanation": "외부 전문자격사가 바로 대조할 수 있는 출처 좌표 부록 포함 마크다운 보고서를 출력한다.",
          "code_path": "src/basisbook/domain/estimation/formatter.py",
          "symbol_name": "render_estimate_markdown",
          "line_number": 69,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/formatter.py#L69"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/policies",
      "target_module": "src/basisbook/domain/policies",
      "api_routes": [
        "POST /api/v1/estimates/from-file"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_estimation_engine.py"
    },
    {
      "id": "UC-56",
      "order": 56,
      "actor_id": "A15",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "일반 소비자 · 워크인·온라인 구매 고객",
      "title": "전 품목 상품 10대 카테고리(CM-01~10 · 반려동물 · 웰니스 포함) 및 연계 장소 8대 기능군(VN-01~08) × 4속성 표준 사전 조회",
      "situation": "숙박 여부와 무관한 일반 소비자나 기획자가 화장품·의류·리넨·음료·주류·케이크·굿즈·이용권·반려동물(CM-09)·웰니스(CM-10)와 8대 연계 장소의 분류 체계, 법규 기준, 직교 속성 목록을 표준 API로 조회해야 한다.",
      "expected_outcome": "GET /api/v1/commerce/catalog가 CM-01~10, VN-01~08 및 4대 직교 속성 열거형 전체를 결정론적 JSON으로 반환한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
      "test_path": "tests/unit/test_commerce_and_venue_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "상품 8대 카테고리 정본 사전 조회",
          "plain_explanation": "CM-01~CM-08 상품군의 법규 참조·기본 로스율·반품률·목표 마진 사전을 조회한다.",
          "code_path": "src/basisbook/domain/commerce/catalog.py",
          "symbol_name": "get_commerce_category_definition",
          "line_number": 222,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/catalog.py#L222"
        },
        {
          "step": 2,
          "label": "연계 장소 8대 기능군 정본 사전 조회",
          "plain_explanation": "VN-01~VN-08 장소군의 과금 단위·법규 참조·기상 특성·실내 대체 추천군을 조회한다.",
          "code_path": "src/basisbook/domain/commerce/catalog.py",
          "symbol_name": "get_venue_category_definition",
          "line_number": 227,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/catalog.py#L227"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/commerce",
      "target_module": "src/basisbook/domain/commerce",
      "api_routes": [
        "GET /api/v1/commerce/catalog"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_commerce_and_venue_engine.py"
    },
    {
      "id": "UC-57",
      "order": 57,
      "actor_id": "A15",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "일반 소비자 · 워크인·온라인 구매 고객",
      "title": "일반 소비자(워크인·온라인) 대상 화장품·의류·리넨·음료·케이크·굿즈 + 연계 장소 결합 번들 견적",
      "situation": "호텔 투숙객이 아닌 일반 소비자도 화장품·바쓰 키트·홀케이크·의류 굿즈와 서핑·스파·전시 등 연계 장소를 묶어 구매할 때 할인 적용 최종 결제액과 우천 대체 보장 여부를 확인해야 한다.",
      "expected_outcome": "TargetAudience.GENERAL_CONSUMER 대상으로 상품+실외 장소(실내 대체 포함) 번들을 통과시키고 최종 결제액과 감사 해시를 산출한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
      "test_path": "tests/unit/test_commerce_and_venue_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "일반 소비자 번들 통합 계산 및 우천 대체 검증",
          "plain_explanation": "일반 소비자 대상 상품과 연계 장소 조합의 할인·결제액·규제 통과 여부를 계산한다.",
          "code_path": "src/basisbook/domain/commerce/engine.py",
          "symbol_name": "evaluate_venue_bundle_estimate",
          "line_number": 354,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py#L354"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/commerce",
      "target_module": "src/basisbook/domain/commerce",
      "api_routes": [
        "POST /api/v1/commerce/bundle/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_commerce_and_venue_engine.py"
    },
    {
      "id": "UC-58",
      "order": 58,
      "actor_id": "A16",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "전 품목 커머스 · 상품 기획(MD) · 소싱 담당자",
      "title": "동일 품목(샴푸·리넨·음료·케이크)의 내부 운영 소비(OPEX) 대 고객 판매(RETAIL_MERCHANDISE) 트랙 분리 및 착지원가·마진 계산",
      "situation": "같은 샴푸나 리넨 타월이라도 객실 내부 소모용(OPEX)과 일반 고객 판매용 재고 상품이 뒤섞이면 원가와 매출이 이중 계상되고, 포장비·로스율·반품률을 반영한 권장 판매가 산정이 틀어진다.",
      "expected_outcome": "OPEX_INTERNAL은 고객 판매 불가(OPEX_NOT_CUSTOMER_SELLABLE)로 분리하고, RETAIL_MERCHANDISE는 Decimal 착지원가·부가세 포함/별도 권장 판매가·실현 마진율을 산출한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
      "test_path": "tests/unit/test_commerce_and_venue_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "단일 SKU 착지원가·권장 판매가·트랙 분리 평가",
          "plain_explanation": "기본 매입원가·포장비·로스율·반품률·목표 마진율로 착지원가와 권장 판매가를 계산하고 OPEX 내부소비를 판매에서 분리한다.",
          "code_path": "src/basisbook/domain/commerce/engine.py",
          "symbol_name": "evaluate_merchandise_quote",
          "line_number": 182,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py#L182"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/commerce",
      "target_module": "src/basisbook/domain/commerce",
      "api_routes": [
        "POST /api/v1/commerce/merchandise/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_commerce_and_venue_engine.py"
    },
    {
      "id": "UC-59",
      "order": 59,
      "actor_id": "A16",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "전 품목 커머스 · 상품 기획(MD) · 소싱 담당자",
      "title": "주류(CM-05) 온라인 통신판매 금지(전통주 예외)·화장품 책임판매·제과 소비기한 및 이용권(CM-08) 선수금 부채 자동 판정",
      "situation": "와인 등 일반 주류를 온라인 배송 채널로 등록하거나 상품권·구독권(CM-08)을 즉시 매출로 잡으면 주세법 위반 및 K-IFRS 1115 매출 과대 계상이 발생한다.",
      "expected_outcome": "비전통주 온라인 배송은 ALCOHOL_ONLINE_BLOCKED로 Fail-Closed 차단하고, 전통주는 허용하며, 이용권(CM-08)은 DEFERRED_LIABILITY(선수금 부채)로 분류한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
      "test_path": "tests/unit/test_commerce_and_venue_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "주세법·화장품법·식품위생법·K-IFRS 1115 자동 판정",
          "plain_explanation": "Alloy 6 정형 주장과 동일한 조건으로 비전통주 온라인 배송 차단, 화장품·제과 주의 경고, CM-08 선수금 부채 인식을 수행한다.",
          "code_path": "src/basisbook/domain/commerce/engine.py",
          "symbol_name": "evaluate_merchandise_quote",
          "line_number": 182,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py#L182"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/commerce",
      "target_module": "src/basisbook/domain/commerce",
      "api_routes": [
        "POST /api/v1/commerce/merchandise/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_commerce_and_venue_engine.py"
    },
    {
      "id": "UC-60",
      "order": 60,
      "actor_id": "A17",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "연계 장소(VN-01~08) 파트너 · 입점 운영자",
      "title": "연계 장소 4대 직교 속성(운영주체·K-IFRS 1115 정산·실외 우천 대체·고객군) 4,096조합 불변식 검증 및 정산 산출",
      "situation": "자사 직영·입점 테넌트·외부 제휴·시장 비교군(BenchmarkOnly) 장소와 직매입·위탁 수수료 정산이 뒤섞이면 위탁 매출을 총액으로 잘못 잡거나 비제휴 비교군을 판매 결제에 올리는 사고가 발생한다.",
      "expected_outcome": "AGENT_COMMISSION은 순액 수수료(NET_COMMISSION)와 파트너 지급액 합계가 총결제액과 1원도 오차 없이 일치하게 계산하고, BENCHMARK_ONLY는 결제에서 Fail-Closed 차단한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
      "test_path": "tests/unit/test_commerce_and_venue_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "연계 장소 4대 직교 속성 정산·비교군 차단 계산",
          "plain_explanation": "운영주체와 정산 모델에 따라 K-IFRS 1115 총액/순액 매출과 파트너 지급액을 정확히 분리하고 BenchmarkOnly를 차단한다.",
          "code_path": "src/basisbook/domain/commerce/engine.py",
          "symbol_name": "evaluate_venue_bundle_estimate",
          "line_number": 354,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py#L354"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/commerce",
      "target_module": "src/basisbook/domain/commerce",
      "api_routes": [
        "POST /api/v1/commerce/bundle/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_commerce_and_venue_engine.py"
    },
    {
      "id": "UC-61",
      "order": 61,
      "actor_id": "A17",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "연계 장소(VN-01~08) 파트너 · 입점 운영자",
      "title": "실외 기상 의존 장소(VN-02/07) 우천 실내 대체·환불 정책 강제 및 웰니스(VN-03) 의료행위 경계 차단",
      "situation": "서핑·요트·투어 같은 실외 장소가 우천 대체 장소나 환불 정책 없이 판매되거나, 제휴 스파·에스테틱(VN-03)이 의료 시술 효능을 표방하면 고객 클레임과 의료법 위반이 발생한다.",
      "expected_outcome": "미완화 실외 장소는 OUTDOOR_FALLBACK_REQUIRED로, 의료행위 표방 웰니스는 MEDICAL_BOUNDARY_BLOCKED로 Fail-Closed 차단하고 대체 가능 실내 카테고리(VN-03/04/01)를 안내한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
      "test_path": "tests/unit/test_commerce_and_venue_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "실외 우천 대체 및 웰니스 의료법 경계 Fail-Closed 검증",
          "plain_explanation": "Alloy 6 주장과 1:1 일치하는 규칙으로 실외 미완화 장소와 의료행위 표방 웰니스 장소를 판매 전 차단한다.",
          "code_path": "src/basisbook/domain/commerce/engine.py",
          "symbol_name": "evaluate_venue_bundle_estimate",
          "line_number": 354,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py#L354"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/commerce",
      "target_module": "src/basisbook/domain/commerce",
      "api_routes": [
        "POST /api/v1/commerce/bundle/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_commerce_and_venue_engine.py"
    },
    {
      "id": "UC-62",
      "order": 62,
      "actor_id": "A15",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "일반 소비자 · 워크인·온라인 구매 고객",
      "title": "반려동물 동반 고객 대상 펫 푸드·케어·용품(CM-09) + 펫 친화 연계 장소(VN-08/02) 우천 대체 번들 견적",
      "situation": "반려견·반려묘 동반 일반 소비자가 펫 트릿·펫 샴푸·용품(CM-09)과 아웃도어 펫 놀이터·펫 카페(VN-08)를 함께 이용할 때 번들 할인과 우천 시 실내 펫 라운지 대체 보장 여부를 확인해야 한다.",
      "expected_outcome": "CM-09 상품과 우천 실내 대체가 설정된 VN-08 펫 장소 번들을 통과시키고 최종 결제액·파트너 순액 정산·SHA-256 해시를 산출한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
      "test_path": "tests/unit/test_commerce_and_venue_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "반려동물(CM-09) + 펫 연계 장소(VN-08) 번들 견적 산출",
          "plain_explanation": "CM-09 펫 상품과 실외 펫 놀이터(실내 대체 포함)의 할인·결제액·규제 통과 여부를 계산한다.",
          "code_path": "src/basisbook/domain/commerce/engine.py",
          "symbol_name": "evaluate_venue_bundle_estimate",
          "line_number": 354,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py#L354"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/commerce",
      "target_module": "src/basisbook/domain/commerce",
      "api_routes": [
        "POST /api/v1/commerce/bundle/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_commerce_and_venue_engine.py"
    },
    {
      "id": "UC-63",
      "order": 63,
      "actor_id": "A16",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "전 품목 커머스 · 상품 기획(MD) · 소싱 담당자",
      "title": "반려동물 상품(CM-09) 사료관리법 등록 확인 및 동물용 의약품 표방(PET_MEDICAL_DRUG_BLOCKED) Fail-Closed 차단",
      "situation": "반려동물 펫 푸드·케어 상품(CM-09)을 등록할 때 사료관리법 제조·수입 등록이 누락되거나 약사법상 동물용 처방 의약품을 일반 상품으로 올리면 법령 위반이 발생한다.",
      "expected_outcome": "동물용 의약품 표방(has_pet_medical_drug_claim=True)은 Alloy 주장과 1:1 일치하게 PET_MEDICAL_DRUG_BLOCKED로 Fail-Closed 차단하고, 사료 등록 누락은 경고를 출력한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
      "test_path": "tests/unit/test_commerce_and_venue_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "CM-09 동물용 의약품 차단 및 사료관리법 경고 판정",
          "plain_explanation": "Alloy 6 주장 PetMedicalDrugClaimAlwaysBlocked와 동일 조건으로 동물용 의약품을 차단하고 사료 등록 여부를 점검한다.",
          "code_path": "src/basisbook/domain/commerce/engine.py",
          "symbol_name": "evaluate_merchandise_quote",
          "line_number": 182,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py#L182"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/commerce",
      "target_module": "src/basisbook/domain/commerce",
      "api_routes": [
        "POST /api/v1/commerce/merchandise/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_commerce_and_venue_engine.py"
    },
    {
      "id": "UC-64",
      "order": 64,
      "actor_id": "A15",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "일반 소비자 · 워크인·온라인 구매 고객",
      "title": "웰니스 고객 대상 건강기능식품·아로마·리커버리(CM-10) + 비의료 웰니스 스파(VN-03) 번들 견적",
      "situation": "일반 소비자가 수면 마그네슘·아로마·리커버리 용품(CM-10)과 비의료 웰니스 스파·사우나 세션(VN-03)을 결합 구매할 때 규제 경계를 지키면서 번들 할인 결제액을 확인해야 한다.",
      "expected_outcome": "비질병치료 CM-10 상품과 비의료 VN-03 스파 번들을 통과시키고 최종 결제액·대리인 순액 정산·면책 봉투를 산출한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
      "test_path": "tests/unit/test_commerce_and_venue_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "웰니스(CM-10) + 비의료 스파(VN-03) 번들 견적 산출",
          "plain_explanation": "CM-10 웰니스 상품과 비의료 VN-03 스파 조합의 할인·최종 결제액·K-IFRS 1115 정산을 산출한다.",
          "code_path": "src/basisbook/domain/commerce/engine.py",
          "symbol_name": "evaluate_venue_bundle_estimate",
          "line_number": 354,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py#L354"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/commerce",
      "target_module": "src/basisbook/domain/commerce",
      "api_routes": [
        "POST /api/v1/commerce/bundle/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_commerce_and_venue_engine.py"
    },
    {
      "id": "UC-65",
      "order": 65,
      "actor_id": "A16",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "전 품목 커머스 · 상품 기획(MD) · 소싱 담당자",
      "title": "웰니스 상품(CM-10) 건강기능식품법 표시 확인 및 질병 치료·미허가 의료기기 표방(WELLNESS_MEDICAL_CLAIM_BLOCKED) 차단",
      "situation": "건강기능식품·리커버리 기기(CM-10)에 질병 예방·완치 문구나 미허가 의료기기 효능을 표방하면 건강기능식품법 및 의료기기법 위반이 발생한다.",
      "expected_outcome": "질병 치료·의료기기 표방(has_wellness_medical_claim=True)은 Alloy 주장과 1:1 일치하게 WELLNESS_MEDICAL_CLAIM_BLOCKED로 Fail-Closed 차단하고 건기식 영업신고 누락은 경고한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_commerce_and_venue_engine.py -v",
      "test_path": "tests/unit/test_commerce_and_venue_engine.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "CM-10 질병 치료·미허가 의료기기 차단 및 건기식 경고 판정",
          "plain_explanation": "Alloy 6 주장 WellnessMedicalProductClaimAlwaysBlocked와 동일 조건으로 의료 표방 상품을 차단하고 건강기능식품 표시·신고를 점검한다.",
          "code_path": "src/basisbook/domain/commerce/engine.py",
          "symbol_name": "evaluate_merchandise_quote",
          "line_number": 182,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/commerce/engine.py#L182"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/domain/commerce",
      "target_module": "src/basisbook/domain/commerce",
      "api_routes": [
        "POST /api/v1/commerce/merchandise/estimate"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_commerce_and_venue_engine.py"
    },
    {
      "id": "UC-66",
      "order": 66,
      "actor_id": "A15",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "일반 소비자 · 워크인·온라인 구매 고객",
      "title": "고객 스토어 · 번들 웹 워크스페이스(/shop) 및 세그먼트 URL 프리셋(?segment=pet|wellness|goods|dining|outdoor)",
      "situation": "일반 소비자·반려인·웰니스 고객이 내부 원가(OPEX) 정보 노출 없이 브라우저에서 전 품목(CM-01~10)과 연계 장소(VN-01~08) 번들 결제액·우천 대체·규제 차단을 즉시 실험해야 한다.",
      "expected_outcome": "GET /shop이 제로-인라인 OWASP CSP로 고객 전용 스토어 UI를 제공하고, URL 프리셋 전환과 실시간 번들 가견적을 수행한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v",
      "test_path": "tests/unit/test_api_security.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "역할 분리 웹 워크스페이스 라우트 및 엄격 CSP 적용",
          "plain_explanation": "FastAPI에서 /shop·/ops·/partner·/audit 정적 HTML과 무인라인 script-src 'self' 보안 헤더를 서빙한다.",
          "code_path": "src/basisbook/api/app.py",
          "symbol_name": "_register_workspace_routes",
          "line_number": 961,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/api/app.py#L961"
        },
        {
          "step": 2,
          "label": "워크스페이스 공개 셸과 계산 API 인증 경계 분리",
          "plain_explanation": "UI 셸 경로(/shop, /static/*)는 공개 서빙하되 계산 엔드포인트의 Bearer 토큰 방어선을 유지한다.",
          "code_path": "src/basisbook/api/security.py",
          "symbol_name": "is_workspace_or_static_path",
          "line_number": 125,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/api/security.py#L125"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/api",
      "target_module": "src/basisbook/web",
      "api_routes": [
        "GET /shop"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_api_security.py"
    },
    {
      "id": "UC-67",
      "order": 67,
      "actor_id": "A16",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "전 품목 커머스 · 상품 기획(MD) · 소싱 담당자",
      "title": "사내 운영 · 재무 · MD 통합 웹 워크스페이스(/ops: CM-01~10 원가·36종 분류·7종 파일 가견적·USALI 12판)",
      "situation": "사내 구매·재무·상품기획(MD) 담당자가 고객 스토어와 분리된 내부 화면에서 OPEX/RETAIL 원가·마진, 36종 구매 자동 분류, CSV 7종 가견적, 호텔 월간 USALI 12판 손익을 한곳에서 검증해야 한다.",
      "expected_outcome": "GET /ops가 선택적 메모리 전용 Bearer 인증 헤더를 지원하는 사내 전용 4탭 웹 워크스페이스를 제공한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v",
      "test_path": "tests/unit/test_api_security.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "사내 운영 워크스페이스 HTML 서빙 및 UI 보안 헤더 적용",
          "plain_explanation": "GET /ops 경로에 엄격 OWASP UI CSP 헤더와 사내 4탭 운영 인터페이스를 반환한다.",
          "code_path": "src/basisbook/api/app.py",
          "symbol_name": "_serve_workspace_html",
          "line_number": 954,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/api/app.py#L954"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/api",
      "target_module": "src/basisbook/web",
      "api_routes": [
        "GET /ops",
        "GET /hub"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_api_security.py"
    },
    {
      "id": "UC-68",
      "order": 68,
      "actor_id": "A17",
      "category": "commerce-and-venues",
      "category_label": "전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08)",
      "status": "구현·검증 완료",
      "actor": "연계 장소(VN-01~08) 파트너 · 입점 운영자",
      "title": "연계 장소 파트너 정산 · 4대 직교 속성 · 우천 대체 시뮬레이션 포털(/partner)",
      "situation": "외부 제휴·입점 연계 장소 파트너가 내부 호텔 USALI 원장과 분리된 전용 화면에서 본인 장소의 K-IFRS 1115 총액/순액 정산, 파트너 지급액, 우천 대체 및 의료 경계 차단 여부를 사전 점검해야 한다.",
      "expected_outcome": "GET /partner가 VN-01~08 × 4대 직교 속성 시뮬레이터와 정상·차단 프리셋을 제공한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v",
      "test_path": "tests/unit/test_api_security.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "연계 장소 파트너 포털 HTML 서빙 및 권한 경계 분리",
          "plain_explanation": "GET /partner 경로로 외부 파트너 전용 정산·규제 검증 화면을 서빙한다.",
          "code_path": "src/basisbook/api/app.py",
          "symbol_name": "_serve_workspace_html",
          "line_number": 954,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/api/app.py#L954"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/api",
      "target_module": "src/basisbook/web",
      "api_routes": [
        "GET /partner"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_api_security.py"
    },
    {
      "id": "UC-69",
      "order": 69,
      "actor_id": "A12",
      "category": "safety-and-partners",
      "category_label": "보안 · 개인정보 · 제휴 · 자격사",
      "status": "구현·검증 완료",
      "actor": "외부 협업 15개 국가 전문자격사",
      "title": "법규 · 개인정보 HTTP 422 차단 · 15개 국가 전문자격사 면책 봉투 · 정형 증명 감사 포털(/audit)",
      "situation": "외부 15개 국가 전문자격사와 내부 보안·감사 담당자가 PDF 차단 정책, 개인·신용정보 입구 HTTP 422 비반사 차단, ComplianceGuardedArtifact 면책 봉투 및 Alloy·TLA+·Z3 정형 검증 요약을 브라우저에서 즉시 감사해야 한다.",
      "expected_outcome": "GET /audit이 실시간 파일 형식·개인정보 비반사 차단 테스트, 면책 봉투 조회, 정형 검증 현황 화면을 제공한다.",
      "verify_command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_api_security.py -v",
      "test_path": "tests/unit/test_api_security.py",
      "logic_flow": [
        {
          "step": 1,
          "label": "감사 포털 HTML 서빙 및 계산 응답 면책 봉투 확인",
          "plain_explanation": "GET /audit 경로로 법규·개인정보·전문자격사 감사 화면을 서빙한다.",
          "code_path": "src/basisbook/api/app.py",
          "symbol_name": "_serve_workspace_html",
          "line_number": 954,
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/api/app.py#L954"
        }
      ],
      "implementation_state": "IMPLEMENTED",
      "primary_module": "src/basisbook/api",
      "target_module": "src/basisbook/web",
      "api_routes": [
        "GET /audit"
      ],
      "target_api_routes": [],
      "test_github_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_api_security.py"
    }
  ],
  "references_summary": {
    "official_docs": [
      {
        "category": "hotel-operations",
        "slug": "usali-12th-and-str-benchmarks",
        "title": "USALI 12판 · STR 경영지표 및 호텔 운영 벤치마크 기준",
        "used_for": "USALI 12판 계정 분류, STR KPI(RevPAR·CPOR·GOPPAR), F&B 원가율, POMEC·FF&E 기준",
        "local_snapshot": "references/docs/hotel-operations/usali-12th-and-str-benchmarks.md",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/docs/hotel-operations/usali-12th-and-str-benchmarks.md"
      },
      {
        "category": "hotel-operations",
        "slug": "korea-2026-hotel-rating-and-safety",
        "title": "2026 한국관광공사 관광호텔업 등급평가지표 · 질병관리청 레지오넬라 지침 · 공정위 내용연수",
        "used_for": "1~5성급 등급보류 필수 항목, 6대 법정 안전점검, 레지오넬라 수질·수온, FF&E 내용연수",
        "local_snapshot": "references/docs/hotel-operations/korea-2026-hotel-rating-and-safety.md",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/docs/hotel-operations/korea-2026-hotel-rating-and-safety.md"
      },
      {
        "category": "hotel-operations",
        "slug": "korea-2026-payroll-and-housekeeping-standards",
        "title": "2026 대한민국 최저임금·4대보험 요율 및 호텔 하우스키핑·린넨 PAR 기준",
        "used_for": "최저임금 10,320원, 야간·연장 50% 가산, 2026 4대보험(숙박 산재 0.86%), 하우스키핑 생산성·린넨 PAR",
        "local_snapshot": "references/docs/hotel-operations/korea-2026-payroll-and-housekeeping-standards.md",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/docs/hotel-operations/korea-2026-payroll-and-housekeeping-standards.md"
      },
      {
        "category": "korea-public-rates",
        "slug": "cak-2026-h2-labor-rates",
        "title": "대한건설협회 — 2026년 하반기 적용 건설업 임금실태조사 (시중노임단가)",
        "used_for": "호텔 리모델링 내장공·타일공·도장공·방수공·보통인부 일당 산정",
        "local_snapshot": "references/docs/korea-public-rates/cak-2026-h2-labor-rates.md",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/docs/korea-public-rates/cak-2026-h2-labor-rates.md"
      },
      {
        "category": "korea-public-rates",
        "slug": "pps-2026-building-overhead",
        "title": "조달청 — 2026년 시설공사(건축) 원가계산 제비율 적용기준",
        "used_for": "간접노무비·2026 사회보험료·산업안전보건관리비·일반관리비·재료비 제외 이윤",
        "local_snapshot": "references/docs/korea-public-rates/pps-2026-building-overhead.md",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/docs/korea-public-rates/pps-2026-building-overhead.md"
      },
      {
        "category": "korea-public-rates",
        "slug": "kict-standard-pumsem",
        "title": "한국건설기술연구원(KICT) — 건설공사 표준품셈 (건축 · 유지관리부문)",
        "used_for": "석고보드·도장·타일·방수·철거 공종별 단위(m2/m3/t) 및 투입 품 기준",
        "local_snapshot": "",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/README.md"
      },
      {
        "category": "python-agent-stack",
        "slug": "langgraph-concepts",
        "title": "LangGraph — Stateful Graph Orchestration and Checkpointing",
        "used_for": "계층적 문서 탐색 그래프 및 사람 개입 승인(interrupt) 체크포인트",
        "local_snapshot": "",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/README.md"
      },
      {
        "category": "python-agent-stack",
        "slug": "temporal-python-sdk",
        "title": "Temporal — Python SDK Durable Execution and Signals",
        "used_for": "장기 승인 대기·워커 장애 복구·실행 중 취소 시그널 제어 평면",
        "local_snapshot": "",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/README.md"
      },
      {
        "category": "python-agent-stack",
        "slug": "mcp-specification",
        "title": "Model Context Protocol — Tools and Server Specification",
        "used_for": "외부 단가·환율·저장소 도구 표준 연동",
        "local_snapshot": "",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/README.md"
      },
      {
        "category": "python-agent-stack",
        "slug": "litellm-gemini",
        "title": "LiteLLM — Google Gemini Routing and Context Caching",
        "used_for": "Google AI Ultra 공식 크레딧 기반 Gemini 3계층 라우팅 및 캐싱",
        "local_snapshot": "",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/README.md"
      },
      {
        "category": "ingestion-and-storage",
        "slug": "rfc4180-json-yaml-markdown-specs",
        "title": "RFC 4180 CSV/TSV · JSON/JSONL · YAML 1.2 · CommonMark (PDF 제외 7종 입력 규격)",
        "used_for": "PDF 변환 오차 배제 및 정형 2종·반정형 3종·비정형 2종 결정론적 파싱과 원본 좌표 추출",
        "local_snapshot": "",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/README.md"
      },
      {
        "category": "ingestion-and-storage",
        "slug": "postgresql-pgvector",
        "title": "PostgreSQL and pgvector — Hybrid Search and Decimal Ledger",
        "used_for": "수치 사실 원장(numeric_facts), 체크포인트, 하이브리드 검색",
        "local_snapshot": "",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/README.md"
      },
      {
        "category": "security-and-standards",
        "slug": "owasp-asvs",
        "title": "OWASP ASVS — Application Security Verification Standard",
        "used_for": "정적 온보딩 페이지 엄격 CSP·싱크 차단 및 웹 보안 기준",
        "local_snapshot": "",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/README.md"
      },
      {
        "category": "security-and-standards",
        "slug": "gvisor-security",
        "title": "gVisor — User-space Kernel Container Sandbox",
        "used_for": "격리 컨테이너 런타임 참고 명세 (ADR-0002 D05에 따라 동적 재무코드 실행에는 미사용)",
        "local_snapshot": "",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/README.md"
      },
      {
        "category": "security-and-standards",
        "slug": "iso-29148-ears",
        "title": "ISO/IEC/IEEE 29148 and EARS Requirements Syntax",
        "used_for": "요구사항 모호어 차단 및 req-lint 검증 규격",
        "local_snapshot": "",
        "snapshot_github_url": "https://github.com/coralstay/basisbook/blob/main/references/README.md"
      }
    ],
    "oss_repo_count": 4,
    "books_doc_path": "references/books/curated-book-list.md",
    "books_github_url": "https://github.com/coralstay/basisbook/blob/main/references/books/curated-book-list.md",
    "books_markdown": "# 보유 도서 · 법령 · 국가건설기준 선별 목록 (`~/githubs/freeride`)\n\n<\!-- [왜] 프로젝트 설계와 가견적 규칙에 실제로 근거로 삼을 보유 도서·호텔 기준·국가건설기준(KCS)·법령을 한 표에 모아 추후 2단계 문서 파싱 정본으로 연결한다. -->\n<\!-- [동작] 5개 도메인 영역별로 보유 자료명, 적용 단계, basisbook 활용 지점, ~/githubs/freeride 기준 상대 경로를 유지한다. -->\n<\!-- [확인] python3 -B references/sync_references.py --check 및 make check-onboarding-site (로컬 사용자 홈 절대 경로 미유출 검증). -->\n<\!-- [한계] 원본 PDF 파일 자체는 본 저장소에 복사하지 않고 ~/githubs/freeride 경로 참조만 보관한다. -->\n\n> 모든 경로는 `~/githubs/freeride/` 기준 상대 표기를 사용해 공개 저장소 및 GitHub Pages에서 로컬 계정 경로가 유출되지 않게 유지한다.\n\n## 1. 호텔 운영 · 시설관리 · 호텔회계 · 위생·등급 기준 (`business/`)\n\n| 우선순위 | 도서 · 기준명 | 활용 영역 | `basisbook` 적용 포인트 | 보유 경로 |\n| :---: | :--- | :--- | :--- | :--- |\n| 1순위 | **글로벌 호텔회계 USALI 및 STR 경영지표 레퍼런스** | 경계 A · 원가 분류 | 객실·식음·시설 부서별 원가 분류, `Cost Per Occupied Room (점유 객실당 변동비)` 기준 | `~/githubs/freeride/business/contents/글로벌-호텔회계-USALI-및-STR-경영지표-레퍼런스` |\n| 1순위 | **호텔 시설 관리론** · **최신 호텔 경영 관리론** | 경계 A · 운영 조달 | 예방 보전 주기, 객실·설비 교체 기준, 인력 투입 공수 산정 기준 | `~/githubs/freeride/business/contents/호텔-시설-관리론` |\n| 1순위 | **한국관광공사 관광호텔업 1~5성급 등급평가지표 (2026 개정)** | 경계 A · `P1` 가치 점수 | 등급 유지·상향에 직결되는 객실 비품·시설 개선 항목의 고객 경험 가중치 근거 | `~/githubs/freeride/business/contents/한국관광공사-관광호텔업-1-5성급-등급평가지표-2026개정` |\n| 1순위 | **질병관리청 대형숙박시설 레지오넬라증 관리지침 (2026)** | 경계 A · `P0` 안전 증빙 | 급수·냉각탑 소독·수질 점검을 `P0` 안전 필수로 판정하는 공식 근거 | `~/githubs/freeride/business/contents/질병관리청-대형숙박시설-레지오넬라증-관리지침-2026` |\n| 1순위 | **식품의약품안전처 식품접객업소 식품안전관리 매뉴얼** | 경계 A/C · 식음 위생 | 호텔 조식·제휴 식당 위생 필수 구매 및 점검 기준 | `~/githubs/freeride/business/contents/식품의약품안전처-식품접객업소-식품안전관리-매뉴얼` |\n| 2순위 | **재경관리사 원가관리** · **공정거래위원회 품목별 보증기간·내용연수** | 경계 A · 원가/교체 | 직접비·간접비 배부 원리, 가전·비품 내용연수 기반 교체 우선순위 산출 | `~/githubs/freeride/business/contents/재경관리사-원가관리` |\n\n## 2. 호텔 리모델링 · 실내건축 · 국가건설기준(KCS) · 가치공학 (`architecture/`)\n\n| 우선순위 | 도서 · 기준명 | 활용 영역 | `basisbook` 적용 포인트 | 보유 경로 |\n| :---: | :--- | :--- | :--- | :--- |\n| 1순위 | **실내 건축기사** · **건축기사 4주완성** | 경계 B · 실내건축 적산 | 마감 공종별 적산 절차, 수량 산출 규칙, 실내건축 재료·시공 기준 | `~/githubs/freeride/architecture/contents/실내-건축기사` |\n| 1순위 | **공정 · 생산성 · 사업비 관리 · 경제성 분석** | 경계 B · 사업비 관리 | 공종별 사업비 적산, 공기 지연·휴업 객실 기회비용 경제성 비교 | `~/githubs/freeride/architecture/contents/공정-생산성-사업비-관리-경제성-분석` |\n| 1순위 | **설계정보 관리 · 가치공학 (LCC)** | 경계 B · 대안 비교 | 초기 시공비 대 생애주기비용(`LCC`) 비교, 리모델링 표준/프리미엄 등급 대안 평가 | `~/githubs/freeride/architecture/contents/설계정보-관리-가치공학-LCC` |\n| 1순위 | **소방청 2026 화재안전기준집 (NFPC · NFTC)** | 경계 A/B · `P0` 법정 필수 | 숙박시설 소방·방염·비상유도등 법정 필수 공사 `P0` 자동 판정 근거 | `~/githubs/freeride/architecture/contents/소방청-2026-화재안전기준집-성능기준-NFPC-및-기술기준-NFTC` |\n| 1순위 | **국가건설기준 KCS 41 (방수·도장·타일·수장·천장·창호·해체)** | 경계 B · 공종 시방 | 객실·욕실 리모델링 7대 핵심 공종(`41-40/47/48/51/52/55/85`) 시공 규격 근거 | `~/githubs/freeride/architecture/contents/국가건설기준-KCS-41-51-00-수장공사` |\n| 2순위 | **계약 · 클레임 · 리스크 관리** · **품질 · 안전 · 환경 관리** | 경계 B · 승인 게이트 | 설계 변경·물가 변동 클레임 예방 및 리모델링 안전관리비 계상 근거 | `~/githubs/freeride/architecture/contents/계약-클레임-리스크-관리` |\n\n## 3. 대한민국 관계 법령 (`law/`)\n\n| 우선순위 | 법령명 | 활용 영역 | `basisbook` 적용 포인트 | 보유 경로 |\n| :---: | :--- | :--- | :--- | :--- |\n| 1순위 | **건축법 · 건설산업기본법 · 건축물관리법** | 리모델링 법규 | 대수선·용도변경·실내건축 공사 범위 및 안전 점검 기준 | `~/githubs/freeride/law/contents/건축법` |\n| 1순위 | **소방기본법 · 방염성능기준 · 공중위생관리법 · 전기안전관리법** | `P0` 안전 필수 | 객실 커튼·카펫 방염, 위생 점검, 전기 안전 필수 시정 항목 근거 | `~/githubs/freeride/law/contents/방염성능기준` |\n| 1순위 | **부가가치세법 · 산업안전보건법 · 폐기물관리법** | 원가·세금·폐기물 | 부가가치세 포함/별도 정규화, 산업안전보건관리비, 철거 폐기물 처리 의무 | `~/githubs/freeride/law/contents/부가가치세법` |\n| 1순위 | **근로기준법 · 최저임금법 · 4대 사회보험법 (건강·연금·장기요양·산재·고용)** | 노무·제비율 | 2026 조달청 제비율 사회보험료율 및 외주 인력 법정 기준 근거 | `~/githubs/freeride/law/contents/국민건강보험법` |\n\n## 4. 파이썬 · 인공지능 에이전트 · 정보검색 · 최적화 알고리즘 (`handcrafted-python/`)\n\n| 우선순위 | 도서명 | 활용 영역 | `basisbook` 적용 포인트 | 보유 경로 |\n| :---: | :--- | :--- | :--- | :--- |\n| 1순위 | **LLM을 활용한 실전 AI 애플리케이션 개발** | 계층 3~4 | 에이전트 오케스트레이션, 프롬프트 구조화, 평가 파이프라인 설계 | `~/githubs/freeride/handcrafted-python/contents/LLM을-활용한-실전-AI-애플리케이션-개발` |\n| 1순위 | **CPython 앤 AI 툴콜링 핸드크래프티드** | 계층 5 | 파이썬 도구 호출 계약, 스키마 검증, 실행 격리 원리 | `~/githubs/freeride/handcrafted-python/contents/CPython-앤-AI-툴콜링-핸드크래프티드` |\n| 1순위 | **An Introduction to Information Retrieval** | 계층 7 | `PostgreSQL` 전문 검색 + `pgvector` 하이브리드 검색 증강 생성 설계 | `~/githubs/freeride/handcrafted-python/contents/An-Introduction-to-Information-Retrieval` |\n| 1순위 | **쓰면서 익히는 알고리즘과 자료구조** | 예산 최적화 | 다중 선택 배낭 동적 계획법(`Multiple-Choice Knapsack`) 정확성 및 복잡도 검증 | `~/githubs/freeride/handcrafted-python/contents/쓰면서-익히는-알고리즘과-자료구조` |\n| 1순위 | **Fluent Python (`flunt-python`)** | 파이썬 코어 | `Protocol`, 불변 `dataclass(slots=True)`, `Decimal` 정밀 연산 관용구 | `~/githubs/freeride/handcrafted-python/contents/flunt-python` |\n| 2순위 | **추천 시스템 입문** · **A/B 테스트** | 2차 제휴 패키지 | 고객군별 주변 음식점·액티비티 제휴 추천 및 전환율 실험 설계 | `~/githubs/freeride/handcrafted-python/contents/추천-시스템-입문` |\n\n## 5. 데이터베이스 · 분산 아키텍처 · 보안 · 관찰 가능성 (`databases/`, `software-architecture/`, `cloud-devops/`)\n\n| 우선순위 | 도서명 | 활용 영역 | `basisbook` 적용 포인트 | 보유 경로 |\n| :---: | :--- | :--- | :--- | :--- |\n| 1순위 | **데이터 중심 애플리케이션 설계** | 계층 7·10 | 불변 원장, 멱등성, `Temporal` 내구성 실행, 이벤트 스트림 설계 | `~/githubs/freeride/software-architecture/contents/데이터-중심-어플리케이션-설계` |\n| 1순위 | **SQL 안티패턴** · **친절한 SQL 튜닝** | 계층 7 | `Decimal`/`NUMERIC` 금액 저장, 테넌트 인덱스, `pgvector` 조회 최적화 | `~/githubs/freeride/databases/contents/SQL-안티패턴` |\n| 1순위 | **Building Secure and Reliable Systems** | 계층 2·8 | 최소 권한, 테넌트 격리, 격리 실행 샌드박스 방어 심층화 | `~/githubs/freeride/cloud-devops/contents/Building-Secuire-And-Reliable-System` |\n| 1순위 | **실전 관찰 가능성 엔지니어링** | 계층 11 | `OpenTelemetry` 분산 추적 및 `run_id` 감사 로그 설계 | `~/githubs/freeride/cloud-devops/contents/데브옵스-엔지니어를-위한-실전-관찰-가능성-엔지니어링` |",
    "references_readme_url": "https://github.com/coralstay/basisbook/blob/main/references/README.md"
  },
  "control_layers": [
    {
      "id": "layer-01-channels-bus",
      "order": 1,
      "title": "01. 채널·진입 게이트웨이 및 Redis Streams 이벤트 버스",
      "delivery_stage": "3~4단계",
      "status": "포트 계약 확정",
      "summary": "웹(FastAPI · 서버 전송 이벤트), 명령줄 인터페이스(Typer · Rich), Slack · Discord · Telegram 5개 접점을 정규화하고 Redis Streams로 실시간 이벤트를 중계한다.",
      "stack": [
        "FastAPI",
        "Typer",
        "Redis Streams",
        "Slack/Discord/Telegram"
      ],
      "ports": [
        "ChannelGatewayPort",
        "EventBusPort"
      ],
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
    },
    {
      "id": "layer-02-guardrails-authz",
      "order": 2,
      "title": "02. 보안 가드레일 · 소유권 인가 · 사설망 차단",
      "delivery_stage": "1단계 구현 / 2단계 확장",
      "status": "순수 정책 구현 완료",
      "summary": "예산·단계·토큰 회로 차단기와 테넌트·소유권 인가 순수 정책을 구현했고, Microsoft Presidio 개인식별정보 마스킹과 사설망 차단 수집기를 결합한다.",
      "stack": [
        "Pydantic 2",
        "Presidio",
        "RBAC",
        "Budget Circuit Breaker"
      ],
      "ports": [
        "GuardrailPolicyPort"
      ],
      "source_path": "src/basisbook/domain/policies/control_guard_policy.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/control_guard_policy.py"
    },
    {
      "id": "layer-03-model-router",
      "order": 3,
      "title": "03. 모델 라우팅 · Gemini 계층화 · 컨텍스트 캐싱",
      "delivery_stage": "2단계",
      "status": "포트 계약 확정",
      "summary": "Google AI Ultra 월간 공식 크레딧을 Gemini 인증 키에 연결해 LiteLLM으로 경량 Flash·상위 Pro·차트 멀티모달 3계층 라우팅과 컨텍스트 캐싱을 수행한다.",
      "stack": [
        "LiteLLM",
        "Google Gemini",
        "Context Caching"
      ],
      "ports": [
        "ModelRouterPort"
      ],
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
    },
    {
      "id": "layer-04-orchestration",
      "order": 4,
      "title": "04. LangGraph 상태 전이 및 계층적 문서 탐색",
      "delivery_stage": "3단계",
      "status": "포트 계약 확정",
      "summary": "목차·표 색인 -> 후보 표 조회 -> 수치 원장 질의 -> 샌드박스 계산 -> 주장 검증 순환 그래프와 interrupt 기반 사람 개입 승인 중단점을 제어한다.",
      "stack": [
        "LangGraph",
        "langchain-core",
        "PostgreSQL Checkpointer"
      ],
      "ports": [
        "GraphOrchestratorPort"
      ],
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
    },
    {
      "id": "layer-05-tool-protocol",
      "order": 5,
      "title": "05. Model Context Protocol 도구 및 멱등 호출",
      "delivery_stage": "4단계",
      "status": "포트 계약 확정",
      "summary": "외부 환율·저장소·검색 도구를 표준 프로토콜과 멱등성 키 원장으로 연결해 재시도 시 중복 부수효과를 차단한다.",
      "stack": [
        "Model Context Protocol",
        "OpenAPI",
        "Idempotency Ledger"
      ],
      "ports": [
        "ToolRegistryPort"
      ],
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
    },
    {
      "id": "layer-06-ingestion-minio",
      "order": 6,
      "title": "06. PDF 제외 7종 파일 결정론적 파싱 및 MinIO 불변 저장",
      "delivery_stage": "1단계 순수 파서 / 2단계 MinIO",
      "status": "순수 7종 파서 구현 완료",
      "summary": "PDF·바이너리·XML·HTML을 앞단에서 차단하고, 정형 2종(CSV·TSV)·반정형 3종(JSON·JSONL·YAML)·비정형 2종(Markdown·TXT)만 SHA-256과 행·줄·JSON Pointer 좌표로 결정론적 파싱한다.",
      "stack": [
        "stdlib csv/json",
        "PyYAML",
        "markdown-it-py",
        "MinIO"
      ],
      "ports": [
        "ArtifactStorePort",
        "DocumentIngestionPort"
      ],
      "source_path": "src/basisbook/domain/ingestion/deterministic_parsers.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ingestion/deterministic_parsers.py"
    },
    {
      "id": "layer-07-numeric-ledger",
      "order": 7,
      "title": "07. PostgreSQL 수치 사실 원장 · 장기 기억 · pgvector 검색",
      "delivery_stage": "1단계 정책 / 2단계 원장",
      "status": "비교 정책 구현 완료",
      "summary": "Decimal 원형 수치와 단위·통화·기간·회계기준을 numeric_facts에 저장하고, 단위·기준 불일치 비교 차단과 잠정치/확정치 상충 탐지를 강제한다.",
      "stack": [
        "PostgreSQL 16+",
        "pgvector",
        "psycopg 3",
        "Alembic"
      ],
      "ports": [
        "NumericFactLedgerPort"
      ],
      "source_path": "src/basisbook/domain/policies/comparison_policy.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/comparison_policy.py"
    },
    {
      "id": "layer-08-sandbox",
      "order": 8,
      "title": "08. Docker · gVisor 격리 결정적 수치 계산 샌드박스",
      "delivery_stage": "2단계",
      "status": "포트 계약 확정",
      "summary": "모델 암산을 전면 금지하고 네트워크 차단·읽기 전용 루트 일회성 컨테이너의 Decimal·pint·pandas 코드로만 증감률·비율·단위 환산을 계산한다.",
      "stack": [
        "Docker",
        "gVisor (runsc)",
        "Decimal",
        "pint",
        "pandas"
      ],
      "ports": [
        "SandboxExecutionPort"
      ],
      "source_path": "docs/anatomy/02_ingestion_ledger_and_sandbox.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/anatomy/02_ingestion_ledger_and_sandbox.md"
    },
    {
      "id": "layer-09-claim-verifier",
      "order": 9,
      "title": "09. 주장-근거-계산 1:1 강제 검증기",
      "delivery_stage": "1단계 구현",
      "status": "순수 검증기 구현 완료",
      "summary": "보고서 초안의 모든 수치 주장이 원장 좌표 또는 샌드박스 계산 해시와 정확히 일치하는지 Decimal 정밀도로 대조해 미근거 숫자를 차단한다.",
      "stack": [
        "Decimal Verifier",
        "SourceLocation",
        "CalculationRecord"
      ],
      "ports": [
        "ClaimVerificationPort"
      ],
      "source_path": "src/basisbook/domain/policies/claim_verification_policy.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/claim_verification_policy.py"
    },
    {
      "id": "layer-10-temporal",
      "order": 10,
      "title": "10. Temporal 비동기·내구성 실행 제어 평면",
      "delivery_stage": "3단계",
      "status": "포트 계약 확정",
      "summary": "장시간 다수 문서 분석, 장기 승인 시그널 대기, 워커 강제 종료 후 자동 복구, 실행 중 취소 전파를 결정적 워크플로우로 소유한다.",
      "stack": [
        "Temporal",
        "temporalio",
        "Signal/Cancel"
      ],
      "ports": [
        "RunControlPlanePort"
      ],
      "source_path": "docs/anatomy/03_orchestration_temporal_channels_and_eval.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/anatomy/03_orchestration_temporal_channels_and_eval.md"
    },
    {
      "id": "layer-11-observability",
      "order": 11,
      "title": "11. OpenTelemetry · Langfuse 분산 추적 및 감사 로그",
      "delivery_stage": "3단계",
      "status": "포트 계약 확정",
      "summary": "모델 호출·토큰·크레딧 비용·도구 실행·승인 이력을 run_id 단일 추적 트리와 구조화 감사 로그로 영속화한다.",
      "stack": [
        "OpenTelemetry",
        "Langfuse",
        "structlog"
      ],
      "ports": [
        "ObservabilityAuditPort"
      ],
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
    },
    {
      "id": "layer-12-eval-sync",
      "order": 12,
      "title": "12. 자동 회귀 평가 · 코드-온보딩 정본 동기화 게이트",
      "delivery_stage": "0단계 구현 / 4단계 평가셋",
      "status": "동기화 게이트 구현 완료",
      "summary": "source-header 4절 검사, ruff 린트, 기술 스택 역방향 커버리지, OWASP ASVS 정적 웹 보안·링크 동기화 게이트가 동작하며 DeepEval 골든셋을 연결한다.",
      "stack": [
        "pytest",
        "DeepEval",
        "ruff",
        "pyright",
        "source-header"
      ],
      "ports": [
        "EvaluationHarnessPort"
      ],
      "source_path": "scripts/build_site.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/scripts/build_site.py"
    }
  ],
  "port_contracts": [
    {
      "name": "ChannelGatewayPort",
      "layer_label": "Layer 1",
      "summary": "Layer 1: Normalized ingress and streaming egress across web, CLI, and messengers.",
      "methods": [
        "publish_stream_event"
      ],
      "line_number": 38,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L38"
    },
    {
      "name": "EventBusPort",
      "layer_label": "Layer 1b",
      "summary": "Layer 1b: Worker-to-gateway real-time event streaming over Redis Streams.",
      "methods": [
        "publish_run_event",
        "subscribe_run_events"
      ],
      "line_number": 50,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L50"
    },
    {
      "name": "GuardrailPolicyPort",
      "layer_label": "Layer 2",
      "summary": "Layer 2: Input/tool/output security inspection, PII masking, and RBAC.",
      "methods": [
        "inspect_user_input",
        "inspect_tool_invocation"
      ],
      "line_number": 66,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L66"
    },
    {
      "name": "ModelRouterPort",
      "layer_label": "Layer 3",
      "summary": "Layer 3: Tiered Gemini routing via LiteLLM with explicit context caching.",
      "methods": [
        "create_context_cache",
        "generate_completion"
      ],
      "line_number": 85,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L85"
    },
    {
      "name": "GraphOrchestratorPort",
      "layer_label": "Layer 4",
      "summary": "Layer 4: LangGraph state segment execution with PostgreSQL checkpoints.",
      "methods": [
        "execute_segment"
      ],
      "line_number": 106,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L106"
    },
    {
      "name": "ToolRegistryPort",
      "layer_label": "Layer 5",
      "summary": "Layer 5: Model Context Protocol and OpenAPI tool execution with idempotency keys.",
      "methods": [
        "invoke_tool"
      ],
      "line_number": 118,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L118"
    },
    {
      "name": "ArtifactStorePort",
      "layer_label": "Layer 6a",
      "summary": "Layer 6a: Immutable SHA-256 object storage over MinIO.",
      "methods": [
        "put_immutable_bytes",
        "get_bytes"
      ],
      "line_number": 130,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L130"
    },
    {
      "name": "DocumentIngestionPort",
      "layer_label": "Layer 6b",
      "summary": "Layer 6b: Deterministic parser restricted to CSV/TSV, JSON/JSONL/YAML, and Markdown/TXT (PDF blocked).",
      "methods": [
        "parse_document"
      ],
      "line_number": 147,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L147"
    },
    {
      "name": "NumericFactLedgerPort",
      "layer_label": "Layer 7",
      "summary": "Layer 7: Structured PostgreSQL numeric_facts ledger and pgvector hybrid retrieval.",
      "methods": [
        "save_facts",
        "query_facts",
        "save_calculation_record"
      ],
      "line_number": 157,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L157"
    },
    {
      "name": "SandboxExecutionPort",
      "layer_label": "Layer 8",
      "summary": "Layer 8: Isolated Docker/gVisor deterministic numerical computation runner.",
      "methods": [
        "execute_isolated"
      ],
      "line_number": 178,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L178"
    },
    {
      "name": "ClaimVerificationPort",
      "layer_label": "Layer 9",
      "summary": "Layer 9: Mandatory claim-to-evidence and calculation verifier before response output.",
      "methods": [
        "verify_draft_claims"
      ],
      "line_number": 191,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L191"
    },
    {
      "name": "RunControlPlanePort",
      "layer_label": "Layer 10",
      "summary": "Layer 10: Durable Temporal workflow orchestration with ownership-verified signals.",
      "methods": [
        "start_agent_run",
        "submit_approval_decision",
        "cancel_agent_run"
      ],
      "line_number": 203,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L203"
    },
    {
      "name": "ObservabilityAuditPort",
      "layer_label": "Layer 11",
      "summary": "Layer 11: OpenTelemetry, Langfuse, and immutable structured audit logging.",
      "methods": [
        "record_audit_event"
      ],
      "line_number": 234,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L234"
    },
    {
      "name": "EvaluationHarnessPort",
      "layer_label": "Layer 12",
      "summary": "Layer 12: Automated golden dataset regression evaluation harness.",
      "methods": [
        "run_golden_suite"
      ],
      "line_number": 247,
      "source_path": "src/basisbook/domain/ports/control_ports.py",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py#L247"
    }
  ],
  "experiments": [
    {
      "id": "01-comparison-basis-guard",
      "order": 1,
      "category": "numeric-core",
      "category_label": "수치 비교 · 정합성",
      "title": "F1. 통화·단위·기간·회계기준 불일치 차단 및 스케일 정규화 반증",
      "summary": "백만원 대 조원 스케일은 Decimal 정확도로 자동 비교하고, KRW 대 USD·연간 대 분기·연결 대 별도 기준은 명시적 환율 근거 없이 비교를 차단하며 잠정치/확정치 충돌을 탐지한다.",
      "tools": [
        "Decimal",
        "comparison_policy",
        "unittest"
      ],
      "metrics_badge": "불일치 3축 차단 · 상충 탐지 100%",
      "command": "make test-unit-domain",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_domain_policies.TestDomainPolicies.test_comparison_blocks_currency_period_and_basis_mismatch -v",
      "evidence_path": "tests/unit/test_domain_policies.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_domain_policies.py",
      "captured_status": "PASS",
      "captured_duration_millis": 89,
      "captured_output": "test_comparison_blocks_currency_period_and_basis_mismatch (tests.unit.test_domain_policies.TestDomainPolicies.test_comparison_blocks_currency_period_and_basis_mismatch) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.000s\n\nOK"
    },
    {
      "id": "02-claim-evidence-verifier",
      "order": 2,
      "category": "numeric-core",
      "category_label": "근거 추적 · 환각 차단",
      "title": "F2. 보고서 초안 환각 수치 및 미출처 주장 강제 차단 반증",
      "summary": "원장 좌표와 샌드박스 계산 기록에 일치하는 주장만 VERIFIED로 통과시키고, 1자리라도 어긋난 수치나 출처 누락 주장은 VALUE_MISMATCH · UNVERIFIED_MISSING_SOURCE로 차단한다.",
      "tools": [
        "claim_verification_policy",
        "CalculationRecord",
        "unittest"
      ],
      "metrics_badge": "환각 통과 0건 · 근거 연결 100%",
      "command": "make test-unit-domain",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_domain_policies.TestDomainPolicies.test_claim_verifier_passes_grounded_facts_and_blocks_hallucinated_numbers -v",
      "evidence_path": "src/basisbook/domain/policies/claim_verification_policy.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/claim_verification_policy.py",
      "captured_status": "PASS",
      "captured_duration_millis": 1,
      "captured_output": "test_claim_verifier_passes_grounded_facts_and_blocks_hallucinated_numbers (tests.unit.test_domain_policies.TestDomainPolicies.test_claim_verifier_passes_grounded_facts_and_blocks_hallucinated_numbers) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.000s\n\nOK"
    },
    {
      "id": "03-budget-and-tenant-guard",
      "order": 3,
      "category": "security-control",
      "category_label": "보안 · 예산 제어",
      "title": "F3. 예산·반복 회로 차단 및 교차 테넌트 승인 시그널 거부 반증",
      "summary": "단계·토큰·비용 상한 도달 시 실행을 즉시 BLOCK하고, 타 테넌트 사용자 또는 승인자 역할 미보유자의 승인 시그널 주입을 순수 도메인 규칙에서 거부한다.",
      "tools": [
        "control_guard_policy",
        "RBAC",
        "Budget Guard"
      ],
      "metrics_badge": "교차 테넌트 0건 · 예산 초과 즉시 차단",
      "command": "make test-unit-domain",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_domain_policies.TestDomainPolicies.test_budget_circuit_breaker_and_ownership_authorization -v",
      "evidence_path": "src/basisbook/domain/policies/control_guard_policy.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/policies/control_guard_policy.py",
      "captured_status": "PASS",
      "captured_duration_millis": 1,
      "captured_output": "test_budget_circuit_breaker_and_ownership_authorization (tests.unit.test_domain_policies.TestDomainPolicies.test_budget_circuit_breaker_and_ownership_authorization) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.000s\n\nOK"
    },
    {
      "id": "04-domain-purity-ast-gate",
      "order": 4,
      "category": "architecture-gate",
      "category_label": "아키텍처 불변식",
      "title": "F4. 순수 도메인 코어 외부 라이브러리 의존성 0개 AST 경계 반증",
      "summary": "src/basisbook/domain 하위 모든 파이썬 파일의 추상 구문 트리를 전수 검사해 표준 라이브러리 외 외부 프레임워크 import 유입을 즉시 차단하고 14개 포트 계약을 고정한다.",
      "tools": [
        "Python AST",
        "Protocol",
        "Functional Core"
      ],
      "metrics_badge": "외부 import 0건 · 포트 14개 고정",
      "command": "make test-unit-domain",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_domain_policies.TestDomainPolicies.test_domain_core_imports_only_stdlib_and_domain_modules -v",
      "evidence_path": "src/basisbook/domain/ports/control_ports.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py",
      "captured_status": "PASS",
      "captured_duration_millis": 150,
      "captured_output": "test_domain_core_imports_only_stdlib_and_domain_modules (tests.unit.test_domain_policies.TestDomainPolicies.test_domain_core_imports_only_stdlib_and_domain_modules) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.150s\n\nOK"
    },
    {
      "id": "05-onboarding-ssot-security-gate",
      "order": 5,
      "category": "onboarding-sync",
      "category_label": "코드-문서 동기화 · 보안",
      "title": "F5. 기술 스택 역방향 커버리지 및 OWASP ASVS 정적 온보딩 보안 감사",
      "summary": "pyproject.toml 미등록 패키지 차단, 엄격 CSP·위험 JS/CSS/SVG 싱크 0건, 로컬 홈 경로·비밀 키 비유출, 해부 상대 링크 실존, HTML 정적 폴백 1:1 일치를 결정론적으로 감사한다.",
      "tools": [
        "build_site.py",
        "generate_tech_stack_docs.py",
        "source-header"
      ],
      "metrics_badge": "드리프트 0건 · OWASP 정적 감사 PASS",
      "command": "make verify-gates-and-tests",
      "followup_command": "make check-tech-stack-docs && make check-onboarding-site",
      "evidence_path": "scripts/build_site.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/scripts/build_site.py",
      "captured_status": "PASS",
      "captured_duration_millis": 9,
      "captured_output": "test_real_catalog_passes_validation_and_cli_check (scripts.test_tech_stack_docs.TestTechStackDocs.test_real_catalog_passes_validation_and_cli_check) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.006s\n\nOK"
    },
    {
      "id": "06-estimation-four-strategies",
      "order": 6,
      "category": "estimation",
      "category_label": "가견적 · 가격 기준",
      "title": "F6. 4종 단가 채택 기준 및 부가세·포장 단위·외화 정규화 반증",
      "summary": "박스·부가가치세 포함·USD 단가를 부가가치세 별도 KRW 기본 단위로 정확히 정규화하고 최저가·절사평균·최근 실거래가·기준 단가표 4종 전략을 결정론적으로 선택한다.",
      "tools": [
        "estimation.engine",
        "Decimal",
        "unittest"
      ],
      "metrics_badge": "4종 기준 100% 일치 · 정규화 오차 0원",
      "command": "make demo-preliminary-estimate",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_003_supports_all_four_unit_price_selection_strategies -v",
      "evidence_path": "src/basisbook/domain/estimation/engine.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/estimation/engine.py",
      "captured_status": "PASS",
      "captured_duration_millis": 3,
      "captured_output": "test_003_supports_all_four_unit_price_selection_strategies (tests.unit.test_estimation_engine.TestEstimationEngine.test_003_supports_all_four_unit_price_selection_strategies) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.000s\n\nOK"
    },
    {
      "id": "07-estimation-decimal-rollup-approval",
      "order": 7,
      "category": "estimation",
      "category_label": "가견적 · 적산 · 승인",
      "title": "F7. 재료·노무·경비 Decimal 적산(0원 오차) 및 미근거·만료 승인 게이트 반증",
      "summary": "손실률·최소 발주 수량·간접노무비·관리비·이윤·부가가치세·천원 절사를 0원 오차로 산출하고, 미근거·유효기간 만료·예산 초과 시 requires_human_approval=True로 차단한다.",
      "tools": [
        "estimation.engine",
        "formatter",
        "req-lint"
      ],
      "metrics_badge": "10회 해시 100% 일치 · 100품목 < 200ms",
      "command": "make test-unit-domain",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_estimation_engine.TestEstimationEngine.test_007_triggers_human_approval_on_ungrounded_expired_or_threshold -v",
      "evidence_path": "tests/unit/test_estimation_engine.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_estimation_engine.py",
      "captured_status": "PASS",
      "captured_duration_millis": 1,
      "captured_output": "test_007_triggers_human_approval_on_ungrounded_expired_or_threshold (tests.unit.test_estimation_engine.TestEstimationEngine.test_007_triggers_human_approval_on_ungrounded_expired_or_threshold) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.000s\n\nOK"
    },
    {
      "id": "08-hotel-p0-knapsack-optimizer",
      "order": 8,
      "category": "hotel-budget",
      "category_label": "호텔 예산 · 배낭 최적화",
      "title": "F8. 무증빙 P0 강등·최소 수량 분리·다중 선택 배낭 전수 대조 반증",
      "summary": "증빙 없는 P0를 자동 강등하고 검증된 P0 최소 필수분을 선배정한 뒤, 잔여 예산에서 대체 거래처·리모델링 등급 조합을 동적 계획법으로 풀어 전수 부분집합 탐색 최댓값과 100% 일치시킴을 검증한다.",
      "tools": [
        "budget_optimizer",
        "MCKP DP",
        "unittest"
      ],
      "metrics_badge": "전수 대조 100% 일치 · 20항목 < 250ms",
      "command": "make demo-hotel-budget-knapsack",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_104_knapsack_matches_brute_force_global_optimum_with_multiple_options -v",
      "evidence_path": "src/basisbook/domain/budget_optimizer/optimizer.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/budget_optimizer/optimizer.py",
      "captured_status": "PASS",
      "captured_duration_millis": 5,
      "captured_output": "test_104_knapsack_matches_brute_force_global_optimum_with_multiple_options (tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_104_knapsack_matches_brute_force_global_optimum_with_multiple_options) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.000s\n\nOK"
    },
    {
      "id": "09-hotel-remodeling-2026-rates",
      "order": 9,
      "category": "hotel-budget",
      "category_label": "호텔 리모델링 · 공표 단가",
      "title": "F9. 호텔 리모델링 일위대가·2026 대한건설협회 노임·조달청 제비율 반증",
      "summary": "2026 하반기 공표 노임(내장공·타일공·방수공·도장공·보통인부)과 조달청 2026 사회보험료·재료비 제외 이윤·휴업 객실 기회비용을 0원 오차 Decimal로 산출하고 미검증 품셈에 승인 대기를 강제한다.",
      "tools": [
        "remodeling",
        "CAK 2026 H2",
        "PPS 2026"
      ],
      "metrics_badge": "사회보험·이윤 0원 오차 · 미검증 품셈 차단",
      "command": "make demo-hotel-budget-knapsack",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_105_and_106_remodeling_composite_rate_and_2026_pps_overhead -v",
      "evidence_path": "src/basisbook/domain/remodeling/composite_unit_price.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/remodeling/composite_unit_price.py",
      "captured_status": "PASS",
      "captured_duration_millis": 1,
      "captured_output": "test_105_and_106_remodeling_composite_rate_and_2026_pps_overhead (tests.unit.test_hotel_budget_and_remodeling.TestHotelBudgetAndRemodeling.test_105_and_106_remodeling_composite_rate_and_2026_pps_overhead) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.000s\n\nOK"
    },
    {
      "id": "10-hotel-ops-usali-payroll-par",
      "order": 10,
      "category": "hotel-budget",
      "category_label": "호텔 운영 · USALI 12판",
      "title": "F10. USALI 12판 월간 운영 가견적·2026 최저임금/4대보험·야간 50% 가산·린넨 PAR 반증",
      "summary": "2026 최저시급(10,320원) 미만 입력을 차단하고, 2026 사업주 4대보험(숙박 산재 0.86% 포함)·프런트 야간 50% 가산·성급별 하우스키핑 생산성·린넨 3~5 PAR 부족 P0 분리를 검증한다.",
      "tools": [
        "hotel_operations",
        "USALI 12th",
        "2026 Payroll"
      ],
      "metrics_badge": "최저임금 위반 차단 · 야간 50%·PAR 정확 산출",
      "command": "make demo-hotel-usali-ops",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_operations_engine.TestHotelOperationsEngine.test_110_housekeeping_and_front_desk_night_shift_50pct_premium -v",
      "evidence_path": "src/basisbook/domain/hotel_operations/engine.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/hotel_operations/engine.py",
      "captured_status": "PASS",
      "captured_duration_millis": 2,
      "captured_output": "test_110_housekeeping_and_front_desk_night_shift_50pct_premium (tests.unit.test_hotel_operations_engine.TestHotelOperationsEngine.test_110_housekeeping_and_front_desk_night_shift_50pct_premium) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.000s\n\nOK"
    },
    {
      "id": "11-hotel-star-rating-compliance-audit",
      "order": 11,
      "category": "security-control",
      "category_label": "호텔 등급 · 레지오넬라 감사",
      "title": "F11. 2026 관광호텔업 등급보류 필수·질병관리청 레지오넬라·공정위 내용연수 감사 반증",
      "summary": "4성급 PMS 미설치·외국어 인력 미확보·식음업장 부족·CCTV 30일 미달·온수탱크 60℃ 미달을 P0 경보로 자동 탐지하고, 공정거래위원회 내용연수와 배낭 예산 최적화 연계를 검증한다.",
      "tools": [
        "2026 Rating Criteria",
        "KDCA Legionella",
        "FTC Useful Life"
      ],
      "metrics_badge": "등급보류·레지오넬라 5종 자동 탐지 · 배낭 연계 PASS",
      "command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_hotel_operations_engine.py -v",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_hotel_operations_engine.TestHotelOperationsEngine.test_112_star_rating_and_legionella_compliance_audit -v",
      "evidence_path": "tests/unit/test_hotel_operations_engine.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/tests/unit/test_hotel_operations_engine.py",
      "captured_status": "PASS",
      "captured_duration_millis": 0,
      "captured_output": "test_112_star_rating_and_legionella_compliance_audit (tests.unit.test_hotel_operations_engine.TestHotelOperationsEngine.test_112_star_rating_and_legionella_compliance_audit) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.000s\n\nOK"
    },
    {
      "id": "12-strict-input-format-and-csv-json-parser",
      "order": 12,
      "category": "numeric-core",
      "category_label": "입력 형식 통제 · 7종 파서",
      "title": "F12. PDF·XML·HTML 차단 및 CSV/TSV·JSON/JSONL/YAML·MD/TXT 7종 결정론적 파싱 반증",
      "summary": "PDF·바이너리 오피스·XML·HTML을 UnsupportedDocumentFormatError로 즉시 차단하고, 허용 7종 파일 바이트에서 SHA-256과 행·줄·JSON Pointer 좌표를 추출해 가견적 엔진에 0원 오차로 연결한다.",
      "tools": [
        "input_format_policy",
        "deterministic_parsers",
        "Decimal"
      ],
      "metrics_badge": "PDF/XML/HTML 100% 차단 · 7종 파일 파싱 PASS",
      "command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_input_format_and_parsers.py -v",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_input_format_and_parsers.TestInputFormatAndParsers.test_012_parses_csv_tsv_json_jsonl_yaml_markdown_and_txt_with_provenance -v",
      "evidence_path": "src/basisbook/domain/ingestion/deterministic_parsers.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ingestion/deterministic_parsers.py",
      "captured_status": "PASS",
      "captured_duration_millis": 2,
      "captured_output": "test_012_parses_csv_tsv_json_jsonl_yaml_markdown_and_txt_with_provenance (tests.unit.test_input_format_and_parsers.TestInputFormatAndParsers.test_012_parses_csv_tsv_json_jsonl_yaml_markdown_and_txt_with_provenance) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.000s\n\nOK"
    },
    {
      "id": "13-expenditure-taxonomy-opex-capex-split",
      "order": 13,
      "category": "budget-knapsack",
      "category_label": "전사 지출 36종 분류 · P0/P1 판정",
      "title": "F13. 일상 운영 OPEX(호텔·사무/IT·액티비티·금융) 대 실내건축 CAPEX 10대 공종 분리 및 미증빙 P0 강등 반증",
      "summary": "호텔 린넨·맥북·사무용품(미증빙 P0)·주변 서핑(URL 크롤링 필요)·화재보험·욕실 타일/방수·스프링클러 7건 혼합 요청을 OPEX/CAPEX로 완전 분리하고 미증빙 P0 자동 강등 및 외부 크롤러 경계 라우팅을 검증한다.",
      "tools": [
        "expenditure_taxonomy",
        "USALI 12th",
        "K-IFRS",
        "KCS/조달청"
      ],
      "metrics_badge": "36종 표준 사전 · OPEX/CAPEX 100% 분리 · P0 강등 PASS",
      "command": "PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py -v",
      "followup_command": "PYTHONPATH=src python3 -B -m unittest tests.unit.test_expenditure_taxonomy.TestExpenditureTaxonomy.test_017_classifies_all_five_domains_and_strictly_splits_opex_from_capex -v",
      "evidence_path": "src/basisbook/domain/expenditure_taxonomy/classifier.py",
      "evidence_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/expenditure_taxonomy/classifier.py",
      "captured_status": "PASS",
      "captured_duration_millis": 2,
      "captured_output": "test_017_classifies_all_five_domains_and_strictly_splits_opex_from_capex (tests.unit.test_expenditure_taxonomy.TestExpenditureTaxonomy.test_017_classifies_all_five_domains_and_strictly_splits_opex_from_capex) ... ok\n\n----------------------------------------------------------------------\nRan 1 test in 0.001s\n\nOK"
    }
  ],
  "anatomy_chapters": [
    {
      "id": "01_core_numeric_policies_and_ports",
      "order": 1,
      "part": "core",
      "part_label": "1단계 · 순수 도메인 · 7종 파서 · 제어 평면",
      "title": "01. 순수 도메인 모델 · 수치 비교 정책 · 14개 포트 계약",
      "summary": "외부 라이브러리 의존성 0개인 순수 코어에서 수치 비교 오류, 환각 숫자 통과, 예산 폭주, 타 테넌트 권한 침해를 밀리초 단위 테스트로 반증한다.",
      "headings": [
        "1. 파일·줄 번호 역추적 지도",
        "2. 반증 기반 1줄 파괴 실험 (학습 실습)",
        "3. 자가 점검 문항 5선"
      ],
      "path": "docs/anatomy/01_core_numeric_policies_and_ports.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/anatomy/01_core_numeric_policies_and_ports.md",
      "markdown": "# 01. 순수 도메인 모델 · 수치 비교 정책 · 14개 포트 계약\n\n<\!-- [왜] 에이전트 오케스트레이션이나 데이터베이스 코드를 작성하기 전에, 절대 깨지면 안 되는 수치 정합성과 권한 경계를 외부 의존성 0개인 순수 파이썬으로 먼저 학습·고정한다. -->\n<\!-- [동작] models.py, comparison_policy.py, claim_verification_policy.py, control_guard_policy.py, control_ports.py의 줄 번호 역추적 표, 1줄 파괴 반증 실험, 자가 점검 문항 5선을 정리한다. -->\n<\!-- [확인] PYTHONPATH=src python3 -B -m unittest discover -s tests/unit -p \"test_*.py\" -v 및 make sync-docs-and-evidence. -->\n<\!-- [한계] 마크다운 보고서에서 DraftNumericClaim을 추출하는 구문 파서는 2단계 어댑터에서 연결한다. -->\n\n> 외부 라이브러리 의존성 `0`개인 순수 코어에서 수치 비교 오류, 환각 숫자 통과, 예산 폭주, 타 테넌트 권한 침해를 밀리초 단위 테스트로 반증한다.\n\n## 1. 파일·줄 번호 역추적 지도\n\n| 모듈 | 핵심 심볼과 줄 위치 | 보호하는 불변식 |\n| :--- | :--- | :--- |\n| [`models.py`](../../src/basisbook/domain/models.py#L64-L120) | `SourceLocation` · `NumericFactRecord.normalized_base_decimal()` | 이진 부동소수점(`float`) 금지, 모든 수치 사실에 원본 `SHA-256` 해시·페이지·표 좌표 필수 부착 |\n| [`comparison_policy.py`](../../src/basisbook/domain/policies/comparison_policy.py#L51-L135) | `evaluate_comparison_compatibility` · `detect_conflicting_facts` | 단위·통화·기간 길이(5일 초과)·회계기준 불일치 차단 및 잠정치 대 확정치 충돌 탐지 |\n| [`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py#L140-L175) | `verify_numeric_claims` | 보고서 초안의 모든 숫자가 원장(`fact_id`) 또는 샌드박스 계산(`calculation_id`)과 `Decimal` 정밀도로 일치해야만 `VERIFIED` 판정 |\n| [`control_guard_policy.py`](../../src/basisbook/domain/policies/control_guard_policy.py#L36-L96) | `evaluate_budget_circuit_breaker` · `authorize_run_control_action` | 단계·토큰·비용·시간 상한 차단 및 교차 테넌트·무권한 승인 시그널 차단 |\n| [`control_ports.py`](../../src/basisbook/domain/ports/control_ports.py#L33-L271) | `PORT_CONTRACTS` (14개 `Protocol`) | 12개 제어·문서 연구 계층이 외부 어댑터에 직접 의존하지 못하도록 포트 경계 고정 |\n\n## 2. 반증 기반 1줄 파괴 실험 (학습 실습)\n\n코드를 눈으로 읽는 대신 아래 1줄 파괴를 가설로 세우고 [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py)로 즉시 반증한다.\n\n- **실험 F1 (통화 혼동 차단 반증)**: [`comparison_policy.py`](../../src/basisbook/domain/policies/comparison_policy.py#L68-L77)의 `currency_mismatch` 분기를 제거한 뒤 `make test-unit-domain`을 실행하면 `test_comparison_blocks_currency_period_and_basis_mismatch`가 실패한다.\n- **실험 F2 (환각 숫자 유입 차단 반증)**: [`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py#L87-L94)에서 `referenced_fact_ids` 빈 값 검사를 제거하면 `test_claim_verifier_passes_grounded_facts_and_blocks_hallucinated_numbers`가 실패한다.\n- **실험 F3 (교차 테넌트 승인 차단 반증)**: [`control_guard_policy.py`](../../src/basisbook/domain/policies/control_guard_policy.py#L73-L77)의 `actor_tenant_id != ownership_record.tenant_id` 검사를 제거하면 `test_budget_circuit_breaker_and_ownership_authorization`가 실패한다.\n- **실험 F4 (도메인 순수성 오염 반증)**: [`models.py`](../../src/basisbook/domain/models.py#L18)에 `import pydantic`을 한 줄 넣으면 `test_domain_core_imports_only_stdlib_and_domain_modules`의 추상 구문 트리 검사가 즉시 차단한다.\n\n## 3. 자가 점검 문항 5선\n\n1. `NumericFactRecord`가 `exact_decimal_value`와 `scale_multiplier`를 별도 필드로 유지하는 이유는 무엇인가? (힌트: 원문 표기 `\"1,200,000\"`(단위: 백만원)과 `\"1.5\"`(단위: 조원)를 원문 손실 없이 동일 기준 단위로 비교하기 위함)\n2. 두 문서의 기간 길이가 `365`일(연간)과 `90`일(분기)일 때 `evaluate_comparison_compatibility`는 어떤 사유 코드를 반환하는가? (`period_length_mismatch:365d!=90d`)\n3. 보고서 초안에 `referenced_calculation_id`가 존재하지만 `claimed_decimal_value`가 샌드박스 `output_metrics`와 `0.01` 어긋나면 어떤 `ClaimVerificationStatus`가 반환되는가? (`VALUE_MISMATCH`)\n4. 일반 분석가(`analyst`) 역할의 작업 소유자가 자신의 `run_id`를 **취소**할 때와 **고위험 도구를 승인**할 때 `authorize_run_control_action`의 판정은 어떻게 다른가? (취소는 허용, 승인은 `approver_role_required` 차단)\n5. `domain/` 패키지에서 `fastapi`나 `langgraph`를 직접 가져오지 않고 `control_ports.py`의 `Protocol`만 두면 온보딩·테스트 관점에서 어떤 이점이 생기는가? (외부 인프라 없이 `0.01`초 안에 모든 수치·권한 불변식을 반증하고 어댑터를 교체할 수 있음)\n\n- **이전 장**: [00. 전체 파일 의존성 역추적 해부도](00_full_dependency_blueprint.md) · **다음 장**: [02. 문서 파싱 · 불변 저장 · 수치 원장 · 격리 샌드박스](02_ingestion_ledger_and_sandbox.md)",
      "mermaid_svg_paths": []
    },
    {
      "id": "02_ingestion_ledger_and_sandbox",
      "order": 2,
      "part": "core",
      "part_label": "1단계 · 순수 도메인 · 7종 파서 · 제어 평면",
      "title": "02. 문서 파싱 · 불변 저장 · 수치 원장 · 격리 샌드박스",
      "summary": "PDF와 바이너리 오피스 변환 오차를 원천 배제하고, 파일로 직접 주어진 정형 2종(CSV·TSV) · 반정형 3종(JSON·JSONL·YAML) · 비정형 2종(Markdown·TXT)만 SHA-256 불변 스냅샷으로 보존해 결정론적으로 파싱한다.",
      "headings": [
        "1. PDF 전면 제외 및 7종 파일 결정론적 파싱 전략 (input_format_policy · DocumentIngestionPort)",
        "2. 불변 원본 저장소와 수치 사실 원장 (ArtifactStorePort · NumericFactLedgerPort)",
        "3. 격리 실행·결정적 계산 샌드박스 (SandboxExecutionPort)"
      ],
      "path": "docs/anatomy/02_ingestion_ledger_and_sandbox.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/anatomy/02_ingestion_ledger_and_sandbox.md",
      "markdown": "# 02. 문서 파싱 · 불변 저장 · 수치 원장 · 격리 샌드박스\n\n<\!-- [왜] 수치 비교 봇의 정확도는 모델 프롬프트보다 앞단의 표·단위 파싱, 원장 정규화, 격리 파이썬 계산 경계에서 결정된다. -->\n<\!-- [동작] 계층 6~8의 포트 계약(ArtifactStorePort, DocumentIngestionPort, NumericFactLedgerPort, SandboxExecutionPort)과 2단계 구현 규칙을 정리한다. -->\n<\!-- [확인] src/basisbook/domain/ports/control_ports.py 포트 정의, docs/tech-stack/catalog.json 매핑, ADR-0001. -->\n<\!-- [한계] 본 장의 어댑터 구현체와 Docker Compose 실측 통합 테스트는 2단계에서 작성한다(현재 미구현). -->\n\n> `PDF`와 바이너리 오피스 변환 오차를 원천 배제하고, 파일로 직접 주어진 **정형 2종(`CSV`·`TSV`) · 반정형 3종(`JSON`·`JSONL`·`YAML`) · 비정형 2종(`Markdown`·`TXT`)**만 `SHA-256` 불변 스냅샷으로 보존해 결정론적으로 파싱한다.\n\n## 1. PDF 전면 제외 및 7종 파일 결정론적 파싱 전략 (`input_format_policy` · `DocumentIngestionPort`)\n\n| 입력 분류 | 허용 형식 (엄격 한정) | 채택 파서 | 보존 좌표 (`SourceLocation`) |\n| :--- | :--- | :--- | :--- |\n| **정형 표 (`2종`)** | `CSV` (`.csv`), `TSV` (`.tsv`) | Python 표준 `csv` · `pandas` | 파일 `SHA-256`, 행 번호(`row_label`, `line_number`), 열 이름(`column_label`) |\n| **반정형 (`3종 한정`)** | `JSON` (`.json`), `JSONL` (`.jsonl`/`.ndjson`), `YAML` (`.yaml`/`.yml`) | Python 표준 `json` · `PyYAML(safe_load)` | 파일 `SHA-256`, JSON Pointer(`/items/0`), 줄 번호(`line_number`) |\n| **비정형 평문 (`2종 한정`)** | `Markdown` (`.md`), `Plain Text` (`.txt`) | `markdown-it-py` · 순수 줄 색인기 | 파일 `SHA-256`, 섹션 제목 계층, 마크다운 표 행·열, 줄 번호(`line_number`) |\n| **명시적 차단 (`Fail-Closed`)** | `PDF` (`.pdf`), `.xlsx`/`.xls`/`.docx`/`.hwp`, `XML`, `HTML` | 앞단 정책(`input_format_policy.py`) 즉시 거부 | `UnsupportedDocumentFormatError` 반환 및 `CSV`/`TSV`/`JSON`/`YAML`/`MD`/`TXT` 변환 안내 |\n\n- 순수 표준 라이브러리 파서 구현: [`input_format_policy.py`](../../src/basisbook/domain/policies/input_format_policy.py) 및 [`deterministic_parsers.py`](../../src/basisbook/domain/ingestion/deterministic_parsers.py)에서 외부 라이브러리 `0`개로 즉시 동작한다.\n\n## 2. 불변 원본 저장소와 수치 사실 원장 (`ArtifactStorePort` · `NumericFactLedgerPort`)\n\n- **오브젝트 저장소 (`MinIO`)**: 원본 파일 바이트를 `SHA-256` 내용 주소 키로 저장해 동일 문서의 중복 적재를 막고, 추후 원본 인용 검증 시 바이트 단위 무결성을 보장한다.\n- **단일 데이터베이스 통합 (`PostgreSQL 16+` + `pgvector`)**:\n  - `document_snapshots`: 문서 해시, 버전 라벨, 발행일, 테넌트 소유권.\n  - `numeric_facts`: `exact_decimal_value`, `scale_multiplier`, `unit_name`, `currency_code`, `period_start_date`, `period_end_date`, `accounting_basis`, `source_location` JSON.\n  - `calculation_records`: 샌드박스 실행 파이썬 코드, 입력 `fact_id` 배열, 출력 지표, `code_sha256_hex`, `output_sha256_hex`.\n  - 모든 조회 쿼리는 `tenant_id` 조건을 필수로 강제해 교차 테넌트 검색을 차단한다.\n\n## 3. 격리 실행·결정적 계산 샌드박스 (`SandboxExecutionPort`)\n\n- `Large Language Model (대규모 언어 모델)`의 수치 암산을 금지하고, 합계·차이·증감률·비율·단위 환산·통계 검정은 `Docker` 일회성 컨테이너(리눅스 운영 시 `gVisor` `runsc` 런타임) 내부의 `Decimal`·`pint`·`pandas`·`scipy`로만 실행한다.\n- 필수 격리 조건: `--network none`, 읽기 전용 루트 파일시스템(`--read-only`), 비권한 사용자, 중앙처리장치·메모리·시간 상한(`timeout_seconds`, `memory_limit_megabytes`), 실행 종료 즉시 컨테이너 강제 삭제(잔여 `0`건).\n- 상세 포트 계약은 [`control_ports.py`](../../src/basisbook/domain/ports/control_ports.py)와 [ADR-0001](../adr/0001-architecture-and-control-layers.md)를 기준으로 구현한다.\n\n- **이전 장**: [01. 순수 도메인 모델 · 수치 비교 정책 · 14개 포트 계약](01_core_numeric_policies_and_ports.md) · **다음 장**: [03. 오케스트레이션 · Temporal 제어 평면 · 채널 · 평가](03_orchestration_temporal_channels_and_eval.md)",
      "mermaid_svg_paths": []
    },
    {
      "id": "03_orchestration_temporal_channels_and_eval",
      "order": 3,
      "part": "core",
      "part_label": "1단계 · 순수 도메인 · 7종 파서 · 제어 평면",
      "title": "03. 오케스트레이션 · Temporal 제어 평면 · 채널 · 평가 · 온보딩 동기화",
      "summary": "Temporal이 작업 수명 주기와 승인·취소를 소유하고, LangGraph가 체크포인트 기반 추론 세그먼트를 실행하며, Redis Streams가 5개 채널로 실시간 이벤트를 중계한다.",
      "headings": [
        "1. 오케스트레이션과 내구성 제어 평면",
        "2. LiteLLM · Gemini 모델 계층화와 관측·평가",
        "3. 지금 당장 동작하는 코드 ↔ 온보딩 동기화 장치"
      ],
      "path": "docs/anatomy/03_orchestration_temporal_channels_and_eval.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/anatomy/03_orchestration_temporal_channels_and_eval.md",
      "markdown": "# 03. 오케스트레이션 · `Temporal` 제어 평면 · 채널 · 평가 · 온보딩 동기화\n\n<\!-- [왜] 장시간 다수 문서 연구 작업이 워커 재시작이나 승인 대기 중에도 유실되지 않고, 5개 채널로 실시간 스트리밍되며, 코드와 학습 문서가 항상 동기화되도록 제어 평면을 해부한다. -->\n<\!-- [동작] LangGraph 세그먼트 실행, Temporal 시그널 제어, Redis Streams 중계, Gemini 모델 계층화, 그리고 현재 동작 중인 온보딩 동기화 파이프라인을 정리한다. -->\n<\!-- [확인] scripts/build_site.py --check --strict --json, scripts/test_showcase_site.py, scripts/test_tech_stack_docs.py. -->\n<\!-- [한계] Temporal·LangGraph·Redis·5개 채널 실행 어댑터는 3~4단계에서 추가하며, 현재 동작 검증 대상은 온보딩·기술스택 동기화 엔진이다. -->\n\n> `Temporal`이 작업 수명 주기와 승인·취소를 소유하고, `LangGraph`가 체크포인트 기반 추론 세그먼트를 실행하며, `Redis Streams`가 5개 채널로 실시간 이벤트를 중계한다.\n\n## 1. 오케스트레이션과 내구성 제어 평면\n\n- **`Temporal` 워크플로우 (`RunControlPlanePort`)**: 작업 1건의 결정적 수명 주기, 장기 `Human-in-the-Loop (사람 개입 승인)` 대기, 실행 중 취소 시그널, 재시도 정책을 소유한다.\n- **`LangGraph` 액티비티 (`GraphOrchestratorPort`)**: 계층적 문서 탐색(목차·표 색인 -> 후보 표 조회 -> `numeric_facts` 조회 -> 샌드박스 계산 -> `ClaimVerificationPort` 검증 -> 보고서 합성)을 수행하고 노드마다 하트비트를 전송한다.\n- **실시간 중계 (`EventBusPort` · `Redis Streams`)**: 워커 프로세스가 발행한 진행 상태·토큰·승인 요청 이벤트를 `last_seen_event_id` 기반으로 `FastAPI` `Server-Sent Events (서버 전송 이벤트)`, `Typer` 명령줄 인터페이스, `Slack`·`Discord`·`Telegram` 어댑터에 무손실 전달한다.\n\n## 2. `LiteLLM` · `Gemini` 모델 계층화와 관측·평가\n\n- **Google AI Ultra 공식 크레딧 연동**: 월간 Google AI Studio / Google Cloud 프로모션 크레딧을 공식 인증 키에 연결해 `EXTRACTION_FAST`(경량 Flash) · `REASONING_HIGH`(상위 Pro) · `MULTIMODAL_VISION`(차트 한정) 3계층으로 호출하고, 반복 조회 문서 묶음에는 명시적 컨텍스트 캐싱을 적용한다.\n- **관측성 및 자동 평가**: `OpenTelemetry` + 자체 호스팅 `Langfuse` + `structlog`로 모든 모델·도구·계산·승인 단계를 단일 `run_id` 추적 트리로 묶고, `DeepEval` 골든 수치 비교 시나리오로 프롬프트·모델 변경 회귀를 차단한다.\n\n## 3. 지금 당장 동작하는 코드 ↔ 온보딩 동기화 장치\n\n`basisbook`는 첫 코드 작성 시점부터 실제 코드와 학습·온보딩 웹 페이지의 드리프트를 막는 3중 동기화 장치를 갖춘다.\n\n1. **소스 헤더 게이트**: [`.githooks/pre-commit`](../../.githooks/pre-commit)와 [`.source-header.json`](../../.source-header.json)이 모든 파일의 YAML 헤더와 `[왜] [동작] [확인] [한계]` 4절을 강제한다.\n2. **기술 스택 단일 정본**: [`catalog.json`](../tech-stack/catalog.json)을 [`generate_tech_stack_docs.py`](../../scripts/generate_tech_stack_docs.py)가 검증·렌더링해 [`pyproject.toml`](../../pyproject.toml)의 실제 의존성과 1:1 대조한다.\n3. **정적 온보딩 웹 동기화·보안 감사**: [`site_data.py`](../../scripts/site_data.py)와 [`build_site.py`](../../scripts/build_site.py)가 실저장소 파일 수·포트·기술스택·해부 장에서 `docs/data.json`과 `docs/data.js`를 파생하고, 엄격 `Content-Security-Policy`·위험 JavaScript/CSS/SVG 싱크·로컬 홈 경로 비유출·상대 링크 실존·정적 HTML 폴백 일치를 `--check --strict --json`으로 검증한다.\n\n- **이전 장**: [02. 문서 파싱 · 불변 저장 · 수치 원장 · 격리 샌드박스](02_ingestion_ledger_and_sandbox.md) · **처음으로**: [00. 전체 파일 의존성 역추적 해부도](00_full_dependency_blueprint.md)",
      "mermaid_svg_paths": []
    },
    {
      "id": "04_local_sqlite_web_and_api_hardening",
      "order": 4,
      "part": "runtime-ops",
      "part_label": "2단계 · 로컬 SQLite/API · 적대적 반증 · 복원 자가 점검",
      "title": "04. 로컬 SQLite 3 영속 저장 · 5대 역할 웹 워크스페이스 · API 방어선 해부",
      "summary": "이전 장: 03. 오케스트레이션 · 제어 평면 · 채널 · 동기화 · 다음 장: 05. 적대적 파괴 반증 실험 20선",
      "headings": [
        "1. 로컬 SQLite 3 영속 저장소와 무파괴 v1 -> v2 마이그레이션",
        "2. FastAPI 55경로 입구 방어선과 OpenAPI 3.1 계약",
        "3. 제로-인라인 5대 역할 웹 워크스페이스와 Headless Chrome E2E"
      ],
      "path": "docs/anatomy/04_local_sqlite_web_and_api_hardening.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/anatomy/04_local_sqlite_web_and_api_hardening.md",
      "markdown": "# 04. 로컬 `SQLite 3` 영속 저장 · 5대 역할 웹 워크스페이스 · API 방어선 해부\n\n<\!-- [왜] 순수 도메인 코어 바깥의 실제 실행 셸(로컬 SQLite 3 저장소, FastAPI 55경로 서버, 5개 역할 분리 웹 워크스페이스, CLI)이 어떻게 무결성과 보안을 유지하며 연결되는지 코드 단위로 해부한다. -->\n<\!-- [동작] SQLite 영속성·동적 기준 팩 주입·FastAPI 5단계 미들웨어·제로-인라인 DOM 렌더링·OpenAPI 3.1 계약 호환성 구조를 실제 소스 파일 링크와 함께 추적한다. -->\n<\!-- [확인] scripts/build_site.py --check --strict --json, make test-integration-api, make test-e2e-browser. -->\n<\!-- [한계] 다중 서버 분산 PostgreSQL 어댑터는 Tier 1 전환 시 StoragePort 구현체로 추가하며 본 장은 현행 로컬 SQLite 3 + FastAPI 셸을 다룬다. -->\n\n> 이전 장: [03. 오케스트레이션 · 제어 평면 · 채널 · 동기화](03_orchestration_temporal_channels_and_eval.md) · 다음 장: [05. 적대적 파괴 반증 실험 20선](05_adversarial_falsification_experiments.md)\n\n## 1. 로컬 `SQLite 3` 영속 저장소와 무파괴 `v1 -> v2` 마이그레이션\n\n- 핵심 파일: [`sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py) · [`registry.py`](../../src/basisbook/ref_packs/registry.py) · [`cli.py`](../../src/basisbook/cli.py) · [`test_local_sqlite_storage.py`](../../tests/unit/test_local_sqlite_storage.py)\n- `LocalSqliteDatabase`는 `~/.local/share/basisbook/basisbook.db` (`0700`/`0600`)에 `WAL` + `synchronous=FULL` + `busy_timeout=5000`으로 연결하고, `schema_migrations`로 구버전 `v1` DB를 무손실 `v2`(`scenario_name`, `tags_json`, `input_payload_json`)로 자동 확장한다.\n- `SqliteAuditHashLedger`는 모든 계산 산출물의 비식별 해시를 이전 체인 해시와 연쇄해 기록하며, `restore_from_backup()`은 복원 전에 임시 연결에서 `PRAGMA integrity_check`와 `verify_chain()`을 통과하지 못한 백업을 즉시 거부한다.\n- 2027 기준 팩은 `reference_packs` 테이블에 저장되어 [`engine.py`](../../src/basisbook/domain/hotel_operations/engine.py), [`payroll.py`](../../src/basisbook/domain/labor_hr_kr/payroll.py), [`ordinance_and_audit.py`](../../src/basisbook/domain/remodeling_permit/ordinance_and_audit.py)에 런타임 주입된다.\n\n## 2. FastAPI 55경로 입구 방어선과 OpenAPI 3.1 계약\n\n- 핵심 파일: [`app.py`](../../src/basisbook/api/app.py) · [`schemas.py`](../../src/basisbook/api/schemas.py) · [`security.py`](../../src/basisbook/api/security.py) · [`basisbook-v1.openapi.json`](../../contracts/openapi/basisbook-v1.openapi.json)\n- 요청은 `413(2 MiB)` -> `429(BoundedTokenBucketLimiter 10,000 IP LRU)` -> `401(선택 Bearer)` -> `428(X-Basisbook-Notice-Ack 사전 고지)` -> `422(PDF·개인정보·고영향 AI 비반사 차단)` 5단계 필터를 통과한다.\n- 모든 스키마 변경은 [`update_openapi_contract.py`](../../scripts/update_openapi_contract.py)와 [`check_openapi_compat.py`](../../scripts/check_openapi_compat.py)로 10대 공변/반공변 파괴 변경을 CI에서 자동 차단한다.\n\n## 3. 제로-인라인 5대 역할 웹 워크스페이스와 Headless Chrome E2E\n\n- 핵심 파일: [`hub.html`](../../src/basisbook/web/hub.html) · [`shop.html`](../../src/basisbook/web/shop.html) · [`ops.html`](../../src/basisbook/web/ops.html) · [`partner.html`](../../src/basisbook/web/partner.html) · [`audit.html`](../../src/basisbook/web/audit.html) · [`workspace.js`](../../src/basisbook/web/workspace.js) · [`styles.css`](../../src/basisbook/web/styles.css)\n- 모든 워크스페이스는 `Content-Security-Policy: script-src 'self'` 아래 순수 `document.createElement` + `textContent`만 사용하며, 한글 시나리오명은 RFC-9110 헤더 안전성을 위해 `encodeURIComponent` / `urllib.parse.unquote`로 왕복 인코딩한다.\n- [`test_workspaces_browser_e2e.py`](../../tests/e2e/test_workspaces_browser_e2e.py)가 실제 Headless Chrome(CDP)으로 5개 화면 전체에서 JS 콘솔 오류 `0건`, HTTP `>= 400` `0건`, 시나리오 A/B 비교 렌더링을 검증하고, [`check_web_bundle_budget.py`](../../scripts/check_web_bundle_budget.py)가 gzip 예산과 외부 CDN 차단을 강제한다.",
      "mermaid_svg_paths": []
    },
    {
      "id": "05_adversarial_falsification_experiments",
      "order": 5,
      "part": "runtime-ops",
      "part_label": "2단계 · 로컬 SQLite/API · 적대적 반증 · 복원 자가 점검",
      "title": "05. 적대적 파괴 반증 실험 20선 (비정상 경로 · 법규 · 영속성 · 계약 · 공급망)",
      "summary": "이전 장: 04. 로컬 SQLite 3 · 5대 워크스페이스 · API 방어선 · 다음 장: 06. 코드베이스 완전 역추적 복원 자가 점검 24문항",
      "headings": [
        "1. 순수 도메인 · 입력 경계 · 법규 면책 파괴 실험 (1 ~ 8번)",
        "2. SQLite 영속성 · API 과부하 · 웹 보안 · 계약 · 공급망 파괴 실험 (9 ~ 20번)"
      ],
      "path": "docs/anatomy/05_adversarial_falsification_experiments.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/anatomy/05_adversarial_falsification_experiments.md",
      "markdown": "# 05. 적대적 파괴 반증 실험 20선 (비정상 경로 · 법규 · 영속성 · 계약 · 공급망)\n\n<\!-- [왜] 정상 경로(Happy Path) 통과만으로는 비허용 입력, 환각 수치, 법규 우회, SQLite 변조, 계약 파괴, 비용 누수를 막을 수 없으므로 20종 적대적 파괴 시나리오를 실제 방어 코드·테스트와 1:1로 연결해 반증 학습한다. -->\n<\!-- [동작] 도메인·법규·영속성/API·웹/계약/인프라 4개 영역 20개 파괴 시나리오의 공격 입력, 방어 코드 경로, 영구 봉쇄 테스트를 표로 제공한다. -->\n<\!-- [확인] scripts/build_site.py --check --strict --json (모든 상대 링크 실존 검증) 및 make verify-gates-and-tests. -->\n<\!-- [한계] 실제 파괴 주입 시 작업 트리를 변경한 경우에는 반증 확인 직후 반드시 git checkout으로 원복한다. -->\n\n> 이전 장: [04. 로컬 SQLite 3 · 5대 워크스페이스 · API 방어선](04_local_sqlite_web_and_api_hardening.md) · 다음 장: [06. 코드베이스 완전 역추적 복원 자가 점검 24문항](06_full_codebase_reconstruction_guide.md)\n\n## 1. 순수 도메인 · 입력 경계 · 법규 면책 파괴 실험 (1 ~ 8번)\n\n| 번호 | 파괴 · 우회 시나리오 | 방어 위치 | 영구 회귀 테스트 |\n| :---: | :--- | :--- | :--- |\n| **1** | `src/basisbook/domain/*`에 외부 패키지(`fastapi`, `requests`) 임포트 삽입 | [`models.py`](../../src/basisbook/domain/models.py) | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |\n| **2** | `KRW`와 `USD` 또는 연간과 분기 수치를 환율 근거 없이 직접 비교 시도 | [`comparison_policy.py`](../../src/basisbook/domain/policies/comparison_policy.py) | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |\n| **3** | 보고서 초안에 원장·계산 기록과 1자리 어긋난 환각 수치 삽입 | [`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py) | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |\n| **4** | `PDF` 매직 바이트(`%PDF-1.7`) 또는 `.xml`/`.html` 파일 업로드 시도 | [`input_format_policy.py`](../../src/basisbook/domain/policies/input_format_policy.py) | [`test_input_format_and_parsers.py`](../../tests/unit/test_input_format_and_parsers.py) |\n| **5** | 주민등록번호·계좌번호·고영향 AI(개인 대출·채용 판정) 문구 주입 | [`guard.py`](../../src/basisbook/domain/compliance/guard.py) | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |\n| **6** | 반려동물 동물용 의약품·웰니스 질병 치료·비전통주 온라인 배송 판매 시도 | [`engine.py`](../../src/basisbook/domain/commerce/engine.py) | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| **7** | 증빙 없는 `P0` 요청 강등 우회 또는 배낭 최적화 국소해 오류 | [`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| **8** | 최저임금 미만 시급 입력, 야간 50% 가산 누락, 레지오넬라 60℃ 미달 무시 | [`engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |\n\n## 2. SQLite 영속성 · API 과부하 · 웹 보안 · 계약 · 공급망 파괴 실험 (9 ~ 20번)\n\n| 번호 | 파괴 · 우회 시나리오 | 방어 위치 | 영구 회귀 테스트 |\n| :---: | :--- | :--- | :--- |\n| **9** | 구버전 `v1` SQLite DB 업그레이드 시 기존 계산 이력 유실 여부 | [`sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py) | [`test_local_sqlite_storage.py`](../../tests/unit/test_local_sqlite_storage.py) |\n| **10** | `audit_hash_entries` 1행 변조된 SQLite 백업으로 `db restore` 시도 | [`sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py) | [`test_local_sqlite_storage.py`](../../tests/unit/test_local_sqlite_storage.py) |\n| **11** | `X-Basisbook-Notice-Ack` 사전 고지 헤더 누락 상태로 계산 API 호출 (`HTTP 428`) | [`app.py`](../../src/basisbook/api/app.py) | [`test_api_http_integration.py`](../../tests/integration/test_api_http_integration.py) |\n| **12** | 한글 시나리오명(`\"B안 증액\"`)을 원시 UTF-8 HTTP 헤더로 전송 시 Latin-1 깨짐 | [`app.py`](../../src/basisbook/api/app.py) · [`workspace.js`](../../src/basisbook/web/workspace.js) | [`test_api_http_integration.py`](../../tests/integration/test_api_http_integration.py) · [`test_workspaces_browser_e2e.py`](../../tests/e2e/test_workspaces_browser_e2e.py) |\n| **13** | 10,000개 초과 IP 폭주(메모리 DoS) 및 버스트 초과 요청 (`HTTP 429`) | [`security.py`](../../src/basisbook/api/security.py) | [`test_api_security.py`](../../tests/unit/test_api_security.py) |\n| **14** | 정적 온보딩 웹(`docs/app.js`)에 `innerHTML`·외부 CDN·`/Users/` 홈 경로 유입 | [`site_data.py`](../../scripts/site_data.py) · [`check_web_bundle_budget.py`](../../scripts/check_web_bundle_budget.py) | [`test_showcase_site.py`](../../scripts/test_showcase_site.py) · [`test_web_bundle_budget.py`](../../scripts/test_web_bundle_budget.py) |\n| **15** | OpenAPI 3.1 계약에 필수 요청 필드 추가 또는 응답 필드 삭제 | [`check_openapi_compat.py`](../../scripts/check_openapi_compat.py) | [`test_openapi_contracts.py`](../../scripts/test_openapi_contracts.py) |\n| **16** | 코드 로직 1줄 변경 후 `catalog.json` / `code-sync.lock.json` 미갱신 | [`sync_use_cases.py`](../../scripts/sync_use_cases.py) | [`test_sync_use_cases.py`](../../scripts/test_sync_use_cases.py) |\n| **17** | `pyproject.toml`에 신규 패키지 추가 후 `docs/tech-stack/catalog.json` 누락 | [`generate_tech_stack_docs.py`](../../scripts/generate_tech_stack_docs.py) | [`test_tech_stack_docs.py`](../../scripts/test_tech_stack_docs.py) |\n| **18** | 무단 외부 HTML 스크래핑(`--docs`) 또는 저작권 4등급 미분류 스냅샷 커밋 | [`sync_references.py`](../../references/sync_references.py) | [`test_sync_references.py`](../../references/test_sync_references.py) |\n| **19** | Terraform `min_instance_count=1`·VPC Connector·보호 자원 삭제 플랜 유입 | [`check_cost_guardrails.py`](../../infra/terraform/check_cost_guardrails.py) · [`check_terraform_plan_safety.py`](../../scripts/check_terraform_plan_safety.py) | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) |\n| **20** | 루트 MIT `LICENSE` 1바이트 변조 또는 LaunchAgent `0.0.0.0` 외부 노출 | [`check_license_policy.py`](../../scripts/check_license_policy.py) · [`manage_local_launchagent.py`](../../scripts/manage_local_launchagent.py) | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) · [`test_manage_local_launchagent.py`](../../scripts/test_manage_local_launchagent.py) |",
      "mermaid_svg_paths": []
    },
    {
      "id": "06_full_codebase_reconstruction_guide",
      "order": 6,
      "part": "runtime-ops",
      "part_label": "2단계 · 로컬 SQLite/API · 적대적 반증 · 복원 자가 점검",
      "title": "06. 코드베이스 완전 역추적 복원 가이드 (자가 점검 24문항)",
      "summary": "이전 장: 05. 적대적 파괴 반증 실험 20선 · 전체 해부도: 00. 전체 파일 의존성 역추적 해부도",
      "headings": [
        "1. 순수 도메인 코어 · 7종 입력 · 법규 면책 (Q01 ~ Q08)",
        "2. 로컬 SQLite 3 · FastAPI 보안 · 5대 워크스페이스 (Q09 ~ Q16)",
        "3. 정형명세 · 계약 · IaC · Code-as-SSOT 자동화 (Q17 ~ Q24)"
      ],
      "path": "docs/anatomy/06_full_codebase_reconstruction_guide.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/anatomy/06_full_codebase_reconstruction_guide.md",
      "markdown": "# 06. 코드베이스 완전 역추적 복원 가이드 (자가 점검 24문항)\n\n<\!-- [왜] 해부 01~05장을 읽고 난 뒤 실제로 핵심 설계 원리와 실패 모드를 자신의 언어로 설명하고 백지에서 재구현할 수 있는지 계층별 24문항으로 자가 점검한다. -->\n<\!-- [동작] 순수 도메인·법규(Q1~Q8), SQLite·FastAPI·웹 UI(Q9~Q16), 정형명세·계약·IaC·SSOT 자동화(Q17~Q24) 3개 영역 24문항과 근거 파일 링크를 제공한다. -->\n<\!-- [확인] scripts/build_site.py --check --strict --json (모든 상대 링크 실존 검증) 및 ~/githubs/bin/source-header lint --strict .. -->\n<\!-- [한계] 모범 답안을 암기용으로 나열하지 않고 각 문항이 가리키는 정본 코드·명세를 직접 열어 검증하도록 유도한다. -->\n\n> 이전 장: [05. 적대적 파괴 반증 실험 20선](05_adversarial_falsification_experiments.md) · 전체 해부도: [00. 전체 파일 의존성 역추적 해부도](00_full_dependency_blueprint.md)\n\n## 1. 순수 도메인 코어 · 7종 입력 · 법규 면책 (`Q01 ~ Q08`)\n\n1. **`Q01`**: `src/basisbook/domain/*`가 왜 외부 패키지와 형제 도메인 교차 임포트를 금지하며, 이를 어떤 AST 테스트가 강제하는가? ([`test_domain_policies.py`](../../tests/unit/test_domain_policies.py))\n2. **`Q02`**: `PDF`·바이너리·`XML`·`HTML`을 입구에서 차단하고 7종 형식만 허용하는 이유와 각 형식의 `SourceLocation` 좌표 구조는 무엇인가? ([`input_format_policy.py`](../../src/basisbook/domain/policies/input_format_policy.py), [`deterministic_parsers.py`](../../src/basisbook/domain/ingestion/deterministic_parsers.py))\n3. **`Q03`**: `comparison_policy.py`가 스케일 차이(백만원 대 조원)는 허용하면서 통화·기간·회계기준 불일치는 차단하는 판정 원리는 무엇인가? ([`comparison_policy.py`](../../src/basisbook/domain/policies/comparison_policy.py))\n4. **`Q04`**: `claim_verification_policy.py`가 대규모 언어 모델의 환각 수치를 0건으로 막기 위해 원장·계산 기록을 대조하는 절차는 무엇인가? ([`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py))\n5. **`Q05`**: 15개 국가 전문자격사 면책(`ComplianceGuardedArtifact`)과 개인정보·고영향 AI HTTP `422` 비반사 차단이 왜 모든 계산 API에 필수인가? ([`guard.py`](../../src/basisbook/domain/compliance/guard.py))\n6. **`Q06`**: 커머스 10군(`CM-01~10`)과 연계 장소 8군(`VN-01~08`) × 4속성 조합에서 `K-IFRS 1115` 본인(총액) vs 대리인(순액) 매출 인식과 우천 대체 차단 규칙은 어떻게 동작하는가? ([`engine.py`](../../src/basisbook/domain/commerce/engine.py))\n7. **`Q07`**: 증빙 없는 `P0` 요청이 왜 자동 강등되며, 다중 선택 배낭 최적화(`MCKP DP`)의 정확성은 어떻게 검증하는가? ([`optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py))\n8. **`Q08`**: `USALI 12판` 호텔 월간 운영 가견적과 동적 SQLite 기준 팩(`payroll_rate_overrides`, `custom_ordinance_packs`) 주입 구조는 어떻게 결합되는가? ([`engine.py`](../../src/basisbook/domain/hotel_operations/engine.py), [`ordinance_and_audit.py`](../../src/basisbook/domain/remodeling_permit/ordinance_and_audit.py))\n\n## 2. 로컬 `SQLite 3` · FastAPI 보안 · 5대 워크스페이스 (`Q09 ~ Q16`)\n\n9. **`Q09`**: 로컬 `SQLite 3`가 `WAL` + `synchronous=FULL` + `0700/0600` 권한을 쓰는 이유와 `v1 -> v2` 무파괴 마이그레이션 절차는 무엇인가? ([`sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py))\n10. **`Q10`**: `restore_from_backup()`이 백업 파일을 실제 DB 경로로 덮어쓰기 전에 수행하는 2단계 Fail-Closed 검증은 무엇인가? ([`sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py))\n11. **`Q11`**: FastAPI 입구 5단계 미들웨어(`413 -> 429 -> 401 -> 428 -> 422`)의 실행 순서와 `BoundedTokenBucketLimiter`의 `10,000 IP` LRU 상한이 막는 공격은 무엇인가? ([`app.py`](../../src/basisbook/api/app.py), [`security.py`](../../src/basisbook/api/security.py))\n12. **`Q12`**: 한글 시나리오명을 `X-Basisbook-Scenario-Name` 헤더로 전송할 때 브라우저 `fetch`와 Starlette에서 깨지지 않게 처리하는 인코딩 계약은 무엇인가? ([`workspace.js`](../../src/basisbook/web/workspace.js), [`app.py`](../../src/basisbook/api/app.py))\n13. **`Q13`**: 5개 워크스페이스(`/hub`, `/shop`, `/ops`, `/partner`, `/audit`)가 `innerHTML`과 외부 CDN 없이도 동적 결과·내보내기·인쇄 레이아웃을 렌더링하는 원리는 무엇인가? ([`workspace.js`](../../src/basisbook/web/workspace.js), [`styles.css`](../../src/basisbook/web/styles.css))\n14. **`Q14`**: `tests/integration/test_api_http_integration.py`가 외부 `httpx` 없이 순수 ASGI 3.0 코루틴으로 48개 `/api/v1/*` 웹 연결 100%를 검증하는 방식은 무엇인가? ([`test_api_http_integration.py`](../../tests/integration/test_api_http_integration.py))\n15. **`Q15`**: `tests/e2e/test_workspaces_browser_e2e.py`가 외부 드라이버 없이 실제 Headless Chrome을 제어하고 `/favicon.ico` 404까지 잡아내는 원리는 무엇인가? ([`test_workspaces_browser_e2e.py`](../../tests/e2e/test_workspaces_browser_e2e.py))\n16. **`Q16`**: `manage_local_launchagent.py`가 비-루프백 호스트(`0.0.0.0`)와 특권 포트(`< 1024`)를 거부하는 이유는 무엇인가? ([`manage_local_launchagent.py`](../../scripts/manage_local_launchagent.py))\n\n## 3. 정형명세 · 계약 · IaC · Code-as-SSOT 자동화 (`Q17 ~ Q24`)\n\n17. **`Q17`**: `Alloy 6`, `TLA+ TLC`, `Z3 SMT` 3계층 정형명세가 각각 어떤 다른 결함 부류를 증명하는가? ([`verify_formal_specs.py`](../../scripts/verify_formal_specs.py), [`formal/README.md`](../../formal/README.md))\n18. **`Q18`**: `check_openapi_compat.py`에서 요청 스키마는 반공변(Contravariant), 응답 스키마는 공변(Covariant)으로 판정하는 이유는 무엇인가? ([`check_openapi_compat.py`](../../scripts/check_openapi_compat.py))\n19. **`Q19`**: `sync_use_cases.py`가 Python 3.9.6과 Python 3.14에서 동일한 정규화 소스 해시를 산출하고 주석 수정 시 거짓 경보 0건을 달성하는 원리는 무엇인가? ([`sync_use_cases.py`](../../scripts/sync_use_cases.py))\n20. **`Q20`**: `render_mermaid_diagrams.py`가 브라우저 `mermaid.js` 대신 정적 SVG를 사전 렌더링하고 `foreignObject`·`<script>`를 차단하는 보안 이유는 무엇인가? ([`render_mermaid_diagrams.py`](../../scripts/render_mermaid_diagrams.py))\n21. **`Q21`**: `check_cost_guardrails.py`와 `terraform_tag_rollback.py`가 클라우드 월 `$10` 상한과 보호 자원 삭제 방지를 오프라인에서 강제하는 원리는 무엇인가? ([`check_cost_guardrails.py`](../../infra/terraform/check_cost_guardrails.py), [`terraform_tag_rollback.py`](../../scripts/terraform_tag_rollback.py))\n22. **`Q22`**: `app-prod-*` 앱 태그와 `infra-prod-*` 인프라 태그를 분리하고 교차 오입력을 거부하는 이유는 무엇인가? ([`app_tag_rollback.py`](../../scripts/app_tag_rollback.py), [`DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md))\n23. **`Q23`**: `check_license_policy.py`가 루트 MIT `LICENSE` SHA-256과 `license-policy.json` 강한 카피레프트 차단을 동시에 검증하는 이유와 `NOTICE` 제4절의 외부 CI 도구 경계는 무엇인가? ([`check_license_policy.py`](../../scripts/check_license_policy.py))\n24. **`Q24`**: `docsync check --strict`, `build_site.py --check --strict`, `source-header lint --strict` 3중 문서-코드 무결성 게이트가 어떤 드리프트를 각각 차단하는가? ([`build_site.py`](../../scripts/build_site.py), [`site_data.py`](../../scripts/site_data.py))",
      "mermaid_svg_paths": []
    }
  ],
  "reference_pillars": [
    {
      "id": "business-actor-mermaid-diagrams",
      "badge": "비즈니스 액터 Mermaid (15대 액터 · 69건)",
      "title": "15대 비즈니스·커머스·감사·전문자격사 액터별 유즈케이스 Mermaid 다이어그램 (UC-01~69)",
      "summary": "구매·총지배인·F&B/OTA·컨시어지·사무/IT·노무·시설·건축/인허가·자금/보험·자산/세무/회계·보안/감사·15개 전문자격사·일반 소비자·MD·연계 장소 파트너 15대 액터의 69개 유즈케이스 총괄 1장 + 액터별 15장 정적 SVG 렌더링 정본.",
      "path": "docs/use-cases/01-actor-use-case-diagrams.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/use-cases/01-actor-use-case-diagrams.md",
      "markdown": "# `basisbook` 비즈니스 액터별 유즈케이스 다이어그램 (`A01` ~ `A12` · `UC-01` ~ `UC-69`)\n\n<\!-- [왜] 12대 비즈니스 액터(구매·총지배인·F&B/OTA·컨시어지·사무/IT·노무·시설·건축/인허가·자금/보험·자산/세무/회계·보안/감사·15개 전문자격사)가 사용하는 55개 유즈케이스를 한눈에 파악하고 코드와 동기화한다. -->\n<\!-- [동작] scripts/sync_use_cases.py가 docs/use-cases/catalog.json에서 총괄 Mermaid 1장과 액터별 상세 Mermaid 12장(총 13장)을 결정론적으로 자동 생성한다. -->\n<\!-- [확인] make check-use-cases-and-ast (catalog.json과 본 문서 간 불일치 0건 검증). -->\n<\!-- [한계] 내부 기준 데이터·플랫폼/SRE 운영 유즈케이스(A13~A14 · OPS-01~OPS-08)는 의도적으로 분리해 docs/runbooks/ops-actor-use-case-diagrams.md에서 별도 관리한다. -->\n\n> 비즈니스 정본: [`catalog.json`](catalog.json) · 요약 지도: [`README.md`](README.md) · 상세 명세서: [`00-complete-user-use-case-specification.md`](00-complete-user-use-case-specification.md) · 분리된 운영 다이어그램(`A13`~`A14`): [`ops-actor-use-case-diagrams.md`](../runbooks/ops-actor-use-case-diagrams.md)\n> 현황 요약: 비즈니스 액터 **`15`명** · 총 유즈케이스 **`69`건** (구현·검증 완료 `69`건 · 명세 확정 예정 `0`건) · 색상 범례: 초록(`구현 완료`) · 빨강(`P0 최우선 예정`) · 노랑(`2차/3차 예정`)\n\n---\n\n## 1. 비즈니스 전체 액터 총괄 지도 (`4개 집단 · 12대 액터 · 55개 유즈케이스`)\n\n```mermaid\nflowchart LR\n    ROOT[\"basisbook 비즈니스 영역 (15대 액터 · 69건)\"]\n    subgraph GRP_daily_operations[\"집단 1. 일상 운영 · 조달 · 매출\"]\n        ACT_A01[\"A01 호텔 구매 · 객실 · 자재 담당자<br/>총 9건\"]\n        SUM_A01[\"UC-01 ~ UC-31 (9건)<br/>구현 9 · 예정 0\"]\n        ACT_A01 --> SUM_A01\n        ACT_A02[\"A02 총지배인 · 전사 예산 결재자<br/>총 9건\"]\n        SUM_A02[\"UC-05 ~ UC-34 (9건)<br/>구현 9 · 예정 0\"]\n        ACT_A02 --> SUM_A02\n        ACT_A03[\"A03 식음료(F&B) · 연회 · 세일즈(OTA) 담당자<br/>총 2건\"]\n        SUM_A03[\"UC-35, UC-36<br/>구현 2 · 예정 0\"]\n        ACT_A03 --> SUM_A03\n        ACT_A04[\"A04 컨시어지 · 제휴 상품 기획자<br/>총 3건\"]\n        SUM_A04[\"UC-12, UC-17, UC-37<br/>구현 3 · 예정 0\"]\n        ACT_A04 --> SUM_A04\n        ACT_A05[\"A05 사무 · 경영지원 · IT · FinOps 담당자<br/>총 3건\"]\n        SUM_A05[\"UC-38, UC-39, UC-40<br/>구현 3 · 예정 0\"]\n        ACT_A05 --> SUM_A05\n    end\n    ROOT --> GRP_daily_operations\n    subgraph GRP_field_labor_facility_construction[\"집단 2. 현장 인력 · 시설 · 건축/인허가\"]\n        ACT_A06[\"A06 인사 · 노무 · 현장 인력 관리자<br/>총 4건\"]\n        SUM_A06[\"UC-23, UC-24, UC-41, UC-42<br/>구현 4 · 예정 0\"]\n        ACT_A06 --> SUM_A06\n        ACT_A07[\"A07 시설관리(FM) · 안전 · 에너지 관리자<br/>총 4건\"]\n        SUM_A07[\"UC-18, UC-19, UC-43, UC-44<br/>구현 4 · 예정 0\"]\n        ACT_A07 --> SUM_A07\n        ACT_A08[\"A08 신축 · 리모델링 · 실내건축 담당자<br/>총 6건\"]\n        SUM_A08[\"UC-09 ~ UC-46 (6건)<br/>구현 6 · 예정 0\"]\n        ACT_A08 --> SUM_A08\n    end\n    ROOT --> GRP_field_labor_facility_construction\n    subgraph GRP_treasury_valuation_tax_accounting[\"집단 3. 자금 · 투자 · 세무 · 회계\"]\n        ACT_A09[\"A09 자금 · 보험 · 리스 · 결제(Treasury) 담당자<br/>총 3건\"]\n        SUM_A09[\"UC-47, UC-48, UC-49<br/>구현 3 · 예정 0\"]\n        ACT_A09 --> SUM_A09\n        ACT_A10[\"A10 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자<br/>총 6건\"]\n        SUM_A10[\"UC-22 ~ UC-52 (6건)<br/>구현 6 · 예정 0\"]\n        ACT_A10 --> SUM_A10\n    end\n    ROOT --> GRP_treasury_valuation_tax_accounting\n    subgraph GRP_governance_privacy_professionals[\"집단 4. 보안 · 감사 · 외부 전문자격사\"]\n        ACT_A11[\"A11 보안 · 개인정보 보호 책임자 · 내부 감사자<br/>총 4건\"]\n        SUM_A11[\"UC-11, UC-27, UC-53, UC-54<br/>구현 4 · 예정 0\"]\n        ACT_A11 --> SUM_A11\n        ACT_A12[\"A12 외부 협업 15개 국가 전문자격사<br/>총 3건\"]\n        SUM_A12[\"UC-28, UC-55, UC-69<br/>구현 3 · 예정 0\"]\n        ACT_A12 --> SUM_A12\n    end\n    ROOT --> GRP_governance_privacy_professionals\n    subgraph GRP_commerce_and_linked_venues[\"집단 5. 전 품목 커머스 · 반려동물 · 웰니스 · 연계 장소 · 일반 소비자\"]\n        ACT_A15[\"A15 일반 소비자 · 워크인·온라인 구매 고객<br/>총 5건\"]\n        SUM_A15[\"UC-56 ~ UC-66 (5건)<br/>구현 5 · 예정 0\"]\n        ACT_A15 --> SUM_A15\n        ACT_A16[\"A16 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자<br/>총 5건\"]\n        SUM_A16[\"UC-58 ~ UC-67 (5건)<br/>구현 5 · 예정 0\"]\n        ACT_A16 --> SUM_A16\n        ACT_A17[\"A17 연계 장소(VN-01~08) 파트너 · 입점 운영자<br/>총 3건\"]\n        SUM_A17[\"UC-60, UC-61, UC-68<br/>구현 3 · 예정 0\"]\n        ACT_A17 --> SUM_A17\n    end\n    ROOT --> GRP_commerce_and_linked_venues\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ROOT moduleNode;\n    class ACT_A01,ACT_A02,ACT_A03,ACT_A04,ACT_A05,ACT_A06,ACT_A07,ACT_A08,ACT_A09,ACT_A10,ACT_A11,ACT_A12,ACT_A15,ACT_A16,ACT_A17 actorNode;\n    class SUM_A01,SUM_A02,SUM_A03,SUM_A04,SUM_A05,SUM_A06,SUM_A07,SUM_A08,SUM_A09,SUM_A10,SUM_A11,SUM_A12,SUM_A15,SUM_A16,SUM_A17 implemented;\n```\n\n---\n\n## 2. 액터별 상세 유즈케이스 다이어그램 (`A01` ~ `A12`)\n\n### A01. 호텔 구매 · 객실 · 자재 담당자 (`9`건 · 구현 `9` / 예정 `0`)\n\n- **소속 집단**: 집단 1. 일상 운영 · 조달 · 매출\n- **역할 요약**: 거래처 견적 정규화, 4종 단가 비교, 손실률·MOQ 가견적, 7종 파일 파싱, 실적 차이 분석\n\n```mermaid\nflowchart LR\n    ACT_A01[\"A01: 호텔 구매 · 객실 · 자재 담당자\"]\n    ITEM_UC_01[\"UC-01: 서로 다른 조건의 거래처 견적서(박스 · 부가세 포함 · 외화)를 한 기준으로 통일하기<br/>[구현 완료]\"]\n    MOD_A01_1[\"모듈<br/>domain/estimation\"]\n    EP_A01_1[\"POST /api/v1/estimates/from-file\"]\n    EP_A01_2[\"POST /api/v1/facts/compare\"]\n    ITEM_UC_02[\"UC-02: 4가지 가격 결정 기준(최저가 · 절사평균 · 최근 실거래가 · 표준단가표)으로 가견…<br/>[구현 완료]\"]\n    EP_A01_3[\"POST /api/v1/estimates/compare-files\"]\n    ITEM_UC_03[\"UC-03: 자재 손실률과 최소 발주 수량(MOQ)을 반영해 3구간(하한·기준·상한) 가견적 뽑기<br/>[구현 완료]\"]\n    ITEM_UC_04[\"UC-04: 성수기 객실 점유율에 맞춘 하우스키핑 외주 인력과 운영 경비 산출하기<br/>[구현 완료]\"]\n    ITEM_UC_06[\"UC-06: 타월 500장 요청을 '최소 필수 200장(P0)'과 '여유분 300장(P1)'으로…<br/>[구현 완료]\"]\n    MOD_A01_2[\"모듈<br/>domain/budget_optimizer\"]\n    EP_A01_4[\"POST /api/v1/budget/optimize\"]\n    ITEM_UC_15[\"UC-15: 변환 오차가 나는 PDF·XML·HTML을 차단하고 정형(CSV/TSV)·반정형 3종…<br/>[구현 완료]\"]\n    MOD_A01_3[\"모듈<br/>domain/ingestion\"]\n    EP_A01_5[\"POST /api/v1/formats/validate\"]\n    ITEM_UC_29[\"UC-29: 가견적서 다중 포맷(Markdown · JSON) 내보내기 및 10회 결정론 해시 재…<br/>[구현 완료]\"]\n    ITEM_UC_30[\"UC-30: 거래처 단가 유효기간 만료 임박·경과 추적 및 재견적 경보<br/>[구현 완료]\"]\n    EP_A01_6[\"POST /api/v1/estimates/expiry-audit\"]\n    EP_A01_7[\"GET /api/v1/ref-packs\"]\n    EP_A01_8[\"POST /api/v1/ref-packs\"]\n    ITEM_UC_31[\"UC-31: 가견적 대 실제 발주·집행 실적 차이 분석 (Budget-vs-Actual Varia…<br/>[구현 완료]\"]\n    MOD_A01_4[\"모듈<br/>domain/variance_analytics\"]\n    EP_A01_9[\"POST /api/v1/estimates/variance\"]\n    ACT_A01 --> ITEM_UC_01\n    ITEM_UC_01 --> MOD_A01_1\n    MOD_A01_1 --> EP_A01_1\n    MOD_A01_1 --> EP_A01_2\n    ACT_A01 --> ITEM_UC_02\n    ITEM_UC_02 --> MOD_A01_1\n    MOD_A01_1 --> EP_A01_3\n    ACT_A01 --> ITEM_UC_03\n    ITEM_UC_03 --> MOD_A01_1\n    ACT_A01 --> ITEM_UC_04\n    ITEM_UC_04 --> MOD_A01_1\n    ACT_A01 --> ITEM_UC_06\n    ITEM_UC_06 --> MOD_A01_2\n    MOD_A01_2 --> EP_A01_4\n    ACT_A01 --> ITEM_UC_15\n    ITEM_UC_15 --> MOD_A01_3\n    MOD_A01_3 --> EP_A01_5\n    MOD_A01_3 --> EP_A01_1\n    ACT_A01 --> ITEM_UC_29\n    ITEM_UC_29 --> MOD_A01_1\n    ACT_A01 --> ITEM_UC_30\n    ITEM_UC_30 --> MOD_A01_1\n    MOD_A01_1 --> EP_A01_6\n    MOD_A01_1 --> EP_A01_7\n    MOD_A01_1 --> EP_A01_8\n    ACT_A01 --> ITEM_UC_31\n    ITEM_UC_31 --> MOD_A01_4\n    MOD_A01_4 --> EP_A01_9\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A01 actorNode;\n    class ITEM_UC_01,ITEM_UC_02,ITEM_UC_03,ITEM_UC_04,ITEM_UC_06,ITEM_UC_15,ITEM_UC_29,ITEM_UC_30,ITEM_UC_31 implemented;\n    class MOD_A01_1,MOD_A01_2,MOD_A01_3,MOD_A01_4 moduleNode;\n    class EP_A01_1,EP_A01_2,EP_A01_3,EP_A01_4,EP_A01_5,EP_A01_6,EP_A01_7,EP_A01_8,EP_A01_9 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-01` | 서로 다른 조건의 거래처 견적서(박스 · 부가세 포함 · 외화)를 한 기준으로 통일하기 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/facts/compare` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-02` | 4가지 가격 결정 기준(최저가 · 절사평균 · 최근 실거래가 · 표준단가표)으로 가견적 비교하기 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/estimates/compare-files` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-03` | 자재 손실률과 최소 발주 수량(MOQ)을 반영해 3구간(하한·기준·상한) 가견적 뽑기 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-04` | 성수기 객실 점유율에 맞춘 하우스키핑 외주 인력과 운영 경비 산출하기 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-06` | 타월 500장 요청을 '최소 필수 200장(P0)'과 '여유분 300장(P1)'으로 쪼개 배정하기 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-15` | 변환 오차가 나는 PDF·XML·HTML을 차단하고 정형(CSV/TSV)·반정형 3종(JSON/JSONL/YAML)·비정형 2종(MD/TXT)만 파싱하기 | 구현·검증 완료 | `src/basisbook/domain/ingestion` | `POST /api/v1/formats/validate`<br>`POST /api/v1/estimates/from-file` | [`test_input_format_and_parsers.py`](../../tests/unit/test_input_format_and_parsers.py) |\n| `UC-29` | 가견적서 다중 포맷(Markdown · JSON) 내보내기 및 10회 결정론 해시 재현 검증 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-30` | 거래처 단가 유효기간 만료 임박·경과 추적 및 재견적 경보 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/expiry-audit`<br>`GET /api/v1/ref-packs`<br>`POST /api/v1/ref-packs` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-31` | 가견적 대 실제 발주·집행 실적 차이 분석 (Budget-vs-Actual Variance) | 구현·검증 완료 | `src/basisbook/domain/variance_analytics` | `POST /api/v1/estimates/variance` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n\n### A02. 총지배인 · 전사 예산 결재자 (`9`건 · 구현 `9` / 예정 `0`)\n\n- **소속 집단**: 집단 1. 일상 운영 · 조달 · 매출\n- **역할 요약**: 무증빙 P0 차단, P0 적자 비상 통제, 다중 선택 배낭 최적화, USALI 12판 월간 운영·3트랙 자본화\n\n```mermaid\nflowchart LR\n    ACT_A02[\"A02: 총지배인 · 전사 예산 결재자\"]\n    ITEM_UC_05[\"UC-05: 증빙 없이 P0(필수)로 올라온 구매 요청을 자동으로 P1로 강등해 남발 막기<br/>[구현 완료]\"]\n    MOD_A02_1[\"모듈<br/>domain/budget_optimizer\"]\n    EP_A02_1[\"POST /api/v1/budget/optimize\"]\n    ITEM_UC_07[\"UC-07: 긴급 보일러 수선 등 필수 P0 합계가 월 예산을 초과하는 적자 비상 상황 처리하기<br/>[구현 완료]\"]\n    ITEM_UC_08[\"UC-08: 남은 예산 안에서 대체 옵션(표준 대 프리미엄)을 조합해 총 가치가 최대인 구매안 찾기<br/>[구현 완료]\"]\n    ITEM_UC_13[\"UC-13: 성급(1~5성)·객실 수·점유율만 넣어 USALI 12판 월간 운영 가견적 뽑기 (2…<br/>[구현 완료]\"]\n    MOD_A02_2[\"모듈<br/>domain/hotel_operations\"]\n    EP_A02_2[\"POST /api/v1/hotel/operations/estimate\"]\n    ITEM_UC_14[\"UC-14: 2026 관광호텔업 등급보류 필수 항목·레지오넬라 수온·공정위 내용연수 자동 감사 및…<br/>[구현 완료]\"]\n    ITEM_UC_16[\"UC-16: 일상 운영(호텔·사무/IT·주변 액티비티·금융상품 OPEX)과 실내건축 10대 공종(…<br/>[구현 완료]\"]\n    MOD_A02_3[\"모듈<br/>domain/expenditure_taxonomy\"]\n    EP_A02_3[\"GET /api/v1/taxonomy/catalog\"]\n    EP_A02_4[\"POST /api/v1/procurement/classify\"]\n    ITEM_UC_32[\"UC-32: 근거 누락·유효기간 경과·임계 초과 가견적 사람 승인 대기 및 테넌트 제어<br/>[구현 완료]\"]\n    MOD_A02_4[\"모듈<br/>domain/estimation\"]\n    EP_A02_5[\"POST /api/v1/estimates/from-file\"]\n    ITEM_UC_33[\"UC-33: OPEX · FF&E Reserve · CAPEX 3트랙 자본화 분리 및 구조화 P0…<br/>[구현 완료]\"]\n    ITEM_UC_34[\"UC-34: USALI 12판 Schedule 10·11·1-1·15·16 완전 반영 및 안정화…<br/>[구현 완료]\"]\n    EP_A02_6[\"POST /api/v1/hotel/operations/stabilized-noi\"]\n    ACT_A02 --> ITEM_UC_05\n    ITEM_UC_05 --> MOD_A02_1\n    MOD_A02_1 --> EP_A02_1\n    ACT_A02 --> ITEM_UC_07\n    ITEM_UC_07 --> MOD_A02_1\n    ACT_A02 --> ITEM_UC_08\n    ITEM_UC_08 --> MOD_A02_1\n    ACT_A02 --> ITEM_UC_13\n    ITEM_UC_13 --> MOD_A02_2\n    MOD_A02_2 --> EP_A02_2\n    ACT_A02 --> ITEM_UC_14\n    ITEM_UC_14 --> MOD_A02_2\n    ACT_A02 --> ITEM_UC_16\n    ITEM_UC_16 --> MOD_A02_3\n    MOD_A02_3 --> EP_A02_3\n    MOD_A02_3 --> EP_A02_4\n    ACT_A02 --> ITEM_UC_32\n    ITEM_UC_32 --> MOD_A02_4\n    MOD_A02_4 --> EP_A02_5\n    MOD_A02_4 --> EP_A02_1\n    ACT_A02 --> ITEM_UC_33\n    ITEM_UC_33 --> MOD_A02_3\n    ACT_A02 --> ITEM_UC_34\n    ITEM_UC_34 --> MOD_A02_2\n    MOD_A02_2 --> EP_A02_6\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A02 actorNode;\n    class ITEM_UC_05,ITEM_UC_07,ITEM_UC_08,ITEM_UC_13,ITEM_UC_14,ITEM_UC_16,ITEM_UC_32,ITEM_UC_33,ITEM_UC_34 implemented;\n    class MOD_A02_1,MOD_A02_2,MOD_A02_3,MOD_A02_4 moduleNode;\n    class EP_A02_1,EP_A02_2,EP_A02_3,EP_A02_4,EP_A02_5,EP_A02_6 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-05` | 증빙 없이 P0(필수)로 올라온 구매 요청을 자동으로 P1로 강등해 남발 막기 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-07` | 긴급 보일러 수선 등 필수 P0 합계가 월 예산을 초과하는 적자 비상 상황 처리하기 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-08` | 남은 예산 안에서 대체 옵션(표준 대 프리미엄)을 조합해 총 가치가 최대인 구매안 찾기 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-13` | 성급(1~5성)·객실 수·점유율만 넣어 USALI 12판 월간 운영 가견적 뽑기 (2026 노무·4대보험·린넨 PAR) | 구현·검증 완료 | `src/basisbook/domain/hotel_operations` | `POST /api/v1/hotel/operations/estimate` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |\n| `UC-14` | 2026 관광호텔업 등급보류 필수 항목·레지오넬라 수온·공정위 내용연수 자동 감사 및 배낭 예산 연계 | 구현·검증 완료 | `src/basisbook/domain/hotel_operations` | `POST /api/v1/hotel/operations/estimate` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |\n| `UC-16` | 일상 운영(호텔·사무/IT·주변 액티비티·금융상품 OPEX)과 실내건축 10대 공종(CAPEX) 자동 분리 및 P0/P1 증빙 판정 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | `GET /api/v1/taxonomy/catalog`<br>`POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |\n| `UC-32` | 근거 누락·유효기간 경과·임계 초과 가견적 사람 승인 대기 및 테넌트 제어 | 구현·검증 완료 | `src/basisbook/domain/estimation` | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/budget/optimize` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-33` | OPEX · FF&E Reserve · CAPEX 3트랙 자본화 분리 및 구조화 P0 증빙 검증 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | `POST /api/v1/procurement/classify` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-34` | USALI 12판 Schedule 10·11·1-1·15·16 완전 반영 및 안정화 연간 NOI 변환 | 구현·검증 완료 | `src/basisbook/domain/hotel_operations` | `POST /api/v1/hotel/operations/stabilized-noi` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n\n### A03. 식음료(F&B) · 연회 · 세일즈(OTA) 담당자 (`2`건 · 구현 `2` / 예정 `0`)\n\n- **소속 집단**: 집단 1. 일상 운영 · 조달 · 매출\n- **역할 요약**: 식자재·음료 원가율·연회 가견적, OTA 수수료·채널별 순기여 객실수익(Net RevPAR) 비교\n\n```mermaid\nflowchart LR\n    ACT_A03[\"A03: 식음료(F&B) · 연회 · 세일즈(OTA) 담당자\"]\n    ITEM_UC_35[\"UC-35: 식자재·음료 원가율(F&B Cost %)·연회 행사 가견적 및 면세농산물 의제매입 연계<br/>[구현 완료]\"]\n    MOD_A03_1[\"모듈<br/>domain/fnb_banquet\"]\n    EP_A03_1[\"POST /api/v1/hotel/fnb/estimate\"]\n    ITEM_UC_36[\"UC-36: OTA 수수료·마케팅 채널 원가 및 순기여 객실수익(Net RevPAR) 비교<br/>[구현 완료]\"]\n    MOD_A03_2[\"모듈<br/>domain/channel_revenue\"]\n    EP_A03_2[\"POST /api/v1/hotel/channels/net-revpar\"]\n    ACT_A03 --> ITEM_UC_35\n    ITEM_UC_35 --> MOD_A03_1\n    MOD_A03_1 --> EP_A03_1\n    ACT_A03 --> ITEM_UC_36\n    ITEM_UC_36 --> MOD_A03_2\n    MOD_A03_2 --> EP_A03_2\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A03 actorNode;\n    class ITEM_UC_35,ITEM_UC_36 implemented;\n    class MOD_A03_1,MOD_A03_2 moduleNode;\n    class EP_A03_1,EP_A03_2 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-35` | 식자재·음료 원가율(F&B Cost %)·연회 행사 가견적 및 면세농산물 의제매입 연계 | 구현·검증 완료 | `src/basisbook/domain/fnb_banquet` | `POST /api/v1/hotel/fnb/estimate` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-36` | OTA 수수료·마케팅 채널 원가 및 순기여 객실수익(Net RevPAR) 비교 | 구현·검증 완료 | `src/basisbook/domain/channel_revenue` | `POST /api/v1/hotel/channels/net-revpar` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n\n### A04. 컨시어지 · 제휴 상품 기획자 (`3`건 · 구현 `3` / 예정 `0`)\n\n- **소속 집단**: 집단 1. 일상 운영 · 조달 · 매출\n- **역할 요약**: 주변 식당·액티비티 제휴 패키지 원가·마진, 대체 공급자 비교, 비정형 웹 수집 경계 라우팅\n\n```mermaid\nflowchart LR\n    ACT_A04[\"A04: 컨시어지 · 제휴 상품 기획자\"]\n    ITEM_UC_12[\"UC-12: 고객군별(일반 소비자·투숙·기업·특수) 상품·연계 장소 8대 기능군 번들 원가·마진·…<br/>[구현 완료]\"]\n    MOD_A04_1[\"모듈<br/>domain/commerce\"]\n    EP_A04_1[\"POST /api/v1/commerce/bundle/estimate\"]\n    ITEM_UC_17[\"UC-17: 비정형 웹 가격 출처(주변 상점·액티비티 URL)를 격리 크롤링 경계로 분리 라우팅하기<br/>[구현 완료]\"]\n    MOD_A04_2[\"모듈<br/>domain/expenditure_taxonomy\"]\n    EP_A04_2[\"POST /api/v1/procurement/classify\"]\n    ITEM_UC_37[\"UC-37: 주변 상점·액티비티 거리·시즌·날씨 조건별 대체 공급자 비교 및 수수료 정산<br/>[구현 완료]\"]\n    MOD_A04_3[\"모듈<br/>domain/partner_packages\"]\n    EP_A04_3[\"POST /api/v1/partners/supplier-compare\"]\n    ACT_A04 --> ITEM_UC_12\n    ITEM_UC_12 --> MOD_A04_1\n    MOD_A04_1 --> EP_A04_1\n    ACT_A04 --> ITEM_UC_17\n    ITEM_UC_17 --> MOD_A04_2\n    MOD_A04_2 --> EP_A04_2\n    ACT_A04 --> ITEM_UC_37\n    ITEM_UC_37 --> MOD_A04_3\n    MOD_A04_3 --> EP_A04_3\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A04 actorNode;\n    class ITEM_UC_12,ITEM_UC_17,ITEM_UC_37 implemented;\n    class MOD_A04_1,MOD_A04_2,MOD_A04_3 moduleNode;\n    class EP_A04_1,EP_A04_2,EP_A04_3 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-12` | 고객군별(일반 소비자·투숙·기업·특수) 상품·연계 장소 8대 기능군 번들 원가·마진·K-IFRS 1115 가견적 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-17` | 비정형 웹 가격 출처(주변 상점·액티비티 URL)를 격리 크롤링 경계로 분리 라우팅하기 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | `POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |\n| `UC-37` | 주변 상점·액티비티 거리·시즌·날씨 조건별 대체 공급자 비교 및 수수료 정산 | 구현·검증 완료 | `src/basisbook/domain/partner_packages` | `POST /api/v1/partners/supplier-compare` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n\n### A05. 사무 · 경영지원 · IT · FinOps 담당자 (`3`건 · 구현 `3` / 예정 `0`)\n\n- **소속 집단**: 집단 1. 일상 운영 · 조달 · 매출\n- **역할 요약**: 클라우드·AI 토큰·SaaS 구독 FinOps, 전산장비·사무용품 OPEX 분류, ISMS-P·도메인·SSL P0 관리\n\n```mermaid\nflowchart LR\n    ACT_A05[\"A05: 사무 · 경영지원 · IT · FinOps 담당자\"]\n    ITEM_UC_38[\"UC-38: 클라우드·AI API 토큰·SaaS/ERP 구독 FinOps 가견적 및 중복·유휴 절…<br/>[구현 완료]\"]\n    MOD_A05_1[\"모듈<br/>domain/it_finops\"]\n    EP_A05_1[\"POST /api/v1/finops/subscription-audit\"]\n    ITEM_UC_39[\"UC-39: 전산장비·사무용품·복리후생·법무/세무 자문 OPEX 7종 자동 분류 및 결재선 편성<br/>[구현 완료]\"]\n    MOD_A05_2[\"모듈<br/>domain/expenditure_taxonomy\"]\n    EP_A05_2[\"GET /api/v1/taxonomy/catalog\"]\n    EP_A05_3[\"POST /api/v1/procurement/classify\"]\n    ITEM_UC_40[\"UC-40: ISMS-P·도메인·SSL 인증서·법정 필수교육 P0 유지 원가 관리<br/>[구현 완료]\"]\n    EP_A05_4[\"POST /api/v1/finops/security-baseline\"]\n    ACT_A05 --> ITEM_UC_38\n    ITEM_UC_38 --> MOD_A05_1\n    MOD_A05_1 --> EP_A05_1\n    ACT_A05 --> ITEM_UC_39\n    ITEM_UC_39 --> MOD_A05_2\n    MOD_A05_2 --> EP_A05_2\n    MOD_A05_2 --> EP_A05_3\n    ACT_A05 --> ITEM_UC_40\n    ITEM_UC_40 --> MOD_A05_1\n    MOD_A05_1 --> EP_A05_4\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A05 actorNode;\n    class ITEM_UC_38,ITEM_UC_39,ITEM_UC_40 implemented;\n    class MOD_A05_1,MOD_A05_2 moduleNode;\n    class EP_A05_1,EP_A05_2,EP_A05_3,EP_A05_4 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-38` | 클라우드·AI API 토큰·SaaS/ERP 구독 FinOps 가견적 및 중복·유휴 절감 비교 | 구현·검증 완료 | `src/basisbook/domain/it_finops` | `POST /api/v1/finops/subscription-audit` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-39` | 전산장비·사무용품·복리후생·법무/세무 자문 OPEX 7종 자동 분류 및 결재선 편성 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | `GET /api/v1/taxonomy/catalog`<br>`POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |\n| `UC-40` | ISMS-P·도메인·SSL 인증서·법정 필수교육 P0 유지 원가 관리 | 구현·검증 완료 | `src/basisbook/domain/it_finops` | `POST /api/v1/finops/security-baseline` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n\n### A06. 인사 · 노무 · 현장 인력 관리자 (`4`건 · 구현 `4` / 예정 `0`)\n\n- **소속 집단**: 집단 2. 현장 인력 · 시설 · 건축/인허가\n- **역할 요약**: 2026~33 연금·통상임금 익명 집계, 8단계 규모 임계치·장애인부담금, 4조3교대·E-9·일용직·불법파견 점검\n\n```mermaid\nflowchart LR\n    ACT_A06[\"A06: 인사 · 노무 · 현장 인력 관리자\"]\n    ITEM_UC_23[\"UC-23: 2026~2033 국민연금 단계 인상·통상임금·8단계 규모 임계치 반영 익명 집계 노…<br/>[구현 완료]\"]\n    MOD_A06_1[\"모듈<br/>domain/labor_hr_kr\"]\n    EP_A06_1[\"POST /api/v1/labor/payroll-projection\"]\n    ITEM_UC_24[\"UC-24: 4조3교대(4.75명)·E-9 외국인근로자·건설일용(월 8일/원천징수 2.97%/퇴직…<br/>[구현 완료]\"]\n    EP_A06_2[\"POST /api/v1/labor/shift-and-contractor-audit\"]\n    ITEM_UC_41[\"UC-41: 8단계 상시근로자 임계치(5~300인)·장애인고용부담금 5구간·안전보건 선임 의무 판정<br/>[구현 완료]\"]\n    EP_A06_3[\"POST /api/v1/labor/headcount-thresholds\"]\n    ITEM_UC_42[\"UC-42: 외주 하우스키핑·시설 도급의 파견법 위장도급·불법파견 사전 점검<br/>[구현 완료]\"]\n    EP_A06_4[\"POST /api/v1/labor/contractor-compliance\"]\n    ACT_A06 --> ITEM_UC_23\n    ITEM_UC_23 --> MOD_A06_1\n    MOD_A06_1 --> EP_A06_1\n    ACT_A06 --> ITEM_UC_24\n    ITEM_UC_24 --> MOD_A06_1\n    MOD_A06_1 --> EP_A06_2\n    ACT_A06 --> ITEM_UC_41\n    ITEM_UC_41 --> MOD_A06_1\n    MOD_A06_1 --> EP_A06_3\n    ACT_A06 --> ITEM_UC_42\n    ITEM_UC_42 --> MOD_A06_1\n    MOD_A06_1 --> EP_A06_4\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A06 actorNode;\n    class ITEM_UC_23,ITEM_UC_24,ITEM_UC_41,ITEM_UC_42 implemented;\n    class MOD_A06_1 moduleNode;\n    class EP_A06_1,EP_A06_2,EP_A06_3,EP_A06_4 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-23` | 2026~2033 국민연금 단계 인상·통상임금·8단계 규모 임계치 반영 익명 집계 노무비 시뮬레이션 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | `POST /api/v1/labor/payroll-projection` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-24` | 4조3교대(4.75명)·E-9 외국인근로자·건설일용(월 8일/원천징수 2.97%/퇴직공제)·불법파견 점검 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | `POST /api/v1/labor/shift-and-contractor-audit` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-41` | 8단계 상시근로자 임계치(5~300인)·장애인고용부담금 5구간·안전보건 선임 의무 판정 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | `POST /api/v1/labor/headcount-thresholds` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-42` | 외주 하우스키핑·시설 도급의 파견법 위장도급·불법파견 사전 점검 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | `POST /api/v1/labor/contractor-compliance` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n\n### A07. 시설관리(FM) · 안전 · 에너지 관리자 (`4`건 · 구현 `4` / 예정 `0`)\n\n- **소속 집단**: 집단 2. 현장 인력 · 시설 · 건축/인허가\n- **역할 요약**: 6대+ 법정 안전점검 P0 바닥원가, ISO 55001 15~30년 LCC, 에너지·CMMS 연동, 다년 CAPEX 투자 순위\n\n```mermaid\nflowchart LR\n    ACT_A07[\"A07: 시설관리(FM) · 안전 · 에너지 관리자\"]\n    ITEM_UC_18[\"UC-18: 연면적·층수·설비 기반 6대+ 법정 안전점검 의무 자동 판정 및 P0 바닥원가 산출<br/>[구현 완료]\"]\n    MOD_A07_1[\"모듈<br/>domain/facility_mgmt\"]\n    EP_A07_1[\"POST /api/v1/facility/statutory-audit\"]\n    ITEM_UC_19[\"UC-19: ISO 41001/55001/15686-5 기반 설비 대장 및 15~30년 생애주기비…<br/>[구현 완료]\"]\n    EP_A07_2[\"POST /api/v1/facility/lcc-compare\"]\n    ITEM_UC_43[\"UC-43: 에너지·수도·광열(EWW) 계절 변동 추정 및 CMMS/BEMS 7종 집계 파일 읽기…<br/>[구현 완료]\"]\n    EP_A07_3[\"POST /api/v1/facility/energy-baseline\"]\n    ITEM_UC_44[\"UC-44: 다년 설비·리모델링 CAPEX 투자 순위(NPV · IRR · Yield on Cos…<br/>[구현 완료]\"]\n    EP_A07_4[\"POST /api/v1/facility/capex-ranking\"]\n    ACT_A07 --> ITEM_UC_18\n    ITEM_UC_18 --> MOD_A07_1\n    MOD_A07_1 --> EP_A07_1\n    ACT_A07 --> ITEM_UC_19\n    ITEM_UC_19 --> MOD_A07_1\n    MOD_A07_1 --> EP_A07_2\n    ACT_A07 --> ITEM_UC_43\n    ITEM_UC_43 --> MOD_A07_1\n    MOD_A07_1 --> EP_A07_3\n    ACT_A07 --> ITEM_UC_44\n    ITEM_UC_44 --> MOD_A07_1\n    MOD_A07_1 --> EP_A07_4\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A07 actorNode;\n    class ITEM_UC_18,ITEM_UC_19,ITEM_UC_43,ITEM_UC_44 implemented;\n    class MOD_A07_1 moduleNode;\n    class EP_A07_1,EP_A07_2,EP_A07_3,EP_A07_4 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-18` | 연면적·층수·설비 기반 6대+ 법정 안전점검 의무 자동 판정 및 P0 바닥원가 산출 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | `POST /api/v1/facility/statutory-audit` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-19` | ISO 41001/55001/15686-5 기반 설비 대장 및 15~30년 생애주기비용(LCC) 수리 대 교체 비교 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | `POST /api/v1/facility/lcc-compare` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-43` | 에너지·수도·광열(EWW) 계절 변동 추정 및 CMMS/BEMS 7종 집계 파일 읽기 연동 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | `POST /api/v1/facility/energy-baseline` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-44` | 다년 설비·리모델링 CAPEX 투자 순위(NPV · IRR · Yield on Cost) 산출 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | `POST /api/v1/facility/capex-ranking` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n\n### A08. 신축 · 리모델링 · 실내건축 담당자 (`6`건 · 구현 `6` / 예정 `0`)\n\n- **소속 집단**: 집단 2. 현장 인력 · 시설 · 건축/인허가\n- **역할 요약**: 공표 노임 일위대가, 조달청 2025/2026 제비율·면허 예외, 신축10/리모5 인허가·3단 총사업비·지자체 조례\n\n```mermaid\nflowchart LR\n    ACT_A08[\"A08: 신축 · 리모델링 · 실내건축 담당자\"]\n    ITEM_UC_09[\"UC-09: 객실·욕실 실내건축 공종의 m2당 일위대가 산출하기 (2026 공표 노임 + 영업중…<br/>[구현 완료]\"]\n    MOD_A08_1[\"모듈<br/>domain/remodeling\"]\n    EP_A08_1[\"POST /api/v1/remodeling/estimate (예정)\"]\n    ITEM_UC_10[\"UC-10: 조달청 2026 제비율 · 휴업 객실 매출 손실까지 합쳐 리모델링과 운영 구매를 함께…<br/>[구현 완료]\"]\n    ITEM_UC_20[\"UC-20: 신축 10단계 · 리모델링 5분기 인허가 절차 및 3단 총사업비(공사·부담금·공기이자…<br/>[구현 완료]\"]\n    MOD_A08_2[\"모듈<br/>domain/remodeling_permit\"]\n    EP_A08_2[\"POST /api/v1/permitting/total-project-cost\"]\n    ITEM_UC_21[\"UC-21: 지자체 연도 고시 조례 팩 적용 + 위반건축·생활숙박시설·관광진흥개발기금·상가 환산보…<br/>[구현 완료]\"]\n    EP_A08_3[\"POST /api/v1/permitting/regional-ordinance\"]\n    ITEM_UC_45[\"UC-45: 경미한 공사 면허 예외(5,000만/1,500만·6대 안전공종)·2025 산안비·건설…<br/>[구현 완료]\"]\n    EP_A08_4[\"POST /api/v1/remodeling/overhead-and-license-…\"]\n    ITEM_UC_46[\"UC-46: 리모델링 5분기(단순/대수선/증축/상위군 용도변경 내진·소방 소급/해체허가) 판정<br/>[구현 완료]\"]\n    EP_A08_5[\"POST /api/v1/permitting/remodeling-branch\"]\n    ACT_A08 --> ITEM_UC_09\n    ITEM_UC_09 --> MOD_A08_1\n    MOD_A08_1 --> EP_A08_1\n    ACT_A08 --> ITEM_UC_10\n    ITEM_UC_10 --> MOD_A08_1\n    ACT_A08 --> ITEM_UC_20\n    ITEM_UC_20 --> MOD_A08_2\n    MOD_A08_2 --> EP_A08_2\n    ACT_A08 --> ITEM_UC_21\n    ITEM_UC_21 --> MOD_A08_2\n    MOD_A08_2 --> EP_A08_3\n    ACT_A08 --> ITEM_UC_45\n    ITEM_UC_45 --> MOD_A08_2\n    MOD_A08_2 --> EP_A08_4\n    ACT_A08 --> ITEM_UC_46\n    ITEM_UC_46 --> MOD_A08_2\n    MOD_A08_2 --> EP_A08_5\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A08 actorNode;\n    class ITEM_UC_09,ITEM_UC_10,ITEM_UC_20,ITEM_UC_21,ITEM_UC_45,ITEM_UC_46 implemented;\n    class MOD_A08_1,MOD_A08_2 moduleNode;\n    class EP_A08_1,EP_A08_2,EP_A08_3,EP_A08_4,EP_A08_5 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-09` | 객실·욕실 실내건축 공종의 m2당 일위대가 산출하기 (2026 공표 노임 + 영업중 할증) | 구현·검증 완료 | `src/basisbook/domain/remodeling` | `POST /api/v1/remodeling/estimate (예정)` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-10` | 조달청 2026 제비율 · 휴업 객실 매출 손실까지 합쳐 리모델링과 운영 구매를 함께 비교하기 | 구현·검증 완료 | `src/basisbook/domain/remodeling` | `POST /api/v1/remodeling/estimate (예정)` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-20` | 신축 10단계 · 리모델링 5분기 인허가 절차 및 3단 총사업비(공사·부담금·공기이자) 산출 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | `POST /api/v1/permitting/total-project-cost` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-21` | 지자체 연도 고시 조례 팩 적용 + 위반건축·생활숙박시설·관광진흥개발기금·상가 환산보증금 실사 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | `POST /api/v1/permitting/regional-ordinance` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-45` | 경미한 공사 면허 예외(5,000만/1,500만·6대 안전공종)·2025 산안비·건설 산재 제비율 감사 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | `POST /api/v1/remodeling/overhead-and-license-audit` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-46` | 리모델링 5분기(단순/대수선/증축/상위군 용도변경 내진·소방 소급/해체허가) 판정 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | `POST /api/v1/permitting/remodeling-branch` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n\n### A09. 자금 · 보험 · 리스 · 결제(Treasury) 담당자 (`3`건 · 구현 `3` / 예정 `0`)\n\n- **소속 집단**: 집단 3. 자금 · 투자 · 세무 · 회계\n- **역할 요약**: 화재·배상·사이버 보험 비교, 대출·리스·PG/환전 수수료 총비용, 관광진흥개발기금 우대융자 비교\n\n```mermaid\nflowchart LR\n    ACT_A09[\"A09: 자금 · 보험 · 리스 · 결제(Treasury) 담당자\"]\n    ITEM_UC_47[\"UC-47: 화재·재산종합·영업배상·사이버·D&O·보증보험 조건 및 보험료 비교<br/>[구현 완료]\"]\n    MOD_A09_1[\"모듈<br/>domain/treasury_insurance\"]\n    EP_A09_1[\"POST /api/v1/treasury/insurance-compare\"]\n    ITEM_UC_48[\"UC-48: 대출 이자·장비/차량 리스(K-IFRS 1116 연계)·PG/카드/환전 수수료 총비용…<br/>[구현 완료]\"]\n    EP_A09_2[\"POST /api/v1/treasury/financing-and-pg-compare\"]\n    ITEM_UC_49[\"UC-49: 관광진흥개발기금 우대융자(1.25%p) 대 시중 브리지·시설 대출 금융비용 비교<br/>[구현 완료]\"]\n    EP_A09_3[\"POST /api/v1/treasury/tourism-fund-compare\"]\n    ACT_A09 --> ITEM_UC_47\n    ITEM_UC_47 --> MOD_A09_1\n    MOD_A09_1 --> EP_A09_1\n    ACT_A09 --> ITEM_UC_48\n    ITEM_UC_48 --> MOD_A09_1\n    MOD_A09_1 --> EP_A09_2\n    ACT_A09 --> ITEM_UC_49\n    ITEM_UC_49 --> MOD_A09_1\n    MOD_A09_1 --> EP_A09_3\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A09 actorNode;\n    class ITEM_UC_47,ITEM_UC_48,ITEM_UC_49 implemented;\n    class MOD_A09_1 moduleNode;\n    class EP_A09_1,EP_A09_2,EP_A09_3 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-47` | 화재·재산종합·영업배상·사이버·D&O·보증보험 조건 및 보험료 비교 | 구현·검증 완료 | `src/basisbook/domain/treasury_insurance` | `POST /api/v1/treasury/insurance-compare` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-48` | 대출 이자·장비/차량 리스(K-IFRS 1116 연계)·PG/카드/환전 수수료 총비용 비교 | 구현·검증 완료 | `src/basisbook/domain/treasury_insurance` | `POST /api/v1/treasury/financing-and-pg-compare` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-49` | 관광진흥개발기금 우대융자(1.25%p) 대 시중 브리지·시설 대출 금융비용 비교 | 구현·검증 완료 | `src/basisbook/domain/treasury_insurance` | `POST /api/v1/treasury/tourism-fund-compare` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n\n### A10. 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자 (`6`건 · 구현 `6` / 예정 `0`)\n\n- **소속 집단**: 집단 3. 자금 · 투자 · 세무 · 회계\n- **역할 요약**: 다중 가치평가 9종·리파이낸싱·입찰가 역산, 한국 5대 세목·취득세 6분기, K-IFRS 8종 브리지·인수 실사\n\n```mermaid\nflowchart LR\n    ACT_A10[\"A10: 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자\"]\n    ITEM_UC_22[\"UC-22: 다중 가치평가 시뮬레이션(Tier 1 5종 + Tier 2 4종) · 러시모어 가치분…<br/>[구현 완료]\"]\n    MOD_A10_1[\"모듈<br/>domain/valuation\"]\n    EP_A10_1[\"POST /api/v1/valuation/simulate\"]\n    ITEM_UC_25[\"UC-25: 2026 한국 5대 세목 시뮬레이션 (법인세·대도시 6분기 취득세·보유세·부가세·특례)<br/>[구현 완료]\"]\n    MOD_A10_2[\"모듈<br/>domain/tax_accounting_kr\"]\n    EP_A10_2[\"POST /api/v1/tax/korea-five-taxes\"]\n    ITEM_UC_26[\"UC-26: K-IFRS 8개 기준서 이중 원장 요약 브리지 및 2027 K-IFRS 1118 M…<br/>[구현 완료]\"]\n    EP_A10_3[\"POST /api/v1/accounting/kifrs-bridge\"]\n    ITEM_UC_50[\"UC-50: 평가 목적 3모드(시장가치/K-IFRS 1113/1036)·리파이낸싱 3중 제약·목표…<br/>[구현 완료]\"]\n    EP_A10_4[\"POST /api/v1/valuation/refinancing-and-bid\"]\n    ITEM_UC_51[\"UC-51: 대도시 6분기 취득세·리츠/PFV 2년 추징·스프링클러·창업감면·사치성 중과 특례 분기<br/>[구현 완료]\"]\n    EP_A10_5[\"POST /api/v1/tax/acquisition-tax-branches\"]\n    ITEM_UC_52[\"UC-52: 기존 호텔 인수·전환 종합 실사(Due Diligence: 건축·설비·노무·세무·가치…<br/>[구현 완료]\"]\n    MOD_A10_3[\"모듈<br/>domain/acquisition_dd\"]\n    EP_A10_6[\"POST /api/v1/acquisition/due-diligence\"]\n    ACT_A10 --> ITEM_UC_22\n    ITEM_UC_22 --> MOD_A10_1\n    MOD_A10_1 --> EP_A10_1\n    ACT_A10 --> ITEM_UC_25\n    ITEM_UC_25 --> MOD_A10_2\n    MOD_A10_2 --> EP_A10_2\n    ACT_A10 --> ITEM_UC_26\n    ITEM_UC_26 --> MOD_A10_2\n    MOD_A10_2 --> EP_A10_3\n    ACT_A10 --> ITEM_UC_50\n    ITEM_UC_50 --> MOD_A10_1\n    MOD_A10_1 --> EP_A10_4\n    ACT_A10 --> ITEM_UC_51\n    ITEM_UC_51 --> MOD_A10_2\n    MOD_A10_2 --> EP_A10_5\n    ACT_A10 --> ITEM_UC_52\n    ITEM_UC_52 --> MOD_A10_3\n    MOD_A10_3 --> EP_A10_6\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A10 actorNode;\n    class ITEM_UC_22,ITEM_UC_25,ITEM_UC_26,ITEM_UC_50,ITEM_UC_51,ITEM_UC_52 implemented;\n    class MOD_A10_1,MOD_A10_2,MOD_A10_3 moduleNode;\n    class EP_A10_1,EP_A10_2,EP_A10_3,EP_A10_4,EP_A10_5,EP_A10_6 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-22` | 다중 가치평가 시뮬레이션(Tier 1 5종 + Tier 2 4종) · 러시모어 가치분리 · 리파이낸싱 3중 제약 | 구현·검증 완료 | `src/basisbook/domain/valuation` | `POST /api/v1/valuation/simulate` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-25` | 2026 한국 5대 세목 시뮬레이션 (법인세·대도시 6분기 취득세·보유세·부가세·특례) | 구현·검증 완료 | `src/basisbook/domain/tax_accounting_kr` | `POST /api/v1/tax/korea-five-taxes` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-26` | K-IFRS 8개 기준서 이중 원장 요약 브리지 및 2027 K-IFRS 1118 MPM 차이조정표 | 구현·검증 완료 | `src/basisbook/domain/tax_accounting_kr` | `POST /api/v1/accounting/kifrs-bridge` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-50` | 평가 목적 3모드(시장가치/K-IFRS 1113/1036)·리파이낸싱 3중 제약·목표 IRR 입찰가 역산 | 구현·검증 완료 | `src/basisbook/domain/valuation` | `POST /api/v1/valuation/refinancing-and-bid` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-51` | 대도시 6분기 취득세·리츠/PFV 2년 추징·스프링클러·창업감면·사치성 중과 특례 분기 | 구현·검증 완료 | `src/basisbook/domain/tax_accounting_kr` | `POST /api/v1/tax/acquisition-tax-branches` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-52` | 기존 호텔 인수·전환 종합 실사(Due Diligence: 건축·설비·노무·세무·가치평가 통합) | 구현·검증 완료 | `src/basisbook/domain/acquisition_dd` | `POST /api/v1/acquisition/due-diligence` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n\n### A11. 보안 · 개인정보 보호 책임자 · 내부 감사자 (`4`건 · 구현 `4` / 예정 `0`)\n\n- **소속 집단**: 집단 4. 보안 · 감사 · 외부 전문자격사\n- **역할 요약**: 환각·만료·타테넌트 차단, 개인·신용정보 HTTP 422 차단·국외이전 통제, 사전고지 HTTP 428·증적 해시 감사\n\n```mermaid\nflowchart LR\n    ACT_A11[\"A11: 보안 · 개인정보 보호 책임자 · 내부 감사자\"]\n    ITEM_UC_11[\"UC-11: 환각 수치 · 만료 견적 · 예산 폭주 · 타 테넌트 무단 승인 차단하기<br/>[구현 완료]\"]\n    MOD_A11_1[\"모듈<br/>domain/policies\"]\n    EP_A11_1[\"POST /api/v1/claims/verify\"]\n    ITEM_UC_27[\"UC-27: 개인정보 보호법·신용정보법 입구 HTTP 422 차단, 원문 비반사 및 국외이전(제2…<br/>[구현 완료]\"]\n    MOD_A11_2[\"모듈<br/>api/privacy_guard.py\"]\n    EP_A11_2[\"POST /api/v1/estimates/from-file\"]\n    EP_A11_3[\"POST /api/v1/hotel/operations/estimate\"]\n    EP_A11_4[\"POST /api/v1/budget/optimize\"]\n    EP_A11_5[\"POST /api/v1/procurement/classify\"]\n    ITEM_UC_53[\"UC-53: 이용자 사전 고지 확인(HTTP 428) 및 인공지능 기본법 제31조 표시·고영향 A…<br/>[구현 완료]\"]\n    MOD_A11_3[\"모듈<br/>domain/compliance\"]\n    EP_A11_6[\"GET /api/v1/compliance/notice\"]\n    ITEM_UC_54[\"UC-54: GCS Bucket Lock(3~5년) 비식별 검토·승인 증적 해시 원장 조회 및 감…<br/>[구현 완료]\"]\n    MOD_A11_4[\"모듈<br/>domain/audit_ledger\"]\n    EP_A11_7[\"GET /api/v1/audit/evidence-hashes\"]\n    EP_A11_8[\"GET /api/v1/history/calculations\"]\n    EP_A11_9[\"POST /api/v1/history/compare\"]\n    ACT_A11 --> ITEM_UC_11\n    ITEM_UC_11 --> MOD_A11_1\n    MOD_A11_1 --> EP_A11_1\n    ACT_A11 --> ITEM_UC_27\n    ITEM_UC_27 --> MOD_A11_2\n    MOD_A11_2 --> EP_A11_2\n    MOD_A11_2 --> EP_A11_3\n    MOD_A11_2 --> EP_A11_4\n    MOD_A11_2 --> EP_A11_5\n    ACT_A11 --> ITEM_UC_53\n    ITEM_UC_53 --> MOD_A11_3\n    MOD_A11_3 --> EP_A11_6\n    MOD_A11_3 --> EP_A11_2\n    MOD_A11_3 --> EP_A11_3\n    MOD_A11_3 --> EP_A11_4\n    MOD_A11_3 --> EP_A11_5\n    ACT_A11 --> ITEM_UC_54\n    ITEM_UC_54 --> MOD_A11_4\n    MOD_A11_4 --> EP_A11_7\n    MOD_A11_4 --> EP_A11_8\n    MOD_A11_4 --> EP_A11_9\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A11 actorNode;\n    class ITEM_UC_11,ITEM_UC_27,ITEM_UC_53,ITEM_UC_54 implemented;\n    class MOD_A11_1,MOD_A11_2,MOD_A11_3,MOD_A11_4 moduleNode;\n    class EP_A11_1,EP_A11_2,EP_A11_3,EP_A11_4,EP_A11_5,EP_A11_6,EP_A11_7,EP_A11_8,EP_A11_9 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-11` | 환각 수치 · 만료 견적 · 예산 폭주 · 타 테넌트 무단 승인 차단하기 | 구현·검증 완료 | `src/basisbook/domain/policies` | `POST /api/v1/claims/verify` | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |\n| `UC-27` | 개인정보 보호법·신용정보법 입구 HTTP 422 차단, 원문 비반사 및 국외이전(제28조의8) 게이트 | 구현·검증 완료 | `src/basisbook/api/privacy_guard.py` | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |\n| `UC-53` | 이용자 사전 고지 확인(HTTP 428) 및 인공지능 기본법 제31조 표시·고영향 AI 차단 통제 | 구현·검증 완료 | `src/basisbook/domain/compliance` | `GET /api/v1/compliance/notice`<br>`POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |\n| `UC-54` | GCS Bucket Lock(3~5년) 비식별 검토·승인 증적 해시 원장 조회 및 감사 추적 | 구현·검증 완료 | `src/basisbook/domain/audit_ledger` | `GET /api/v1/audit/evidence-hashes`<br>`GET /api/v1/history/calculations`<br>`POST /api/v1/history/compare` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n\n### A12. 외부 협업 15개 국가 전문자격사 (`3`건 · 구현 `3` / 예정 `0`)\n\n- **소속 집단**: 집단 4. 보안 · 감사 · 외부 전문자격사\n- **역할 요약**: ComplianceGuardedArtifact 면책 봉투·15개 업역 핸드오프 수령 및 원본 SHA-256·좌표·수식 역검증\n\n```mermaid\nflowchart LR\n    ACT_A12[\"A12: 외부 협업 15개 국가 전문자격사\"]\n    ITEM_UC_28[\"UC-28: ComplianceGuardedArtifact 비우회 면책 봉투 · 금지명칭 차단 ·…<br/>[구현 완료]\"]\n    MOD_A12_1[\"모듈<br/>domain/compliance\"]\n    EP_A12_1[\"POST /api/v1/estimates/from-file\"]\n    EP_A12_2[\"POST /api/v1/hotel/operations/estimate\"]\n    EP_A12_3[\"POST /api/v1/budget/optimize\"]\n    EP_A12_4[\"POST /api/v1/procurement/classify\"]\n    ITEM_UC_55[\"UC-55: 핸드오프 패키지의 모든 수치에 대해 원본 SHA-256·행/줄 좌표·수식·기준일 역검증<br/>[구현 완료]\"]\n    MOD_A12_2[\"모듈<br/>domain/policies\"]\n    ITEM_UC_69[\"UC-69: 법규 · 개인정보 HTTP 422 차단 · 15개 국가 전문자격사 면책 봉투 · 정형…<br/>[구현 완료]\"]\n    MOD_A12_3[\"모듈<br/>api\"]\n    EP_A12_5[\"GET /audit\"]\n    ACT_A12 --> ITEM_UC_28\n    ITEM_UC_28 --> MOD_A12_1\n    MOD_A12_1 --> EP_A12_1\n    MOD_A12_1 --> EP_A12_2\n    MOD_A12_1 --> EP_A12_3\n    MOD_A12_1 --> EP_A12_4\n    ACT_A12 --> ITEM_UC_55\n    ITEM_UC_55 --> MOD_A12_2\n    MOD_A12_2 --> EP_A12_1\n    ACT_A12 --> ITEM_UC_69\n    ITEM_UC_69 --> MOD_A12_3\n    MOD_A12_3 --> EP_A12_5\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A12 actorNode;\n    class ITEM_UC_28,ITEM_UC_55,ITEM_UC_69 implemented;\n    class MOD_A12_1,MOD_A12_2,MOD_A12_3 moduleNode;\n    class EP_A12_1,EP_A12_2,EP_A12_3,EP_A12_4,EP_A12_5 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-28` | ComplianceGuardedArtifact 비우회 면책 봉투 · 금지명칭 차단 · 15개 국가 전문자격사 핸드오프 | 구현·검증 완료 | `src/basisbook/domain/compliance` | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |\n| `UC-55` | 핸드오프 패키지의 모든 수치에 대해 원본 SHA-256·행/줄 좌표·수식·기준일 역검증 | 구현·검증 완료 | `src/basisbook/domain/policies` | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-69` | 법규 · 개인정보 HTTP 422 차단 · 15개 국가 전문자격사 면책 봉투 · 정형 증명 감사 포털(/audit) | 구현·검증 완료 | `src/basisbook/api` | `GET /audit` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |\n\n### A15. 일반 소비자 · 워크인·온라인 구매 고객 (`5`건 · 구현 `5` / 예정 `0`)\n\n- **소속 집단**: 집단 5. 전 품목 커머스 · 반려동물 · 웰니스 · 연계 장소 · 일반 소비자\n- **역할 요약**: 숙박 여부와 무관하게 화장품·의류·리넨·음료·주류·케이크·반려동물(CM-09)·웰니스(CM-10)·굿즈·이용권 및 연계 장소 번들 견적·구매(/shop)\n\n```mermaid\nflowchart LR\n    ACT_A15[\"A15: 일반 소비자 · 워크인·온라인 구매 고객\"]\n    ITEM_UC_56[\"UC-56: 전 품목 상품 10대 카테고리(CM-01~10 · 반려동물 · 웰니스 포함) 및 연계…<br/>[구현 완료]\"]\n    MOD_A15_1[\"모듈<br/>domain/commerce\"]\n    EP_A15_1[\"GET /api/v1/commerce/catalog\"]\n    ITEM_UC_57[\"UC-57: 일반 소비자(워크인·온라인) 대상 화장품·의류·리넨·음료·케이크·굿즈 + 연계 장소…<br/>[구현 완료]\"]\n    EP_A15_2[\"POST /api/v1/commerce/bundle/estimate\"]\n    ITEM_UC_62[\"UC-62: 반려동물 동반 고객 대상 펫 푸드·케어·용품(CM-09) + 펫 친화 연계 장소(VN…<br/>[구현 완료]\"]\n    ITEM_UC_64[\"UC-64: 웰니스 고객 대상 건강기능식품·아로마·리커버리(CM-10) + 비의료 웰니스 스파(V…<br/>[구현 완료]\"]\n    ITEM_UC_66[\"UC-66: 고객 스토어 · 번들 웹 워크스페이스(/shop) 및 세그먼트 URL 프리셋(?seg…<br/>[구현 완료]\"]\n    MOD_A15_2[\"모듈<br/>api\"]\n    EP_A15_3[\"GET /shop\"]\n    ACT_A15 --> ITEM_UC_56\n    ITEM_UC_56 --> MOD_A15_1\n    MOD_A15_1 --> EP_A15_1\n    ACT_A15 --> ITEM_UC_57\n    ITEM_UC_57 --> MOD_A15_1\n    MOD_A15_1 --> EP_A15_2\n    ACT_A15 --> ITEM_UC_62\n    ITEM_UC_62 --> MOD_A15_1\n    ACT_A15 --> ITEM_UC_64\n    ITEM_UC_64 --> MOD_A15_1\n    ACT_A15 --> ITEM_UC_66\n    ITEM_UC_66 --> MOD_A15_2\n    MOD_A15_2 --> EP_A15_3\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A15 actorNode;\n    class ITEM_UC_56,ITEM_UC_57,ITEM_UC_62,ITEM_UC_64,ITEM_UC_66 implemented;\n    class MOD_A15_1,MOD_A15_2 moduleNode;\n    class EP_A15_1,EP_A15_2,EP_A15_3 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-56` | 전 품목 상품 10대 카테고리(CM-01~10 · 반려동물 · 웰니스 포함) 및 연계 장소 8대 기능군(VN-01~08) × 4속성 표준 사전 조회 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `GET /api/v1/commerce/catalog` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-57` | 일반 소비자(워크인·온라인) 대상 화장품·의류·리넨·음료·케이크·굿즈 + 연계 장소 결합 번들 견적 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-62` | 반려동물 동반 고객 대상 펫 푸드·케어·용품(CM-09) + 펫 친화 연계 장소(VN-08/02) 우천 대체 번들 견적 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-64` | 웰니스 고객 대상 건강기능식품·아로마·리커버리(CM-10) + 비의료 웰니스 스파(VN-03) 번들 견적 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-66` | 고객 스토어 · 번들 웹 워크스페이스(/shop) 및 세그먼트 URL 프리셋(?segment=pet|wellness|goods|dining|outdoor) | 구현·검증 완료 | `src/basisbook/api` | `GET /shop` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |\n\n### A16. 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 (`5`건 · 구현 `5` / 예정 `0`)\n\n- **소속 집단**: 집단 5. 전 품목 커머스 · 반려동물 · 웰니스 · 연계 장소 · 일반 소비자\n- **역할 요약**: OPEX 내부소비 대 고객판매 재고 분리, 10대 상품군 착지원가·권장 판매가·마진·주류/화장품/식품/동물용의약품/웰니스 규제 검증(/ops)\n\n```mermaid\nflowchart LR\n    ACT_A16[\"A16: 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자\"]\n    ITEM_UC_58[\"UC-58: 동일 품목(샴푸·리넨·음료·케이크)의 내부 운영 소비(OPEX) 대 고객 판매(RET…<br/>[구현 완료]\"]\n    MOD_A16_1[\"모듈<br/>domain/commerce\"]\n    EP_A16_1[\"POST /api/v1/commerce/merchandise/estimate\"]\n    ITEM_UC_59[\"UC-59: 주류(CM-05) 온라인 통신판매 금지(전통주 예외)·화장품 책임판매·제과 소비기한…<br/>[구현 완료]\"]\n    ITEM_UC_63[\"UC-63: 반려동물 상품(CM-09) 사료관리법 등록 확인 및 동물용 의약품 표방(PET_MED…<br/>[구현 완료]\"]\n    ITEM_UC_65[\"UC-65: 웰니스 상품(CM-10) 건강기능식품법 표시 확인 및 질병 치료·미허가 의료기기 표방…<br/>[구현 완료]\"]\n    ITEM_UC_67[\"UC-67: 사내 운영 · 재무 · MD 통합 웹 워크스페이스(/ops: CM-01~10 원가·3…<br/>[구현 완료]\"]\n    MOD_A16_2[\"모듈<br/>api\"]\n    EP_A16_2[\"GET /ops\"]\n    EP_A16_3[\"GET /hub\"]\n    ACT_A16 --> ITEM_UC_58\n    ITEM_UC_58 --> MOD_A16_1\n    MOD_A16_1 --> EP_A16_1\n    ACT_A16 --> ITEM_UC_59\n    ITEM_UC_59 --> MOD_A16_1\n    ACT_A16 --> ITEM_UC_63\n    ITEM_UC_63 --> MOD_A16_1\n    ACT_A16 --> ITEM_UC_65\n    ITEM_UC_65 --> MOD_A16_1\n    ACT_A16 --> ITEM_UC_67\n    ITEM_UC_67 --> MOD_A16_2\n    MOD_A16_2 --> EP_A16_2\n    MOD_A16_2 --> EP_A16_3\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A16 actorNode;\n    class ITEM_UC_58,ITEM_UC_59,ITEM_UC_63,ITEM_UC_65,ITEM_UC_67 implemented;\n    class MOD_A16_1,MOD_A16_2 moduleNode;\n    class EP_A16_1,EP_A16_2,EP_A16_3 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-58` | 동일 품목(샴푸·리넨·음료·케이크)의 내부 운영 소비(OPEX) 대 고객 판매(RETAIL_MERCHANDISE) 트랙 분리 및 착지원가·마진 계산 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-59` | 주류(CM-05) 온라인 통신판매 금지(전통주 예외)·화장품 책임판매·제과 소비기한 및 이용권(CM-08) 선수금 부채 자동 판정 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-63` | 반려동물 상품(CM-09) 사료관리법 등록 확인 및 동물용 의약품 표방(PET_MEDICAL_DRUG_BLOCKED) Fail-Closed 차단 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-65` | 웰니스 상품(CM-10) 건강기능식품법 표시 확인 및 질병 치료·미허가 의료기기 표방(WELLNESS_MEDICAL_CLAIM_BLOCKED) 차단 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-67` | 사내 운영 · 재무 · MD 통합 웹 워크스페이스(/ops: CM-01~10 원가·36종 분류·7종 파일 가견적·USALI 12판) | 구현·검증 완료 | `src/basisbook/api` | `GET /ops`<br>`GET /hub` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |\n\n### A17. 연계 장소(VN-01~08) 파트너 · 입점 운영자 (`3`건 · 구현 `3` / 예정 `0`)\n\n- **소속 집단**: 집단 5. 전 품목 커머스 · 반려동물 · 웰니스 · 연계 장소 · 일반 소비자\n- **역할 요약**: 8대 장소 기능군 × 4대 직교 속성(운영주체·K-IFRS 1115 정산·기상/우천 대체·고객군) 등록 및 번들 정산 검증(/partner)\n\n```mermaid\nflowchart LR\n    ACT_A17[\"A17: 연계 장소(VN-01~08) 파트너 · 입점 운영자\"]\n    ITEM_UC_60[\"UC-60: 연계 장소 4대 직교 속성(운영주체·K-IFRS 1115 정산·실외 우천 대체·고객군…<br/>[구현 완료]\"]\n    MOD_A17_1[\"모듈<br/>domain/commerce\"]\n    EP_A17_1[\"POST /api/v1/commerce/bundle/estimate\"]\n    ITEM_UC_61[\"UC-61: 실외 기상 의존 장소(VN-02/07) 우천 실내 대체·환불 정책 강제 및 웰니스(V…<br/>[구현 완료]\"]\n    ITEM_UC_68[\"UC-68: 연계 장소 파트너 정산 · 4대 직교 속성 · 우천 대체 시뮬레이션 포털(/partn…<br/>[구현 완료]\"]\n    MOD_A17_2[\"모듈<br/>api\"]\n    EP_A17_2[\"GET /partner\"]\n    ACT_A17 --> ITEM_UC_60\n    ITEM_UC_60 --> MOD_A17_1\n    MOD_A17_1 --> EP_A17_1\n    ACT_A17 --> ITEM_UC_61\n    ITEM_UC_61 --> MOD_A17_1\n    ACT_A17 --> ITEM_UC_68\n    ITEM_UC_68 --> MOD_A17_2\n    MOD_A17_2 --> EP_A17_2\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A17 actorNode;\n    class ITEM_UC_60,ITEM_UC_61,ITEM_UC_68 implemented;\n    class MOD_A17_1,MOD_A17_2 moduleNode;\n    class EP_A17_1,EP_A17_2 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | API 경로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `UC-60` | 연계 장소 4대 직교 속성(운영주체·K-IFRS 1115 정산·실외 우천 대체·고객군) 4,096조합 불변식 검증 및 정산 산출 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-61` | 실외 기상 의존 장소(VN-02/07) 우천 실내 대체·환불 정책 강제 및 웰니스(VN-03) 의료행위 경계 차단 | 구현·검증 완료 | `src/basisbook/domain/commerce` | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-68` | 연계 장소 파트너 정산 · 4대 직교 속성 · 우천 대체 시뮬레이션 포털(/partner) | 구현·검증 완료 | `src/basisbook/api` | `GET /partner` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |",
      "mermaid_svg_paths": [
        "diagrams/mmd-3615c6a8fa49b5e2.svg",
        "diagrams/mmd-8b0230c898da348c.svg",
        "diagrams/mmd-e15840ecda6328ce.svg",
        "diagrams/mmd-400c37aaf40bdf8c.svg",
        "diagrams/mmd-85d3d65c7ffc9a26.svg",
        "diagrams/mmd-a3770c8cfdd7728c.svg",
        "diagrams/mmd-52deab8d2e52f835.svg",
        "diagrams/mmd-31c0cd35af189804.svg",
        "diagrams/mmd-7e34a838a21f60dc.svg",
        "diagrams/mmd-b925db1c90ef4126.svg",
        "diagrams/mmd-7775a6e33f22ad87.svg",
        "diagrams/mmd-4f544d9aa6d616e4.svg",
        "diagrams/mmd-17742bf7e92cc18f.svg",
        "diagrams/mmd-3153fbe1a0ef49b0.svg",
        "diagrams/mmd-824f84f592aa4527.svg",
        "diagrams/mmd-d4e2a6aa1c49c0f6.svg"
      ]
    },
    {
      "id": "ops-actor-mermaid-diagrams",
      "badge": "운영 액터 Mermaid (A13~A14 · 8건)",
      "title": "기준 데이터·플랫폼/SRE 운영 액터별 유즈케이스 Mermaid 다이어그램 (OPS-01~08)",
      "summary": "비즈니스 영역과 물리 분리된 기준 데이터·외곽 전처리 운영자(A13)와 플랫폼·SRE·릴리스 운영자(A14)의 8개 운영 유즈케이스 정적 SVG 다이어그램 및 스크립트·워크플로 추적 정본.",
      "path": "docs/runbooks/ops-actor-use-case-diagrams.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/runbooks/ops-actor-use-case-diagrams.md",
      "markdown": "# `basisbook` 운영 액터별 유즈케이스 다이어그램 (`A13` ~ `A14` · `OPS-01` ~ `OPS-08`)\n\n<\!-- [왜] 서비스 이용자(비즈니스) 유즈케이스와 내부 데이터 팩·배포·롤백·비용·거버넌스 운영 유즈케이스를 물리 분리해 책임 경계와 운영 절차를 명확히 한다. -->\n<\!-- [동작] scripts/sync_use_cases.py가 docs/runbooks/ops-use-cases.json에서 운영 총괄 Mermaid 1장과 운영 액터별 상세 Mermaid 2장(총 3장) 및 코드 추적 표를 자동 생성한다. -->\n<\!-- [확인] make check-use-cases-and-ast (ops-use-cases.json과 본 문서·스크립트 AST 지문 불일치 0건 검증). -->\n<\!-- [한계] 비즈니스 이용자 유즈케이스(A01~A12 · UC-01~UC-55)는 docs/use-cases/01-actor-use-case-diagrams.md에서 별도 관리한다. -->\n\n> 운영 정본: [`ops-use-cases.json`](ops-use-cases.json) · 배포 전략: [`DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md) · SRE 기준: [`SRE_OPERATIONS_STANDARD.md`](../reference/SRE_OPERATIONS_STANDARD.md) · 분리된 비즈니스 다이어그램(`A01`~`A12`): [`01-actor-use-case-diagrams.md`](../use-cases/01-actor-use-case-diagrams.md)\n> 현황 요약: 운영 액터 **`2`명** · 총 운영 유즈케이스 **`8`건** (구현·검증 완료 `8`건 · 명세 확정 예정 `0`건) · 색상 범례: 초록(`구현 완료`) · 빨강(`P0 보강 예정`) · 노랑(`2차 예정`)\n\n---\n\n## 1. 운영 전체 액터 총괄 지도 (`2개 운영 집단 · 2대 운영 액터 · 8개 운영 유즈케이스`)\n\n```mermaid\nflowchart LR\n    ROOT[\"basisbook 운영 영역 (2대 액터 · 8건)\"]\n    subgraph GRP_data_and_reference_ops[\"운영 집단 1. 기준 데이터 팩 · 외곽 전처리 운영\"]\n        ACT_A13[\"A13 기준 데이터 팩 · 외곽 전처리 운영자<br/>총 3건\"]\n        SUM_A13[\"OPS-01, OPS-02, OPS-03<br/>구현 3 · 예정 0\"]\n        ACT_A13 --> SUM_A13\n    end\n    ROOT --> GRP_data_and_reference_ops\n    subgraph GRP_platform_sre_release_ops[\"운영 집단 2. 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영\"]\n        ACT_A14[\"A14 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자<br/>총 5건\"]\n        SUM_A14[\"OPS-04 ~ OPS-08 (5건)<br/>구현 5 · 예정 0\"]\n        ACT_A14 --> SUM_A14\n    end\n    ROOT --> GRP_platform_sre_release_ops\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ROOT moduleNode;\n    class ACT_A13,ACT_A14 actorNode;\n    class SUM_A13,SUM_A14 implemented;\n```\n\n---\n\n## 2. 운영 액터별 상세 유즈케이스 다이어그램 (`A13` ~ `A14`)\n\n### A13. 기준 데이터 팩 · 외곽 전처리 운영자 (`3`건 · 구현 `3` / 예정 `0`)\n\n- **소속 집단**: 운영 집단 1. 기준 데이터 팩 · 외곽 전처리 운영\n- **역할 요약**: 외곽 사람 서명 Document Pre-Staging Gate, 시행일 버전 기준 팩 관리·만료 승인, 공공 Open API·저작권 4등급 위생 검증\n\n```mermaid\nflowchart LR\n    ACT_A13[\"A13: 기준 데이터 팩 · 외곽 전처리 운영자\"]\n    ITEM_OPS_01[\"OPS-01: 외곽 사람 서명 Document Pre-Staging Gate (PDF·비정형 → 7…<br/>[구현 완료]\"]\n    MOD_A13_1[\"모듈<br/>scripts/pre_staging_gate.py\"]\n    EP_A13_1[\"CLI / 로컬 실행\"]\n    ITEM_OPS_02[\"OPS-02: 시행일 버전 기준 팩(effective_from/effective_to: 법령·노임·…<br/>[구현 완료]\"]\n    MOD_A13_2[\"모듈<br/>ref_packs\"]\n    ITEM_OPS_03[\"OPS-03: 공공 Open API 기준 데이터 동기화 및 references/ 저작권 4등급(저작…<br/>[구현 완료]\"]\n    MOD_A13_3[\"모듈<br/>references/sync_references.py\"]\n    EP_A13_2[\"ci.yml\"]\n    EP_A13_3[\"pages.yml\"]\n    ACT_A13 --> ITEM_OPS_01\n    ITEM_OPS_01 --> MOD_A13_1\n    MOD_A13_1 --> EP_A13_1\n    ACT_A13 --> ITEM_OPS_02\n    ITEM_OPS_02 --> MOD_A13_2\n    MOD_A13_2 --> EP_A13_1\n    ACT_A13 --> ITEM_OPS_03\n    ITEM_OPS_03 --> MOD_A13_3\n    MOD_A13_3 --> EP_A13_2\n    MOD_A13_3 --> EP_A13_3\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A13 actorNode;\n    class ITEM_OPS_01,ITEM_OPS_02,ITEM_OPS_03 implemented;\n    class MOD_A13_1,MOD_A13_2,MOD_A13_3 moduleNode;\n    class EP_A13_1,EP_A13_2,EP_A13_3 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | 워크플로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `OPS-01` | 외곽 사람 서명 Document Pre-Staging Gate (PDF·비정형 -> 7종 계약 파일 + SHA-256 봉투 정제 반입) | 구현·검증 완료 | `scripts/pre_staging_gate.py` | `CLI / 로컬 실행` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `OPS-02` | 시행일 버전 기준 팩(effective_from/effective_to: 법령·노임·제비율·세율·조례) 등록·갱신 및 만료 경고 | 구현·검증 완료 | `src/basisbook/ref_packs` | `CLI / 로컬 실행` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `OPS-03` | 공공 Open API 기준 데이터 동기화 및 references/ 저작권 4등급(저작권법 제7조·공공누리 제1유형) 위생 검증 | 구현·검증 완료 | `references/sync_references.py` | `ci.yml`<br>`pages.yml` | [`test_sync_references.py`](../../references/test_sync_references.py) |\n\n### A14. 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자 (`5`건 · 구현 `5` / 예정 `0`)\n\n- **소속 집단**: 운영 집단 2. 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영\n- **역할 요약**: Tier 0 Cloud Run 카나리/블루-그린 배포, 이중 서명 Git 태그 롤백(app-prod-*/infra-prod-*), 고아 과금 자원·비용 가드·거버넌스 감사\n\n```mermaid\nflowchart LR\n    ACT_A14[\"A14: 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자\"]\n    ITEM_OPS_04[\"OPS-04: Tier 0 Cloud Run 카나리(1→5→25→50→100%)·블루-그린(0% g…<br/>[구현 완료]\"]\n    MOD_A14_1[\"모듈<br/>scripts/report_workflow_incident.py\"]\n    EP_A14_1[\"deploy-cloudrun.yml\"]\n    EP_A14_2[\"rollout-control.yml\"]\n    ITEM_OPS_05[\"OPS-05: 서명 앱 태그(app-prod-*) 봉인, 10~20초 즉시 롤백 및 30분 카나리…<br/>[구현 완료]\"]\n    MOD_A14_2[\"모듈<br/>scripts/app_tag_rollback.py\"]\n    EP_A14_3[\"canary-watchdog.yml\"]\n    ITEM_OPS_06[\"OPS-06: 서명 인프라 태그(infra-prod-*) 봉인 및 격리 워크트리 terraform…<br/>[구현 완료]\"]\n    MOD_A14_3[\"모듈<br/>scripts/terraform_tag_rollback.py\"]\n    EP_A14_4[\"terraform-ref-rollback.yml\"]\n    ITEM_OPS_07[\"OPS-07: 라이브 Cloud Run 프로브·보안 헤더·고아 과금 자원 5종·월 $10 비용 가드…<br/>[구현 완료]\"]\n    MOD_A14_4[\"모듈<br/>scripts/check_deploy_status.py\"]\n    EP_A14_5[\"drift-check.yml\"]\n    EP_A14_6[\"cost.yml\"]\n    ITEM_OPS_08[\"OPS-08: 브랜치 보호·SPDX 라이선스/공급망·코드-유즈케이스 양방향 드리프트·온보딩 허브 거…<br/>[구현 완료]\"]\n    MOD_A14_5[\"모듈<br/>scripts/sync_use_cases.py\"]\n    EP_A14_7[\"ci.yml\"]\n    EP_A14_8[\"security.yml\"]\n    EP_A14_9[\"pages.yml\"]\n    ACT_A14 --> ITEM_OPS_04\n    ITEM_OPS_04 --> MOD_A14_1\n    MOD_A14_1 --> EP_A14_1\n    MOD_A14_1 --> EP_A14_2\n    ACT_A14 --> ITEM_OPS_05\n    ITEM_OPS_05 --> MOD_A14_2\n    MOD_A14_2 --> EP_A14_2\n    MOD_A14_2 --> EP_A14_3\n    ACT_A14 --> ITEM_OPS_06\n    ITEM_OPS_06 --> MOD_A14_3\n    MOD_A14_3 --> EP_A14_4\n    ACT_A14 --> ITEM_OPS_07\n    ITEM_OPS_07 --> MOD_A14_4\n    MOD_A14_4 --> EP_A14_5\n    MOD_A14_4 --> EP_A14_6\n    ACT_A14 --> ITEM_OPS_08\n    ITEM_OPS_08 --> MOD_A14_5\n    MOD_A14_5 --> EP_A14_7\n    MOD_A14_5 --> EP_A14_8\n    MOD_A14_5 --> EP_A14_9\n    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;\n    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;\n    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;\n    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;\n    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;\n    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;\n    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;\n    class ACT_A14 actorNode;\n    class ITEM_OPS_04,ITEM_OPS_05,ITEM_OPS_06,ITEM_OPS_07,ITEM_OPS_08 implemented;\n    class MOD_A14_1,MOD_A14_2,MOD_A14_3,MOD_A14_4,MOD_A14_5 moduleNode;\n    class EP_A14_1,EP_A14_2,EP_A14_3,EP_A14_4,EP_A14_5,EP_A14_6,EP_A14_7,EP_A14_8,EP_A14_9 routeNode;\n```\n\n| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | 워크플로 | 검증 테스트 |\n| :---: | :--- | :---: | :--- | :--- | :--- |\n| `OPS-04` | Tier 0 Cloud Run 카나리(1->5->25->50->100%)·블루-그린(0% green) 배포 승격 및 장애 보고 | 구현·검증 완료 | `scripts/report_workflow_incident.py` | `deploy-cloudrun.yml`<br>`rollout-control.yml` | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) |\n| `OPS-05` | 서명 앱 태그(app-prod-*) 봉인, 10~20초 즉시 롤백 및 30분 카나리 워치독 자동 롤백 | 구현·검증 완료 | `scripts/app_tag_rollback.py` | `rollout-control.yml`<br>`canary-watchdog.yml` | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) |\n| `OPS-06` | 서명 인프라 태그(infra-prod-*) 봉인 및 격리 워크트리 terraform plan/apply 안전 롤백 | 구현·검증 완료 | `scripts/terraform_tag_rollback.py` | `terraform-ref-rollback.yml` | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) |\n| `OPS-07` | 라이브 Cloud Run 프로브·보안 헤더·고아 과금 자원 5종·월 $10 비용 가드 일간 감사 | 구현·검증 완료 | `scripts/check_deploy_status.py` | `drift-check.yml`<br>`cost.yml` | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) |\n| `OPS-08` | 브랜치 보호·SPDX 라이선스/공급망·코드-유즈케이스 양방향 드리프트·온보딩 허브 거버넌스 검증 | 구현·검증 완료 | `scripts/sync_use_cases.py` | `ci.yml`<br>`security.yml`<br>`pages.yml` | [`test_sync_use_cases.py`](../../scripts/test_sync_use_cases.py) |",
      "mermaid_svg_paths": [
        "diagrams/mmd-d93ad0f51f38a118.svg",
        "diagrams/mmd-f60cb578ef0d7f7f.svg",
        "diagrams/mmd-c9a12d8242f68360.svg"
      ]
    },
    {
      "id": "complete-user-use-cases",
      "badge": "비즈니스 유즈케이스 명세 (UC-01~69)",
      "title": "15대 비즈니스 액터 · 69개 유즈케이스 완전 명세서 (15개 전문자격사 협업 · 개인정보 차단 포함)",
      "summary": "15대 비즈니스·커머스·감사·외부 전문자격사 액터의 69개 유즈케이스 사전조건·입력·흐름·예외차단·코드/API 1:1 추적 단일 정본.",
      "path": "docs/use-cases/00-complete-user-use-case-specification.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/use-cases/00-complete-user-use-case-specification.md",
      "markdown": "# `basisbook` 비즈니스 이용자 유즈케이스 완전 명세서 (`A01` ~ `A12` · `UC-01` ~ `UC-55`)\n\n<\!-- [왜] 호텔·사무/IT·시설·노무·건축/인허가·자금/보험·가치평가/세무/회계·감사/15개 전문자격사 12대 비즈니스 액터의 55개 유즈케이스와 차단 경계를 코드 구현 전 완전 명세해 기능 누락과 법적 경계 이탈을 막는다. -->\n<\!-- [동작] 12대 비즈니스 액터(A01~A12), 55개 유즈케이스(구현·검증 완료 20건 + 명세 확정 35건)와 코드·API 1:1 추적 표를 유지하며, 액터별 Mermaid 다이어그램(01-actor-use-case-diagrams.md) 및 분리된 운영 유즈케이스(docs/runbooks/ops-actor-use-case-diagrams.md)와 동기화한다. -->\n<\!-- [확인] docs/use-cases/catalog.json(55건 1:1 일치), make check-use-cases-and-ast, make check-onboarding-site, make check-docsync-ledger. -->\n<\!-- [한계] 내부 기준 데이터·플랫폼/SRE 운영 유즈케이스(A13~A14 · OPS-01~OPS-08)는 docs/runbooks/ops-use-cases.json과 ops-actor-use-case-diagrams.md로 물리 분리해 관리한다. -->\n\n> 정본 카탈로그: [`catalog.json`](catalog.json) · 액터별 Mermaid 다이어그램(13장): [`01-actor-use-case-diagrams.md`](01-actor-use-case-diagrams.md) · 요약 지도: [`README.md`](README.md) · 분리된 운영 유즈케이스(`A13`~`A14` · `OPS-01`~`08`): [`ops-actor-use-case-diagrams.md`](../runbooks/ops-actor-use-case-diagrams.md) · 확정 의사결정: [`ADR-0002`](../adr/0002-master-decisions-and-v3-architecture.md) · 36종 분류 다이어그램: [`16-full-expenditure-taxonomy-and-crawl-boundary.md`](16-full-expenditure-taxonomy-and-crawl-boundary.md)\n\n---\n\n## 1. 법적 경계 및 이용 전제 (모든 유즈케이스 공통)\n\n1. **참고용 시뮬레이션 원칙**: `basisbook`의 모든 가견적·예산 배분·노무·인허가·가치평가·세무·회계 산출물은 입력된 가정과 공표 기준일 데이터 팩을 바탕으로 계산한 **참고용 시뮬레이션 자료**이며 법적 효력을 갖지 않는다.\n2. **15개 국가 전문자격사·법정 등록업종 공동 의사결정 경계**: 최종 거래·신고·결산·고용·설계·인허가·점검·보험·금융 의사결정은 반드시 해당 분야 국가 전문자격사 및 법정 등록업종과 함께 검증·확정한다.\n   - 감정평가사 · 공인회계사 · 세무사 · 공인노무사 · 건축사 · 기술사 · 행정사 · 변호사 · 공인중개사 · 보험설계사/대리점/중개사/계리사/손해사정사 · 등록 금융상품/투자자문업자 · 소방시설관리업자/소방시설관리사 · 안전진단전문기관 · 전기안전관리자/기계설비유지관리자/승강기 안전검사기관 · 지정 특수건강진단기관/의사\n3. **입력 데이터 및 개인정보 원칙**: `PDF`·바이너리 오피스·`XML`·`HTML`은 앞단에서 차단하고 7종 계약 파일(`CSV`·`TSV`·`JSON`·`JSONL`·`YAML`·`Markdown`·`TXT`)과 **익명·법인 집계 데이터**만 수용한다. 주민등록번호·외국인등록번호·여권번호·야간작업 특수건강진단 결과(민감정보)·개인신용정보는 입구에서 즉시 차단한다(`UC-27`).\n4. **고영향 인공지능 및 금지 업무 경계**: 개인 단위 채용·인사평가·해고 판정, 개인 대출 심사(`인공지능 기본법 제2조 제4호 사목`), 법정 감정평가서·세무조정계산서·회계감사보고서·설계도서·법률의견서 작성 대체는 영구 비범위다.\n\n---\n\n## 2. 12대 비즈니스 액터 (`A01` ~ `A12`) · 55개 유즈케이스 확장 개요\n\n- 2027-01-01 `O4` 확정(비즈니스 대 운영 물리 분리)에 따라 기존 `8대 페르소나 · 28건`(`UC-01`~`UC-28`)을 **12대 비즈니스 액터(`A01`~`A12`) · 55건(`UC-01`~`UC-55`)**으로 확장하고, 내부 기준 데이터·플랫폼/SRE 운영 액터(`A13`~`A14` · `OPS-01`~`OPS-08`)는 [`docs/runbooks/ops-actor-use-case-diagrams.md`](../runbooks/ops-actor-use-case-diagrams.md)로 분리했습니다.\n- **액터별 전체 `Mermaid` 다이어그램 13장(총괄 1장 + `A01`~`A12` 상세 12장)**은 [`01-actor-use-case-diagrams.md`](01-actor-use-case-diagrams.md)에서 `catalog.json` 정본으로부터 자동 생성됩니다.\n- 아래 절은 초기 `UC-01`~`UC-28`의 상세 서술과 `UC-01`~`UC-55` 전체의 자동 동기화 코드·API 추적 표(5절)를 함께 제공합니다. (`UC-29`~`UC-55`의 상황·기대결과·코드 흐름 정본은 [`catalog.json`](catalog.json)과 [`01-actor-use-case-diagrams.md`](01-actor-use-case-diagrams.md)에서 관리합니다.)\n\n```text\n[도식 1] basisbook 8대 이용자 페르소나 -> 28개 유즈케이스 지도\n====================================================================\n[P1] 호텔 구매·객실·자재 담당자\n     -> UC-01 견적 단위/부가세/외화 정규화       [구현 완료]\n     -> UC-02 4종 가격 기준 시나리오 비교        [구현 완료]\n     -> UC-03 손실률·MOQ·3구간 가견적 적산       [구현 완료]\n     -> UC-04 성수기 외주 인력·경비·출처 부록    [구현 완료]\n     -> UC-06 단일 요청 최소 P0 / 여유 P1 분리   [구현 완료]\n     -> UC-15 PDF/XML/HTML 차단 · 7종 파싱       [구현 완료]\n\n[P2] 총지배인(GM) · 전사 구매요청자 · 예산 결재자\n     -> UC-05 무증빙 P0 남발 차단 (자동 P1 강등) [구현 완료]\n     -> UC-07 P0 예산 적자 경보 및 P1 중단       [구현 완료]\n     -> UC-08 잔여 예산 다중 선택 배낭 최적화    [구현 완료]\n     -> UC-13 USALI 12판 월간 운영 가견적        [구현 완료]\n     -> UC-14 2026 등급보류·레지오넬라·내용연수  [구현 완료]\n     -> UC-16 전사 36종(OPEX/CAPEX) 자동 분류    [구현 완료]\n\n[P3] 컨시어지 · 제휴 상품 기획자\n     -> UC-12 고객군별 주변 식당·액티비티 패키지 [2차 예정]\n     -> UC-17 비정형 웹 URL -> 격리 크롤러 경계  [구현 완료]\n\n[P4] 인사 · 노무 · 현장 인력 관리자\n     -> UC-23 2026~33 연금·통상임금·8단계 임계치 [2차 예정]\n     -> UC-24 4조3교대·E-9·건설일용·불법파견점검 [2차 예정]\n\n[P5] 시설관리(FM) · 안전·에너지 관리자\n     -> UC-18 연면적/층수 기반 6대+ 법정 P0 원가 [2차 예정]\n     -> UC-19 ISO 55001 설비대장·15~30년 LCC     [2차 예정]\n\n[P6] 신축 · 리모델링 · 실내건축 PM · 개발 담당자\n     -> UC-09 2026 공표 노임 실내건축 일위대가   [구현 완료]\n     -> UC-10 조달청 제비율·휴업손실 통합 비교   [구현 완료]\n     -> UC-20 신축10/리모5 인허가·3단 총사업비   [2차 예정]\n     -> UC-21 지자체 조례·위반건축·기금융자·상가 [2차 예정]\n\n[P7] 소유주 · 자산운용 · 재무 · 회계 · 세무 담당자\n     -> UC-22 다중 가치평가(9종)·러시모어·리파이 [3차 예정]\n     -> UC-25 2026 한국 5대 세목·6분기 취득세    [3차 예정]\n     -> UC-26 K-IFRS 8종 이중원장·1118 MPM 공시  [3차 예정]\n\n[P8] 감사 · 보안/개인정보 책임자 · 15개 국가 전문자격사 협업자\n     -> UC-11 환각 수치·만료·예산·타테넌트 차단  [구현 완료]\n     -> UC-27 개인정보·신용정보·국외이전 차단    [P0 예정]\n     -> UC-28 면책 봉투·금지명칭·15업역 핸드오프 [P0 예정]\n====================================================================\n현황 요약: 총 28건 = 구현·검증 완료 16건 | P0 우선 2건 | 2차 7건 | 3차 3건\n```\n\n---\n\n## 3. 영역별 유즈케이스 상세 명세 (`UC-01` ~ `UC-28`)\n\n### 영역 A. 호텔 조달 · 운영 가견적 (`USALI 12판`) — `UC-01 ~ UC-04, UC-13`\n\n#### `UC-01` 서로 다른 조건의 거래처 견적서(박스·부가세 포함·외화)를 한 기준으로 통일하기 `[구현·검증 완료]`\n- **주 행위자**: 호텔 구매 담당자 (`P1`)\n- **사전 조건**: 품목별 기본 단위(`EA`, `m2`, `hour` 등), 부가세율, 외화 기준 환율 정책(`PricingPolicy`)이 설정되어 있다.\n- **입력(In)**: 7종 허용 파일 또는 API JSON으로 제출된 거래처별 원시 단가 후보(포장 수량, 부가세 포함 여부, 통화 코드, 원본 파일 좌표).\n- **정상 흐름**:\n  1. 정책 유효성(음수 세율·비정상 환율 여부)을 검사한다.\n  2. 박스 수량으로 나누고, 부가세 포함 단가는 `1 + vat_rate`로 나누어 별도 단가로 맞추며, 외화는 명시된 환율을 곱해 원화(`KRW`) 기본 단위로 `Decimal` 정규화한다.\n  3. 원본 파일 SHA-256과 행·줄·JSON Pointer 좌표를 모든 정규화 단가에 유지한다.\n- **예외 · 차단 흐름**: 환율 미기재 외화 또는 환산표가 없는 이종 단위는 임의 추측 없이 비교 불일치 사유 코드와 함께 제외한다.\n- **산출물(Out)**: 정규화 단가 목록 및 제외 사유 보고.\n- **협업 전문자격사**: 없음(사내 구매 검토; 대규모 수입 계약은 관세사·변호사 검토).\n\n#### `UC-02` 4가지 가격 결정 기준(최저가·절사평균·최근 실거래가·표준단가표)으로 가견적 비교하기 `[구현·검증 완료]`\n- **주 행위자**: 구매 팀장 · 의사결정자 (`P1`)\n- **사전 조건**: 동일 품목군에 2개 이상의 정규화 단가 후보가 존재한다.\n- **입력(In)**: 품목 요청 목록, 기준안 가격 전략(예: 최저가), 비교안 가격 전략(예: 최근 실거래가 또는 절사평균).\n- **정상 흐름**:\n  1. 4종 전략(`LOWEST`, `TRIMMED_MEAN`, `LATEST_ACTUAL`, `STANDARD_RATE_TABLE`) 중 지정된 두 정책으로 각각 독립 가견적을 계산한다.\n  2. 품목별 단가 차액(원), 소계 차액(원), 총액 증감률(%)을 대조표로 산출한다.\n- **예외 · 차단 흐름**: 선택한 전략에 해당하는 근거 단가가 없으면 임의 대체하지 않고 미근거 승인 대기 플래그를 켠다.\n- **산출물(Out)**: 2개 기준안 비교표(JSON 및 마크다운).\n- **협업 전문자격사**: 없음(사내 결재).\n\n#### `UC-03` 자재 손실률과 최소 발주 수량(MOQ)을 반영해 3구간(하한·기준·상한) 가견적 뽑기 `[구현·검증 완료]`\n- **주 행위자**: 객실 · 자재 담당자 (`P1`)\n- **사전 조건**: 요청 수량, 시공·파손 손실률(%), 거래처 최소 발주 수량(MOQ), 간접비·이윤·절사 규칙이 입력되어 있다.\n- **입력(In)**: 품목 요청 목록 및 후보 단가 집합.\n- **정상 흐름**:\n  1. 요청 수량에 손실률을 곱해 올림한 뒤 MOQ와 비교해 큰 값을 실제 발주 수량으로 확정한다.\n  2. 후보 단가의 최솟값·선택값·최댓값 기준으로 하한/기준/상한 3구간 소계를 `Decimal` 원 단위로 적산한다.\n  3. 간접노무비·관리비·이윤·부가가치세·천원 절사를 거쳐 입력 단가 대비 산술 반올림 오차 0원 총액을 확정한다.\n- **예외 · 차단 흐름**: 음수 수량·음수 손실률·0 이하 MOQ 입력 시 즉시 `ValueError`로 거부한다.\n- **산출물(Out)**: 3구간 가견적 총액표 및 결정론적 입력-결과 해시.\n- **협업 전문자격사**: 없음(사내 발주 검토).\n\n#### `UC-04` 성수기 하우스키핑 외주 인력·경비 가견적과 출처 부록 자동 생성 `[구현·검증 완료]`\n- **주 행위자**: 객실 · 인사 담당자 (`P1`)\n- **사전 조건**: 재료비·노무비·경비 구분과 거래처 출처 문서 메타데이터가 준비되어 있다.\n- **입력(In)**: 성수기 객실 정비 인력·운송·세탁 경비 항목 목록 및 7종 파일 출처.\n- **정상 흐름**:\n  1. 항목 유형(재료·노무·경비)별로 소계를 분리 적산한다.\n  2. 본문 모든 금액에 원본 파일명·해시·좌표를 1:1 매핑한 출처 부록 마크다운을 자동 생성한다.\n- **예외 · 차단 흐름**: 출처 좌표가 누락된 단가는 승인 대기 경고를 부착한다. (향후 `UC-24`와 연계해 외주 하우스키핑 위장도급·불법파견 체크리스트를 병기한다.)\n- **산출물(Out)**: 품목별 가견적표 + 출처 부록 마크다운 보고서.\n- **협업 전문자격사**: 공인노무사(외주 도급 계약 적법성 검토).\n\n#### `UC-13` 성급(1~5성)·객실 수·점유율 기반 `USALI 12판` 월간 운영 가견적 뽑기 `[구현·검증 완료 · Schedule 10/11 확장 예정]`\n- **주 행위자**: 총지배인 · 재무·객실 팀장 (`P2`)\n- **사전 조건**: 호텔 프로필(성급 1~5성, 객실 수, 예상 점유율, 평균객실단가, 세탁 방식, 시급)이 입력된다.\n- **입력(In)**: `HotelPropertyProfile` 익명 집계 입력.\n- **정상 흐름**:\n  1. 2026년 최저시급(`10,320원`) 미만 입력을 검증하고, 사업주 4대보험(국민연금 `4.75%`·건강 `3.595%`·장기요양 `0.4724%`·고용·숙박업 산재 `0.86%`)과 퇴직급여 충당금을 합산한다.\n  2. 성급별 하우스키핑 생산성과 3교대 프런트 야간 `50%` 가산, 린넨 목표 `3~5 PAR` 부족분(`P0`)과 마모 교체분(`P1`)을 산출한다.\n  3. `USALI 12판` 부서별 손익(`Rooms`, `F&B`, `POM`, `EWW`, `A&G`, `IT`, `S&M`, `FF&E Reserve 4%`)과 `RevPAR`·`CPOR`·`GOP`·`GOPPAR`를 계산한다.\n  4. *(2차 보강 예정)* `Schedule 10`(위탁경영수수료)·`Schedule 11`(비운영세금·보험·임차료)·`Schedule 1-1/15/16` 및 일회성 표식(`is_non_recurring`), `AnnualStabilizedNoiAdapter`를 연결해 가치평가(`UC-22`)의 순영업소득(`NOI`) 과대계상을 차단한다.\n- **예외 · 차단 흐름**: 법정 최저임금 미만 시급 입력 시 즉시 `ValueError`로 차단한다.\n- **산출물(Out)**: `USALI 12판` 월간 운영 가견적 보고서 및 벤치마크 이탈 경고.\n- **협업 전문자격사**: 공인회계사(재무제표 결산) · 공인노무사(근로조건·임금 설계).\n\n---\n\n### 영역 B. 전사 36종 지출 분류 · `P0`/`P1` 배낭 예산 최적화 — `UC-05 ~ UC-08, UC-16`\n\n#### `UC-05` 증빙 없는 `P0` 요청을 자동 `P1` 강등해 남발 차단하기 `[구현·검증 완료]`\n- **주 행위자**: 총지배인 · 예산 결재자 (`P2`)\n- **사전 조건**: 구매 요청에 희망 우선순위(`P0`/`P1`/`P2`), 법정·안전·판매중단·계약 사유 코드, 증빙 요약이 제출된다.\n- **입력(In)**: 복수 부서의 구매·리모델링 예산 요청 목록.\n- **정상 흐름**: 객관적 `P0` 사유와 유효 증빙(최소 길이 및 향후 구조화 `SHA-256`·만기일·계측값)이 모두 있는 항목만 `CONFIRMED_P0`로 확정한다.\n- **예외 · 차단 흐름**: 사유 또는 증빙이 누락된 `P0` 요청은 `DOWNGRADED_UNVERIFIED_P0` 경고와 함께 자동 `P1`으로 강등하고 필수 증빙 체크리스트를 반환한다.\n- **산출물(Out)**: 검증된 `P0` 목록, 자동 강등 목록, 보완 증빙 체크리스트.\n- **협업 전문자격사**: 해당 없음(사내 내부통제).\n\n#### `UC-06` 단일 요청을 최소 필수 수량(`P0`)과 여유·업그레이드(`P1`)로 분리하기 `[구현·검증 완료]`\n- **주 행위자**: 객실 · 구매 담당자 (`P1`)\n- **사전 조건**: 하나의 요청 항목에 최소 필수 옵션(`minimum_mandatory_option`)과 추가 수량/상위 등급 옵션(`discretionary_options`)이 정의되어 있다.\n- **입력(In)**: 예) 타월 500장 요청(운영 유지 최소 200장 `P0` + 여유 300장 `P1`).\n- **정상 흐름**: 최소 200장 비용만 `P0` 예산에 선배정하고, 나머지 300장의 증분 비용과 증분 가치를 `P1` 배낭 후보로 분리 투입한다.\n- **예외 · 차단 흐름**: 추가 옵션 금액이 최소 필수 옵션보다 작거나 음수 증분인 모순 입력은 즉시 거부한다.\n- **산출물(Out)**: 최소 `P0` 확정분 + 잔여 예산 경쟁 대상 `P1` 증분 후보.\n- **협업 전문자격사**: 해당 없음.\n\n#### `UC-07` 검증된 `P0` 합계가 예산을 넘는 적자 비상 상황 경보 및 `P1` 중단하기 `[구현·검증 완료]`\n- **주 행위자**: 시설팀 · 총지배인 (`P2`)\n- **사전 조건**: 가용 예산 상한(`total_budget_krw`)과 검증된 `P0` 목록이 존재한다.\n- **입력(In)**: 가용 예산보다 큰 검증 `P0` 필수 지출 목록.\n- **정상 흐름**: 검증된 `P0` 총합에서 가용 예산을 뺀 정확한 적자 금액(`mandatory_deficit_krw`)을 계산한다.\n- **예외 · 차단 흐름**: `is_mandatory_budget_deficit=True`, `requires_human_approval=True`를 반환하고 모든 `P1`/`P2` 배낭 선택을 즉시 중단해 예산 초과 집행을 막는다.\n- **산출물(Out)**: 적자 경보 보고서 및 증액 결재 요청 요약.\n- **협업 전문자격사**: 해당 없음(경영진 예산 승인).\n\n#### `UC-08` 잔여 예산에서 대체 옵션(표준 대 프리미엄) 다중 선택 배낭 최적화 `[구현·검증 완료 · 버킷 상한 보강 예정]`\n- **주 행위자**: 총지배인 · 예산 결재자 (`P2`)\n- **사전 조건**: `P0` 선배정 후 잔여 예산이 0원 이상이며, `P1`·`P2` 후보와 각 항목별 상호배타 대체 옵션(최대 1개 선택)이 존재한다.\n- **입력(In)**: 단기 `OPEX` 잔여 예산, 버킷 단위, 4축 가치 점수(재무 기여·고객군 영향·성수기 임박도·공급 위험도), 불확실성 패널티.\n- **정상 흐름**: 다중 선택 배낭 동적 계획법(MCKP DP)으로 잔여 예산을 1원도 넘기지 않으면서 총 가치를 최대화하는 조합과 보류 항목 사유를 산출한다.\n- **예외 · 차단 흐름**: *(P0 보강 예정)* `budget / bucket > 50,000` 메모리 고갈(OOM DoS) 입력은 차단하고, 다년 `CAPEX`/`LCC` 투자는 단기 배낭에서 분리해 `NPV`/`IRR`/`Yield on Cost` 순위 모델(`UC-19`)로 라우팅한다.\n- **산출물(Out)**: 최적 채택 조합, 보류 목록, 잔여 예산, 결정론적 해시.\n- **협업 전문자격사**: 해당 없음.\n\n#### `UC-16` 전사 36종 지출(호텔·사무/IT·주변 액티비티·금융상품 `OPEX` 대 실내건축 10대 공종 `CAPEX`) 자동 분리 `[구현·검증 완료 · 3트랙 자본화 보강 예정]`\n- **주 행위자**: 전사 구매요청자 · 재무·시설 결재자 (`P2`)\n- **사전 조건**: 36종 표준 지출 사전(`USALI 12판`·`K-IFRS`·`ITAM/FinOps`·`보험업법`·`KCS`/조달청)이 적재되어 있다.\n- **입력(In)**: 혼합 구매·공사·구독·보험 요청 배치(`RawPurchaseRequest` 목록).\n- **정상 흐름**:\n  1. 각 요청을 트랙 A 일상 운영(`OPEX` 26종: 호텔 8·사무/IT 7·주변 액티비티 5·금융/보험 6)과 트랙 B 실내건축·리모델링(`CAPEX` 10대 공종)으로 분리한다.\n  2. *(2차 보강 예정)* 계약 의무 `FF&E Reserve`를 별도 제3트랙으로 분리하고, 단순 부분문자열 오분류를 방지한다.\n  3. 트랙별 결재선(부서·IT FinOps·재무·시설위원회·이사회)을 지정하고 트랙별 배낭 입력으로 변환한다.\n- **예외 · 차단 흐름**: 분류 불가 항목은 보수적 수동 검토 큐로 보내고, 미증빙 `P0`는 자동 `P1` 강등한다.\n- **산출물(Out)**: 트랙별 분리 집계표, 강등 건수, 결재선 지정 보고서.\n- **협업 전문자격사**: 공인회계사·세무사(자본적지출 대 수익적지출 회계·세무 경계), 보험·금융 등록 전문가(보험·금융상품 비교 경계).\n\n---\n\n### 영역 C. 시설관리(`FM`) · 생애주기비용(`LCC`) · 고용·노무(`Labor/HR`) — `UC-18, UC-19, UC-23, UC-24`\n\n#### `UC-18` 연면적·층수·준공연도·설비 기반 6대+ 법정 안전점검 의무 판정 및 `P0` 바닥원가 산출 `[명세 확정 · 2차 구현 예정]`\n- **주 행위자**: 시설관리(FM) · 안전·에너지 관리자 (`P5`)\n- **사전 조건**: 건물 제원(연면적, 층수, 준공연도, 수전용량, 냉각탑 수, 승강기 대수, 가스·보일러·스프링클러 유무)과 법정 안전 기준 팩이 입력되어 있다.\n- **입력(In)**: 건물·설비 제원 JSON/YAML/CSV(익명·물리 자산 데이터).\n- **정상 흐름**:\n  1. `시설물안전법`(연면적 5,000m2 이상 안전점검·정밀안전진단), `소방시설법`(자체점검·방염·스프링클러), `전기안전관리법`(수전용량별 선임/대행), `기계설비법`(유지관리자·성능점검), `승강기 안전관리법`(정기검사), `감염병예방법`(냉각탑 레지오넬라), `도시가스사업법` 의무 여부를 자동 판정한다.\n  2. 연간 필수 점검·선임·유지보수 `P0` 바닥원가와 법정 점검 주기 캘린더를 산출한다.\n- **예외 · 차단 흐름**: 연면적·설비 핵심 제원이 누락되면 임의 면제로 판정하지 않고 `INSUFFICIENT_BUILDING_DATA` 보류 경고를 반환한다.\n- **산출물(Out)**: 법정 의무 매트릭스, 연간 `P0` 시설 바닥원가표, 배낭 최적화용 `P0` 항목 목록.\n- **협업 전문자격사**: 소방시설관리업자·소방시설관리사, 안전진단전문기관, 전기안전관리자·기계설비유지관리자·승강기 안전검사기관, 기술사.\n\n#### `UC-19` `ISO 41001/55001/15686-5` 기반 설비 대장 및 15~30년 생애주기비용(`LCC`) 수리 대 교체 시뮬레이션 `[명세 확정 · 2차 구현 예정]`\n- **주 행위자**: 시설관리(FM) 관리자 · 자산운용 담당자 (`P5`, `P7`)\n- **사전 조건**: 주요 설비(냉동기·보일러·승강기·변압기·배관 등) 대장, 잔존 수명, 연간 정비비·에너지비·교체 투자비·할인율이 입력되어 있다.\n- **입력(In)**: 설비 대장 CSV/YAML/JSON 및 할인율·물가상승률 가정.\n- **정상 흐름**:\n  1. `ISO 15686-5` 생애주기비용 산식으로 `현행 유지(수리)` 대 `선제 교체(고효율 설비)` 대 `단계 리트로핏` 시나리오의 순현재가치(`NPV`)와 연간등가비용(`EUAC`)을 계산한다.\n  2. 단기 `OPEX` 배낭(`UC-08`)과 분리된 다년 `CAPEX` 투자 순위(`NPV`/`IRR`/`Yield on Cost`)를 제시한다.\n  3. 읽기 전용 포트로 기존 `CMMS`/`BEMS`에서 내보낸 7종 집계 파일을 수용한다.\n- **예외 · 차단 흐름**: 할인율 0% 이하 또는 내용연수 0년 이하 입력 시 즉시 차단한다.\n- **산출물(Out)**: 15~30년 `LCC` 현금흐름표, `NPV`/`EUAC` 비교표, 연도별 `FF&E`/`CAPEX` 적립 권고안.\n- **협업 전문자격사**: 기술사(설비 수명·에너지 진단), 공인회계사(구성요소 감가상각 반영).\n\n#### `UC-23` 2026~2033 국민연금 인상·통상임금·8단계 규모 임계치 반영 익명 집계 노무비 시뮬레이션 `[명세 확정 · 2차 구현 예정]`\n- **주 행위자**: 인사 · 노무 · 현장 인력 관리자 (`P4`)\n- **사전 조건**: 개인식별정보가 제거된 직군·교대·급여 구간별 **익명 집계 인력 계획**과 기준 연도(`2026~2033`)가 입력되어 있다.\n- **입력(In)**: 익명 직군별 인원수, 기본급, 정기상여금(재직·일수 조건부 포함), 연장/야간/휴일 시간, 총 상시근로자 수. (개인 성명·주민번호·건강정보 컬럼 존재 시 `UC-27`에서 즉시 차단.)\n- **정상 흐름**:\n  1. `2024.12.19` 대법원 전원합의체 통상임금 판결(고정성 폐기)에 따라 재직·일수 조건부 정기상여금을 통상임금 4계층에 반영해 연장·야간·연차수당을 재계산한다.\n  2. `국민연금법` 부칙에 따른 2026~2033년 사업주 부담률 자동 인상(`4.75% -> 6.50%`, 연 `+0.25%p`)과 기준소득월액 상한(`2026 상반기 637만 / 하반기 659만 원`)을 적용한다.\n  3. **8단계 상시근로자 임계치(`5 / 10 / 30 / 50 / 100 / 150 / 200 / 300`명)**를 판정해 5인 미만 가산수당 미적용, 5인 이상 중대재해처벌법·연차·관공서 공휴일 15일, 10인 취업규칙, 30인 노사협의회, 50인 숙박업 안전보건관리책임자·안전관리자·장애인 의무고용(`3.1%`), 100인 산업안전보건위원회·장애인고용부담금 5구간(`1,295,000 ~ 2,156,880원`), 150인 고용보험료율 경계, 200인 숙박업 우선지원대상기업 경계, 300인 전담 선임을 자동 계산·경고한다.\n- **예외 · 차단 흐름**: 개인 단위 성명·주민등록번호·건강정보 컬럼이나 최저시급(`10,320원`) 미만 입력 시 즉시 `HTTP 422` 차단한다.\n- **산출물(Out)**: 연도별(2026~2033) 총노무비 시뮬레이션표, 8단계 규모 임계치 경보 및 장애인부담금 추정표.\n- **협업 전문자격사**: 공인노무사(임금체계·취업규칙·통상임금 확정), 세무사(원천징수 신고).\n\n#### `UC-24` 4조3교대·E-9 외국인근로자·건설일용·외주 위장도급/불법파견 리스크 점검 `[명세 확정 · 2차 구현 예정]`\n- **주 행위자**: 인사 · 노무 · 현장 인력 관리자 (`P4`)\n- **사전 조건**: 24시간 포스트 수, 교대 방식, 외국인근로자(E-9) 배치 계획, 단기/건설 일용직 투입 일수, 외주 도급 구조가 익명 집계 형태로 입력되어 있다.\n- **입력(In)**: 교대 편성표(익명), E-9 허용 권역·직종(청소·주방보조·음식서비스), 일용직 일당·월 투입일수, 민간 공사 예정금액.\n- **정상 흐름**:\n  1. 24시간 상시 포스트당 법정 예비인력(`4.75명`), 야간 8시간 교대 시 법정 휴게 1시간(`근로기준법 제54조`), 야간작업 특수건강진단 비용 예산(`산업안전보건법 제130조`, 개인 진단결과 미수집)을 반영한다.\n  2. E-9 직접 고용 인력을 상시근로자 수에 합산하고 출국만기·귀국비용보험 등 법정 부대비용을 가산한다.\n  3. 건설·연회 일용직의 월 8일 이상 4대보험 강제 전환, `일용근로소득 원천징수`(1일 `15만 원` 공제, 지방 포함 `2.97%`, 합산 지급 시 소액부징수 판정), 민간 `50억 원 이상`(공공 `1억 원 이상`) 건설근로자 퇴직공제(`2026-04-01` `8,700원/일`)를 분기 계산한다.\n  4. 하우스키핑·시설 외주 시 지휘·명령 혼재 여부를 체크리스트로 진단해 `파견법` 위장도급·불법파견 위험 경고를 출력한다.\n- **예외 · 차단 흐름**: 개인별 건강진단 결과나 외국인등록번호가 포함되면 `UC-27`에서 즉시 차단한다.\n- **산출물(Out)**: 교대 인원·인건비 산출표, 일용직 세무/4대보험 분기표, 외주 적법성 사전 점검표.\n- **협업 전문자격사**: 공인노무사(도급·파견 적법성, E-9 고용허가), 지정 특수건강진단기관·의사(야간작업 건강진단 판정), 변호사(파견법 분쟁 예방).\n\n---\n\n### 영역 D. 실내건축 `CAPEX` · 신축·리모델링 인허가 · 지자체 조례 — `UC-09, UC-10, UC-20, UC-21`\n\n#### `UC-09` 2026 공표 노임 + 영업중 할증으로 `m2`당 실내건축 일위대가 산출 `[구현·검증 완료 · 6직종/면허예외 보강 예정]`\n- **주 행위자**: 시설 · 실내건축 PM (`P6`)\n- **사전 조건**: 대한건설협회 공표 시중노임단가(공표일 명시)와 공종별 자재·노무 품·경비 레시피가 준비되어 있다.\n- **입력(In)**: 실내건축 공종 레시피(자재·노무 품·장비 경비·영업중 할증률·공사 예정금액).\n- **정상 흐름**:\n  1. 공표 노임단가(현재 5직종 + 향후 누락 6직종: 전기·배관·덕트·유리·소방·목공 추가)와 할증률을 적용해 `m2`당 일위대가(`UnitPriceCandidate`)를 산출한다.\n  2. *(2차 보강 예정)* `건설산업기본법 시행령 제8조` 경미한 공사 면허 예외(종합 `5,000만 원`·전문 `1,500만 원` 미만, 단 가스·철강·삭도·승강기·궤도·난방 6대 안전공종 제외, 분할발주 합산 및 무등록 하도급 차단) 경보를 병기한다.\n- **예외 · 차단 흐름**: 미검증 자체 품셈은 `requires_human_approval=True`를 강제하며, 모든 공사 가견적에 `AACE Class 4~5` 정밀도 한계를 고정 표기한다.\n- **산출물(Out)**: 공종별 일위대가표 및 면허 예외 검토 경고.\n- **협업 전문자격사**: 건축사 · 기술사(실시설계 및 물량 확정).\n\n#### `UC-10` 조달청 제비율 + 휴업 객실 기회비용 반영 리모델링 통합 예산 비교 `[구현·검증 완료 · 2025 산안비/산재 보정 예정]`\n- **주 행위자**: 호텔 대표 · 리모델링 PM (`P6`)\n- **사전 조건**: 공종별 직접공사비와 공사 기간, 폐쇄 객실 수, 객실 공헌이익 정보가 입력되어 있다.\n- **입력(In)**: 부분 리프레시 대 전면 리모델링 2개 이상의 시나리오 입력.\n- **정상 흐름**:\n  1. 조달청 제비율(간접노무비·사회보험료·산업안전보건관리비·일반관리비·재료비 제외 이윤·부가가치세)을 분리 적산한다.\n  2. *(P0/2차 보정 예정)* 2024년 구 산안비(`2.93%`)를 2025년 개정 건축공사 기준(`2,000만 원 미만` 미계상 / `5억 미만 3.11%` / `5~50억 2.28% + 4,325,000원` / `50억+ 2.37%`)으로 교체하고, 건설 산재(`3.56%`)·고용·민간 `50억+` 퇴직공제·31일 미만 임계치·소규모 일반관리비 상한(`8%/6.5%`)을 반영한다.\n  3. 휴업 객실 손실을 단순 총매출이 아닌 변동비 차감 **공헌이익 기준**으로 합산해 시나리오별 통합 예산을 비교한다.\n- **예외 · 차단 흐름**: 음수 공사비 또는 비정상 요율 입력 시 차단한다.\n- **산출물(Out)**: 직접·간접 공사비 + 휴업 기회비용 통합 비교표.\n- **협업 전문자격사**: 건축사 · 기술사 · 공인회계사.\n\n#### `UC-20` 신축 10단계 · 리모델링 5분기 인허가 절차 및 3단 총사업비 산출 `[명세 확정 · 2차 구현 예정]`\n- **주 행위자**: 신축 · 리모델링 · 개발 PM (`P6`)\n- **사전 조건**: 사업 유형(신축 / 증축 / 대수선 / 용도변경 / 단순 실내 리모델링), 연면적, 용도지역, 자금 조달 구조(브리지 대출 금리·기간)가 입력되어 있다.\n- **입력(In)**: 개발·리모델링 프로젝트 프로필 YAML/JSON.\n- **정상 흐름**:\n  1. 사업 유형에 따라 신축 10단계(입지·건축심의·영향평가·건축허가·착공·사용승인·관광숙박업 등록·등급심사 등) 또는 리모델링 5분기(단순 인테리어 / 대수선 / 증축 / 상위군 용도변경 내진·소방 소급 / 해체허가·감리) 인허가 체크리스트와 예상 소요일정을 생성한다.\n  2. **3단 총사업비 가견적**을 분리 산출한다: `① 직·간접 공사비` + `② 인허가 설계·감리·영향평가 용역비 및 법정 부담금` + `③ 착공 전 인허가 6~18개월 브리지 대출 이자 및 공헌이익 휴업손실`.\n- **예외 · 차단 흐름**: 상위군 용도변경(예: 오피스 -> 호텔) 시 내진·소방 소급 보강 비용 누락을 자동 경고한다.\n- **산출물(Out)**: 단계별 인허가 로드맵, 3단 총사업비 산출표, 필수 용역·부담금 목록.\n- **협업 전문자격사**: 건축사(인허가·설계·감리), 기술사(구조·소방·교통·지하안전), 행정사(관광숙박업 등록 등 인허가 절차).\n\n#### `UC-21` 지자체 연도 고시 조례 팩 적용 + 위반건축·생활숙박시설·기금융자·상가 임대차 실사 `[명세 확정 · 2차 구현 예정]`\n- **주 행위자**: 개발 PM · 소유주 · 인수 실사 담당자 (`P6`, `P7`)\n- **사전 조건**: 대상 부지의 시·군·구 코드, 연도별 지자체 조례 데이터 팩(5대 핵심 권역: 서울·부산·제주·강원·경기 우선), 학교 거리, 기존 건물 적법성 여부가 입력되어 있다.\n- **입력(In)**: 부지·건물 위치 및 조례 변수 JSON/YAML, 상가 임대 조건(보증금·월차임), 자금조달 옵션.\n- **정상 흐름**:\n  1. 지자체 연도 고시 단가 팩으로 `하수도원인자부담금`(1일 오수 `10m3` 이상 증가 시, 관광호텔 `0.01 m3/m2·일` 원단위), `부설주차장`(서울·부산 `134m2` / 제주 동 `150m2` + 기계식 `50%` 상한 / 전국 `200m2`), `과밀부담금`(서울 복합건물 한정, 2026 표준건축비 `2,392,000원/m2`), `교육환경보호구역`(출입문 `50m` 절대금지 / 경계 `200m` 위원회 심의), `ZEB 5등급`(1,000m2 이상 신축·증축 인허가 한정), `미술작품`(10,000m2+)을 계산·판정한다.\n  2. 기존 건물 인수·전환 시 `건축법 제80조` 위반건축물 이행강제금(영리·50m2+ 최대 100% 가중, 연 2회)과 생활숙박시설 2025-09-30 사전 신청 여부·2027년 말 유예 종료 실사 경고를 산출한다.\n  3. 호텔 내 임차 상가(F&B·스파·리테일)에 `상가건물 임대차보호법` 지역별 환산보증금(`9억/6.9억/5.4억/3.7억`)을 적용해 5% 증액 상한 적용 여부와 강행 규정(10년 갱신권·권리금)을 구분한다.\n  4. `관광진흥개발기금` 2026 시설자금 우대융자(`1.25%p` 우대, 신축 최대 `150~300억`·개보수 `80억`) 적용 시 금융비용 절감 시나리오를 비교한다.\n- **예외 · 차단 흐름**: 미등록 시·군 코드는 서울 등 타 지역 단가로 절대 대체하지 않고 `Fail-Closed` 미검증 밴드로 차단한다. 학교 출입문 `50m` 이내는 즉시 불가 경보를 반환한다.\n- **산출물(Out)**: 지자체 조례 부담금·주차·입지 판정표, 실사 리스크 보고서, 기금융자 비교표.\n- **협업 전문자격사**: 건축사 · 기술사 · 행정사 · 변호사(상가 임대차·위반건축물) · 공인중개사(부동산 거래 실사).\n\n---\n\n### 영역 E. 다중 자산 가치평가 · 한국 5대 세목 · `K-IFRS` 회계 브리지 — `UC-22, UC-25, UC-26`\n\n#### `UC-22` 다중 가치평가 시뮬레이션(`Tier 1` 5종 + `Tier 2` 4종)·러시모어 분리·리파이낸싱 검증 `[명세 확정 · 3차 구현 예정]`\n- **주 행위자**: 소유주 · 자산운용 · 투자심의 담당자 (`P7`)\n- **사전 조건**: 안정화 연간 `NOI`(`UC-13` `AnnualStabilizedNoiAdapter` 출력), 시장 비교사례, 할인율·환원이율, 부채 조건이 입력되어 있다.\n- **입력(In)**: 10개년 운영 가정, 비교 거래사례(7종 파일), 평가 목적 모드(시장가치 / `K-IFRS 1113` / `K-IFRS 1036`), 대출 조건.\n- **정상 흐름**:\n  1. `Tier 1` 필수 5종(10년 `DCF` · 직접환원법 · 거래사례비교법 · 러시모어 가치분리[계속기업 대 순수 부동산] · 최유효이용 바닥가)을 상시 산출하고, 목적에 따라 `Tier 2` 4종(원가법·개발법·공시지가기준법·`EV/EBITDA(R)`)을 병렬 산출한다(`Tier 3` `GRM`/`GIM`·엘우드·잔여법은 호텔 코어 제외).\n  2. 평가 목적 3모드(시장가치 10년·매도비용 포함 / `K-IFRS 1113` 매도비용 0% / `K-IFRS 1036` 5년·세전·성능향상 CAPEX 차단)를 엄격히 분리한다.\n  3. 리파이낸싱 3중 제약(`LTV` · `DSCR` · `Debt Yield`)으로 최대 조달 가능 대출 한도를 계산한다.\n- **예외 · 차단 흐름**: 출력 문구에 `감정평가서`·`감정평가액` 등 금지 명칭이 포함되면 `UC-28` 게이트에서 즉시 차단한다. 보유세는 외생 공시가격으로만 단방향 주입해 순환참조를 막는다.\n- **산출물(Out)**: 다중 가치평가 참고 시뮬레이션 밴드, 민감도 표(할인율 × 출구환원이율), 리파이낸싱 한도표.\n- **협업 전문자격사**: 감정평가사(법정 감정평가), 공인회계사(공정가치·손상 감사), 등록 금융상품/투자자문업자(자금조달·투자 자문).\n\n#### `UC-25` 2026 한국 5대 세목 시뮬레이션 (법인세·6분기 취득세·보유세·부가세·특례) `[명세 확정 · 3차 구현 예정]`\n- **주 행위자**: 소유주 · 재무 · 세무 담당자 (`P7`)\n- **사전 조건**: 법인 유형(일반 / 소규모 부동산임대 / 리츠·부동산펀드·PFV), 취득 유형·지역, 공시가격, 매출·매입 구조가 입력되어 있다.\n- **입력(In)**: 법인·거래·보유·매출 집계 입력(개인신용·주민번호 미포함).\n- **정상 흐름**:\n  1. **법인세(2026 시행)**: `10/20/22/25%`(지방소득세 포함 `11.0/22.0/24.2/27.5%`), 성실신고 소규모 임대법인 `22.0%` 시작(단 리츠·PFV 제외 분기).\n  2. **취득세(대도시 6분기 및 특례)**: 과밀억제권역 5년 미만 법인 호텔의 **유상승계 `9.4%` / 신축·증축 `5.08%` / 본점 신증축 `9.08%` / 비본점 개수 `2.2%` / 본점 개수 `6.6%` / 단순 인테리어 `0%`** 분기; 외국인투자 감면(`제78조의3`) 2025-12-31 일몰 반영, 관광단지 3단계(`10/25/40%`+조례·농특세 20%), 리츠/PFV(`제180조의2`) `2027-12-31` 일몰 + **2년 내 지위 상실 추징** 경고; 비의무 숙박시설 스프링클러 자진 설치(`제47조의6` + 최소납부 85%·농특세 20% 게이트); 비수도권 관광숙박업 창업 감면(`조특법 제6조`·`지특법 제58조의3`); 사치성 재산 중과(`13.4%`/재산 `4.0%`) 경고.\n  3. **보유세**: 재산세 공정시장가액비율 `70%` + 도시지역분 `0.14%` + 지방교육세 `20%` + 지역자원시설세, 기준면적 배율 초과 종합합산 전환, 별도합산토지 종부세 `80억` 공제·`100%`·농특세 `20%`.\n  4. **부가가치세**: 외국인 관광객 숙박 환급(`조특법 제107조의2` `2028-12-31` 연장 + 객실가 인상률 `10%` 상한 체크 + 조기 종료 입법 추적 플래그), 구 건물 철거 토지 불공제, 겸영 면세비율 10년 재계산, 식음료 면세농산물 의제매입세액공제(`6/106`, 한도 `50%`).\n- **예외 · 차단 흐름**: 세율 팩 기준일 만료 시 만료 경고와 사람 승인을 강제한다. 세무조정계산서·확정 환급액 명칭은 `UC-28`에서 차단한다.\n- **산출물(Out)**: 5대 세목별 참고 추정표, 세후 현금흐름 요약, 세무사 검토용 가정 명세.\n- **협업 전문자격사**: 세무사(세무조정·신고·감면 적격 확정) · 공인회계사.\n\n#### `UC-26` `K-IFRS` 8개 기준서 이중 원장 요약 브리지 및 `K-IFRS 1118` 공시 차이조정 `[명세 확정 · 3차 구현 예정]`\n- **주 행위자**: 재무 · 회계 결산 담당자 (`P7`)\n- **사전 조건**: 세전 운영·공사·평가 결과와 세무 시뮬레이션(`UC-25`) 출력이 단방향 비순환 그래프(DAG)로 전달된다.\n- **입력(In)**: 자산 분류(자가운영·위탁 대 통임대), 구성요소별 내용연수, 리스 계약 집계, 이연법인세 기초 차이.\n- **정상 흐름**:\n  1. `K-IFRS 1016`(유형자산·구성요소 감가상각) 대 `K-IFRS 1040`(투자부동산) 분류를 분기한다.\n  2. 회계상 장부가액과 세무상 기준액의 일시적 차이에 대해 `K-IFRS 1012` 비할인 이연법인세부채/자산을 요약 산출한다.\n  3. 임차 자산의 `K-IFRS 1116` 사용권자산·리스부채 차이, `K-IFRS 1036` 현금창출단위 손상 징후, `2027-01-01` 시행 `K-IFRS 1118`의 5대 범주·종전 영업이익 병기·경영진 정의 성과측정치(`MPM`, 예: Adjusted EBITDA) 차이조정표 초안을 생성한다.\n  4. 목표 세후 `IRR`에 맞는 입찰가 역산은 코어 외부 1차원 수치 탐색기(`Brent`)로만 수행해 순환참조를 원천 차단한다.\n- **예외 · 차단 흐름**: `회계감사보고서`·`적정의견` 표현과 공식 전표 자동 기장 요청은 차단한다.\n- **산출물(Out)**: 회계-세무 이중 원장 요약표, `K-IFRS 1118` `MPM` 차이조정 초안.\n- **협업 전문자격사**: 공인회계사(회계처리 확정·외부감사, 외부감사인 독립성 자가점검 경고 포함) · 세무사.\n\n---\n\n### 영역 F. 입력 통제 · 개인정보/신용정보 차단 · 제휴/크롤링 · 15개 자격사 협업 — `UC-11, UC-12, UC-14, UC-15, UC-17, UC-27, UC-28`\n\n#### `UC-11` 환각 수치·만료 견적·상충 문서·예산 폭주·타 테넌트 무단 승인 차단 `[구현·검증 완료]`\n- **주 행위자**: 감사 담당자 · 시스템 가드레일 (`P8`)\n- **사전 조건**: 원장 수치(`numeric_facts`), 결정적 계산 기록(`calculation_records`), 테넌트 권한 정책이 활성화되어 있다.\n- **입력(In)**: 보고서 초안 주장, 상충 문서 쌍, 실행 제어(승인/취소) 요청.\n- **정상 흐름**: 원장·계산 기록과 1:1 일치하는 수치와 정당한 테넌트 승인자의 제어 요청만 통과시킨다.\n- **예외 · 차단 흐름**: 1자리라도 어긋난 수치(`VALUE_MISMATCH`), 미근거 숫자(`UNVERIFIED_MISSING_SOURCE`), 잠정/확정 상충, 토큰/비용 상한 초과, 타 테넌트 승인 요청을 즉시 `BLOCK`한다.\n- **산출물(Out)**: 검증 통과 보고서 또는 차단 사유·위반 좌표 목록.\n- **협업 전문자격사**: 사내 감사 · 외부감사인 참고 자료.\n\n#### `UC-12` 고객군별(가족·커플·비즈니스·단체) 주변 음식점·액티비티 제휴 패키지 원가·마진 가견적 `[명세 확정 · 2차 구현 예정]`\n- **주 행위자**: 컨시어지 · 제휴 상품 기획자 (`P3`)\n- **사전 조건**: 내부 조달과 분리된 `GUEST_PARTNER_PACKAGE` 경계와 정제된 제휴 단가 파일(7종)이 존재한다.\n- **입력(In)**: 고객군 세그먼트, 제휴 식당·액티비티·셔틀 단가 및 수수료율, 목표 판매가.\n- **정상 흐름**: 공통 `Decimal` 가견적 코어로 패키지 원가, 제휴 수수료, 예상 마진율 및 손익분기 수량을 시뮬레이션한다.\n- **예외 · 차단 흐름**: 비정형 웹 URL이 그대로 들어오면 `UC-17` 격리 크롤러 경계로 라우팅한다.\n- **산출물(Out)**: 고객군별 제휴 패키지 원가·마진 비교표.\n- **협업 전문자격사**: 변호사(제휴·위탁 계약서 검토), 세무사(수수료·부가세 처리).\n\n#### `UC-14` 2026 관광호텔업 등급보류 필수 항목·레지오넬라 수온·공정위 내용연수 자동 감사 `[구현·검증 완료]`\n- **주 행위자**: 총지배인 · 시설·안전 관리자 (`P2`, `P5`)\n- **사전 조건**: 호텔 등급 목표(1~5성), 설비 운영 상태(PMS·외국어 인력·식음업장·연회·CCTV·온수/냉수 수온)가 입력되어 있다.\n- **입력(In)**: `HotelPropertyProfile` 및 위생·시설 점검 측정값.\n- **정상 흐름**: 한국관광공사 2026 등급평가지표, 질병관리청 2026 레지오넬라 수온 기준(`온수탱크 >=60C`, `말단 >=50C`, `냉수 <=20C`), 공정거래위원회 내용연수 기준을 대조해 `ComplianceGapAlert`와 배낭 최적화 `P0` 요청 목록을 생성한다.\n- **예외 · 차단 흐름**: 결격 항목 발견 시 `RATING_HOLD_RISK` 또는 `STATUTORY_RISK` 경보를 즉시 반환한다.\n- **산출물(Out)**: 등급·위생 감사 경보 목록, 가전 연차 교체 적립액, 배낭 연계 입력.\n- **협업 전문자격사**: 한국관광공사 등급심사 공식 절차 및 관할 보건·위생 기관 확인.\n\n#### `UC-15` `PDF`·`XML`·`HTML` 차단 및 허용 7종 파일 결정론적 파싱 `[구현·검증 완료]`\n- **주 행위자**: 견적 담당자 · 자동 파싱 게이트 (`P1`)\n- **사전 조건**: 허용 확장자 레지스트리(`CSV`, `TSV`, `JSON`, `JSONL`, `YAML`, `Markdown`, `TXT`)가 활성화되어 있다.\n- **입력(In)**: 업로드 파일명 및 원본 바이트.\n- **정상 흐름**: 허용 7종 파일의 바이트 `SHA-256`을 봉인하고 행·줄·JSON Pointer 좌표와 함께 `Decimal` 단가 후보로 파싱한다.\n- **예외 · 차단 흐름**: `PDF`, `XLSX`, `DOCX`, `HWP`, `XML`, `HTML` 등은 `UnsupportedDocumentFormatError`로 즉시 거부한다.\n- **산출물(Out)**: 출처 좌표가 부착된 단가 후보 목록 또는 형식 차단 사유.\n- **협업 전문자격사**: 해당 없음.\n\n#### `UC-17` 비정형 웹 가격 출처(주변 상점·액티비티 URL) 격리 크롤링 경계 라우팅 `[구현·검증 완료]`\n- **주 행위자**: 컨시어지 · 조달 기획자 (`P3`)\n- **사전 조건**: `basisbook` 도메인 코어는 아웃바운드 네트워크 0 원칙을 유지한다.\n- **입력(In)**: `http://`/`https://` URL 또는 비정형 웹 출처 플래그가 포함된 가격 조사 요청.\n- **정상 흐름**: 코어가 직접 크롤링하지 않고 `EXTERNAL_CRAWLER_NORMALIZATION_REQUIRED`로 분류해 외부 격리 수집 서비스(`crawl-forge` 설계 경계 또는 공공 `Open API` 팩)로 안내한다.\n- **예외 · 차단 흐름**: 외부 수집기가 생성한 `JSONL`/`YAML`/`Markdown` + `source_url`·`fetched_at`·`sha256` 봉투가 없는 비정형 웹 본문은 코어 진입을 차단한다.\n- **산출물(Out)**: 격리 크롤러 라우팅 지시 및 계약 아티팩트 요구 명세.\n- **협업 전문자격사**: 해당 없음(외부 수집 시 `robots.txt`·저작권 준수는 수집 계층 책임).\n\n#### `UC-27` 개인정보·민감정보·개인신용정보 입구 `HTTP 422` 차단 및 국외이전(`제28조의8`) 게이트 `[명세 확정 · P0 최우선 구현 예정]`\n- **주 행위자**: 보안·개인정보 보호 책임자 · 전 API 이용자 (`P8`)\n- **사전 조건**: 순수 표준 라이브러리 기반 `api/privacy_guard.py`가 파싱·로깅·저장 이전 단계에 배치되어 있고, `BASISBOOK_ALLOW_OVERSEAS_LLM=false`가 기본값으로 고정되어 있다.\n- **입력(In)**: 모든 `POST` API 요청 본문(`raw_text`, 자유 텍스트, 급여·금융 집계 JSON) 및 향후 LLM/추적 외부 호출 페이로드.\n- **정상 흐름**: 개인식별·민감·신용정보 패턴이 0건인 익명·법인 집계 입력만 파서와 계산 엔진으로 통과시키고, 국내 리전(`Vertex AI asia-northeast3`) 우선 정책을 적용한다.\n- **예외 · 차단 흐름**:\n  1. 주민등록번호(13자리+체크섬, `개인정보 보호법 제24조의2`), 외국인등록번호(`5~8`), 한국 여권번호, 운전면허번호, 카드번호, 야간작업 특수건강진단 결과(`제23조` 민감정보), 개인신용등급·연체이력(`신용정보법`)이 1건이라도 탐지되면 즉시 `HTTP 422 (prohibited_personal_or_sensitive_data)`로 거부하며 메모리·로그·원장 어디에도 저장하지 않는다.\n  2. 파싱 오류 예외 응답 및 구조화 로그에서 원문 값(`raw_value`) 반사를 전면 금지하고 오류 코드와 컬럼 좌표만 반환한다.\n  3. 해외 추론/관측/메신저 전송 시 익명 증명 토큰(`PrivacyClearanceToken`)과 2차 재스캔이 없으면 `Fail-Closed` 차단한다.\n- **산출물(Out)**: 통과된 익명 집계 입력 또는 원문 비반사 `HTTP 422` 차단 응답.\n- **협업 전문자격사**: 개인정보 보호 책임자(CPO) · 변호사(향후 유료 위탁 계약·국외이전 적법성 검토).\n\n#### `UC-28` `ComplianceGuardedArtifact` 비우회 출력 봉투 및 15개 국가 전문자격사 핸드오프 패키지 `[명세 확정 · P0 최우선 구현 예정]`\n- **주 행위자**: 감사 담당자 · 경영진 · 15개 국가 전문자격사 협업자 (`P8`)\n- **사전 조건**: 모든 계산·분류·가치평가·세무·노무·인허가 응답은 `ComplianceGuardedArtifact` 최종 직렬화 게이트를 거쳐야 한다.\n- **입력(In)**: 이용자의 사전 고지 확인(`notice_version`, `notice_acknowledged: true`) 및 각 도메인 엔진의 계산 결과.\n- **정상 흐름**:\n  1. 모든 응답 JSON·마크다운 보고서·웹 화면에 `statutory_legal_effect: false`, `submittable_as_statutory_filing: false`, `qualified_human_signoff_required: true`, `data_effective_date`, `ai_generation_disclosure`(`인공지능 기본법 제31조`), 고의·중과실 유보 표준 면책 문구(`약관법 제7조`), 산술 한정 문구(`표시광고법 제10조`)를 비우회 주입한다.\n  2. 도메인에 해당하는 **15개 법정 전문자격사·등록업종** 목록과 전문가 검토용 입력·가정·근거 좌표 체크리스트(핸드오프 패키지)를 자동 부착한다.\n  3. `Tier 0`에서는 사전 고지 확인과 검토 증적의 비식별 해시 로그만 `Cloud Logging Sink -> GCS Bucket Lock(3~5년)`에 불변 기록한다.\n- **예외 · 차단 흐름**: 사전 고지 미확인 요청은 `HTTP 428`로 차단한다. 출력 본문에 금지 명칭(`감정평가서`, `감정평가액`, `세무조정계산서`, `회계감사보고서`, `적정의견`, `노무관리진단서`, `건축설계도서`, `법률의견서`, `투자권유`, `확정 환급액`)이 1건이라도 포함되면 직렬화 직전 `Fail-Closed` 차단한다.\n- **산출물(Out)**: `ComplianceGuardedArtifact` 봉투가 결합된 최종 보고서 및 15개 업역별 전문가 핸드오프 패키지.\n- **협업 전문자격사**: 해당 도메인 국가 전문자격사·법정 등록업종 전원(15개 업역 매핑).\n\n---\n\n## 4. 구현 단계별 추적 요약 (`1안` 로드맵 정합)\n\n| 구현 단계 | 포함 유즈케이스 | 건수 | 검증 기준 |\n| :--- | :--- | :---: | :--- |\n| **1단계 (구현·검증 완료)** | `UC-01 ~ UC-11`, `UC-13 ~ UC-17` | `16`건 | 단위 테스트 `54/54` · 반증 실험 `13/13` · `make verify-gates-and-tests` 통과 |\n| **P0 차단 해제 (즉시 후속 PR)** | `UC-27`, `UC-28` + `UC-08`(버킷 상한)·`UC-10`(산안비 2025 보정) + `D03`/`D31`/`D32` | `2`건 신규 + `2`건 보강 | PII `HTTP 422` 차단 · 금지명칭 차단 · 인증/프로브 정합 · `Tier 0` GCP 실배포 및 이중 태그 롤백 실증 |\n| **2단계 (운영·노무·FM·인허가 PR)** | `UC-12`, `UC-18`, `UC-19`, `UC-20`, `UC-21`, `UC-23`, `UC-24` | `7`건 | 2026~33 노무·8단계 임계치·6대+ 법정안전·5대권역 지자체 조례 팩 골든 테스트 |\n| **3단계 (가치평가·세무·회계 PR)** | `UC-22`, `UC-25`, `UC-26` | `3`건 | 다중 가치평가 9종·러시모어·6분기 취득세·5대세목·`K-IFRS` 8종 이중원장 골든 테스트 |\n\n---\n\n## 5. 코드-유즈케이스 양방향 추적성 및 자동 동기화 정본 (`scripts/sync_use_cases.py`)\n\n코드가 바뀌었을 때 유즈케이스 명세가 뒤처지는 드리프트를 차단하기 위해 `scripts/sync_use_cases.py`가 아래 4중 게이트를 `pre-push` 및 GitHub Actions `CI`에서 강제한다.\n\n1. **정방향 AST 검증 (`Use Case -> Code`)**: 모든 `UC-01~28`의 `primary_module`, `target_module`, `logic_flow[].code_path`, `symbol_name`, `test_path` 실존 및 구현 상태 모순 검사(`PLANNED`인데 `target_module`이 이미 실존하면 실패).\n2. **역방향 100% 커버리지 (`Code -> Use Case`)**: `src/basisbook/domain/*`의 모든 도메인 패키지와 `src/basisbook/api/app.py`의 모든 비즈니스 FastAPI 라우트가 최소 1개 `IMPLEMENTED` 유즈케이스에 연결되어야 통과.\n3. **정규화 AST 지문 잠금 (`docs/use-cases/code-sync.lock.json`)**: 주석·줄 번호를 제거한 파이썬 AST 구조와 함수 시그니처의 `SHA-256`을 기록해, 로직·매개변수가 1줄이라도 바뀌면 영향받는 `UC-xx` 목록을 출력하고 `make sync-use-cases-and-diagrams` 전까지 CI 차단.\n4. **삼각 문서 자동 동기화**: `catalog.json`과 실제 코드 AST에서 본 절과 `docs/use-cases/README.md`, `GitHub Pages`(`docs/data.json`)를 자동 생성해 수동 불일치 원천 차단.\n\n<\!-- use-case-sync:start id=\"spec.code-map\" -->\n> 자동 동기화 정본: [`catalog.json`](catalog.json) · 액터 다이어그램: [`01-actor-use-case-diagrams.md`](01-actor-use-case-diagrams.md) · AST 지문 잠금: [`code-sync.lock.json`](code-sync.lock.json) · 비즈니스 총 `69`건(구현 `69` · 명세 확정 `0`) · 추적 심볼 `87`개 · 추적 API `52`개 · 도메인 모듈 역방향 커버리지 `22/22 (100%)`\n\n### 5.1 도메인 모듈 · API 역방향 추적 표 (Code -> Use Case)\n\n| 구현 모듈 / API 경로 | 연결된 유즈케이스 (`UC`) | 지문 검증 방식 |\n| :--- | :--- | :--- |\n| `src/basisbook/domain/acquisition_dd` | `UC-52` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/audit_ledger` | `UC-54` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/budget_optimizer` | `UC-05`, `UC-06`, `UC-07`, `UC-08` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/channel_revenue` | `UC-36` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/commerce` | `UC-12`, `UC-56`, `UC-57`, `UC-58`, `UC-59`, `UC-60`, `UC-61`, `UC-62`, `UC-63`, `UC-64`, `UC-65` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/compliance` | `UC-28`, `UC-53` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/estimation` | `UC-01`, `UC-02`, `UC-03`, `UC-04`, `UC-29`, `UC-30`, `UC-32` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/expenditure_taxonomy` | `UC-16`, `UC-17`, `UC-33`, `UC-39` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/facility_mgmt` | `UC-18`, `UC-19`, `UC-43`, `UC-44` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/fnb_banquet` | `UC-35` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/hotel_operations` | `UC-13`, `UC-14`, `UC-34` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/ingestion` | `UC-15` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/it_finops` | `UC-38`, `UC-40` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/labor_hr_kr` | `UC-23`, `UC-24`, `UC-41`, `UC-42` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/partner_packages` | `UC-37` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/policies` | `UC-11`, `UC-55` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/remodeling` | `UC-09`, `UC-10` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/remodeling_permit` | `UC-20`, `UC-21`, `UC-45`, `UC-46` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/tax_accounting_kr` | `UC-25`, `UC-26`, `UC-51` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/treasury_insurance` | `UC-47`, `UC-48`, `UC-49` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/valuation` | `UC-22`, `UC-50` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `src/basisbook/domain/variance_analytics` | `UC-31` | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |\n| `GET /api/v1/audit/evidence-hashes` (`app.py::get_audit_evidence_hashes`) | `UC-54` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `GET /api/v1/commerce/catalog` (`app.py::get_commerce_catalog`) | `UC-56` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `GET /api/v1/compliance/notice` (`app.py::get_compliance_notice`) | `UC-53` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `GET /api/v1/history/calculations` (`app.py::get_calculation_history`) | `UC-54` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `GET /api/v1/ref-packs` (`app.py::get_reference_packs`) | `UC-30` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `GET /api/v1/taxonomy/catalog` (`app.py::get_taxonomy_catalog`) | `UC-16`, `UC-39` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `GET /audit` (`app.py::get_compliance_audit_workspace`) | `UC-69` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `GET /hub` (`app.py::get_local_hub_workspace`) | `UC-67` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `GET /ops` (`app.py::get_internal_ops_workspace`) | `UC-67` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `GET /partner` (`app.py::get_linked_venue_partner_workspace`) | `UC-68` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `GET /shop` (`app.py::get_customer_shop_workspace`) | `UC-66` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/accounting/kifrs-bridge` (`app.py::post_accounting_kifrs_bridge`) | `UC-26` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/acquisition/due-diligence` (`app.py::post_acquisition_due_diligence`) | `UC-52` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/budget/optimize` (`app.py::post_budget_optimize`) | `UC-05`, `UC-06`, `UC-07`, `UC-08`, `UC-27`, `UC-28`, `UC-32`, `UC-53` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/claims/verify` (`app.py::post_verify_numeric_claims`) | `UC-11` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/commerce/bundle/estimate` (`app.py::post_commerce_bundle_estimate`) | `UC-12`, `UC-57`, `UC-60`, `UC-61`, `UC-62`, `UC-64` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/commerce/merchandise/estimate` (`app.py::post_commerce_merchandise_estimate`) | `UC-58`, `UC-59`, `UC-63`, `UC-65` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/estimates/compare-files` (`app.py::post_compare_multi_file_estimates`) | `UC-02` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/estimates/expiry-audit` (`app.py::post_estimates_expiry_audit`) | `UC-30` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/estimates/from-file` (`app.py::post_estimate_from_file`) | `UC-01`, `UC-02`, `UC-03`, `UC-04`, `UC-15`, `UC-27`, `UC-28`, `UC-29`, `UC-32`, `UC-53`, `UC-55` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/estimates/variance` (`app.py::post_estimates_variance`) | `UC-31` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/facility/capex-ranking` (`app.py::post_facility_capex_ranking`) | `UC-44` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/facility/energy-baseline` (`app.py::post_facility_energy_baseline`) | `UC-43` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/facility/lcc-compare` (`app.py::post_facility_lcc_compare`) | `UC-19` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/facility/statutory-audit` (`app.py::post_facility_statutory_audit`) | `UC-18` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/facts/compare` (`app.py::post_compare_numeric_facts`) | `UC-01` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/finops/security-baseline` (`app.py::post_finops_security_baseline`) | `UC-40` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/finops/subscription-audit` (`app.py::post_finops_subscription_audit`) | `UC-38` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/formats/validate` (`app.py::post_validate_format`) | `UC-15` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/history/compare` (`app.py::post_compare_calculation_history`) | `UC-54` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/hotel/channels/net-revpar` (`app.py::post_hotel_channels_net_revpar`) | `UC-36` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/hotel/fnb/estimate` (`app.py::post_hotel_fnb_estimate`) | `UC-35` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/hotel/operations/estimate` (`app.py::post_hotel_operations_estimate`) | `UC-13`, `UC-14`, `UC-27`, `UC-28`, `UC-53` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/hotel/operations/stabilized-noi` (`app.py::post_hotel_stabilized_noi`) | `UC-34` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/labor/contractor-compliance` (`app.py::post_labor_contractor_compliance`) | `UC-42` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/labor/headcount-thresholds` (`app.py::post_labor_headcount_thresholds`) | `UC-41` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/labor/payroll-projection` (`app.py::post_labor_payroll_projection`) | `UC-23` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/labor/shift-and-contractor-audit` (`app.py::post_labor_shift_audit`) | `UC-24` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/partners/supplier-compare` (`app.py::post_partners_supplier_compare`) | `UC-37` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/permitting/regional-ordinance` (`app.py::post_permitting_regional_ordinance`) | `UC-21` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/permitting/remodeling-branch` (`app.py::post_permitting_remodeling_branch`) | `UC-46` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/permitting/total-project-cost` (`app.py::post_permitting_total_project_cost`) | `UC-20` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/procurement/classify` (`app.py::post_classify_procurement`) | `UC-16`, `UC-17`, `UC-27`, `UC-28`, `UC-33`, `UC-39`, `UC-53` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/ref-packs` (`app.py::post_upsert_reference_pack`) | `UC-30` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/remodeling/overhead-and-license-audit` (`app.py::post_remodeling_overhead_and_license_audit`) | `UC-45` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/tax/acquisition-tax-branches` (`app.py::post_tax_acquisition_tax_branches`) | `UC-51` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/tax/korea-five-taxes` (`app.py::post_tax_korea_five_taxes`) | `UC-25` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/treasury/financing-and-pg-compare` (`app.py::post_treasury_financing_and_pg_compare`) | `UC-48` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/treasury/insurance-compare` (`app.py::post_treasury_insurance_compare`) | `UC-47` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/treasury/tourism-fund-compare` (`app.py::post_treasury_tourism_fund_compare`) | `UC-49` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/valuation/refinancing-and-bid` (`app.py::post_valuation_refinancing_and_bid`) | `UC-50` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n| `POST /api/v1/valuation/simulate` (`app.py::post_valuation_simulate`) | `UC-22` | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |\n\n### 5.2 전 비즈니스 유즈케이스별 담당 모듈 · 핵심 코드 · API · 테스트 매핑 (`UC-01` ~ `UC-69`)\n\n| ID | 액터 | 영역 | 상태 | 담당 · 목표 모듈 | 핵심 코드 · 심볼 (AST 추적) | API 경로 | 검증 테스트 |\n| :---: | :--- | :--- | :---: | :--- | :--- | :--- | :--- |\n| `UC-01` | `A01` 호텔 구매 담당자 | 호텔 조달 · 인력 · 경비 가견적 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`engine.py::validate_pricing_policy`](../../src/basisbook/domain/estimation/engine.py)<br>[`engine.py::normalize_unit_price_candidate`](../../src/basisbook/domain/estimation/engine.py)<br>[`comparison_policy.py::evaluate_comparison_compatibility`](../../src/basisbook/domain/policies/comparison_policy.py) | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/facts/compare` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-02` | `A01` 구매 팀장 · 의사결정자 | 호텔 조달 · 인력 · 경비 가견적 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`engine.py::_select_unit_price`](../../src/basisbook/domain/estimation/engine.py)<br>[`engine.py::compute_preliminary_estimate`](../../src/basisbook/domain/estimation/engine.py)<br>[`engine.py::compare_estimates`](../../src/basisbook/domain/estimation/engine.py) | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/estimates/compare-files` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-03` | `A01` 객실 · 자재 담당자 | 호텔 조달 · 인력 · 경비 가견적 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`engine.py::_compute_effective_quantity`](../../src/basisbook/domain/estimation/engine.py)<br>[`engine.py::_estimate_single_line`](../../src/basisbook/domain/estimation/engine.py)<br>[`engine.py::_compute_rollup_amounts`](../../src/basisbook/domain/estimation/engine.py) | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-04` | `A01` 객실팀 · 인사 담당자 | 호텔 조달 · 인력 · 경비 가견적 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`run_estimate_demo.py::build_sample_requests`](../../scripts/run_estimate_demo.py)<br>[`engine.py::compute_preliminary_estimate`](../../src/basisbook/domain/estimation/engine.py)<br>[`formatter.py::render_estimate_markdown`](../../src/basisbook/domain/estimation/formatter.py) | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-05` | `A02` 총지배인 · 재무 승인자 | P0/P1 분리 · 예산 배낭 최적화 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | [`optimizer.py::_partition_requests`](../../src/basisbook/domain/budget_optimizer/optimizer.py)<br>[`optimizer.py::_collect_plan_approval_reasons`](../../src/basisbook/domain/budget_optimizer/optimizer.py) | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-06` | `A01` 객실팀 · 구매 담당자 | P0/P1 분리 · 예산 배낭 최적화 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | [`optimizer.py::_partition_requests`](../../src/basisbook/domain/budget_optimizer/optimizer.py)<br>[`optimizer.py::optimize_budget_allocation`](../../src/basisbook/domain/budget_optimizer/optimizer.py) | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-07` | `A02` 시설팀 · 총지배인 | P0/P1 분리 · 예산 배낭 최적화 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | [`optimizer.py::optimize_budget_allocation`](../../src/basisbook/domain/budget_optimizer/optimizer.py)<br>[`optimizer.py::_collect_plan_approval_reasons`](../../src/basisbook/domain/budget_optimizer/optimizer.py) | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-08` | `A02` 총지배인 · 운영 총괄 | P0/P1 분리 · 예산 배낭 최적화 | 구현·검증 완료 | `src/basisbook/domain/budget_optimizer` | [`optimizer.py::compute_option_value_score`](../../src/basisbook/domain/budget_optimizer/optimizer.py)<br>[`optimizer.py::_solve_multiple_choice_knapsack`](../../src/basisbook/domain/budget_optimizer/optimizer.py)<br>[`optimizer.py::render_budget_plan_markdown`](../../src/basisbook/domain/budget_optimizer/optimizer.py) | `POST /api/v1/budget/optimize` | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-09` | `A08` 시설 · 리모델링 담당자 | 호텔 리모델링 (건축 · 실내건축) | 구현·검증 완료 | `src/basisbook/domain/remodeling` | [`composite_unit_price.py::compute_composite_unit_price`](../../src/basisbook/domain/remodeling/composite_unit_price.py)<br>[`composite_unit_price.py::compute_composite_unit_price`](../../src/basisbook/domain/remodeling/composite_unit_price.py) | `POST /api/v1/remodeling/estimate` *(예정)* | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-10` | `A08` 호텔 대표 · 시설 총괄 | 호텔 리모델링 (건축 · 실내건축) | 구현·검증 완료 | `src/basisbook/domain/remodeling` | [`composite_unit_price.py::compute_remodeling_estimate`](../../src/basisbook/domain/remodeling/composite_unit_price.py)<br>[`composite_unit_price.py::remodeling_summary_to_procurement_option`](../../src/basisbook/domain/remodeling/composite_unit_price.py)<br>[`run_hotel_budget_demo.py::main`](../../scripts/run_hotel_budget_demo.py) | `POST /api/v1/remodeling/estimate` *(예정)* | [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) |\n| `UC-11` | `A11` 감사 담당자 · 시스템 가드레일 | 예외 방어 · 근거 검증 · 제휴 확장 | 구현·검증 완료 | `src/basisbook/domain/policies` | [`claim_verification_policy.py::verify_numeric_claims`](../../src/basisbook/domain/policies/claim_verification_policy.py)<br>[`comparison_policy.py::detect_conflicting_facts`](../../src/basisbook/domain/policies/comparison_policy.py)<br>[`control_guard_policy.py::authorize_run_control_action`](../../src/basisbook/domain/policies/control_guard_policy.py) | `POST /api/v1/claims/verify` | [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) |\n| `UC-12` | `A04` 제휴 · 컨시어지 상품 기획자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py)<br>[`engine.py::render_commerce_bundle_markdown`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-13` | `A02` 총지배인 · 재무·객실 팀장 | 호텔 운영 조달 · 인력 · 경비 가견적 | 구현·검증 완료 | `src/basisbook/domain/hotel_operations` | [`engine.py::calculate_employer_payroll_breakdown`](../../src/basisbook/domain/hotel_operations/engine.py)<br>[`engine.py::determine_target_linen_par`](../../src/basisbook/domain/hotel_operations/engine.py)<br>[`engine.py::estimate_hotel_monthly_operations`](../../src/basisbook/domain/hotel_operations/engine.py) | `POST /api/v1/hotel/operations/estimate` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |\n| `UC-14` | `A02` 총지배인 · 시설·안전 관리자 | 예외 방어 · 근거 검증 · 제휴 확장 | 구현·검증 완료 | `src/basisbook/domain/hotel_operations` | [`engine.py::audit_star_rating_and_statutory_compliance`](../../src/basisbook/domain/hotel_operations/engine.py)<br>[`engine.py::calculate_ffe_annual_depreciation_krw`](../../src/basisbook/domain/hotel_operations/engine.py)<br>[`engine.py::build_budget_requests_from_hotel_estimate`](../../src/basisbook/domain/hotel_operations/engine.py) | `POST /api/v1/hotel/operations/estimate` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |\n| `UC-15` | `A01` 견적 담당자 · 자동 파싱 게이트 | 예외 방어 · 근거 검증 · 제휴 확장 | 구현·검증 완료 | `src/basisbook/domain/ingestion` | [`input_format_policy.py::validate_supported_document_format`](../../src/basisbook/domain/policies/input_format_policy.py)<br>[`deterministic_parsers.py::parse_unit_price_candidates_from_bytes`](../../src/basisbook/domain/ingestion/deterministic_parsers.py)<br>[`deterministic_parsers.py::parse_markdown_or_text_lines`](../../src/basisbook/domain/ingestion/deterministic_parsers.py) | `POST /api/v1/formats/validate`<br>`POST /api/v1/estimates/from-file` | [`test_input_format_and_parsers.py`](../../tests/unit/test_input_format_and_parsers.py) |\n| `UC-16` | `A02` 전사 구매요청 당사자 · 재무·시설 결재자 | P0/P1 분리 · 예산 배낭 최적화 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | [`classifier.py::classify_purchase_request`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py)<br>[`classifier.py::classify_and_split_requests`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py)<br>[`classifier.py::classified_request_to_budget_item`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py) | `GET /api/v1/taxonomy/catalog`<br>`POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |\n| `UC-17` | `A04` 컨시어지·조달 기획자 · 수집 경계 게이트 | 예외 방어 · 근거 검증 · 제휴 확장 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | [`classifier.py::_resolve_intake_route`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py)<br>[`deterministic_parsers.py::parse_unit_price_candidates_from_bytes`](../../src/basisbook/domain/ingestion/deterministic_parsers.py) | `POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |\n| `UC-18` | `A07` 시설관리(FM) · 안전·에너지 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | [`statutory_and_energy.py::audit_statutory_facility_obligations`](../../src/basisbook/domain/facility_mgmt/statutory_and_energy.py) | `POST /api/v1/facility/statutory-audit` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-19` | `A07` 시설관리(FM) · 자산운용 담당자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | [`lcc_and_capex.py::compare_equipment_lifecycle_cost`](../../src/basisbook/domain/facility_mgmt/lcc_and_capex.py) | `POST /api/v1/facility/lcc-compare` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-20` | `A08` 신축 · 리모델링 · 개발 PM | 실내건축 · 인허가 · 조례 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | [`permitting.py::estimate_permitting_and_total_project_cost`](../../src/basisbook/domain/remodeling_permit/permitting.py) | `POST /api/v1/permitting/total-project-cost` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-21` | `A08` 개발 PM · 소유주 · 인수 실사 담당자 | 실내건축 · 인허가 · 조례 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | [`ordinance_and_audit.py::evaluate_regional_ordinance_and_site_risks`](../../src/basisbook/domain/remodeling_permit/ordinance_and_audit.py) | `POST /api/v1/permitting/regional-ordinance` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-22` | `A10` 소유주 · 자산운용 · 투자심의 담당자 | 가치평가 · 세무 · 회계 | 구현·검증 완료 | `src/basisbook/domain/valuation` | [`engine.py::simulate_multi_method_valuation`](../../src/basisbook/domain/valuation/engine.py) | `POST /api/v1/valuation/simulate` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-23` | `A06` 인사 · 노무 · 현장 인력 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | [`payroll.py::project_korea_payroll_2026_to_2033`](../../src/basisbook/domain/labor_hr_kr/payroll.py) | `POST /api/v1/labor/payroll-projection` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-24` | `A06` 인사 · 노무 · 현장 인력 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | [`payroll.py::audit_shift_e9_and_daily_workers`](../../src/basisbook/domain/labor_hr_kr/payroll.py) | `POST /api/v1/labor/shift-and-contractor-audit` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-25` | `A10` 소유주 · 재무 · 세무 담당자 | 가치평가 · 세무 · 회계 | 구현·검증 완료 | `src/basisbook/domain/tax_accounting_kr` | [`taxes.py::simulate_korea_five_taxes`](../../src/basisbook/domain/tax_accounting_kr/taxes.py) | `POST /api/v1/tax/korea-five-taxes` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-26` | `A10` 재무 · 회계 결산 담당자 | 가치평가 · 세무 · 회계 | 구현·검증 완료 | `src/basisbook/domain/tax_accounting_kr` | [`kifrs_bridge.py::build_kifrs_eight_standards_bridge`](../../src/basisbook/domain/tax_accounting_kr/kifrs_bridge.py) | `POST /api/v1/accounting/kifrs-bridge` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-27` | `A11` 보안 · 개인정보 보호 책임자 · 전 API 이용자 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/api/privacy_guard.py` | [`privacy_guard.py::scan_raw_bytes_for_prohibited_data`](../../src/basisbook/api/privacy_guard.py)<br>[`privacy_guard.py::build_privacy_block_response`](../../src/basisbook/api/privacy_guard.py)<br>[`privacy_guard.py::evaluate_overseas_transfer_gate`](../../src/basisbook/api/privacy_guard.py) | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |\n| `UC-28` | `A12` 감사 담당자 · 경영진 · 15개 국가 전문자격사 협업자 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/domain/compliance` | [`guard.py::detect_forbidden_statutory_titles`](../../src/basisbook/domain/compliance/guard.py)<br>[`guard.py::resolve_handoff_professions`](../../src/basisbook/domain/compliance/guard.py)<br>[`guard.py::wrap_compliance_guarded_artifact`](../../src/basisbook/domain/compliance/guard.py) | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |\n| `UC-29` | `A01` 호텔 구매 · 객실 · 자재 담당자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`engine.py::compute_preliminary_estimate`](../../src/basisbook/domain/estimation/engine.py)<br>[`formatter.py::render_estimate_markdown`](../../src/basisbook/domain/estimation/formatter.py) | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-30` | `A01` 호텔 구매 · 객실 · 자재 담당자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`expiry.py::audit_candidate_quote_expiry`](../../src/basisbook/domain/estimation/expiry.py) | `POST /api/v1/estimates/expiry-audit`<br>`GET /api/v1/ref-packs`<br>`POST /api/v1/ref-packs` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-31` | `A01` 호텔 구매 · 객실 · 자재 담당자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/variance_analytics` | [`engine.py::analyze_budget_vs_actual_variance`](../../src/basisbook/domain/variance_analytics/engine.py) | `POST /api/v1/estimates/variance` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-32` | `A02` 총지배인 · 전사 예산 결재자 | 전사 36종 · P0/P1 배낭 | 구현·검증 완료 | `src/basisbook/domain/estimation` | [`engine.py::compute_preliminary_estimate`](../../src/basisbook/domain/estimation/engine.py)<br>[`control_guard_policy.py::authorize_run_control_action`](../../src/basisbook/domain/policies/control_guard_policy.py) | `POST /api/v1/estimates/from-file`<br>`POST /api/v1/budget/optimize` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-33` | `A02` 총지배인 · 전사 예산 결재자 | 전사 36종 · P0/P1 배낭 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | [`three_track.py::classify_three_track_and_structured_p0`](../../src/basisbook/domain/expenditure_taxonomy/three_track.py) | `POST /api/v1/procurement/classify` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-34` | `A02` 총지배인 · 전사 예산 결재자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/hotel_operations` | [`stabilized_noi.py::compute_annual_stabilized_noi`](../../src/basisbook/domain/hotel_operations/stabilized_noi.py) | `POST /api/v1/hotel/operations/stabilized-noi` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-35` | `A03` 식음료(F&B) · 연회 · 세일즈(OTA) 담당자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/fnb_banquet` | [`engine.py::evaluate_fnb_and_banquet_estimate`](../../src/basisbook/domain/fnb_banquet/engine.py) | `POST /api/v1/hotel/fnb/estimate` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-36` | `A03` 식음료(F&B) · 연회 · 세일즈(OTA) 담당자 | 호텔 조달 · 운영 · 매출 | 구현·검증 완료 | `src/basisbook/domain/channel_revenue` | [`engine.py::compare_distribution_channels`](../../src/basisbook/domain/channel_revenue/engine.py) | `POST /api/v1/hotel/channels/net-revpar` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-37` | `A04` 컨시어지 · 제휴 상품 기획자 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/domain/partner_packages` | [`engine.py::compare_partner_suppliers`](../../src/basisbook/domain/partner_packages/engine.py) | `POST /api/v1/partners/supplier-compare` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-38` | `A05` 사무 · 경영지원 · IT · FinOps 담당자 | 전사 36종 · P0/P1 배낭 | 구현·검증 완료 | `src/basisbook/domain/it_finops` | [`engine.py::audit_it_subscriptions`](../../src/basisbook/domain/it_finops/engine.py) | `POST /api/v1/finops/subscription-audit` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-39` | `A05` 사무 · 경영지원 · IT · FinOps 담당자 | 전사 36종 · P0/P1 배낭 | 구현·검증 완료 | `src/basisbook/domain/expenditure_taxonomy` | [`catalog.py::list_taxonomy_by_domain`](../../src/basisbook/domain/expenditure_taxonomy/catalog.py)<br>[`classifier.py::classify_purchase_request`](../../src/basisbook/domain/expenditure_taxonomy/classifier.py)<br>[`formatter.py::render_classification_report_markdown`](../../src/basisbook/domain/expenditure_taxonomy/formatter.py) | `GET /api/v1/taxonomy/catalog`<br>`POST /api/v1/procurement/classify` | [`test_expenditure_taxonomy.py`](../../tests/unit/test_expenditure_taxonomy.py) |\n| `UC-40` | `A05` 사무 · 경영지원 · IT · FinOps 담당자 | 전사 36종 · P0/P1 배낭 | 구현·검증 완료 | `src/basisbook/domain/it_finops` | [`engine.py::evaluate_security_and_training_baseline`](../../src/basisbook/domain/it_finops/engine.py) | `POST /api/v1/finops/security-baseline` | [`test_stage1_ops_and_analytics.py`](../../tests/unit/test_stage1_ops_and_analytics.py) |\n| `UC-41` | `A06` 인사 · 노무 · 현장 인력 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | [`workforce_audit.py::evaluate_headcount_thresholds_and_levy`](../../src/basisbook/domain/labor_hr_kr/workforce_audit.py) | `POST /api/v1/labor/headcount-thresholds` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-42` | `A06` 인사 · 노무 · 현장 인력 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/labor_hr_kr` | [`workforce_audit.py::audit_outsourcing_dispatch_risk`](../../src/basisbook/domain/labor_hr_kr/workforce_audit.py) | `POST /api/v1/labor/contractor-compliance` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-43` | `A07` 시설관리(FM) · 안전 · 에너지 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | [`statutory_and_energy.py::forecast_seasonal_energy_baseline`](../../src/basisbook/domain/facility_mgmt/statutory_and_energy.py) | `POST /api/v1/facility/energy-baseline` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-44` | `A07` 시설관리(FM) · 안전 · 에너지 관리자 | 시설관리(FM) · 고용·노무 | 구현·검증 완료 | `src/basisbook/domain/facility_mgmt` | [`lcc_and_capex.py::rank_multiyear_capex_projects`](../../src/basisbook/domain/facility_mgmt/lcc_and_capex.py) | `POST /api/v1/facility/capex-ranking` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-45` | `A08` 신축 · 리모델링 · 실내건축 담당자 | 실내건축 · 인허가 · 조례 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | [`ordinance_and_audit.py::audit_construction_overhead_and_license`](../../src/basisbook/domain/remodeling_permit/ordinance_and_audit.py) | `POST /api/v1/remodeling/overhead-and-license-audit` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-46` | `A08` 신축 · 리모델링 · 실내건축 담당자 | 실내건축 · 인허가 · 조례 | 구현·검증 완료 | `src/basisbook/domain/remodeling_permit` | [`permitting.py::classify_remodeling_permit_branch`](../../src/basisbook/domain/remodeling_permit/permitting.py) | `POST /api/v1/permitting/remodeling-branch` | [`test_stage2_field_domains.py`](../../tests/unit/test_stage2_field_domains.py) |\n| `UC-47` | `A09` 자금 · 보험 · 리스 · 결제(Treasury) 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/treasury_insurance` | [`engine.py::compare_insurance_programs`](../../src/basisbook/domain/treasury_insurance/engine.py) | `POST /api/v1/treasury/insurance-compare` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-48` | `A09` 자금 · 보험 · 리스 · 결제(Treasury) 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/treasury_insurance` | [`engine.py::compare_financing_lease_and_pg`](../../src/basisbook/domain/treasury_insurance/engine.py) | `POST /api/v1/treasury/financing-and-pg-compare` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-49` | `A09` 자금 · 보험 · 리스 · 결제(Treasury) 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/treasury_insurance` | [`engine.py::compare_tourism_fund_vs_market_loan`](../../src/basisbook/domain/treasury_insurance/engine.py) | `POST /api/v1/treasury/tourism-fund-compare` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-50` | `A10` 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/valuation` | [`engine.py::evaluate_refinancing_and_target_irr_bid`](../../src/basisbook/domain/valuation/engine.py) | `POST /api/v1/valuation/refinancing-and-bid` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-51` | `A10` 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/tax_accounting_kr` | [`taxes.py::evaluate_acquisition_tax_six_branches`](../../src/basisbook/domain/tax_accounting_kr/taxes.py) | `POST /api/v1/tax/acquisition-tax-branches` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-52` | `A10` 소유주 · 자산운용 · 재무 · 세무 · 회계 담당자 | 자금·보험 · 가치평가 · 세무·회계 | 구현·검증 완료 | `src/basisbook/domain/acquisition_dd` | [`engine.py::evaluate_acquisition_due_diligence`](../../src/basisbook/domain/acquisition_dd/engine.py) | `POST /api/v1/acquisition/due-diligence` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-53` | `A11` 보안 · 개인정보 보호 책임자 · 내부 감사자 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/domain/compliance` | [`guard.py::verify_notice_acknowledgment`](../../src/basisbook/domain/compliance/guard.py)<br>[`guard.py::validate_non_high_impact_ai_usage`](../../src/basisbook/domain/compliance/guard.py) | `GET /api/v1/compliance/notice`<br>`POST /api/v1/estimates/from-file`<br>`POST /api/v1/hotel/operations/estimate`<br>`POST /api/v1/budget/optimize`<br>`POST /api/v1/procurement/classify` | [`test_privacy_and_compliance.py`](../../tests/unit/test_privacy_and_compliance.py) |\n| `UC-54` | `A11` 보안 · 개인정보 보호 책임자 · 내부 감사자 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/domain/audit_ledger` | [`engine.py::query_audit_evidence_hashes`](../../src/basisbook/domain/audit_ledger/engine.py)<br>[`engine.py::verify_audit_hash_chain`](../../src/basisbook/domain/audit_ledger/engine.py) | `GET /api/v1/audit/evidence-hashes`<br>`GET /api/v1/history/calculations`<br>`POST /api/v1/history/compare` | [`test_stage3_finance_and_audit.py`](../../tests/unit/test_stage3_finance_and_audit.py) |\n| `UC-55` | `A12` 외부 협업 15개 국가 전문자격사 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/domain/policies` | [`engine.py::compute_preliminary_estimate`](../../src/basisbook/domain/estimation/engine.py)<br>[`claim_verification_policy.py::verify_numeric_claims`](../../src/basisbook/domain/policies/claim_verification_policy.py)<br>[`formatter.py::render_estimate_markdown`](../../src/basisbook/domain/estimation/formatter.py) | `POST /api/v1/estimates/from-file` | [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) |\n| `UC-56` | `A15` 일반 소비자 · 워크인·온라인 구매 고객 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`catalog.py::get_commerce_category_definition`](../../src/basisbook/domain/commerce/catalog.py)<br>[`catalog.py::get_venue_category_definition`](../../src/basisbook/domain/commerce/catalog.py) | `GET /api/v1/commerce/catalog` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-57` | `A15` 일반 소비자 · 워크인·온라인 구매 고객 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-58` | `A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_merchandise_quote`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-59` | `A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_merchandise_quote`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-60` | `A17` 연계 장소(VN-01~08) 파트너 · 입점 운영자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-61` | `A17` 연계 장소(VN-01~08) 파트너 · 입점 운영자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-62` | `A15` 일반 소비자 · 워크인·온라인 구매 고객 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-63` | `A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_merchandise_quote`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-64` | `A15` 일반 소비자 · 워크인·온라인 구매 고객 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_venue_bundle_estimate`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/bundle/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-65` | `A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/domain/commerce` | [`engine.py::evaluate_merchandise_quote`](../../src/basisbook/domain/commerce/engine.py) | `POST /api/v1/commerce/merchandise/estimate` | [`test_commerce_and_venue_engine.py`](../../tests/unit/test_commerce_and_venue_engine.py) |\n| `UC-66` | `A15` 일반 소비자 · 워크인·온라인 구매 고객 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/api` | [`app.py::_register_workspace_routes`](../../src/basisbook/api/app.py)<br>[`security.py::is_workspace_or_static_path`](../../src/basisbook/api/security.py) | `GET /shop` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |\n| `UC-67` | `A16` 전 품목 커머스 · 상품 기획(MD) · 소싱 담당자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/api` | [`app.py::_serve_workspace_html`](../../src/basisbook/api/app.py) | `GET /ops`<br>`GET /hub` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |\n| `UC-68` | `A17` 연계 장소(VN-01~08) 파트너 · 입점 운영자 | 전 품목 커머스(CM-01~10 · 반려동물 · 웰니스) · 연계 장소(VN-01~08) | 구현·검증 완료 | `src/basisbook/api` | [`app.py::_serve_workspace_html`](../../src/basisbook/api/app.py) | `GET /partner` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |\n| `UC-69` | `A12` 외부 협업 15개 국가 전문자격사 | 보안 · 개인정보 · 제휴 · 자격사 | 구현·검증 완료 | `src/basisbook/api` | [`app.py::_serve_workspace_html`](../../src/basisbook/api/app.py) | `GET /audit` | [`test_api_security.py`](../../tests/unit/test_api_security.py) |\n<\!-- use-case-sync:end -->",
      "mermaid_svg_paths": []
    },
    {
      "id": "adr-0002",
      "badge": "ADR-0002 (확정 정본)",
      "title": "마스터 의사결정 정본 (D01~D32 · 1안 확정 · D26=C) 및 v3.0 비순환 아키텍처",
      "summary": "3차례 11개 독립 적대적 반증 감사를 거쳐 확정된 basisbook 1안(D01~D32), 개인정보·저작권·15개 전문업역·2026 세법/노무/조례 기준 및 P0->Tier 0->플러그인 PR 로드맵.",
      "path": "docs/adr/0002-master-decisions-and-v3-architecture.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/adr/0002-master-decisions-and-v3-architecture.md",
      "markdown": "# ADR-0002: `basisbook` 마스터 의사결정 정본 (`D01` ~ `D32`) 및 `v3.0` 비순환 아키텍처\n\n<\!-- [왜] 3차례 11개 독립 적대적 반증 감사(호텔/FM·가치평가·세법·노무·인허가·개인정보·저작권·운영 파이프라인)를 거쳐 사용자가 확정한 1안(D01~D32, D26=C)을 저장소 내부 단일 정본으로 고정해 후속 PR 간 모순과 재논의를 차단한다. -->\n<\!-- [동작] Why·How·Verify·Limit 프레임워크로 v3.0 5계층 플러그인 아키텍처, D01~D32 확정표, 15개 국가 전문자격사 협업 경계, 4등급 저작권 위생 규칙, P0->Tier 0->플러그인 PR 실행 순서를 명문화한다. -->\n<\!-- [확인] docs/use-cases/00-complete-user-use-case-specification.md(UC-01~28 1:1 매핑), make verify-gates-and-tests. -->\n<\!-- [한계] 본 문서는 의사결정 정본이며 각 결정의 실제 코드 반영 여부는 PR별 테스트와 docs/docsync/VERIFICATION.md 기계 실측으로만 완료 판정한다. -->\n\n## 1. 왜 이 결정이 필요한가 (Why · 배경과 반증 요약)\n\n- 초기 `factdiff`에서 확장된 `basisbook`은 호텔 운영 구매·시설관리·고용/노무·실내건축/인허가·다중 가치평가·한국 5대 세목·`K-IFRS` 회계 브리지를 포괄하는 **근거 추적형 가견적·의사결정 지원 엔진**이다.\n- 3차례 11개 독립 적대적 반증(1차 3종, 2차 5종, 3차 무문맥 Cold-Read 3종)에서 아래 핵심 결함과 경계 조건이 실측 확인되었다.\n  1. **공개 저장소 위생 결함**: 루트 `LICENSE` 변조(`non-commercial` 및 고의·중과실 유보 삭제), `scripts/terraform_tag_rollback.py` 청구 계정 식별자 하드코딩, `references/` 4등급 저작권·공공누리 비호환 위험.\n  2. **개인정보·신용정보·국외이전 공백**: 고용·노무 및 금융 모듈 유입 시 `개인정보 보호법`(제23·24·24조의2·28조의8·37조의2)·`신용정보법`·`인공지능 기본법`(제31조·제2조 제4호 사목) 위반 위험과 422 원문 반사.\n  3. **인증·프로브·배포 드리프트 충돌**: `/api/v1/*` 인증 시 5개 비인증 CI/프로브 경로 동시 실패, `cloudrun.tf` `env` 드리프트, `check_deploy_status.py` 거짓 통과, `apis_and_registry.tf` 태그 이미지 무한 누적.\n  4. **2026년 한국 법령·수리 정정**: 대도시 5년 미만 법인 취득세 6분기(`9.4%/5.08%/9.08%/2.2%/6.6%/0%`), 2025 개정 산업안전보건관리비(`2,000만` 임계치·`3.11%/2.28%+432.5만/2.37%`), 민간 `50억+` 퇴직공제(`8,700원/일`), 8단계 상시근로자 임계치(`5~300인`), 15개 국가 전문자격사·법정 등록업종 경계.\n- 사용자는 **`1안` 확정 + `D26=C`(`~/githubs/freeride`는 타 세션 작업 중이므로 수정·OCR 보강 없이 현 상태 유지) + 전체 이용자 유즈케이스 완전 명세 최우선**을 지시했다(2026-12-28).\n\n---\n\n## 2. 어떻게 동작하는가 (How · `v3.0` 확정 구조와 `D01` ~ `D32` 정본)\n\n### 2.1 `v3.0` 단방향 비순환 5계층 플러그인 구조\n\n```text\n[외곽 전처리] Document Pre-Staging | 공공 Open API 팩 | crawl-forge(동결)\n                             | (7종 계약 파일 · 익명 집계만 유입)\n                             v\n[Ingress Guard] api/privacy_guard.py (HTTP 422 차단 + 비반사) + JWT/IAM\n                             |\n                             v\n[Layer 0: kernel/]      Decimal · SourceLocation · 7종 파서 · 금융수학\n[Layer 1: ref_packs/]   시행일 버전 팩 · 4등급 저작권 위생 · 15업역 면책팩\n[Layer 2: engines/]     8대 순수 stdlib 엔진 (형제 import 0건 AST 강제)\n[Layer 3: orch/]        단방향 비순환 그래프(DAG) · 순환참조 원천 차단\n[Layer 4: compliance/]  ComplianceGuardedArtifact (금지명칭·면책·AI표시)\n[Layer 5: Stage]        Tier 0($0~$10 + GCS Lock) -> Tier 1($35~$80)\n```\n\n### 2.2 확정 의사결정 정본표 (`D01` ~ `D32`, 1안 기준 · `D26=C` 예외 반영)\n\n| ID | 영역 | 확정 결정 | 핵심 구현 경계 |\n| :---: | :--- | :---: | :--- |\n| `D01` | 배포 순서 | **A** | 전 이용자 유즈케이스 명세 -> P0 차단 7건 봉합 -> `Tier 0` GCP 실배포·이중 태그 롤백 실증 -> 8대 플러그인 순차 PR |\n| `D02` | 클라우드 티어 | **A** | `Tier 0`(`$0~$10/월`) 무상태 8엔진 + 증적 `Cloud Logging Sink -> GCS Bucket Lock(3~5년, <$0.05/월)` -> 영속 필요 시 `Tier 1` |\n| `D03` | 인증·프로브 계약 | **A** | Cloud Run `allUsers` 유지 + `/`,`/health`,`/ready` 공개 프로브, 계산·분류(`/api/v1/*`) 앱 계층 `JWT/IAM` + `X-Forwarded-For` 우측 홉 + CI/프로브 동시 정합 |\n| `D04` | 수집·전처리 | **A** | `crawl-forge` 독립 동결 보관(삭제 안 함) + 공공 `Open API` 우선 + 외곽 사람 서명 `Document Pre-Staging Gate` |\n| `D05` | AI·오케스트레이션 | **A** | 고정 결정론 파이썬 수식 전용(`gVisor` 동적 재무코드 금지), `Gemini` 추출·요약 한정 + `AI 기본법 제31조` 표시 + 고영향 AI(채용·대출심사) 차단 |\n| `D06` | 유통·사업 경계 | **A** | 1단계 사내 자가 의사결정 전용 -> 2단계 국가 전문자격사 협업 보조 도구 |\n| `D07` | 면책·금지명칭 강제 | **A** | `ComplianceGuardedArtifact` 비우회 내장 + 금지명칭 Fail-Closed + `약관법 제7조` 고의·중과실 유보 + `표시광고법 제10조` 산술 한정 + `HTTP 428` 동의 확인 |\n| `D08` | 전문자격사 핸드오프 | **A** | **15개 법정 업역**(기존 8 + 공인중개사·보험·금융자문·소방시설관리·안전진단전문기관·전기/기계/승강기·특수건강진단기관) 자동 매핑·핸드오프(유상 알선 금지) |\n| `D09` | 지출 분류·3트랙 | **A** | 전사 36+ 유지 + 3트랙(`OPEX` / `FF&E Reserve` / `CAPEX`) + 구조화 `P0` 증빙(`SHA-256`·만기·계측값) |\n| `D10` | `USALI 12판` 깊이 | **A** | `Schedule 1~11, 1-1, 15, 16` 완전형 + 일회성 표식 + 별도 `AnnualStabilizedNoiAdapter` 단방향 연결 |\n| `D11` | 시설관리·`LCC` | **A** | 연면적·층수·설비 기반 6대+ 법정 의무·`P0` 바닥원가 + `ISO 55001/15686-5` `LCC`(`NPV`/`EUAC`) + 읽기 포트 |\n| `D12` | 공통 노무 엔진 | **A** | `engines/labor_hr_kr/` 신설(2026~33 연금 인상·상한·통상임금·건설 4대보험, 익명 집계 스키마 전용) |\n| `D13` | 고용·노무 범위 | **A** | 1단계 8단계 임계치(`5/10/30/50/100/150/200/300`)·장애인부담금 5구간·5인미만/휴게/공휴일·일용세(`2.97%`)·민간 `50억+` 퇴직공제 -> 2단계 4조3교대·E-9·불법파견 |\n| `D14` | 배낭·다년투자 분리 | **A** | 배낭은 단기 `OPEX` 전용 + `max_buckets <= 50,000` 상한, 다년 투자는 `NPV`/`IRR`/`Yield on Cost` 분리 |\n| `D15` | 인허가·3단 총사업비 | **A** | 신축 10/리모 5분기 인허가 + 3단 총사업비(공사+부담금+공기이자/공헌이익 휴업손실) + 위반건축·생활숙박·관광진흥개발기금·상가 환산보증금 |\n| `D16` | 지자체 조례 팩 | **A** | 5대 권역 + 지자체 코드·연도 고시 외부 데이터팩(YAML/JSON), 미등록 시·군 타지역 대체 금지(`Fail-Closed`) |\n| `D17` | 실내건축·제비율 | **A** | 누락 6직종 + 2025 산안비(`2,000만` 임계치·`3.11%/2.28%+432.5만/2.37%`) + 산재 `3.56%` + 경미공사 면허 예외 + `AACE Class 4~5` 표기 |\n| `D18` | 기준 팩 만료 정책 | **A** | `effective_from`/`effective_to` 버전 조회 + 만료 시 경고 및 사람 승인 강제 |\n| `D19` | 가치평가 기법 | **A** | `Tier 1` 5종 상시 + `Tier 2` 4종 목적별 선택, `Tier 3` 코어 제외 |\n| `D20` | 소유권·회계 3모드 | **A** | 1단계 자가소유 + 시장가치 / `K-IFRS 1113` / `K-IFRS 1036` 3모드 엄격 분리 |\n| `D21` | 가치분리·금융제약 | **A** | 러시모어 방법론 기본 + 리파이낸싱 3중 제약(`LTV`/`DSCR`/`Debt Yield`) |\n| `D22` | 한국 5대 세목 | **A** | 2026 법인세(리츠/PFV 제외), 대도시 취득세 6분기(`9.4%/5.08%/9.08%/2.2%/6.6%/0%`), 외투 일몰, 리츠/PFV 2년 추징, 스프링클러 `47조의6`, 창업감면, 사치성 중과, 보유세, 부가세(`2028-12-31`+`10%`·의제매입 `6/106`) |\n| `D23` | `K-IFRS` 8종 브리지 | **A** | 이중 원장 요약(`1016/1040`, `1012` 비할인 이연법인세, `1116`, `1036`, `1118` 2027 `MPM` 차이조정표) |\n| `D24` | 순환참조 차단 | **A** | 단방향 비순환 그래프(DAG) + 외생 공시가격 보유세 + 세후 `IRR` 역산은 외부 `Brent` 1차원 탐색기 전용 |\n| `D25` | `references/` 저작권 | **A** | 8주제 재편성 + 4등급 저작권(`Public-Domain-KR-Copyright-Art7`, `KOGL-Type-1`+`NOTICE`만 커밋 허용; `KOGL-2~4`·민간 DB권·유료 표준·상업 PDF 커밋 금지) + 무단 HTML 스크래핑 제거 |\n| `D26` | `freeride` 보강 | **C (예외 확정)** | **타 세션에서 `freeride` 도서 배치·교안 작업 진행 중이므로 `~/githubs/freeride`는 현 상태 유지(수정·법령 추가·OCR 미수행)** |\n| `D27` | GitHub 거버넌스 | **A** | `coralstay/basisbook` `Public`·Pages·무우회 `main` 보호 완료; `app-prod-*`/`infra-prod-*` Tag Protection Ruleset 및 워크스페이스 등록 보강 |\n| `D28` | 아키텍처 경계 | **A** | 형제 엔진 임포트 `0`건 AST 테스트 + `hotel_operations/engine.py` 분해 + 4대보험 요율 단일화 + 액터 유즈케이스 `Mermaid` 다이어그램 자동 생성 |\n| `D29` | 개인·신용정보 차단 | **A** | `api/privacy_guard.py` 입구 `HTTP 422 Fail-Closed` 차단 + 예외/로그 원문 비반사 + 익명 집계 스키마 + 불변 원장 개인정보 적재 금지 |\n| `D30` | 국외이전 차단 | **A** | `BASISBOOK_ALLOW_OVERSEAS_LLM=false` 기본 + 국내 `Vertex AI asia-northeast3` 우선 + 해외 전송 시 익명 증명 토큰·2차 재스캔 강제 |\n| `D31` | 라이선스·`NOTICE` | **A (2027-01-01 MIT 개정)** | 초기 루트 `LICENSE` `Apache-2.0` 복구 후 2027-01-01 단독 저작권자(`coralstay`) 결정으로 `MIT`로 전환·공식 본문 SHA-256 검증 유지 + `NOTICE` 정보성 귀속 유지 + `references/` 라이선스 세탁 차단 + `canary-rollout-lab`(`AGPL-3.0-only`) CI 비배포 경계 명문화 |\n| `D32` | P0 운영 결함 7건 | **A** | 청구계정 하드코딩 제거·인자화, `cloudrun.tf` `env` ignore, `check_deploy_status.py` 고아자원/`nosniff` Fail-Closed, Rulesets 지원, Artifact Registry `ANY` 정리, `pages.yml` SHA 고정, `app_tag_rollback.py` 서명·태그정리·프로브, 최초 롤백 실증 |\n\n### 2.3 후속 실행 확정 결정 (`O1` ~ `O4`, 2027-01-01) 및 비즈니스·운영 유즈케이스 물리 분리\n\n| ID | 사안 | 확정안 | 실행 기준 |\n| :---: | :--- | :---: | :--- |\n| `O1` | `ADR-0001` 대 `ADR-0002` 충돌 해소 | **A** | `ADR-0001`의 `gVisor` 동적 재무코드(`D05`)·해외 `Google AI Studio` 직접 전송(`D30`)을 공식 대체하고, `Temporal`·`LangGraph`·영속 저장소·메신저 채널은 `Tier 1+` 선택 확장으로 격리 |\n| `O2` | 패키지 디렉터리 구조 | **A** | 현행 `src/basisbook/domain/<모듈>` + `src/basisbook/api/` 구조 유지, 형제 도메인 `import` `0`건 추상 구문 트리 검사로 내부 경계 강제 |\n| `O3` | `D03` 앱 계층 인증 방식 | **A** | 공개 프로브 4종(`/`, `/health`, `/ready`, `/api/v1/capabilities`) 비인증 유지 + 계산·분류 경로 앱 계층 `Bearer`/API Key 인증(`Secret Manager` 주입) -> 추후 `OIDC JWT` 확장 |\n| `O4` | 저장소 경계 및 유즈케이스 분리 | **단일 저장소 + 2-트랙 분리** | 현 단계 단일 저장소(`basisbook`) 유지(비공개 데이터팩·`Tier 1` 영속 원장·독립 제품화 신호 시 추출); **비즈니스(`A01`~`A12`, `UC-01`~`UC-55`)**는 `docs/use-cases/`에, **기준 데이터·플랫폼 운영(`A13`~`A14`, `OPS-01`~`OPS-08`)**은 `docs/runbooks/`에 물리 분리하고 각각 `Mermaid` 액터 다이어그램을 자동 생성 |\n\n---\n\n## 3. 무엇으로 확인하는가 (Verify · 판정 기준)\n\n1. **명세 및 다이어그램 정합성**: 비즈니스 정본([`docs/use-cases/catalog.json`](../use-cases/catalog.json), `12`대 액터 `55`건)과 운영 정본([`docs/runbooks/ops-use-cases.json`](../runbooks/ops-use-cases.json), `2`대 액터 `8`건), 자동 생성 `Mermaid` 액터 다이어그램 2종([`01-actor-use-case-diagrams.md`](../use-cases/01-actor-use-case-diagrams.md), [`ops-actor-use-case-diagrams.md`](../runbooks/ops-actor-use-case-diagrams.md))이 `make check-use-cases-and-ast` 및 `make check-onboarding-site`에서 `0`건 위반으로 통과한다.\n2. **공개 저장소 위생**: `scripts/check_license_policy.py`가 루트 `LICENSE` 공식 `MIT` 본문 무결성을 검증하고, 저장소 전체에서 청구 계정 하드코딩 문자열이 `0`건임을 확인한다.\n3. **후속 PR 단계 검증**: 각 PR에서 P0 차단 해제 -> `Tier 0` 실배포·이중 태그 롤백(`10~20초`) 실증 -> 도메인별 골든 테스트 및 추상 구문 트리 경계 테스트 통과로 단계별 완료를 판정한다.\n\n---\n\n## 4. 어디까지이고 대가 · 한계는 무엇인가 (Limit & Trade-off)\n\n- **적용 경계**: `D26=C`에 따라 `~/githubs/freeride` 저장소는 읽기 전용으로만 취급하며 일절 쓰기·OCR·법령 다운로드를 수행하지 않는다. 공개 법령 스냅샷이 필요하면 `basisbook/references/` 내부에만 저작권 4등급 규칙(`저작권법 제7조`)에 맞춰 저장한다.\n- **대가 · 한계**: 1안은 P0 봉합과 `Tier 0` 실배포·롤백 실증을 먼저 끝낸 뒤 2차(노무·시설·인허가·조례)와 3차(가치평가·5대세목·`K-IFRS`) 엔진을 순차 PR로 합류시키므로, 첫 라이브 배포 직후에는 `UC-01~11, 13~17, 27~28` 범위가 먼저 가동된다.",
      "mermaid_svg_paths": []
    },
    {
      "id": "expenditure-taxonomy-diagrams",
      "badge": "전사 지출 36종 · 다이어그램",
      "title": "OPEX 4대 영역 · CAPEX 실내건축 10대 공종 · P0/P1 자동 분류 · 크롤링 분리 경계",
      "summary": "호텔(USALI 12판)·사무/IT·주변 액티비티·금융상품(OPEX 26종)과 실내건축·리모델링(CAPEX 10대 공종) 분리, P0 증빙 판정, 외부 크롤러 분리 4종 Mermaid 다이어그램.",
      "path": "docs/use-cases/16-full-expenditure-taxonomy-and-crawl-boundary.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/use-cases/16-full-expenditure-taxonomy-and-crawl-boundary.md",
      "markdown": "# 전체 비용 지출 분류 체계 · P0/P1 자동 분류 · 크롤링 경계 유즈케이스\n\n<\!-- [왜] 일상 운영 지출(OPEX)과 실내건축·리모델링 공사(CAPEX)를 회계·결재·단가 차원에서 분리하고, 호텔·사무/IT·주변 액티비티·금융상품·실내건축 모든 상황에 대한 유즈케이스 다이어그램과 크롤링 분리 경계를 한눈에 이해하도록 정리한다. -->\n<\!-- [동작] 4개 Mermaid 유즈케이스·흐름 다이어그램, 36종 표준 분류 요약, P0/P1 판정 규칙, 비정형 크롤러 분리 아키텍처 근거(Why·How·Verify·Limit)를 src/basisbook/domain/expenditure_taxonomy/ 코드와 1:1 매핑한다. -->\n<\!-- [확인] PYTHONPATH=src python3 -B -m unittest tests/unit/test_expenditure_taxonomy.py -v 및 POST /api/v1/procurement/classify. -->\n<\!-- [한계] 비정형 웹 페이지 수집 자체는 외부 격리 크롤러 서비스(crawl-forge 설계 경계)가 수행하며 basisbook는 정제된 7종 파일 계약만 직접 수용한다. -->\n\n---\n\n## 1. 전체 상황 유즈케이스 다이어그램 (행위자 × 5대 도메인 × 17개 유즈케이스)\n\n```mermaid\nflowchart LR\n    subgraph Actors[\"요청 행위자 (Actors)\"]\n        A1[\"호텔 객실·식음료·시설팀\"]\n        A2[\"사무·경영지원·IT·FinOps팀\"]\n        A3[\"컨시어지·주변 제휴 기획자\"]\n        A4[\"재무·자금·보험 담당자\"]\n        A5[\"실내건축·리모델링·신축 PM\"]\n        A6[\"총지배인·경영진·감사\"]\n    end\n\n    subgraph TrackA[\"트랙 A: 일상 운영 구매·비용 지출 (OPEX · 26종)\"]\n        UC_HOTEL[\"호텔 운영 가견적 · USALI 12판<br/>UC-01~04, UC-13, UC-14\"]\n        UC_OFFICE[\"사무용품 · 전산장비 · 클라우드/SaaS · 보안<br/>UC-16 (OPEX IT/Office)\"]\n        UC_NEARBY[\"주변 식당 · 상점 · 해양/문화 액티비티 · 셔틀<br/>UC-12, UC-16 (Nearby)\"]\n        UC_FIN[\"화재/배상/사이버 보험 · 대출 · 리스 · PG/금융상품<br/>UC-16 (Finance/Treasury)\"]\n    end\n\n    subgraph TrackB[\"트랙 B: 리모델링·신축·실내건축공사 (CAPEX · 10대 공종)\"]\n        UC_CONST[\"철거·목공·방수타일·마감·창호·기계·전기·소방·가구·제비율<br/>UC-09, UC-10, UC-16 (CAPEX)\"]\n    end\n\n    subgraph CoreEngine[\"공통 결정론적 판단 코어 (basisbook)\"]\n        CLASSIFY[\"Python 자동 분류 · P0/P1 증빙 판정<br/>classify_purchase_request()\"]\n        CRAWL_GATE[\"입력 채널 라우팅<br/>7종 파일 직결 vs 외부 크롤러 위임 (UC-15, UC-17)\"]\n        KNAPSACK[\"OPEX/CAPEX 분리 다중선택 배낭 최적화<br/>UC-05~08\"]\n        GUARD[\"환각 수치·만료 견적·타 테넌트 차단<br/>UC-11\"]\n    end\n\n    A1 --> UC_HOTEL\n    A2 --> UC_OFFICE\n    A3 --> UC_NEARBY\n    A4 --> UC_FIN\n    A5 --> UC_CONST\n\n    UC_HOTEL --> CLASSIFY\n    UC_OFFICE --> CLASSIFY\n    UC_NEARBY --> CRAWL_GATE --> CLASSIFY\n    UC_FIN --> CLASSIFY\n    UC_CONST --> CLASSIFY\n\n    CLASSIFY --> KNAPSACK --> GUARD --> A6\n```\n\n---\n\n## 2. 트랙 A(일상 운영 OPEX) vs 트랙 B(실내건축 CAPEX) 36종 표준 분류 지도\n\n일상적인 운영 구매와 리모델링·신축 실내건축공사는 **회계 기준(당기비용 대 자본화)·단가 구조(개당/구독/요율 대 일위대가/제비율)·결재선(부서/재무 대 시설위원회/이사회)** 이 근본적으로 다르므로 두 트랙을 예산 통에서부터 분리한다.\n\n```mermaid\nflowchart TB\n    ROOT[\"모든 비용 지출 요청 (36종 표준 분류)\"]\n    ROOT --> TRACK_A[\"트랙 A: 일상 운영 구매·비용 지출 (OPEX · 26종)\"]\n    ROOT --> TRACK_B[\"트랙 B: 리모델링·신축·실내건축공사 (CAPEX · 10대 공종)\"]\n\n    TRACK_A --> D1[\"1. 호텔 일상 운영 (8종)<br/>USALI 12판 · 관광진흥법 · 질병관리청\"]\n    TRACK_A --> D2[\"2. 사무·전산·IT 기업 운영 (7종)<br/>K-IFRS 판관비 · ITAM · FinOps · ISMS-P\"]\n    TRACK_A --> D3[\"3. 주변 상권·액티비티·제휴 (5종)<br/>거리/반경 · 시즌 · 날씨 · 수수료\"]\n    TRACK_A --> D4[\"4. 금융상품·보험·리스·결제 (6종)<br/>K-IFRS 1109/1116 · 보험업법 · 여전법\"]\n\n    D1 --> D1_LIST[\"객실 린넨·어메니티 / 세탁·하우스키핑 / 식자재·음료 / 주방소모품<br/>시설수선·에너지·레지오넬라 / 프런트·야간·보안 / OTA·마케팅 / FF&E 보충\"]\n    D2 --> D2_LIST[\"사무용품·복사용지·탕비 / 복리후생·법정교육 / 노트북·모니터·전산장비<br/>클라우드·AI API 토큰 / SaaS·ERP·IDE 구독 / ISMS-P·도메인·SSL / 법무·세무 자문\"]\n    D3 --> D3_LIST[\"주변 제휴 식당·카페 바우처 / 해양·산악 야외 액티비티 / 문화·전시·스파<br/>공항 셔틀·렌터카 / 주변 편의점·상점 시장가 비교\"]\n    D4 --> D4_LIST[\"화재·재산종합·영업배상 보험 / 사이버·D&O·보증보험 / 대출이자·보증료<br/>장비·차량 리스·렌탈 / PG·카드·환전 수수료 / MMF·CMA·환헤지 운용보수\"]\n\n    TRACK_B --> C1[\"01 가설·보양·철거·폐기물 (KCS 41 10)\"]\n    TRACK_B --> C2[\"02 목공·경량철골·석고보드·천장·도어\"]\n    TRACK_B --> C3[\"03 방수·미장·포세린 타일·석재\"]\n    TRACK_B --> C4[\"04 친환경 도장·방염벽지·바닥 마감\"]\n    TRACK_B --> C5[\"05 금속·강화유리·샤워부스·창호·방화문\"]\n    TRACK_B --> C6[\"06 기계설비·배관·위생도기·냉난방(HVAC)\"]\n    TRACK_B --> C7[\"07 전기·분전반·LED·객실제어(RMS)·CCTV\"]\n    TRACK_B --> C8[\"08 소방·스프링클러·방염필증·설계·감리·인허가\"]\n    TRACK_B --> C9[\"09 제작가구·붙박이장·로비 카운터·사인물\"]\n    TRACK_B --> C10[\"10 간접노무·4대보험·안전관리비·일반관리비·이윤·예비비 (조달청 2026)\"]\n```\n\n---\n\n## 3. 구매 요청 당사자의 P0/P1 자동 분류·증빙 판정·결재선 흐름도\n\n당사자가 자유 텍스트 요청서와 희망 등급(`P0`/`P1`/`P2`)을 제출하면, 파이썬 결정론적 분류기(`src/basisbook/domain/expenditure_taxonomy/classifier.py`)가 트랙 분리·표준 코드 매핑·객관 증빙 판정·결재선 라우팅을 대규모 언어 모델 추측 없이 수행한다.\n\n```mermaid\nsequenceDiagram\n    actor Requester as 구매요청 당사자\n    participant API as FastAPI (/api/v1/procurement/classify)\n    participant Classifier as Python 분류·판정기 (classifier.py)\n    participant Optimizer as 배낭 최적화기 (optimizer.py)\n    participant Approver as 트랙별 결재선\n\n    Requester->>API: 요청 제목·설명·금액·희망 P0/P1·증빙·장소·출처 URL 제출\n    API->>Classifier: RawPurchaseRequest 전달\n    Classifier->>Classifier: 1. 36종 사전 매칭 -> OPEX vs CAPEX 분리\n    Classifier->>Classifier: 2. 출처 URL/비정형 여부 -> 외부 크롤러 선행 여부 판정\n    alt 당사자가 P0 요청 + 법정/안전/판매중단/계약 증빙(8자 이상) 존재\n        Classifier-->>Classifier: CONFIRMED_P0 확정\n    else 당사자가 P0 요청했으나 사유·증빙 누락\n        Classifier-->>Classifier: DOWNGRADED_UNVERIFIED_P0 (자동 P1 강등 + 필수 증빙 체크리스트 반환)\n    end\n    Classifier->>Classifier: 3. 트랙·도메인·금액별 결재선 지정 (부서/IT FinOps/재무/시설위/이사회)\n    Classifier->>Optimizer: OPEX 버킷 / CAPEX 버킷 별도 BudgetRequestItem 변환\n    Optimizer-->>Approver: P0 선배정 + P1 최대 가치 조합 + 미증빙 강등 목록 보고서 전달\n```\n\n---\n\n## 4. 비정형 웹 크롤링 분리 경계 아키텍처 (왜 `basisbook`에서 따로 떼는가)\n\n```mermaid\nflowchart LR\n    subgraph ExternalWeb[\"외부 비정형 웹 생태계 (신뢰 불가 영역)\"]\n        W1[\"주변 상점 메뉴판·액티비티 요금 페이지\"]\n        W2[\"온라인 몰 사무용품·전산장비 공개 단가\"]\n        W3[\"공공 고시·보험/금융 공시 웹페이지\"]\n    end\n\n    subgraph IsolatedCrawler[\"독립 수집 서비스 (crawl-forge 경계 · 별도 런타임)\"]\n        C1[\"RFC 9309 robots.txt · llms.txt · TDMRep 준수 게이트\"]\n        C2[\"27-CIDR SSRF 방어 · Playwright 격리 브라우저\"]\n        C3[\"정규화 변환기 -> JSONL / YAML / Markdown + SHA-256 + fetched_at\"]\n    end\n\n    subgraph DirectFiles[\"사용자 직접 제출 7종 파일\"]\n        F1[\"CSV · TSV · JSON · JSONL · YAML · Markdown · TXT\"]\n    end\n\n    subgraph BasisbookCore[\"basisbook 결정론적 계산·의사결정 코어 (아웃바운드 네트워크 0)\"]\n        FD1[\"7종 형식 허용 게이트 (PDF/HTML/XML 차단)\"]\n        FD2[\"OPEX/CAPEX 36종 자동 분류 · P0/P1 증빙 판정\"]\n        FD3[\"Decimal 가견적 · USALI 12판 · 일위대가 · 배낭 최적화\"]\n    end\n\n    W1 & W2 & W3 --> C1 --> C2 --> C3\n    C3 -- \"계약 아티팩트 (JSONL/Markdown + 출처 URL·해시)\" --> FD1\n    F1 --> FD1\n    FD1 --> FD2 --> FD3\n```\n\n### 분리 아키텍처 의사결정 근거 (`Why · How · Verify · Limit`)\n\n| 항목 | 내용 |\n| :--- | :--- |\n| **왜 분리하는가 (Why)** | 웹 크롤링은 외부 비신뢰 URL 접속, `Playwright`/Chromium 대용량 메모리(`1~2 GiB`), `SSRF` 방어, 프록시/재시도 큐, `robots.txt`/`llms.txt` 법적 준수 계층이 필요하다. 반면 `basisbook`는 **외부 네트워크 아웃바운드 0, `tier0` 초경량(`min=0`, 월 `$0~$10`), 결정론적 `Decimal` 계산**이 핵심이다. 둘을 한 컨테이너·한 서비스에 합치면 브라우저 취약점·메모리 폭주·과금 급증이 재무·가견적 코어에 직접 전파된다. |\n| **어떻게 연결하는가 (How)** | 독립 크롤러(`crawl-forge` 등 별도 서비스)가 비정형 웹을 수집·정제해 **`JSONL`/`YAML`/`Markdown` + `source_url`·`fetched_at`·`sha256` 출처 봉투**로 출력하면, `basisbook`는 기존 7종 파서로 그대로 검증·분류·가견적한다. `basisbook` 분류기(`classifier.py`)는 `http://`/`https://` 또는 `is_unstructured_web_source=True` 요청을 `EXTERNAL_CRAWLER_NORMALIZATION_REQUIRED`로 표시해 앞단 크롤러 경계로 안내한다. |\n| **무엇으로 확인하는가 (Verify)** | `tests/unit/test_expenditure_taxonomy.py`에서 URL 출처 요청이 `EXTERNAL_CRAWLER_NORMALIZATION_REQUIRED`로 분리 라우팅됨을 검증하고, `tests/unit/test_domain_policies.py` AST 검사로 `basisbook` 도메인 코어에 `httpx`/`playwright`/`requests` 등 네트워크 import가 `0`건임을 강제한다. |\n| **어디까지이고 한계는 무엇인가 (Limit)** | 두 서비스 간 계약 파일 스키마(`JSONL` 필수 필드) 버전을 함께 관리해야 하며, 실시간 동기 HTTP 응답 안에서 즉시 웹 크롤링을 끝내는 용도가 아니라 비동기 수집 -> 정규화 아티팩트 전달 구조로 운영한다. |",
      "mermaid_svg_paths": [
        "diagrams/mmd-034e5e74fd490564.svg",
        "diagrams/mmd-25f0263ebff72ba8.svg",
        "diagrams/mmd-c6e0da185ee6a07f.svg",
        "diagrams/mmd-8c45218e448b2f8d.svg"
      ]
    },
    {
      "id": "hotel-remodeling-srs",
      "badge": "호텔 · 리모델링 SRS",
      "title": "호텔 운영 조달·USALI·리모델링 예산 최적화 요구사항 명세 (FR-101~110)",
      "summary": "USALI 12판 월간 운영 가견적, 2026 등급·레지오넬라 P0 감사, 증빙 기반 P0/P1 분리, 배낭 최적화, 2026 공표 노임·제비율 요구사항.",
      "path": "docs/requirements/hotel-ops-and-remodeling-srs.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/requirements/hotel-ops-and-remodeling-srs.md",
      "markdown": "# 호텔 운영 조달 및 호텔 리모델링 가견적 · 예산 최적화 요구사항 명세서 (`SRS` · `EARS`)\n\n<\!-- [왜] 호텔 내부 운영(구매·인력·경비)과 호텔 리모델링(건축·실내건축 표준품셈 일위대가) 요청이 예산 상한 안에서 객관적 증빙과 수학적 최적화로 결정되도록 요구사항을 고정한다. -->\n<\!-- [동작] 상위 목표(G-101~G-103), 환경 가정(ASM-101~ASM-102), 기능 요구사항(FR-101~FR-106), 정량 품질 요구사항(NFR-101~NFR-102)과 검증 식별자(TEST-101~TEST-108)를 매핑한다. -->\n<\!-- [확인] ~/githubs/bin/req-lint check --strict docs/requirements/hotel-ops-and-remodeling-srs.md 및 make test-unit-domain. -->\n<\!-- [한계] 고객군별 주변 음식점·액티비티 제휴 패키지(경계 C)와 표준품셈 정형(CSV/JSON/YAML) 단가표 일괄 적재 어댑터는 2차 단계에서 연결하며 PDF 변환은 제외한다. -->\n\n## 1. 시스템 목적 및 상위 목표 (`Goals`)\n\n| Goal ID | 상위 목표 (`Why`) | 성공 판정 기준 (`Falsification / Acceptance`) | 비범위 경계 (`Out-of-Scope`) |\n| :---: | :--- | :--- | :--- |\n| `G-101` | 주관적 `P0` 남발을 막고 객관적 증빙과 최소 필수 수량 분리로 운영 정지·안전 필수 구매를 예산에서 최우선 보호한다 | 증빙이 없는 `P0` 요청이 `100%` `P1`로 강등되고, 검증된 `P0` 누락이 `0`건이며 예산 적자 시 부족액을 정확히 산출한다 | 부서 간 정치적 우선순위 조정이나 최종 예산 증액 결재는 사람이 수행한다 |\n| `G-102` | 잔여 예산 안에서 4축 가치 점수(재무·고객·성수기·공급위험)와 대체 옵션을 다중 선택 배낭 최적화로 풀어 최적 구매·리모델링 조합을 제시한다 | 동적 계획법 결과가 소규모 전수 부분집합 탐색 최댓값과 `100%` 일치하고 잔여 예산 초과가 `0`원이다 | 비선형 장기 투자 포트폴리오 최적화는 범위 밖이다 |\n| `G-103` | 호텔 리모델링 건축·실내건축 공종에 대한건설협회 시중노임단가와 조달청 제비율 구조를 적용해 일위대가 가견적을 결정론적으로 산출한다 | 2026년 하반기 공표 노임단가 및 재료비 제외 이윤·사회보험료 산출 오차가 `0`원이고 모든 출처 기준일이 기록된다 | 신축 구조물 구조계산 및 인허가 도면 작성은 범위 밖이며 호텔 리모델링으로 한정한다 |\n| `G-104` | 호텔 성급(1~5성)·객실 수·점유율·세탁 방식과 보유 도서·2026 공표 운영기준(USALI 12판 · 관광호텔업 등급평가지표 · 2026 최저임금/4대보험 · 질병관리청 레지오넬라 지침)을 결합해 월간 운영 가견적과 법정 `P0` 결격 경보를 산출한다 | 2026 최저임금(`10,320`원)·4대보험·야간 50% 가산·린넨 `3~5 PAR`·등급보류 항목 탐지 및 USALI `GOP`/`CPOR` 산출 오차가 `0`원이다 | 실시간 PMS/POS 회계전표 자동 기장은 2차 어댑터 범위이며 도메인 코어는 순수 결정론적 계산만 수행한다 |\n\n---\n\n## 2. 도메인 지식 및 환경 가정 (`D` — `Domain Assumptions`)\n\n| ID | 우선순위 | 환경 가정 진술 (`World / Environment Fact`) | 가정 붕괴 시 감지 · 완화 수단 (`Verify`) |\n| :---: | :---: | :--- | :--- |\n| `ASM-101` | `P0` | 대한건설협회 시중노임단가(1일 8시간 기본급 기준)와 조달청 제비율은 공표 시점(상반기 1월 1일 · 하반기 9월 1일)마다 개정되므로 기준일을 명시해 적재한다 | `TEST-106` (노임단가 테이블의 공표 기관·적용일 메타데이터 누락 차단 확인) |\n| `ASM-102` | `P1` | 배낭 최적화의 예산 금액은 지정된 예산 버킷 단위(예: `10,000원` 단위 올림 정규화)를 적용해 다항 시간 내 정확해를 계산한다 | `TEST-104` (전수 부분집합 탐색 결과와 동적 계획법 최적해 일치 확인) |\n| `ASM-103` | `P0` | 2026년 대한민국 최저시급(`10,320원`), 4대보험 사업주 부담률(숙박·음식점업 산재 `0.86%` 포함), 한국관광공사 2026 등급평가지표, 질병관리청 2026 레지오넬라 지침은 기준일과 출처 스냅샷(`references/docs/hotel-operations/`)을 함께 버전 관리한다 | `TEST-109` · `TEST-112` (법정 요율·등급보류 감사 정합성 및 `references/sync_references.py --check`) |\n\n---\n\n## 3. 기능 요구사항 (`S` — `Functional Requirements`, `EARS` 구문)\n\n| ID | 우선순위 | EARS 유형 | 요구사항 명세 (`RFC 2119` 규범 동사 필수) | 상위 목표 | 검증 식별자 (`Verify`) |\n| :---: | :---: | :--- | :--- | :---: | :---: |\n| `FR-101` | `P0` | `Unwanted-Behavior` | 만약 구매·리모델링 요청이 `P0` 사유(`SAFETY_OR_LAW`, `ROOM_OUTAGE_PREVENTION`, `CONTRACTED_BOOKING`)를 선언했으나 증빙 요약(`mandatory_evidence_summary`)이 비어 있으면, `basisbook`는 해당 요청을 `P1`로 강등하고 `unverified_p0_demoted` 경고를 반드시 기록해야 한다. | `G-101` | `TEST-101` |\n| `FR-102` | `P0` | `Event-Driven` | 단일 구매 요청에 최소 필수 수량 옵션(`minimum_mandatory_option`)과 추가 여유·등급 업그레이드 옵션(`discretionary_options`)이 함께 제출될 때, `basisbook`는 최소 필수분만 `P0`로 선배정하고 추가 증분 비용과 증분 가치를 `P1` 배낭 후보로 반드시 분리해야 한다. | `G-101` | `TEST-102` |\n| `FR-103` | `P0` | `Unwanted-Behavior` | 만약 검증된 `P0` 필수 항목 총합이 가용 예산(`total_budget_krw`)을 초과하면, `basisbook`는 `is_mandatory_budget_deficit=True`, 정확한 부족 금액(`mandatory_deficit_krw`), `requires_human_approval=True`를 반드시 반환하고 `P1` 선택을 중단해야 한다. | `G-101` | `TEST-103` |\n| `FR-104` | `P0` | `Complex` | 검증된 `P0` 선배정 후 잔여 예산이 `0원` 이상인 상태에서 `P1`·`P2` 후보와 대체 옵션이 존재할 때, `basisbook`는 4축 가중 가치 점수(재무 기여·고객군 영향·성수기 임박도·공급 위험도)에서 불확실성 패널티를 차감한 총 가치를 최대화하는 다중 선택 배낭 최적 조합과 보류 항목별 사유를 반드시 반환해야 한다. | `G-102` | `TEST-104` |\n| `FR-105` | `P0` | `Event-Driven` | 호텔 리모델링 공종 레시피(`CompositeRateRecipe`: 자재·노무 품·경비·영업중 할증률)가 입력될 때, `basisbook`는 대한건설협회 시중노임단가와 자재 할증률을 적용해 단위당 일위대가(`UnitPriceCandidate`)를 `Decimal`로 산출하고 출처 메타데이터를 반드시 부착해야 한다. | `G-103` | `TEST-105` |\n| `FR-106` | `P0` | `Event-Driven` | 호텔 리모델링 공사 원가를 적산할 때, `basisbook`는 조달청 제비율 구조(간접노무비 · 건강보험 `3.595%` · 국민연금 `4.75%` · 노인장기요양 `건강보험의 13.14%` · 산업안전보건관리비 · 일반관리비 · 재료비 제외 이윤 · 부가가치세)를 분리 항목으로 반드시 계산해야 한다. | `G-103` | `TEST-106` |\n| `FR-107` | `P0` | `Unwanted-Behavior` | 만약 호텔 운영 프로필에 입력된 하우스키핑 또는 프런트 시급이 2026년 법정 최저임금(`10,320원`) 미만이면, `basisbook`는 가견적 산출을 즉시 거부하고 `ValueError`로 반드시 차단해야 한다. | `G-104` | `TEST-109` |\n| `FR-108` | `P0` | `Event-Driven` | 호텔 운영 프로필(성급·객실 수·점유율·3교대 프런트·세탁 방식)이 입력될 때, `basisbook`는 성급별 하우스키핑 생산성, 근로기준법 제56조 야간 `50%` 가산, 2026 사업주 4대보험 배수, `3~5 PAR` 부족분 `P0` 분리 및 `USALI 12판` `GOP`·`CPOR`·`FF&E` 적립금을 반드시 산출해야 한다. | `G-104` | `TEST-110` |\n| `FR-109` | `P0` | `Event-Driven` | 호텔 성급·안전·위생 준수 감사를 실행할 때, `basisbook`는 한국관광공사 2026 등급평가지표 필수 결격 조건(`PMS`·외국어 인력·식음료업장 수·연회 `50인`·`CCTV 30일`)과 질병관리청 2026 레지오넬라 수온 기준(`온수탱크 >=60℃`, `말단 >=50℃`, `냉수 <=20℃`) 위반을 `ComplianceGapAlert`로 반드시 반환해야 한다. | `G-104` | `TEST-112` |\n| `FR-110` | `P1` | `Event-Driven` | 호텔 월간 운영 가견적 결과를 예산 배낭 최적화로 연계할 때, `basisbook`는 `USALI` 계정별 원가 항목을 `P0` 필수와 `P1` 재량·적립 `BudgetRequestItem`으로 변환하고 공정거래위원회 고시 내용연수 기반 연차 교체 기준을 반드시 제공해야 한다. | `G-104` | `TEST-113` |\n\n---\n\n## 4. 정량 품질 요구사항 (`S` — `Quality / Non-Functional Requirements`)\n\n| ID | 우선순위 | 품질 속성 (`ISO 25010`) | 정량 요구사항 명세 (수치 · 단위 필수) | 상위 목표 | 검증 식별자 (`Verify`) |\n| :---: | :---: | :--- | :--- | :---: | :---: |\n| `NFR-101` | `P0` | 이식성 · 순수성 | `src/basisbook/domain/budget_optimizer/`, `src/basisbook/domain/remodeling/`, `src/basisbook/domain/hotel_operations/` 모듈은 항상 외부 서드파티 패키지 `0개`, 파이썬 표준 라이브러리만으로 반드시 동작해야 한다. | `G-102` | `TEST-107` |\n| `NFR-102` | `P0` | 정확성 · 성능 | `20개` 구매·리모델링 요청(각 최대 `3개` 옵션)과 `50,000,000원` 예산을 최적화할 때, `basisbook`는 로컬 단일 코어 기준 `250ms` 이내에 결정론적 해시와 최적안을 반드시 반환해야 한다. | `G-102` | `TEST-108` |",
      "mermaid_svg_paths": []
    },
    {
      "id": "estimation-srs",
      "badge": "SRS · 유저 스토리",
      "title": "가견적 엔진 유저 스토리(US-01~08) 및 EARS 요구사항 명세",
      "summary": "재료·노무·경비 가견적의 가격 결정 기준 5축, 8개 유저 스토리, ISO/IEC/IEEE 29148·EARS 검증 추적 표.",
      "path": "docs/requirements/preliminary-estimation-srs.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/requirements/preliminary-estimation-srs.md",
      "markdown": "# 가견적 엔진 유저 스토리 및 요구사항 명세서 (`SRS` · `EARS`)\n\n<\!-- [왜] 재료비·노무비·경비·물품 구매 가견적 엔진의 가격 결정 기준과 8개 유저 스토리를 검증 가능한 요구사항으로 고정해 구현·테스트·온보딩 문서 간 기준을 일치시킨다. -->\n<\!-- [동작] 상위 목표(G-001~G-003), 환경 가정(ASM-001~ASM-002), 유저 스토리(US-01~US-08), EARS 기능 요구사항(FR-001~FR-008), 정량 품질 요구사항(NFR-001~NFR-003)을 테스트 식별자와 1:1 매핑한다. -->\n<\!-- [확인] ~/githubs/bin/req-lint check --strict docs/requirements/preliminary-estimation-srs.md 및 make test-unit-domain. -->\n<\!-- [한계] 1단계에서는 순수 Decimal 적산·비교 엔진, PDF 제외 7종 파일 파서, 마크다운/명령줄 출력을 구현하며 웹 화면과 인프라 어댑터는 2~3단계에서 연결한다. -->\n\n## 1. 시스템 목적 및 상위 목표 (`Goals`)\n\n| Goal ID | 상위 목표 (`Why`) | 성공 판정 기준 (`Falsification / Acceptance`) | 비범위 경계 (`Out-of-Scope`) |\n| :---: | :--- | :--- | :--- |\n| `G-001` | 재료비·노무비·경비 및 물품 구매 가견적을 대규모 언어 모델 암산 없이 `Decimal`로 0원 오차로 산출한다 | 동일 입력·동일 `PricingPolicy` 10회 반복 시 계산 결과 해시가 100% 일치하고 항목 합계 오차가 `0`원이다 | 법적 구속력이 있는 최종 계약 견적서·세무 신고서 발행은 범위 밖이다 |\n| `G-002` | 복수 거래처 견적·단가표·실거래가 간 단위·부가가치세·통화·유효기간 차이를 정규화하고 기준별 가견적을 비교한다 | 부가가치세 포함/별도·포장 단위·환율 정규화 및 4종 단가 채택 기준 비교 테스트가 100% 통과한다 | 비정형 설계 도면의 자동 물량 산출은 1단계 범위 밖이다 |\n| `G-003` | 가견적서의 모든 수치에 원본 문서 좌표와 계산 근거를 연결하고 근거 부족·임계 초과 시 사람 개입 승인을 강제한다 | 근거 없는 추정 항목이나 유효기간 만료 단가가 포함되면 자동 확정이 차단되고 `requires_human_approval=True`를 반환한다 | 외부 전자결재 시스템 자동 결재 연동은 1단계 범위 밖이다 |\n\n---\n\n## 2. 유저 스토리 목록 (`US-01` ~ `US-08`)\n\n| 스토리 ID | 역할 -> 행동 -> 목적 | 연결 요구사항 |\n| :---: | :--- | :---: |\n| `US-01` | 견적 담당자로서, `PDF`를 제외한 정형(`CSV`·`TSV`)·반정형 3종(`JSON`·`JSONL`·`YAML`)·비정형 2종(`Markdown`·`TXT`) 견적 파일과 기준표를 올려 품목·단위·단가·부가가치세 기준·유효기간을 원본 좌표와 함께 원장화한다. | `FR-001` |\n| `US-02` | 견적 담당자로서, 단위·부가가치세·통화·유효기간이 다른 단가 근거가 섞여 있을 때 정규화 규칙을 적용하거나 불일치 경고를 받는다. | `FR-002` |\n| `US-03` | 견적 담당자로서, 단가 채택 기준 4종(최저가·중앙값/절사평균·최근 실거래가·기준 단가표)과 손실률·제경비율·이윤율·절사 단위를 정책으로 선택한다. | `FR-003` |\n| `US-04` | 견적 담당자로서, 재료비·노무비·경비 내역을 입력해 `Decimal` 기반 확정 소계·총액과 하한/기준/상한 3구간 가견적을 산출한다. | `FR-004` |\n| `US-05` | 의사결정자로서, 두 가격 결정 기준 또는 거래처 조합의 가견적을 나란히 비교해 항목별 차액과 총액 증감률을 확인한다. | `FR-005` |\n| `US-06` | 검토자로서, 가견적 표의 모든 숫자에 대해 원본 문서 해시·페이지/시트·셀 좌표와 적용된 계산 수식을 역추적한다. | `FR-006` |\n| `US-07` | 승인권자로서, 단가 근거 부재·유효기간 경과·예산 상한 초과 가견적이 승인 대기 상태로 멈추고 승인 시 감사 기록이 남도록 통제한다. | `FR-007` |\n| `US-08` | 견적 담당자로서, 산출된 가견적서와 근거 부록을 마크다운·`CSV`·`JSON`으로 내보내고 명령줄·웹에서 동일 결과를 확인한다. | `FR-008` |\n\n---\n\n## 3. 도메인 지식 및 환경 가정 (`D` — `Domain Assumptions`)\n\n| ID | 우선순위 | 환경 가정 진술 (`World / Environment Fact`) | 가정 붕괴 시 감지 · 완화 수단 (`Verify`) |\n| :---: | :---: | :--- | :--- |\n| `ASM-001` | `P0` | 입력 수량·단가·요율은 `Decimal` 문자열 또는 정수 기반 10진 표현으로 전달되며 이진 부동소수점 반올림 오차를 포함하지 않는다 | `TEST-001` (비정상 음수 요율·0 이하 포장 수량 입력 시 정책 검증 예외 차단 확인) |\n| `ASM-002` | `P1` | 외화 단가를 기준 통화로 환산할 때는 기준일과 명시적 환율 비율이 `PricingPolicy.exchange_rates_to_target`에 제공된다 | `TEST-002` (환율 미제공 외화 후보 입력 시 자동 환산 거부 및 경고 반환 확인) |\n\n---\n\n## 4. 기능 요구사항 (`S` — `Functional Requirements`, `EARS` 구문)\n\n| ID | 우선순위 | EARS 유형 | 요구사항 명세 (`RFC 2119` 규범 동사 필수) | 상위 목표 | 검증 식별자 (`Verify`) |\n| :---: | :---: | :---: | :--- | :---: | :---: |\n| `FR-001` | `P0` | `Ubiquitous` | `basisbook` 가견적 엔진은 항상 모든 단가 후보(`UnitPriceCandidate`)에 출처 구분(`VENDOR_QUOTE`, `ACTUAL_ORDER`, `REFERENCE_RATE_TABLE`, `ESTIMATED_FALLBACK`)과 원본 위치(`SourceLocation`)를 반드시 유지해야 한다. | `G-003` | `TEST-001` |\n| `FR-002` | `P0` | `Event-Driven` | 단가 후보에 부가가치세 포함 단가 또는 포장 단위 수량(`package_quantity > 1`) 또는 외화 통화가 포함될 때, `basisbook`는 기준 단가 비교 전에 부가가치세 별도·기본 단위·기준 통화로 반드시 정규화해야 한다. | `G-002` | `TEST-002` |\n| `FR-003` | `P0` | `State-Driven` | 사용자가 4종 단가 채택 기준(`LOWEST_PRICE`, `MEDIAN_PRICE`/`TRIMMED_MEAN_PRICE`, `LATEST_ACTUAL_ORDER`, `REFERENCE_RATE_TABLE`) 중 하나를 선택한 상태에서 가견적을 산출하는 동안, `basisbook`는 해당 기준에 맞는 후보 단가를 결정론적으로 반드시 선택해야 한다. | `G-002` | `TEST-003` |\n| `FR-004` | `P0` | `Event-Driven` | 재료비·노무비·경비 항목 목록과 `PricingPolicy`가 입력될 때, `basisbook`는 손실률·최소 발주 수량 올림·간접노무비·일반관리비·이윤·예비비·부가가치세·지정 절사 단위를 `Decimal`로 계산하고 하한/기준/상한 총액을 반드시 반환해야 한다. | `G-001` | `TEST-004` |\n| `FR-005` | `P0` | `Event-Driven` | 두 개의 산출 결과(`EstimateSummaryResult`)를 비교할 때, `basisbook`는 항목별 차액·증감률과 총액 차액·총액 증감률을 계산해 비교 표 모델(`EstimateComparisonDiff`)을 반드시 반환해야 한다. | `G-002` | `TEST-005` |\n| `FR-006` | `P0` | `Ubiquitous` | `basisbook`는 항상 모든 확정 항목 결과(`EstimatedLineResult`)에 적용 수식 문자열과 선택된 원본 좌표 목록(`selected_source_locations`) 및 전체 계산 해시(`calculation_hash_sha256`)를 반드시 포함해야 한다. | `G-003` | `TEST-006` |\n| `FR-007` | `P0` | `Unwanted-Behavior` | 만약 단가 근거 누락, 추정 폴백 사용, 유효기간 경과 단가, 또는 승인 임계 금액 초과가 발생하면, `basisbook`는 `requires_human_approval=True`와 구체 사유 코드를 반드시 설정해야 한다. | `G-003` | `TEST-007` |\n| `FR-008` | `P1` | `Event-Driven` | 사용자가 가견적서 마크다운 내보내기를 요청할 때, `basisbook`는 원가 요약표·재료/노무/경비 상세표·출처 좌표 부록을 화면 산출값과 `100%` 일치하게 반드시 렌더링해야 한다. | `G-001` | `TEST-008` |\n| `FR-009` | `P0` | `Unwanted-Behavior` | 만약 입력 파일이 `PDF`(`.pdf`), 바이너리 오피스(`.xlsx`/`.xls`/`.docx`/`.hwp`), 또는 허용 범위 밖 반정형(`.xml`/`.html`)이면, `basisbook`는 파싱을 거부하고 `UnsupportedDocumentFormatError`로 반드시 차단해야 한다. | `G-001` | `TEST-011` |\n| `FR-010` | `P0` | `Event-Driven` | 허용된 7종 파일(`CSV`·`TSV`, 반정형 `JSON`·`JSONL`·`YAML`, 비정형 `Markdown`·`TXT`)이 바이트로 입력될 때, `basisbook`는 원본 `SHA-256`과 행·줄·JSON Pointer 좌표를 유지해 `Decimal` 단가 후보를 결정론적으로 반드시 파싱해야 한다. | `G-003` | `TEST-012` |\n\n---\n\n## 5. 정량 품질 요구사항 (`S` — `Quality / Non-Functional Requirements`)\n\n| ID | 우선순위 | 품질 속성 (`ISO 25010`) | 정량 요구사항 명세 (수치 · 단위 필수) | 상위 목표 | 검증 식별자 (`Verify`) |\n| :---: | :---: | :--- | :--- | :---: | :---: |\n| `NFR-001` | `P0` | 이식성 · 순수성 | `src/basisbook/domain/estimation/` 모듈은 항상 외부 서드파티 패키지 `0개`, 파이썬 표준 라이브러리만으로 반드시 동작해야 한다. | `G-001` | `TEST-009` |\n| `NFR-002` | `P0` | 정확성 · 결정론 | 동일한 내역과 `PricingPolicy`로 가견적을 `10회` 반복 산출하는 동안, `basisbook`는 `calculation_hash_sha256`과 총액을 `100%` 동일하게 반드시 출력해야 한다. | `G-001` | `TEST-010` |\n| `NFR-003` | `P1` | 성능 효율성 | `100개` 품목과 각 `3개` 단가 후보를 포함한 가견적을 산출할 때, `basisbook`는 로컬 단일 코어 기준 `200ms` 이내에 계산을 반드시 완료해야 한다. | `G-001` | `TEST-010` |",
      "mermaid_svg_paths": []
    },
    {
      "id": "adr-0001",
      "badge": "ADR-0001",
      "title": "12계층 아키텍처 · Temporal/LangGraph 경계 · 수치 비교 3단계",
      "summary": "Why·How·Verify·Limit 프레임워크로 확정한 basisbook 핵심 설계 결정과 Google AI Ultra 공식 크레딧 활용 경계.",
      "path": "docs/adr/0001-architecture-and-control-layers.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/adr/0001-architecture-and-control-layers.md",
      "markdown": "# ADR-0001: 12계층 아키텍처 · `Temporal`-`LangGraph` 경계 · 수치 비교 3단계 분리\n\n<\!-- [왜] 근거 추적형 문서 연구·수치 비교 봇의 핵심 기술 선택과 경계 조건을 Why·How·Verify·Limit 프레임워크로 영구 기록한다. -->\n<\!-- [동작] 12계층 기술 스택, Temporal과 LangGraph 분리 규칙, 수치 추출·계산·검증 3단계, Tier 1+ 선택 확장 경계와 ADR-0002 부분 대체 범위를 명문화한다. -->\n<\!-- [확인] src/basisbook/domain/ports/control_ports.py(14개 포트), tests/unit/test_domain_policies.py, make verify-gates-and-tests. -->\n<\!-- [한계] 본 문서의 gVisor 동적 재무코드 실행과 Google AI Studio 국외 직접 전송 전제는 ADR-0002(D05·D30·O1=A)로 공식 대체되었으며, 영속 DB·Temporal·LangGraph·메신저 채널은 Tier 1+ 선택 확장 계층으로 분리 보관한다. -->\n\n> **부분 대체 안내 (`O1=A` 확정, 2027-01-01)**: 본 문서 중 **유효 유지 항목**은 `Functional Core, Imperative Shell (함수형 코어, 명령형 셸)`, 외부 의존성 `0`개 도메인 코어, `14`개 `Protocol` 포트 계약, `PDF` 제외 `7`종 파일 파싱 경계입니다. 반면 아래 두 항목은 [ADR-0002](0002-master-decisions-and-v3-architecture.md)로 공식 대체(`superseded`)되었고, `Temporal`·`LangGraph`·`PostgreSQL`/`MinIO`/`Redis`·메신저 3종은 `Tier 0` 무상태 코어와 분리된 **`Tier 1+` 선택 확장 계층**으로 격리합니다.\n> 1. `gVisor` 동적 재무 코드 실행 -> **고정 결정론 파이썬 수식 전용** (`ADR-0002` `D05`)\n> 2. `Google AI Studio` 해외 직접 전송 -> **`BASISBOOK_ALLOW_OVERSEAS_LLM=false` 기본 차단 및 국내 리전(`asia-northeast3`) 우선** (`ADR-0002` `D30`)\n\n## 1. 왜 이 아키텍처가 필요한가 (Why · 문제와 배경)\n\n일반 에이전트 프레임워크만 연결해 문서 수치 비교 봇을 만들면 네 가지 구조적 결함이 반복된다.\n\n1. **표·단위 손실 및 변환 오차**: PDF·이진 오피스 문서 변환은 병합 셀·줄바꿈·문자 인식 오차를 만들고, 일반 텍스트 청킹은 표의 행·열 헤더와 단위 표기(\"(단위: 백만원)\")를 숫자와 분리한다.\n2. **모델 암산 환각**: `Large Language Model (대규모 언어 모델)`이 직접 합계·증감률·단위 환산을 계산하면 부동소수점·산술·근거 없는 숫자 생성 오류가 발생한다.\n3. **장기 대기·장애 복구 취약**: 사람 개입 승인 대기나 다수 문서 분석 도중 프로세스가 재시작되면 상태가 유실되거나 외부 도구가 중복 실행된다.\n4. **워커-게이트웨이 스트리밍 단절**: 백그라운드 워커와 웹·메신저 서버가 분리될 때 실시간 진행 이벤트와 재연결 재생 경로가 누락된다.\n\n## 2. 어떻게 동작하는가 (How · 핵심 경계와 입출력)\n\n### 2.1 `Functional Core, Imperative Shell (함수형 코어, 명령형 셸)`\n- `src/basisbook/domain/`은 파이썬 표준 라이브러리만 사용한다(외부 의존성 `0`개).\n- 모든 외부 인프라(`FastAPI`, `Redis Streams`, `MinIO`, `PostgreSQL`/`pgvector`, `PyYAML`, `markdown-it-py`, `Docker`/`gVisor`, `LiteLLM`, `LangGraph`, `Temporal`, `OpenTelemetry`/`Langfuse`)는 `src/basisbook/domain/ports/control_ports.py`의 14개 `Protocol` 포트 뒤로 격리한다.\n\n### 2.2 `Temporal`과 `LangGraph` 책임 분리\n- `Temporal` 워크플로우는 결정론을 유지하며 작업 수명 주기, 테넌트 동시성 큐, 장기 승인 시그널 대기, 취소 시그널, 전체 시간 상한만 담당한다.\n- `LangGraph`는 `Temporal` 액티비티 내부에서 `PostgreSQL` 체크포인터와 함께 실행되고 노드마다 하트비트를 전송한다. 승인 중단점(`interrupt()`)에 도달하면 액티비티를 즉시 종료해 워커를 반납하고, 승인 시그널 수신 후 체크포인트에서 재개한다.\n\n### 2.3 입력 형식 엄격 한정(PDF 전면 제외) 및 수치 추출·비교·검증 3단계 분리\n- **허용 입력 형식 3개 군 7종 엄격 한정 (`input_format_policy.py`)**:\n  - **정형 표 (`2종`)**: `CSV` (`.csv`), `TSV` (`.tsv`)\n  - **반정형 (`3종 한정`)**: `JSON` (`.json`), `JSONL`/`NDJSON` (`.jsonl`, `.ndjson`), `YAML` (`.yaml`, `.yml`) — `XML`·`HTML`·`TOML`·`INI` 제외\n  - **비정형 평문 (`2종 한정`)**: `Markdown` (`.md`), `Plain Text` (`.txt`)\n  - **명시적 차단 (`Fail-Closed`)**: `PDF` (`.pdf`), 바이너리 오피스(`.xlsx`/`.xls`/`.docx`/`.hwp`), `XML`/`HTML`은 변환 오차와 표 깨짐을 막기 위해 앞단 도메인 정책에서 즉시 거부(`UnsupportedDocumentFormatError`)한다.\n1. **구조화 추출**: 허용된 원본 파일을 `SHA-256`으로 `MinIO`에 불변 저장하고, 표준 `csv`/`json`·`PyYAML(safe_load)`·`markdown-it-py`로 행·줄·JSON Pointer 좌표를 보존해 `PostgreSQL` `numeric_facts` 원장에 `Decimal` 원형으로 기록한다.\n2. **비교 가능성 검사 및 격리 계산**: `comparison_policy.py`가 단위·통화·기간·회계기준 일치를 검사하고, 통과한 수치만 `Docker`/`gVisor` 격리 샌드박스의 `Decimal`·`pint`·`pandas` 코드로 계산해 코드·결과 해시를 `calculation_records`에 보존한다.\n3. **주장-근거 강제 검증**: `claim_verification_policy.py`가 보고서 초안의 모든 수치 주장을 `numeric_facts`와 `calculation_records`에 1:1 대조해 미근거·불일치 숫자를 차단한다.\n\n### 2.4 Google AI Ultra 크레딧 활용 경계\n- 소비자 웹 세션 스크래핑 대신 Google AI Ultra 구독의 월간 Google AI Studio / Google Cloud 크레딧을 공식 `Gemini` 인증 키에 연결해 `LiteLLM`으로 호출한다.\n- 경량 Flash 모델(분류·추출), 상위 Pro 모델(계획·상충 해석·보고서 합성), 멀티모달 모델(차트 이미지 한정) 3계층 라우팅과 명시적 컨텍스트 캐싱, `ExecutionBudgetLimit` 회로 차단기를 적용한다.\n\n## 3. 무엇으로 확인하는가 (Verify · 판정 기준)\n\n- `tests/unit/test_domain_policies.py`: 단위·통화·기간·회계기준 불일치 차단, 잠정치 대 확정치 상충 탐지, 환각 수치 차단, 예산 초과 차단, 타 테넌트 승인 차단, 도메인 코어 외부 `import` `0`건 AST 검증.\n- `make verify-gates-and-tests`: `source-header lint --strict .`, `ruff check`, `generate_tech_stack_docs.py --check`, `build_site.py --check --strict --json`, 전체 단위 테스트 통과.\n- 2~4단계 추가 게이트: 실제 `PostgreSQL`·`Redis Streams`·`MinIO`·`Temporal`·`Docker` 샌드박스 통합·보안 테스트 및 `DeepEval` 골든셋.\n\n## 4. 어디까지이고 대가·한계는 무엇인가 (Limit & Trade-off)\n\n- **의도적 제외**: `PDF`·바이너리 오피스 문서 변환(표·숫자 추출 오차로 `Decimal 0원 오차` 훼손), `XML`·`HTML` 웹 스크래핑, 실시간 양방향 음성·영상 스트리밍은 범위 밖이다.\n- **로컬 개발 경계**: macOS 로컬 개발 환경에서는 리눅스 커널 전용 `gVisor`(`runsc`) 대신 Docker 가상머신 경계와 `--network none`·읽기 전용 루트·비권한 사용자 제약으로 동작하며, `gVisor` 커널 격리는 리눅스 운영 호스트에서 검증한다.\n- **인프라 복잡도 대가**: 자체 호스팅 일관성을 위해 `PostgreSQL`, `Redis`, `MinIO`, `Temporal`, `Langfuse` 컨테이너를 `Docker Compose`로 함께 운영한다.",
      "mermaid_svg_paths": []
    },
    {
      "id": "anatomy-blueprint",
      "badge": "해부 지도",
      "title": "00. 전체 파일 의존성 역추적 해부도 (3단계 학습 목표)",
      "summary": "외부 의존성 0개 순수 코어에서 파싱·원장·샌드박스·제어 평면으로 확장하는 읽기 순서와 파일 매핑.",
      "path": "docs/anatomy/00_full_dependency_blueprint.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/anatomy/00_full_dependency_blueprint.md",
      "markdown": "# 00. 전체 파일 의존성 역추적 해부도 (1차 목표 -> 2차 목표 -> 3차 목표)\n\n<\!-- [왜] 코드를 위에서 아래로 무작정 읽지 않고, 외부 의존성이 0개인 순수 수치 불변식에서 바깥 어댑터로 나아가는 단방향 읽기 순서를 제공해 학습과 프로그래밍을 동시에 진행한다. -->\n<\!-- [동작] 1차(순수 코어·포트) -> 2차(파싱·원장·샌드박스) -> 3차(오케스트레이션·제어 평면·채널·평가) 목표별 진입 파일과 검증 게이트를 표로 연결한다. -->\n<\!-- [확인] python3 -B scripts/build_site.py --check --strict --json (본 문서의 모든 상대 링크 실존 검증). -->\n<\!-- [한계] 0단계 시점에는 1차 목표 코어와 온보딩 동기화 장치 코드만 실존하며 2~3차 목표 어댑터 파일은 구현 시점에 링크를 추가한다. -->\n\n> `basisbook` 코드베이스는 바깥의 프레임워크·인프라 어댑터가 안쪽의 순수 도메인 불변식에 의존하는 단방향 구조다. 아래 3단계 순서로 읽고 1줄 파괴 반증 실험을 수행하며 학습한다.\n\n## 1. 3단계 학습 목표 총괄표\n\n| 목표 단계 | 담당 영역 | 진입 장 | 현재 상태 및 판정 게이트 |\n| :--- | :--- | :--- | :--- |\n| **1차 목표 · 순수 도메인 코어와 14개 포트** | 불변 모델(`Decimal`·좌표) · 비교 가능성 정책 · 주장 근거 검증기 · 예산/소유권 가드 · 14개 `Protocol` 포트 | [01장](01_core_numeric_policies_and_ports.md) | **구현 완료** · `make test-unit-domain`, `make lint-headers-code-srs` |\n| **2차 목표 · 7종 파일 파싱 · 불변 저장 · 격리 계산** | PDF 제외 7종 파싱(`CSV`·`TSV` / `JSON`·`JSONL`·`YAML` / `Markdown`·`TXT`) · `Decimal` 적산 · 불변 저장 · 격리 계산 | [02장](02_ingestion_ledger_and_sandbox.md) | **순수 7종 파서 구현 완료** · `make test-unit-domain` |\n| **3차 목표 · 오케스트레이션 · 제어 평면 · 채널 · 동기화** | `LangGraph` · `Temporal` · `Redis Streams` · `LiteLLM`/`Gemini` · 5개 채널 · 온보딩 동기화 엔진 | [03장](03_orchestration_temporal_channels_and_eval.md) | **온보딩 동기화 구현 완료** · `make check-onboarding-site` |\n| **4차 목표 · 로컬 SQLite 3 · 5대 워크스페이스 · OpenAPI 3.1** | `SQLite 3` WAL `v1->v2` · 해시 체인 · 백업/복원 · FastAPI 55경로 방어선 · Headless Chrome E2E | [04장](04_local_sqlite_web_and_api_hardening.md) | **구현 완료** · `make test-integration-api`, `make test-e2e-browser` |\n| **5차 목표 · 적대적 파괴 반증 20선 · 자가 점검 24문항** | 비정상 경로·법규·SQLite 변조·OpenAPI 파괴·비용 이탈 20선 반증 및 백지 복원 점검 24문항 | [05장](05_adversarial_falsification_experiments.md) · [06장](06_full_codebase_reconstruction_guide.md) | **구현 완료** · `make verify-gates-and-tests`, `make verify-formal-specs` |\n\n## 2. 현재 실존 파일 역추적 지도 (0단계)\n\n### 2-1. 순수 함수형 코어 (외부 의존성 `0`개)\n\n| 파일 | 역할 |\n| :--- | :--- |\n| [`models.py`](../../src/basisbook/domain/models.py) | `SourceLocation`, `DocumentSnapshot`, `NumericFactRecord`, `CalculationRecord`, `DraftNumericClaim`, `ExecutionBudgetLimit`, `RunOwnershipRecord` 불변 모델 |\n| [`comparison_policy.py`](../../src/basisbook/domain/policies/comparison_policy.py) | 통화·단위·기간 길이·회계기준 비교 가능성 판정 및 잠정치 대 확정치 상충 수치 탐지 |\n| [`claim_verification_policy.py`](../../src/basisbook/domain/policies/claim_verification_policy.py) | 보고서 초안의 수치 주장을 원장·계산 기록과 `Decimal` 정밀도로 1:1 대조하는 강제 검증기 |\n| [`control_guard_policy.py`](../../src/basisbook/domain/policies/control_guard_policy.py) | 단계·토큰·비용·시간 회로 차단기 및 테넌트·소유자·승인자 역할 인가 규칙 |\n| [`control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) | 12개 제어·도메인 계층을 고정하는 14개 추상 `Protocol` 계약 정본 |\n| [`estimation/models.py`](../../src/basisbook/domain/estimation/models.py) · [`estimation/engine.py`](../../src/basisbook/domain/estimation/engine.py) · [`estimation/formatter.py`](../../src/basisbook/domain/estimation/formatter.py) | 재료·노무·경비 가견적 모델, 부가가치세·포장 단위·환율 정규화, 4종 단가 채택, `Decimal` 적산·3구간·시나리오 비교 및 마크다운 보고서 |\n| [`budget_optimizer/optimizer.py`](../../src/basisbook/domain/budget_optimizer/optimizer.py) · [`remodeling/composite_unit_price.py`](../../src/basisbook/domain/remodeling/composite_unit_price.py) · [`remodeling/korea_public_rates.py`](../../src/basisbook/domain/remodeling/korea_public_rates.py) | 증빙 기반 `P0`/`P1` 분리, 다중 선택 배낭 최적화, 대한건설협회 2026 하반기 시중노임·조달청 제비율 호텔 리모델링 일위대가 |\n| [`hotel_operations/standards_2026.py`](../../src/basisbook/domain/hotel_operations/standards_2026.py) · [`hotel_operations/engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) | `USALI 12판` 월간 호텔 운영 가견적, 2026 최저임금·4대보험·야간 50% 가산, 린넨 `3~5 PAR`, 2026 등급보류·레지오넬라 감사 |\n| [`input_format_policy.py`](../../src/basisbook/domain/policies/input_format_policy.py) · [`deterministic_parsers.py`](../../src/basisbook/domain/ingestion/deterministic_parsers.py) | `PDF`·바이너리·`XML`/`HTML` 차단 및 `CSV`·`TSV`·`JSON`·`JSONL`·`YAML`·`Markdown`·`TXT` 7종 결정론적 파싱 |\n| [`test_domain_policies.py`](../../tests/unit/test_domain_policies.py) · [`test_estimation_engine.py`](../../tests/unit/test_estimation_engine.py) · [`test_hotel_budget_and_remodeling.py`](../../tests/unit/test_hotel_budget_and_remodeling.py) · [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) · [`test_input_format_and_parsers.py`](../../tests/unit/test_input_format_and_parsers.py) | 순수 정책, 가견적, 배낭 최적화, 리모델링, `USALI` 호텔 운영, 7종 파서·`PDF` 차단 및 외부 `import` `0`건 AST 테스트 |\n\n### 2-2. 학습·온보딩 동기화 및 정적 보안 감사 장치\n\n| 파일 | 역할 |\n| :--- | :--- |\n| [`showcase_catalog.py`](../../scripts/showcase_catalog.py) | 12개 제어 계층, 반증 실험 시나리오, 핵심 문서 기둥 정적 메타데이터 정본 |\n| [`site_data.py`](../../scripts/site_data.py) | 실저장소 파일·포트·기술스택·해부 장 파생 및 `OWASP ASVS` 정적 웹 보안 감사 순수 코어 |\n| [`build_site.py`](../../scripts/build_site.py) | `docs/data.json` · `docs/data.js` 원자적 생성 및 `--check --strict --json` CLI |\n| [`generate_tech_stack_docs.py`](../../scripts/generate_tech_stack_docs.py) | `docs/tech-stack/catalog.json` 정본 기반 마크다운 허브 생성 및 `pyproject.toml` 커버리지 검증기 |\n| [`docs/index.html`](../index.html) · [`docs/app.js`](../app.js) · [`docs/styles.css`](../styles.css) | 외부 CDN·빌드 도구 의존성 `0`개의 정적 온보딩·학습 허브 및 안전 마크다운 모달 리더 |\n\n- **다음 장**: [01. 순수 도메인 모델 · 수치 비교 정책 · 14개 포트 계약](01_core_numeric_policies_and_ports.md)",
      "mermaid_svg_paths": []
    },
    {
      "id": "actor-handbooks-index",
      "badge": "17대 액터 핸드북",
      "title": "17대 비즈니스·운영 액터별 전용 핸드북 색인 (A01~A17)",
      "summary": "15대 비즈니스 액터(A01~A12·A15~A17)와 2대 운영 액터(A13~A14)의 JWT RBAC 역할·워크스페이스·담당 유즈케이스·호출 API·Fail-Closed 금지 경계 총괄 색인.",
      "path": "docs/specs/actors/README.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/actors/README.md",
      "markdown": "# 17대 액터별 핸드북 허브 (`docs/specs/actors/`)\n\n<\!-- [왜] 69개 비즈니스 유즈케이스와 8개 운영 유즈케이스가 얽힌 복잡한 도메인을 역할(액터) 단위로 쪼개 각 담당자가 자기 워크스페이스·API·금지 경계만 3분 안에 파악할 수 있게 한다. -->\n<\!-- [동작] scripts/sync_actor_docs.py가 docs/use-cases/catalog.json, docs/runbooks/ops-use-cases.json, docs/specs/slices/catalog.json에서 17개 개별 핸드북과 본 색인을 자동 생성한다. -->\n<\!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 make verify-gates-and-tests. -->\n<\!-- [한계] 본 디렉터리의 모든 마크다운은 자동 생성 산출물이므로 수동 편집 대신 원본 카탈로그와 scripts/sync_actor_docs.py를 수정한 뒤 재생성한다. -->\n\n> 상위 색인: [`docs/specs/README.md`](../README.md) · 수직 슬라이스 허브: [`docs/specs/slices/README.md`](../slices/README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 전체 `17`개 액터 · `77`건 유즈케이스(`69` 비즈니스 + `8` 운영)\n\n## 1. 17대 액터별 전용 핸드북 목록 (`A01`~`A17`)\n\n| 액터 | 클러스터 | 역할명 (핸드북 바로가기) | JWT RBAC | 워크스페이스 | 유즈케이스 | API |\n| :---: | :---: | :--- | :---: | :---: | :---: | :---: |\n| `A01` | `A01~A05` | [호텔 구매 · 객실 · 자재 담당자](a01-procurement-and-rooms.md) | `ops` | `/ops` | `9`건 | `9`건 |\n| `A02` | `A01~A05` | [총지배인 · 전사 예산 결재자](a02-general-manager-and-budget-approver.md) | `ops` | `/ops` | `9`건 | `6`건 |\n| `A03` | `A01~A05` | [식음료(F&B) · 연회 · 세일즈(OTA) 담당자](a03-fnb-banquet-and-ota-sales.md) | `ops` | `/ops` | `2`건 | `2`건 |\n| `A04` | `A01~A05` | [컨시어지 · 제휴 상품 기획자](a04-concierge-and-partner-planner.md) | `ops` | `/partner` | `3`건 | `3`건 |\n| `A05` | `A01~A05` | [사무 · 경영지원 · IT · FinOps 담당자](a05-office-it-and-finops.md) | `ops` | `/ops` | `3`건 | `4`건 |\n| `A06` | `A06~A08` | [인사 · 노무 · 현장 인력 관리자](a06-hr-and-labor-manager.md) | `ops` | `/ops` | `4`건 | `4`건 |\n| `A07` | `A06~A08` | [시설관리(FM) · 안전 · 에너지 관리자](a07-facility-safety-and-energy.md) | `ops` | `/ops` | `4`건 | `4`건 |\n| `A08` | `A06~A08` | [신축 · 리모델링 · 실내건축 담당자](a08-construction-and-remodeling.md) | `ops` | `/ops` | `6`건 | `4`건 |\n| `A09` | `A09~A10` | [자금 · 보험 · 리스 · 결제(Treasury) 담당자](a09-treasury-insurance-and-payments.md) | `ops` | `/ops` | `3`건 | `3`건 |\n| `A10` | `A09~A10` | [소유주 · 자산운용 · 재무 · 세무 · 회계 담당자](a10-owner-valuation-tax-and-accounting.md) | `ops` | `/ops` | `6`건 | `6`건 |\n| `A11` | `A11~A12` | [보안 · 개인정보 보호 책임자 · 내부 감사자](a11-security-privacy-and-internal-audit.md) | `audit` | `/audit` | `4`건 | `9`건 |\n| `A12` | `A11~A12` | [외부 협업 15개 국가 전문자격사](a12-statutory-regulated-professionals.md) | `audit` | `/audit` | `3`건 | `5`건 |\n| `A13` | `A13~A14` | [기준 데이터 팩 · 외곽 전처리 운영자](a13-data-pack-and-prestaging-operator.md) | `admin` | `/ops · CLI` | `3`건 | `0`건 |\n| `A14` | `A13~A14` | [플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자](a14-platform-sre-and-release-operator.md) | `admin` | `/hub · CLI · GitHub Actions` | `5`건 | `0`건 |\n| `A15` | `A15~A17` | [일반 소비자 · 워크인·온라인 구매 고객](a15-general-consumer-and-guest.md) | `shop` | `/shop` | `5`건 | `3`건 |\n| `A16` | `A15~A17` | [전 품목 커머스 · 상품 기획(MD) · 소싱 담당자](a16-commerce-md-and-sourcing.md) | `ops` | `/ops` | `5`건 | `3`건 |\n| `A17` | `A15~A17` | [연계 장소(VN-01~08) 파트너 · 입점 운영자](a17-linked-venue-partner.md) | `partner` | `/partner` | `3`건 | `2`건 |\n\n## 2. 동기화 및 검증 명령\n\n```bash\nPYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_actor_docs.py --sync\nPYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_actor_docs.py --check --json\n```",
      "mermaid_svg_paths": []
    },
    {
      "id": "adr-0003-api-policy",
      "badge": "ADR-0003 · API 정책 · TLA+",
      "title": "VPC mTLS·비대칭 JWT · TLA+ 선행 검증 · RFC 9457/9745 · 멱등성 · 커서/ETag API 정책",
      "summary": "로컬 API 도서 7종·RFC 12종·TLA+ TLC 2개 신규 모델(31,277 누적 고유 상태·8단계 Dirty-Read 반례 교정)로 확정한 VPC mTLS+RFC 8725 JWT, RFC 9457 오류, IETF Idempotency(400/409/422), 커서·ETag, RFC 9745 폐기 정본.",
      "path": "docs/specs/API_POLICY.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/specs/API_POLICY.md",
      "markdown": "# basisbook API 설계 · 보안 · 계약 정책 (`API_POLICY.md`)\n\n<\!-- [왜] API 구현·테스트·OpenAPI 3.1 계약·로컬 웹 워크스페이스가 RFC 표준, API 디자인 패턴, TLA+ 정형 검증 불변식에 부합하는 단일 정책 정본을 따르도록 고정한다. -->\n<\!-- [동작] 인증 모드와 VPC mTLS+RFC 8725 비대칭 JWT 규약, 5역할 RBAC 매트릭스, RFC 9457 오류 코드표, IETF Idempotency 3상태 머신(400/409/422), AIP-158 커서 페이지네이션, AIP-154 ETag/If-Match(412/304), RFC 9745/8594 폐기, IETF RateLimit, HTTP 428, 출처 근거를 명세한다. -->\n<\!-- [확인] formal/tla/ApiIdempotencyAndLedger.tla(1,097상태), formal/tla/VpcJwtKeyRotationAndRevocation.tla(28,580상태), scripts/verify_formal_specs.py, scripts/check_openapi_compat.py. -->\n<\!-- [한계] 본 문서는 구현 전 확정된 /api/v1 HTTP 계층 정책 정본이며, 외부 Identity Provider 운영과 서비스 메시 mTLS 인증서 발급 인프라는 배포 인프라 계층의 책임으로 분리한다. -->\n\n> 상위 색인: [`docs/specs/README.md`](README.md) · 결정 근거·참고 문헌: [`ADR-0003`](../adr/0003-api-design-and-vpc-jwt-policy.md) · TLA+ 정형명세: [`formal/README.md`](../../formal/README.md) · OpenAPI 3.1 정본: [`contracts/openapi/basisbook-v1.openapi.json`](../../contracts/openapi/basisbook-v1.openapi.json) · 과부하 방어 전략: [`OVERLOAD_AND_RESILIENCE_STRATEGY.md`](OVERLOAD_AND_RESILIENCE_STRATEGY.md)\n\n---\n\n## 1. 인증 모드 · VPC mTLS 이중 경계 · RFC 8725 비대칭 JWT 규약\n\n### 1-1. 인증 모드 전환 (`BASISBOOK_AUTH_MODE`)\n\n| 모드 | 기본 활성 조건 | 동작 및 테넌트 컨텍스트 | 실패·미설정 시 판정 |\n| :--- | :--- | :--- | :--- |\n| `local_dev` | `BASISBOOK_ENVIRONMENT=dev`이며 JWT 키·고정 토큰 미설정 시 기본값 | 로컬 `127.0.0.1` 무인증 허용 (`tenant_id=\"local-default\"`, `roles=(\"admin\",)`) | 해당 없음 (로컬 개발 전용) |\n| `static_token` | `BASISBOOK_API_TOKEN` 설정 또는 `BASISBOOK_AUTH_MODE=static_token` | 상수 시간 `Bearer` / `X-API-Key` 비교 (`tenant_id=\"local-default\"`, `roles=(\"admin\",)`) | 미설정 `503`, 불일치 `401` |\n| `jwt` (VPC 표준) | `BASISBOOK_AUTH_MODE=jwt` 또는 `BASISBOOK_ENVIRONMENT=prod\\|vpc` 또는 공개키/JWKS 설정 시 | VPC 전송 계층 **mTLS** 전제 + `Authorization: Bearer <jwt>` 비대칭 서명 검증 (`EdDSA` 또는 `RS256` 단일 고정) | 키 미설정 `503`, 무효/만료/PII `401`, 역할 부족 `403` |\n\n### 1-2. RFC 8725 강화 JWT 검증 및 3단계 JWKS 키 회전 규칙\n\n1. **신뢰 출처 단일화**: `tenant_id`와 `roles`는 검증된 JWT 클레임(`tid`, `roles`/`scope`)에서만 읽는다. 클라이언트 평문 `X-Tenant-Id` 헤더는 모든 모드에서 무시한다.\n2. **전송 계층 mTLS 병행**: VPC 내부 서비스 간 통신은 mTLS(SPIFFE/SPIRE 또는 서비스 메시)로 워크로드 신원을 보장해 탈취된 Bearer JWT의 내부 횡이동을 차단한다(고보안 확장 시 RFC 8705 `cnf.x5t#S256` 인증서 바인딩 적용).\n3. **단일 알고리즘 고정 및 헤더 위생 (RFC 8725)**:\n   - `BASISBOOK_JWT_ALGORITHM`은 `EdDSA`(Ed25519 기본) 또는 `RS256` 중 **1종만 코드 레벨 고정**한다. `alg: \"none\"` 및 대칭 `HS256`/`HS384`/`HS512`는 항상 거부한다.\n   - 헤더 `typ`은 반드시 `\"at+jwt\"`여야 하며 리프레시·ID 토큰 오용을 거부한다.\n   - 헤더 `jku`, `x5u`, `jwk` 외부 키 주입 필드는 무시·거부하고 `kid`는 `^[A-Za-z0-9._-]{1,64}$` 정규식만 허용한다.\n4. **짧은 수명 및 필수 클레임**: `iss`(`BASISBOOK_JWT_ISSUER` 일치), `aud` (`\"basisbook-api\"` 엄격 일치), `exp`(`exp - iat <= 300초(5분)`, 시계 오차 `<= 30초`), `nbf`, `iat`, `sub`(불투명 비식별 ID), `tid`(테넌트 ID), `roles`가 필수다.\n5. **무-개인식별정보(Zero-PII) 토큰 가드**: 페이로드에 `email`, `name`, `given_name`, `family_name`, `phone_number`, `address`, `birthdate`, `rrn` 키가 있거나 `sub`/`tid`에 개인정보 패턴이 탐지되면 즉시 HTTP `401`(`jwt_pii_claim_prohibited`)로 차단한다.\n6. **3단계 겹침 JWKS 키 회전 및 60초 스탬피드 쿨다운**:\n   - 정형 검증 모델 [`VpcJwtKeyRotationAndRevocation.tla`](../../formal/tla/VpcJwtKeyRotationAndRevocation.tla) (`28,580` 고유 상태 · 위반 `0`건)에 따라 발급기는 반드시 `UNPUBLISHED -> STAGING(JWKS 공개) -> 캐시 동기화 완료 -> ACTIVE(서명 전환, 구 키 SUNSET) -> 구 키 토큰 전량 만료 후 REVOKED` 순서를 준수한다.\n   - 미지 `kid` 수신 시 JWKS 원격 재조회는 최소 `60초` 쿨다운으로 제한해 인증 서버 캐시 스탬피드(DoS)를 차단한다.\n7. **전송·로그·CORS 경계**: URL 쿼리 스트링 토큰 금지, 로그 `Authorization` 원문 기록 금지, VPC 내부 통신 원칙에 따라 `Access-Control-Allow-Origin` 헤더 기본 미송출.\n\n---\n\n## 2. 역할 기반 접근 제어 (Role-Based Access Control) 매트릭스\n\n| 경로 범위 | 허용 역할 (`roles`) | 비고 |\n| :--- | :--- | :--- |\n| `GET /`, `/health`, `/ready`, `/docs`, `/openapi.json`, `/api/v1/capabilities`, `/api/v1/compliance/notice`, `/hub`, `/shop`, `/ops`, `/partner`, `/audit`, `/static/*` | 공개 (무인증) | 헬스 프로브·면책 고지·정적 셸 |\n| `/api/v1/commerce/*` | `shop`, `ops`, `partner`, `admin` | 소비자 상품·연계 장소 번들 계산 |\n| `/api/v1/partners/*` | `partner`, `ops`, `admin` | 제휴 공급사·패키지 비교 |\n| `GET /api/v1/audit/*` | `audit`, `ops`, `admin` | 테넌트 격리 비식별 감사 해시 원장 조회 |\n| `GET /api/v1/ref-packs`, `GET /api/v1/ref-packs/{pack_id}` | `shop`, `ops`, `partner`, `audit`, `admin` | 활성 공표 기준 팩·테넌트 기준 팩 조회 (`ETag`/`304`) |\n| `POST /api/v1/ref-packs`, `PATCH /api/v1/ref-packs/{pack_id}` | `ops`, `admin` | 기준 팩 등록·갱신·소프트 비활성화 (`If-Match`/`412`) |\n| `GET /api/v1/history/calculations`, `GET /api/v1/history/calculations/{run_id}` | `ops`, `audit`, `admin` | 테넌트 격리 계산 이력 목록(커서)·단건 조회 |\n| `POST /api/v1/history/compare` 및 그 외 모든 계산·분석 `POST /api/v1/*` | `ops`, `admin` | 가견적·호텔·인사·시설·인허가·재무·세무·실사 계산 |\n\n---\n\n## 3. 성공 응답 및 RFC 9457 Problem Details 오류 계약\n\n### 3-1. 성공 응답 · HTTP 시맨틱 (`RFC 9110`) · 직렬화 규약\n\n- **평탄 구조 + `compliance` 유지**: 모든 계산 `POST` 응답은 기존 평탄 JSON 필드와 최상위 `compliance`(`ComplianceGuardedArtifact`) 객체를 유지한다.\n- **프로토콜 메서드 분류 (`RFC 9110 §9.2`)**: 모든 `POST`는 프로토콜 계층에서 비안전·비멱등으로 취급해 `HTTP/3 0-RTT` 및 중개자 자동 재시도 대상에서 제외하며, 중복 억제는 애플리케이션 계층 `Idempotency-Key`로 보장한다.\n- **수치·날짜 직렬화**: 모든 금액·비율·단가는 `Decimal` 문자열(`\"1800000000\"`)로 직렬화하며 통화 단위(`_krw`, `currency_code`)를 필드에 명시한다. 날짜는 ISO-8601 `YYYY-MM-DD`, 타임스탬프는 UTC `YYYY-MM-DDTHH:MM:SSZ`로 고정한다.\n- **민감 응답 캐시 금지 (`RFC 9111`)**: 계산 결과·감사 원장·이력 응답에는 `Cache-Control: no-store, private`를 부여한다.\n\n### 3-2. RFC 9457 Problem Details (`application/problem+json`) 오류 규격\n\n모든 4xx/5xx 응답은 `Content-Type: application/problem+json`과 공통 필드를 반환한다(원시 입력값·개인정보·스택 트레이스 비반사 강제).\n\n```json\n{\n  \"type\": \"https://coralstay.github.io/basisbook/problems/<error_code>\",\n  \"title\": \"Human-readable problem summary\",\n  \"status\": 422,\n  \"detail\": \"Safe non-echoing diagnostic message\",\n  \"instance\": \"/api/v1/valuation/simulate\",\n  \"code\": \"<error_code>\",\n  \"request_id\": \"9f2a1b4c8d7e6f01\"\n}\n```\n\n| HTTP 상태 | 대표 `code` | 발생 조건 및 필수 헤더·확장 필드 |\n| :---: | :--- | :--- |\n| `400` | `invalid_idempotency_key`, `missing_required_header`, `malformed_cursor` | `Idempotency-Key` 형식 오류·필수 헤더 누락·손상된 `cursor` |\n| `401` | `unauthorized`, `jwt_expired`, `jwt_invalid_signature`, `jwt_invalid_claims`, `jwt_algorithm_rejected`, `jwt_pii_claim_prohibited` | 인증 누락·만료·변조·`alg`/`typ` 불일치·PII 클레임 (`WWW-Authenticate: Bearer`) |\n| `403` | `insufficient_role` | 유효 JWT이나 해당 경로 필요 역할 부족 (`required_roles`) |\n| `404` | `resource_not_found` | 미존재 또는 타 테넌트 소유의 `run_id` / `pack_id` |\n| `409` | `idempotency_in_progress` | 동일 `(tenant_id, route_path, Idempotency-Key)` 선행 요청이 아직 `IN_PROGRESS` 처리 중 (`Retry-After`) |\n| `412` | `etag_precondition_failed` | `PATCH`/`POST /api/v1/ref-packs*`의 `If-Match` 헤더가 현재 `ETag`와 불일치 (Lost Update 차단) |\n| `413` | `payload_too_large` | 요청 본문 `2 MiB` 초과 (`max_bytes`) |\n| `415` | `unsupported_document_format` | 허용 7종 외 PDF/XML/HTML 등 비허용 형식 업로드 |\n| `422` | `idempotency_key_payload_mismatch`, `prohibited_personal_or_credit_data`, `high_impact_ai_prohibited`, `forbidden_statutory_title`, `request_validation_failed`, `domain_validation_error` | 확정(`COMPLETED`) 멱등 키 상이 본문 재사용, 입구 개인정보·고영향 AI·금지 법정명칭·스키마 검증 실패(비반사) |\n| `428` | `notice_acknowledgment_required` | `prod`/`vpc` 또는 강제 모드에서 사전 고지 헤더 미충족 (`required_notice_version`, `notice_endpoint`) |\n| `429` | `rate_limit_exceeded` | 3등급 토큰 버킷 초과 (`Retry-After`, `RateLimit-Policy`, `RateLimit`, `tier`) |\n| `500` | `internal_server_error` | 예기치 않은 서버 오류(내부 예외·파일 경로 미노출) |\n| `503` | `auth_not_configured` | `jwt` 또는 `static_token` 강제 모드에서 키·토큰 미설정(Fail-Closed) |\n\n---\n\n## 4. 멱등성(`Idempotency-Key`), 커서 페이지네이션(`AIP-158`), 낙관적 동시성(`ETag`)\n\n### 4-1. IETF `Idempotency-Key` 3상태 머신 (TLA+ TLC `1,097` 고유 상태 검증 완료)\n\n정형 모델 [`ApiIdempotencyAndLedger.tla`](../../formal/tla/ApiIdempotencyAndLedger.tla)로 검증된 원자 전이를 따른다.\n\n1. **형식 및 적용 범위**: 모든 `POST /api/v1/*` 계산·기준 팩 등록 경로에서 선택적으로 지원한다. 키 정규식은 `^[A-Za-z0-9._:-]{1,128}$`이며 위반 시 HTTP `400`(`invalid_idempotency_key`)을 반환한다.\n2. **원자적 선점 (`ABSENT -> IN_PROGRESS`)**: `SQLite BEGIN IMMEDIATE` + `UNIQUE(tenant_id, route_path, idempotency_key)` 제약으로 최초 요청만 `IN_PROGRESS` 행을 생성한다.\n3. **진행 중 동시 충돌 (`IN_PROGRESS -> 409 Conflict`)**: 선행 요청이 커밋 전(`IN_PROGRESS`)인 동안 동일 키로 도착한 동시 요청은 본문 일치 여부와 무관하게 **일괄 HTTP `409 Conflict` + `Retry-After`**를 반환한다(TLC 8단계 반례로 적발된 미확정 Dirty-Read `422` 모순 방지).\n4. **크래시·실패 롤백 (`IN_PROGRESS -> ABSENT`)**: 커밋 전 예외나 크래시가 발생하면 트랜잭션을 롤백하고 `IN_PROGRESS` 행을 제거해 클라이언트가 동일 키로 안전하게 재시도할 수 있게 한다.\n5. **확정 완료 후 재시도 (`COMPLETED`)**:\n   - 동일 요청 본문 SHA-256 -> 저장된 2xx 응답을 그대로 반환 + `X-Idempotency-Replayed: true` (중복 `calculation_runs`·중복 감사 해시 생성 `0`건).\n   - 상이한 요청 본문 SHA-256 -> **HTTP `422 Unprocessable Content`** (`idempotency_key_payload_mismatch`).\n   - 보관 기한: `24시간`.\n\n### 4-2. 리소스 수명주기, 커서 페이지네이션(`AIP-158`), `ETag`/`If-Match`(`AIP-154`)\n\n1. **커서 기반 페이지네이션 (`GET /api/v1/history/calculations`, `GET /api/v1/audit/evidence-hashes`)**:\n   - 쿼리 파라미터: `limit`(기본 `20`, 허용 `1..100`), `cursor`(불투명 Base64URL 커서 토큰; 손상 시 HTTP `400`).\n   - 응답 필드: `next_cursor`(`string | null`), `has_more`(`boolean`) + 다음 페이지 존재 시 **RFC 8288** `Link: <\/api/v1/...?...&cursor=...>; rel=\"next\"` 헤더 부착.\n2. **조건부 요청 및 낙관적 동시성 (`ref-packs`, RFC 9110 · `AIP-154`)**:\n   - `GET /api/v1/ref-packs/{pack_id}`: 강한 `ETag: \"<pack_sha256_hex>\"`와 `Cache-Control: private, no-cache`를 반환하며, `If-None-Match` 일치 시 **`304 Not Modified`**를 반환한다.\n   - `PATCH /api/v1/ref-packs/{pack_id}` (소프트 비활성화/재활성화 `is_active`, `reason`) 및 `POST /api/v1/ref-packs` 갱신: 선택적 `If-Match` 헤더가 현재 `ETag`와 불일치하면 **`412 Precondition Failed`**로 Lost Update를 차단한다.\n3. **추가 전용 감사 원장 경계**: `audit_evidence_entries`는 `GET /api/v1/audit/evidence-hashes` 읽기 전용으로만 노출하며 삭제·수정 API를 영구 금지한다.\n\n---\n\n## 5. 버전 관리, OpenAPI 3.1 정본, RFC 9745/8594 폐기, IETF `RateLimit`, HTTP 428\n\n1. **경로 버전 및 하위 호환 게이트**: `/api/v1/*`를 고정하고 [`scripts/update_openapi_contract.py`](../../scripts/update_openapi_contract.py)와 [`scripts/check_openapi_compat.py`](../../scripts/check_openapi_compat.py)로 스냅샷 드리프트 및 파괴적 계약 변경을 차단한다.\n2. **OpenAPI 3.1 완결성**: 전 오퍼레이션 도메인 태그(`untagged` `0`건), `components.securitySchemes.BearerJwt`(`http`, `bearer`, `JWT`), `components.schemas.ProblemDetails`, 주요 오류 상태 코드(`400`/`401`/`403`/`404`/`409`/`412`/`413`/`422`/`428`/`429`/`503`)를 선언한다.\n3. **RFC 9745 · RFC 8594 · RFC 8288 폐기 수명주기**:\n   - 폐기 예정 엔드포인트는 제거 최소 `90일` 전부터 **RFC 9745** Structured Field Date 형식의 `Deprecation: @<unix-timestamp>`(예: `Deprecation: @1798761600`, 불리언 `true` 금지), **RFC 8594** `Sunset: <HTTP-date>`, **RFC 8288** `Link: <문서URL>; rel=\"deprecation\"` 및 `Link: <후속경로>; rel=\"successor-version\"` 헤더를 함께 송출한다.\n4. **표준 속도 제한 헤더 (IETF `draft-ietf-httpapi-ratelimit-headers`)**:\n   - 모든 응답에 `RateLimit-Policy: \"<tier>\";q=<burst>;w=<window_seconds>` 및 `RateLimit: \"<tier>\";r=<remaining>;t=<reset_seconds>`를 송출하며, 기존 클라이언트 호환을 위해 `X-RateLimit-Remaining`을 병행 유지한다.\n5. **사전 고지(HTTP 428) 게이트**: `BASISBOOK_ENVIRONMENT=prod|vpc` 또는 `BASISBOOK_REQUIRE_NOTICE_ACK=true`일 때 모든 계산 `POST` 경로는 `X-Basisbook-Notice-Ack: true` 및 최신 `X-Basisbook-Notice-Version` 헤더를 검증한다.\n6. **VPC 배포 비용 경계**: [`infra/terraform/check_cost_guardrails.py`](../../infra/terraform/check_cost_guardrails.py)의 월 `$10` 가드레일을 준수해 Cloud Run 배치 시 `google_vpc_access_connector` 대신 사내 VPC 호스팅 또는 Direct VPC Egress + 내부 Ingress를 사용한다.\n\n---\n\n## 6. 참조 규격 · 도서 · TLA+ 근거 요약\n\n- **결정 정본 및 전체 참고 문헌 표**: [`docs/adr/0003-api-design-and-vpc-jwt-policy.md`](../adr/0003-api-design-and-vpc-jwt-policy.md) 5절 (로컬 보유 도서 7종, RFC 9110·9111·9457·9745·9651·8594·8288·7519·6750·8725·8705·9449, IETF `httpapi` 초안 2종, Google `AIP-132/154/155/158/193`, Roy Fielding 2000, AWS·MongoDB·Cosmos DB·Stripe·`settlebook` 실무 사례).\n- **선행 정형 검증 모델**: [`formal/tla/ApiIdempotencyAndLedger.tla`](../../formal/tla/ApiIdempotencyAndLedger.tla) (`1,097` 고유 상태 · 위반 `0`건), [`formal/tla/VpcJwtKeyRotationAndRevocation.tla`](../../formal/tla/VpcJwtKeyRotationAndRevocation.tla) (`28,580` 고유 상태 · 위반 `0`건).",
      "mermaid_svg_paths": []
    },
    {
      "id": "settlebook-parity-inventory",
      "badge": "이식 총람 정본",
      "title": "settlebook 대비 basisbook A·B안 · 문서 · 자동화 · GitHub Pages 전수 이식 총람",
      "summary": "PR #25~#28·#30 5단계에 걸쳐 이식된 기능·문서·자동화·GitHub Pages 전 요소, 보존된 basisbook 고유 강점, 의도적 제외·대체 경계 단일 정본.",
      "path": "docs/reference/SETTLEBOOK_PARITY_INVENTORY.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/reference/SETTLEBOOK_PARITY_INVENTORY.md",
      "markdown": "# `settlebook` 대비 `basisbook` 전수 이식 총람 (`SETTLEBOOK_PARITY_INVENTORY.md`)\n\n<\!-- [왜] A·B안 구현과 settlebook의 문서화·자동화·GitHub Pages 수준을 basisbook에 빠짐없이 이식한 내역과 기술 스택 차이로 인해 적응·제외한 경계를 마크다운 1장에 투명하게 기록해 API·정책 의사결정의 기준표로 삼는다. -->\n<\!-- [동작] PR #25~#28·#30 5단계에 걸쳐 이식된 런타임·저장소·계약·문서·자동화·GitHub Pages 전 요소, basisbook 고유 자산, 그리고 의도적 제외·대체 항목을 1:1 경로와 검증 명령으로 대조한다. -->\n<\!-- [확인] python3 -B scripts/code_doc_impact_guard.py --check-refs, make verify-gates-and-tests, make check-onboarding-site. -->\n<\!-- [한계] 본 문서는 정적 이식 기준표이며, 향후 API·정책 확정 시 관련 코드와 docs/specs/·contracts/openapi/ 정본을 함께 갱신한다. -->\n\n> 상위 색인: [`docs/reference/README.md`](README.md) · 전체 문서 색인: [`docs/README.md`](../README.md) · 업무 플레이북: [`START_HERE.md`](../../START_HERE.md) · 저작권·라이선스 경계: [`LICENSE`](../../LICENSE) (`MIT`, 동일 단일 저작권자 `coralstay` 오리지널 자산 이식)\n\n## 1. 5단계 Pull Request 이식 요약표\n\n| 단계 | Pull Request · 병합 커밋 | 핵심 범위 | 주요 정량 결과 |\n| :--- | :--- | :--- | :--- |\n| **1단계 (A안)** | PR `#25` (`5161af8`) | 동적 `SQLite` 기준 팩 주입, `v1->v2` 마이그레이션, 시나리오 A/B 비교, 백업/복원, 다중 파일 비교·주장 검증 API, 구조화 UI 행 빌더·인쇄 | `SQLite v2`, `compare-files`/`facts/compare`/`claims/verify` API, CI 3/3 통과 |\n| **2단계 (B안)** | PR `#26` (`d1a2f07`) | `pyright` 0오류, `coverage` `>=80%` + 배지, 실 `Headless Chrome` CDP E2E(5개 워크스페이스), `OpenAPI 3.1` 계약·호환성 Diff, 웹 번들 gzip 예산, 옵트인 로컬 `LaunchAgent` | `pyright` 0오류(튜플 쉼표 누락 33건 실버그 수정), 커버리지 `88.91%`, `OpenAPI` `55`경로, Chrome E2E `0`콘솔 오류 |\n| **3단계 (문서)** | PR `#27` (`9d2821c`) | `START_HERE.md`, `docs/GUIDE.md`, Copilot/Agent 지침, `docs/specs/` 5대 전략·피트니스·카오스·11개 슬라이스, `docs/reference/` 6종, 사후 회고, 해부 4~6장, 기술 스택 4축, `docsync` 13역할 활성화 | `76`파일 반영, `docsync` 13/13 문서 역할 활성, 기술 스택 18/18 4축(`Why/How/Limit`) 구비 |\n| **4단계 (자동화)** | PR `#28` (`c02138f`) | 강화 `pre-push`, `PreToolUse` 가드, `.gitleaks.toml`, `.actrc`, Terraform `checks.tf`·목 테스트 10종·`tflint`·`Infracost`, 피트니스·SSOT·중복·봉인 리포트·카오스·주간 다이제스트·운영 스크립트, `CodeQL SAST`, 주간·합성 워크플로 7종 | 워크플로 `16`개(`actionlint`+`shellcheck` 0건, `Checkov` 501/501), `terraform test` 10/10, `Z3` CI 6/6 `unsat`, `CodeQL` 고위험 URL 검열 버그 실탐지·수정 |\n| **5단계 (Pages)** | PR `#30` | `settlebook` GitHub Pages 12대 기능 전수 이식(C4 인터랙티브 지도·정형 보증 배너·페르소나·액터·11슬라이스·`#architecture`/`#limits`/`#standards`·OpenAPI 탐색기·4축 기술 스택·강화 모달·반응형 CSS·OWASP ASVS 5종 추가 감사) + 본 총람 문서 | `build_site --strict` 0건, `docs/` 번들 예산 통과, CI 실 `Headless Chrome` 3/3(`docs/index.html` 포함) 콘솔 오류 0건 |\n\n---\n\n## 2. 영역별 전수 이식 상세 체크리스트\n\n### 2-1. A안 · B안 로컬 실행·품질·계약 강화 (PR `#25`, `#26`)\n\n| 분류 | 이식·구현 요소 | `basisbook` 정본 경로 | 검증 기준 |\n| :--- | :--- | :--- | :--- |\n| **로컬 DB · 백업** | `SQLite 3` WAL 스키마 `v1 -> v2` 무손실 마이그레이션, `0700/0600` 권한, 해시 체인 검증 `db backup` / `db restore` | [`src/basisbook/storage/sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py), [`src/basisbook/cli.py`](../../src/basisbook/cli.py) | `tests/unit/test_local_sqlite_storage.py` |\n| **동적 기준 팩 · 비교** | `reference_packs` 테이블 동적 요율·조례 주입, 시나리오 A vs B Diff, `compare-files`·`facts/compare`·`claims/verify` API | [`src/basisbook/api/app.py`](../../src/basisbook/api/app.py) | `make test-integration-api` |\n| **로컬 UI · 인쇄** | 구조화 입력 행 빌더, 다중 파일 업로드, `@media print` 전문가 검토용 인쇄, 로컬 SVG 파비콘 | [`src/basisbook/web/workspace.js`](../../src/basisbook/web/workspace.js), [`src/basisbook/web/styles.css`](../../src/basisbook/web/styles.css), [`src/basisbook/web/favicon.svg`](../../src/basisbook/web/favicon.svg) | `make test-e2e-browser` |\n| **정적 타입 · 커버리지** | `pyright` 표준 모드 0오류 게이트, `coverage.py` 줄·분기 측정(`>= 80%`) 및 `docs/badges/coverage.svg` 자동 배지 | [`scripts/measure_coverage.py`](../../scripts/measure_coverage.py), [`pyproject.toml`](../../pyproject.toml) | `make lint-typecheck-pyright`, `make measure-test-coverage` |\n| **브라우저 E2E** | 실제 `Headless Chrome` 표준 라이브러리 RFC 6455 CDP 종단간 테스트(`/hub`·`/shop`·`/ops`·`/partner`·`/audit` 0 콘솔/HTTP 오류) | [`tests/e2e/test_workspaces_browser_e2e.py`](../../tests/e2e/test_workspaces_browser_e2e.py) | `make test-e2e-browser` |\n| **OpenAPI 3.1 계약** | `55`개 경로 결정론적 스냅샷 + 공변/반공변 하위 호환성 Diff 게이트 + 예외 허용 목록 | [`contracts/openapi/basisbook-v1.openapi.json`](../../contracts/openapi/basisbook-v1.openapi.json), [`scripts/update_openapi_contract.py`](../../scripts/update_openapi_contract.py), [`scripts/check_openapi_compat.py`](../../scripts/check_openapi_compat.py) | `make check-openapi-compat` |\n| **번들 예산 · 런처** | 워크스페이스(`<= 70 KiB`) 및 GitHub Pages gzip 예산 + 외부 CDN 금지 게이트, 루프백 전용 옵트인 macOS `LaunchAgent` | [`scripts/check_web_bundle_budget.py`](../../scripts/check_web_bundle_budget.py), [`scripts/manage_local_launchagent.py`](../../scripts/manage_local_launchagent.py) | `make check-web-bundle-budget` |\n\n### 2-2. `settlebook` 문서 아키텍처 전수 이식 (PR `#27`)\n\n| `settlebook` 원천 분류 | `basisbook` 이식 경로 | 핵심 내용 |\n| :--- | :--- | :--- |\n| **루트 업무 플레이북** | [`START_HERE.md`](../../START_HERE.md) | 6대 작업 유형별 체크리스트, 커밋·PR·검증 완료 정의(DoD) |\n| **상세 운영·비용 가이드** | [`docs/GUIDE.md`](../GUIDE.md) | 로컬 실행·아키텍처·비용·`docsync` 인라인 슬롯 (`README.md` 220줄 상한 유지) |\n| **AI 리뷰어 지침 4종** | [`.github/copilot-instructions.md`](../../.github/copilot-instructions.md), `.github/instructions/*.instructions.md` | 도메인·보안·한국어 풀 네임 리뷰 기준 및 영역별 `applyTo` 규칙 3종 |\n| **아키텍처 피트니스 정본** | [`docs/specs/fitness-functions/README.md`](../specs/fitness-functions/README.md), [`docs/specs/fitness-functions/catalog.json`](../specs/fitness-functions/catalog.json) | 6대 영역 15종 피트니스 함수 5중 출처(코드·워크플로·표준·명령·증거) 매트릭스 |\n| **수직 슬라이스 11종** | [`docs/specs/slices/README.md`](../specs/slices/README.md), [`docs/specs/slices/catalog.json`](../specs/slices/catalog.json), `docs/specs/slices/{b1..p2}.md` | 5대 독자 페르소나, 6대 액터군, 4대 관점 11개 개별 수직 슬라이스 리빙 명세 |\n| **엔지니어링 전략 5종 + 카오스 정본** | [`docs/specs/DEPLOYMENT_STRATEGY.md`](../specs/DEPLOYMENT_STRATEGY.md), [`LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md`](../specs/LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md), [`CONCURRENCY_AND_DETERMINISM_STRATEGY.md`](../specs/CONCURRENCY_AND_DETERMINISM_STRATEGY.md), [`OVERLOAD_AND_RESILIENCE_STRATEGY.md`](../specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md), [`DR_AND_CHAOS_ENGINEERING_STRATEGY.md`](../specs/DR_AND_CHAOS_ENGINEERING_STRATEGY.md), [`docs/specs/chaos/experiments.json`](../specs/chaos/experiments.json) | 루트 방치 문서 재배치 완료 + Chaos Toolkit 오픈 API 4대 영역 12종 실험 정본 |\n| **프로젝트 표준 6종 (`docs/reference/`)** | [`README.md`](README.md), [`SLA_SLO_CONTRACT.md`](SLA_SLO_CONTRACT.md), [`SRE_OPERATIONS_STANDARD.md`](SRE_OPERATIONS_STANDARD.md), [`SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md`](SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md), [`SYSTEM_STRATEGIES_ROADMAP.md`](SYSTEM_STRATEGIES_ROADMAP.md), [`CHAOS_ENGINEERING_CONCEPTS_CASES_AND_TOOLS.md`](CHAOS_ENGINEERING_CONCEPTS_CASES_AND_TOOLS.md) | `ISO/IEC 20000-1`·Google SRE·DORA Four Keys·15대 전략 로드맵·카오스 생태계 가이드 |\n| **사후 회고 · 리뷰 · 리포트 · 레거시** | [`docs/postmortems/PROCEDURE.md`](../postmortems/PROCEDURE.md), [`docs/reports/VERIFICATION_REPORT.md`](../reports/VERIFICATION_REPORT.md), [`docs/ops-reports/OPS_REPORT.md`](../ops-reports/OPS_REPORT.md), [`docs/reviews/LATEST.md`](../reviews/LATEST.md), [`docs/.legacy/README.md`](../.legacy/README.md) | 비난 없는 6단계 사후 회고 절차, SHA-256 봉인 검증·운영 리포트, 주간 리뷰 아카이브 |\n| **하위 색인 · 보안 · 해부 확장 · 기술 스택 4축** | [`docs/adr/README.md`](../adr/README.md), [`docs/runbooks/applied-tools-and-cli-inventory.md`](../runbooks/applied-tools-and-cli-inventory.md), [`docs/security/owasp-audit-report.md`](../security/owasp-audit-report.md), `docs/anatomy/04~06_*.md`, [`docs/tech-stack/catalog.json`](../tech-stack/catalog.json), [`.docsync.json`](../../.docsync.json) | OWASP Top 10 + API Top 10 + STRIDE, 해부 6장(적대적 반증 20선·복원 24문항), 18종 기술 4축(`Why/How/Limit`), `docsync` 13역할 전원 활성 |\n\n### 2-3. `settlebook` 자동화 · 거버넌스 · CI/CD 파이프라인 전수 이식 (PR `#28`)\n\n| 분류 | 이식 요소 | `basisbook` 정본 경로 | 핵심 동작 |\n| :--- | :--- | :--- | :--- |\n| **훅 · 비밀 · 로컬 CI** | 강화 `pre-push`, Antigravity `PreToolUse` 가드, `.gitleaks.toml`, `.actrc` | [`.githooks/pre-push`](../../.githooks/pre-push), [`.agents/hooks.json`](../../.agents/hooks.json), [`scripts/guard_source_header_edit.py`](../../scripts/guard_source_header_edit.py), [`.gitleaks.toml`](../../.gitleaks.toml), [`.actrc`](../../.actrc) | SSH 전용 전송, `main` 직접 푸시 차단, 금지 경로(`*.bak`/`*.pem`/`*.pdf`/`.env*`) 반출 차단, 헤더 삭제·`--no-verify`·규칙셋 변조 사전 거부 |\n| **Terraform 오프라인 검증 · Infracost** | TFLint 권장 규칙셋, Terraform 1.5+ 지속 `check`, 목 단위 테스트 10종, Infracost 설정 | [`infra/terraform/.tflint.hcl`](../../infra/terraform/.tflint.hcl), [`infra/terraform/checks.tf`](../../infra/terraform/checks.tf), [`infra/terraform/tests/gcp_stack.tftest.hcl`](../../infra/terraform/tests/gcp_stack.tftest.hcl), [`infracost.yml`](../../infracost.yml), [`infracost-usage.yml`](../../infracost-usage.yml) | 자격 증명 없이 스케일-투-제로·WIF 3-SA·예산·HTTPS 웹훅 정상 5종 + 음성 5종 검증 |\n| **SSOT · 피트니스 · 중복 가드** | 피트니스 5중 출처·역방향 커버리지, Code-as-SSOT 경로/PR 동반 갱신, 문서 중복·폐기 경로 차단 | [`scripts/sync_fitness_functions.py`](../../scripts/sync_fitness_functions.py), [`scripts/code_doc_impact_guard.py`](../../scripts/code_doc_impact_guard.py), [`scripts/doc_dedup_guard.py`](../../scripts/doc_dedup_guard.py) | 리빙 문서 깨진 링크 0건, 코드 변경 시 연동 문서 미갱신 차단(`Doc-Impact: none (...)` 탈출구 지원) |\n| **봉인 리포트 · 카오스 · 다이제스트** | SHA-256 봉인 검증·운영·카오스·적대적 근거 리포트, 주간 통합 다이제스트·TLS SMTP 전송, Verified PR 커밋 | [`scripts/generate_verification_reports.py`](../../scripts/generate_verification_reports.py), [`scripts/generate_ops_report.py`](../../scripts/generate_ops_report.py), [`scripts/run_chaos_suite.py`](../../scripts/run_chaos_suite.py), [`scripts/run_llm_adversarial_chaos.py`](../../scripts/run_llm_adversarial_chaos.py), [`scripts/build_weekly_digest_report.py`](../../scripts/build_weekly_digest_report.py), [`scripts/send_weekly_report_email.py`](../../scripts/send_weekly_report_email.py), [`scripts/create_verified_pr_commit.py`](../../scripts/create_verified_pr_commit.py) | 원시 산출물 변조 탐지, `GROUNDED`/`UNGROUNDED_CLAIM` 기계 판정, SMTP 미설정 시 안전 건너뜀 |\n| **운영 · 용량 · 단가 · 합성 프로브** | 상용 전환 6대 조건 감사, 용량 등급 히스테리시스, 서울 리전 단가 시뮬레이터, SSRF 차단 합성 프로브, 기술 스택 외부 링크 실측 | [`scripts/check_prod_cutover_readiness.py`](../../scripts/check_prod_cutover_readiness.py), [`scripts/evaluate_capacity_tier.py`](../../scripts/evaluate_capacity_tier.py), [`scripts/live_pricing.py`](../../scripts/live_pricing.py), [`scripts/run_synthetic_traffic.py`](../../scripts/run_synthetic_traffic.py), [`scripts/weekly_copilot_review.py`](../../scripts/weekly_copilot_review.py), [`scripts/generate_tech_stack_docs.py`](../../scripts/generate_tech_stack_docs.py) | `Decimal` 서울 리전 비용 추정, SSRF 허용 목록, 호스트명 정확 일치 검증 |\n| **워크플로 16종 · 메타 계약 테스트** | `CodeQL SAST`(Python·JS·Actions), 주간·합성 워크플로 7종, 확장 `ci.yml`/`security.yml`(`pip-audit`)/`cost.yml`/`dependabot.yml`/`Makefile`, 파이프라인 메타 테스트 | [`.github/workflows/codeql.yml`](../../.github/workflows/codeql.yml), [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml), [`.github/workflows/security.yml`](../../.github/workflows/security.yml), [`.github/workflows/cost.yml`](../../.github/workflows/cost.yml), [`scripts/test_pipeline_and_reports.py`](../../scripts/test_pipeline_and_reports.py), [`Makefile`](../../Makefile) | 전 워크플로 `ubuntu-24.04`·40자 SHA 고정·최소 권한·`timeout`·`concurrency`·`actionlint`+`shellcheck`·`Checkov` 통과, CI `Z3` 6/6 `unsat` 실행 |\n\n### 2-4. `settlebook` GitHub Pages 정적 쇼케이스 12대 요소 전수 이식 (PR `#30`)\n\n| 번호 | 이식 요소 | 구현 위치 (`docs/` · `scripts/`) |\n| :---: | :--- | :--- |\n| **1** | **인터랙티브 C4 System Context SVG 지도** (6대 액터군 -> 4계층 런타임 코어 -> 4대 관점, 클릭·키보드 필터 및 베지어 연결선 강조) | `docs/index.html` (`#onboarding-system-map`), `docs/app.js`, `scripts/site_data.py` |\n| **2** | **정형 검증 · 역방향 커버리지 보증 배너** (`Alloy 6` · `TLA+ TLC` · `Z3 SMT` · `69+8` AST 잠금 · 커버리지 실측치 + 복사 가능 명령) | `docs/index.html` (`#formal-verification-banner`), `docs/app.js`, `scripts/site_data.py` |\n| **3** | **5대 독자 5분 진입 경로(페르소나) · 6대 액터 매트릭스 · 11개 수직 슬라이스 탐색기** (인라인 흐름 SVG, 검색, `aria-live`, 접이식 코드/정형 점프 목록, 웹 바로 읽기 모달) | `docs/index.html` (`#reader-personas-grid`, `#actor-matrix-grid`, `#onboarding-slices-grid`), `docs/app.js` |\n| **4** | **전용 아키텍처 섹션 (`#architecture`)** — 6단계 종단간 흐름, 4대 설계 원칙 카드, 인라인 벡터 아키텍처 SVG 다이어그램 | `docs/index.html` (`#architecture`), `docs/styles.css` |\n| **5** | **전용 한계 · 트레이드오프 · 전환 기준 섹션 (`#limits`)** — 로컬 전용 vs Tier 0 vs Tier 1 대조표 + 3종 경계·트레이드오프·전환 카드 | `docs/index.html` (`#limits`), `docs/styles.css` |\n| **6** | **전용 검증 근거 · OWASP ASVS · 4중 무결성 게이트 섹션 (`#standards`)** | `docs/index.html` (`#standards`), `docs/styles.css` |\n| **7** | **인터랙티브 OpenAPI 3.1 계약 탐색기 (`#api-contracts`)** — `55`경로 HTTP 메서드 필터 필, 검색, 인증 경계 열, 15건 페이지네이션 | `docs/index.html` (`#api-contracts`), `docs/app.js`, `scripts/site_data.py` |\n| **8** | **기술 스택 4축(`Why/Where/How/Limit`) 탐색기** — 영역 요약 배너, 펼치기 상세(`details`), 다중 파일 `used_in` 링크, 영역 추적 문서 링크 | `docs/index.html` (`#tech-stack`), `docs/app.js`, `scripts/site_data.py` |\n| **9** | **히어로 UX 보강** — CTA 버튼 행, 3단계 검증 파이프라인 명령 스트립, KPI 강조 카드, 동적 푸터 메타(`#footer-meta`), `defer` 스크립트 | `docs/index.html`, `docs/app.js`, `docs/styles.css` |\n| **10** | **해부 장 단계별 그룹화 · `##` 목차 미리보기 · 빠른 열기 버튼** (핵심 01~03장 vs 런타임·적대적·복원 04~06장) | `docs/index.html` (`#anatomy`), `docs/app.js`, `scripts/site_data.py` |\n| **11** | **강화 마크다운 모달 리더 & 반응형/접근성 CSS** — 배경 클릭 닫기, 모달 내 인접 문서 이동, 중첩/번호 목록·`####`·`---`·기울임·클립보드 폴백, `@media (1120/1040/760px)`·`prefers-reduced-motion`·`.sr-only` | `docs/app.js`, `docs/styles.css` |\n| **12** | **강화 OWASP ASVS & 콘텐츠 감사 게이트** — `rel=\"noopener noreferrer\"` 강제, `<form>`/`meta refresh` 차단, `srcset`/비-`<a>` `href` 감사, `<template>`/`<noscript>`/`<svg>` 비활성 깊이 추적, `html.escape` 폴백, 줄 범위·인라인 코드 파일·`docs/` 루트 분류 감사, `--allow-snapshot-drift` | [`scripts/site_data.py`](../../scripts/site_data.py), [`scripts/build_site.py`](../../scripts/build_site.py), [`scripts/test_showcase_site.py`](../../scripts/test_showcase_site.py) |\n\n---\n\n## 3. 보존된 `basisbook` 고유 강점 및 의도적 제외·대체 경계\n\n### 3-1. `settlebook`을 상회해 그대로 유지한 `basisbook` 고유 자산\n\n1. **전용 GitHub Pages 배포 워크플로**: [`.github/workflows/pages.yml`](../../.github/workflows/pages.yml) (`configure-pages` -> `upload-pages-artifact` -> `deploy-pages`).\n2. **CSP 호환 사전 렌더링 Mermaid 정적 SVG 25장 + 모달 확대**: [`scripts/render_mermaid_diagrams.py`](../../scripts/render_mermaid_diagrams.py), `docs/diagrams/mmd-*.svg`.\n3. **비즈니스 `69`건 + 운영 `8`건 양방향 코드-유즈케이스 AST 지문 잠금**: [`scripts/sync_use_cases.py`](../../scripts/sync_use_cases.py) (Python 3.9.6 및 3.14 버전 무관 정규화 해싱).\n4. **3계층 정형명세 (`Alloy 6` + `TLA+ TLC` + `Z3 SMT`) + 4,096 전수 조합 검증**: [`scripts/verify_formal_specs.py`](../../scripts/verify_formal_specs.py), [`formal/README.md`](../../formal/README.md).\n5. **15개 국가 전문자격사 법규 면책 · 비반사 PII/고영향 AI HTTP 422 차단 · 저작권 4등급 감사 · EARS 요구사항 `req-lint`**: [`src/basisbook/domain/compliance/guard.py`](../../src/basisbook/domain/compliance/guard.py), [`references/sync_references.py`](../../references/sync_references.py).\n6. **MIT 라이선스 SHA-256 원문 보호 및 로컬 전용 `SQLite 3` 무비용 기본 런타임**: [`LICENSE`](../../LICENSE), [`NOTICE`](../../NOTICE), `http://127.0.0.1:8000/hub`.\n\n### 3-2. 언어·인프라 차이로 의도적 제외 또는 대체한 `settlebook` 항목\n\n| `settlebook` 고유 항목 | 제외 / 대체 사유 | `basisbook` 대응 수단 |\n| :--- | :--- | :--- |\n| Java 25 · Gradle · ArchUnit · PITest · JaCoCo · jOOQ · Flyway · Testcontainers | 언어·스택 차이 (Python 3.14 순수 표준 라이브러리 코어) | AST 순수 경계 테스트, `ruff (CC<=10)`, `pyright`, `coverage.py (>=80%)`, `SQLite v1->v2` 마이그레이션 테스트 |\n| PostgreSQL 18 · Cloud SQL 복원 훈련 · P6Spy SQL 텔레메트리 · Valkey 8 6계층 캐싱 | 로컬 단일 파일 `SQLite 3` 기본 운영 및 클라우드 `$0` 유휴 원칙 | `basisbook db backup`/`restore` 무결성 검증, 4대 영역 카오스 스위트 (`CHAOS-DB-01~03`) |\n| Next.js 16 · Playwright · `npm audit` · GKE/Helm/Argo CD · OpenFeature A/B 가드레일 | 무빌드 순수 HTML/CSS/JS 5대 워크스페이스 및 서버리스 Cloud Run 단일 구조 | 실 `Headless Chrome` CDP E2E, `check_web_bundle_budget.py`, `pip-audit`, `deploy-cloudrun.yml` + 이중 태그 롤백 |\n| SonarQube (`sonar.yml`) · `references/docs/` 209건 외부 스냅샷 | 외부 유료/호스팅 계정 불필요 및 MIT 저작권 4등급 준수 경계 | `CodeQL SAST` + `ruff` + `pyright` + `coverage`, `references/sync_references.py` 공공누리·법령 스냅샷 15건 |",
      "mermaid_svg_paths": []
    },
    {
      "id": "tech-stack-hub",
      "badge": "기술 스택 정본",
      "title": "pyproject.toml 역방향 커버리지 기술 스택 허브",
      "summary": "5개 영역 기술 목록, 버전 범위, 공식 문서 및 실제 코드 사용처 1:1 추적.",
      "path": "docs/tech-stack/README.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/README.md"
    },
    {
      "id": "docs-index",
      "badge": "문서 색인",
      "title": "basisbook 전체 문서 색인 (docs/README.md)",
      "summary": "아키텍처 결정 기록, 코드베이스 해부 장, 기술 스택 문서 단일 진입점.",
      "path": "docs/README.md",
      "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/README.md"
    }
  ],
  "tech_domains": [
    {
      "id": "01-orchestration-and-models",
      "title": "01. 오케스트레이션 · 모델 라우팅 · 제어 평면",
      "summary": "Python 3.14, LangGraph, langchain-core, LiteLLM(Google Gemini), Model Context Protocol, Temporal 기반 상태 전이·모델 계층화·내구성 실행 계층",
      "filename": "01-orchestration-and-models.md"
    },
    {
      "id": "02-ingestion-and-numeric-storage",
      "title": "02. 문서 파싱 · 불변 저장 · 수치 원장",
      "summary": "정형(CSV·TSV), 반정형 3종(JSON·JSONL·YAML), 비정형 2종(Markdown·TXT) 결정론적 파싱(PDF 제외), PyYAML·pandas·pint·markdown-it-py, 로컬 SQLite 3 영속 원장 및 선택 PostgreSQL 16+ · Google Cloud Storage 불변 저장",
      "filename": "02-ingestion-and-numeric-storage.md"
    },
    {
      "id": "03-channels-and-realtime-bus",
      "title": "03. 채널 게이트웨이 · 실시간 이벤트 버스",
      "summary": "FastAPI, uvicorn, Pydantic 2, Typer, Rich, Redis Streams, Slack · Discord · Telegram 어댑터 및 httpx 외부 수집기",
      "filename": "03-channels-and-realtime-bus.md"
    },
    {
      "id": "04-security-and-sandbox",
      "title": "04. 보안 가드레일 · 격리 실행 샌드박스",
      "summary": "Microsoft Presidio 개인식별정보 마스킹과 Docker · gVisor 기반 격리 결정적 수치 계산 런타임",
      "filename": "04-security-and-sandbox.md"
    },
    {
      "id": "05-observability-and-quality",
      "title": "05. 관측성 · 감사 · 회귀 평가 · 품질 게이트",
      "summary": "OpenTelemetry, Langfuse, structlog, pytest, DeepEval, ruff, pyright, source-header 기반 추적·평가·정적 품질 검증 계층",
      "filename": "05-observability-and-quality.md"
    }
  ],
  "tech_stack": [
    {
      "id": "python-runtime",
      "domain": "01-orchestration-and-models",
      "domain_title": "01. 오케스트레이션 · 모델 라우팅 · 제어 평면",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/01-orchestration-and-models.md",
      "name": "Python 3.14 (dev-toolchain 3.14.11)",
      "version": ">=3.14,<3.15",
      "category": "런타임 · 언어",
      "role": "외부 의존성 0개 순수 도메인 코어(Decimal · dataclass · Protocol) 및 전체 에이전트 백엔드 런타임",
      "why": "외부 프레임워크 없이 순수 표준 라이브러리(Decimal, dataclasses, Protocol, sqlite3)만으로 결정론적 수치·규제 코어를 격리하고 전역 도구체인(3.14.11)과 단일 버전 정합성을 맞추기 위해 채택했다.",
      "how": "src/basisbook/domain/* 22개 패키지가 표준 라이브러리만 임포트하고 AST 단위 테스트가 외부 의존성 유입을 0건으로 차단한다.",
      "limit": "CPython GIL 특성상 CPU 집약 연산의 진정한 다중 스레드 병렬화는 제한되므로 대량 작업 시 프로세스 분리 또는 비동기 큐로 확장한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "requires-python = '>=3.14,<3.15' 및 pyright pythonVersion = '3.14' (.tool-versions 3.14.11 연동) 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/models.py",
          "note": "표준 라이브러리 전용 불변 도메인 값 객체 및 Decimal 기준 정규화",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/models.py"
        }
      ]
    },
    {
      "id": "langgraph",
      "domain": "01-orchestration-and-models",
      "domain_title": "01. 오케스트레이션 · 모델 라우팅 · 제어 평면",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/01-orchestration-and-models.md",
      "name": "LangGraph",
      "version": ">=0.3.0,<2.0.0",
      "category": "오케스트레이션",
      "role": "순환 상태 그래프, 계층적 문서 탐색 루프, PostgreSQL 체크포인트 기반 사람 개입 승인 중단·재개",
      "why": "다문서 탐색·표 색인·수치 검증·사람 승인 중단(interrupt) 같은 순환 상태 전이를 명시적 그래프로 제어하기 위해 채택했다.",
      "how": "GraphOrchestratorPort 뒤에 체크포인트 기반 상태 머신을 결합해 단계별 재개와 승인 대기를 제어한다.",
      "limit": "현행 로컬 전용 결정론 계산 경로에서는 선택 의존성(agents extra)으로 분리되어 있으며 멀티 에이전트 확장 시 활성화한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "langgraph 및 langgraph-checkpoint-postgres 의존성 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ports/control_ports.py",
          "note": "GraphOrchestratorPort 세그먼트 실행 계약",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
        }
      ]
    },
    {
      "id": "langchain-core",
      "domain": "01-orchestration-and-models",
      "domain_title": "01. 오케스트레이션 · 모델 라우팅 · 제어 평면",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/01-orchestration-and-models.md",
      "name": "LangChain Core",
      "version": ">=0.3.0,<2.0.0",
      "category": "메시지 · 도구 스키마",
      "role": "LangGraph 호환 메시지 및 도구 스키마 최소 어댑터 계층(레거시 체인 미사용)",
      "why": "LangGraph 호환 메시지·도구 스키마 표준 인터페이스만 최소 어댑터로 사용하기 위해 채택했다.",
      "how": "레거시 체인 추상화 없이 모델·도구 스키마 변환 경계에서만 제한적으로 참조한다.",
      "limit": "비즈니스 계산·검증 로직에는 절대 침투시키지 않고 순수 도메인 포트 바깥에 격리한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "langchain-core 최소 의존성 고정",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "docs/adr/0001-architecture-and-control-layers.md",
          "note": "최소 어댑터 경계 명문화",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/adr/0001-architecture-and-control-layers.md"
        }
      ]
    },
    {
      "id": "litellm-gemini",
      "domain": "01-orchestration-and-models",
      "domain_title": "01. 오케스트레이션 · 모델 라우팅 · 제어 평면",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/01-orchestration-and-models.md",
      "name": "LiteLLM (Google Gemini 주 공급자)",
      "version": ">=1.60.0,<2.0.0",
      "category": "모델 라우팅 · 예산",
      "role": "Google AI Ultra 월간 크레딧 기반 공식 Gemini 인증 키 연동, 3계층 모델 라우팅, 명시적 컨텍스트 캐싱, 폴백",
      "why": "Google Gemini 모델 계층화(Flash/Pro)와 공급자 교체·컨텍스트 캐싱·비용 추적을 단일 인터페이스로 통합하기 위해 채택했다.",
      "how": "ModelRouterPort 계약 뒤에서 프롬프트 라우팅·예산 회로 차단·폴백 호출을 수행한다.",
      "limit": "모델 추론은 절대 금액 암산에 쓰지 않으며, 모든 수치 산출은 결정론적 Decimal 도메인 코어가 전담한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "litellm 모델 라우터 의존성 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ports/control_ports.py",
          "note": "ModelRouterPort 계층화 및 컨텍스트 캐싱 계약",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
        }
      ]
    },
    {
      "id": "model-context-protocol",
      "domain": "01-orchestration-and-models",
      "domain_title": "01. 오케스트레이션 · 모델 라우팅 · 제어 평면",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/01-orchestration-and-models.md",
      "name": "Model Context Protocol (파이썬 소프트웨어 개발 키트)",
      "version": ">=1.3.0,<2.0.0",
      "category": "도구 프로토콜",
      "role": "외부 데이터·환율·저장소 도구를 표준 스키마와 멱등성 키로 연결하는 도구 프로토콜",
      "why": "외부 환율·저장소·검색 도구를 벤더 종속 없는 표준 JSON-RPC 스키마와 멱등 키로 연결하기 위해 채택했다.",
      "how": "ToolRegistryPort를 통해 도구 스키마 검증과 멱등성 키 기록을 수행한다.",
      "limit": "로컬 오프라인 실행 시 외부 네트워크 도구 호출 없이 내장 SQLite 기준 팩만으로 자족 동작한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "mcp 공식 파이썬 소프트웨어 개발 키트 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ports/control_ports.py",
          "note": "ToolRegistryPort 멱등 호출 계약",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
        }
      ]
    },
    {
      "id": "temporal",
      "domain": "01-orchestration-and-models",
      "domain_title": "01. 오케스트레이션 · 모델 라우팅 · 제어 평면",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/01-orchestration-and-models.md",
      "name": "Temporal (temporalio)",
      "version": ">=1.9.0,<2.0.0",
      "category": "내구성 실행 제어 평면",
      "role": "장시간 다수 문서 분석, 워커 장애 복구, 장기 승인 시그널 대기, 실행 중 취소 전파",
      "why": "장시간 다문서 분석·승인 시그널 대기·워커 장애 복구를 내구성 워크플로(Durable Execution)로 보장하기 위해 채택했다.",
      "how": "RunControlPlanePort 계약으로 실행 소유권·취소·승인 시그널을 영속 이벤트 히스토리로 관리한다.",
      "limit": "단기 로컬 동기 계산에는 과도한 오버헤드이므로 agents 선택 의존성으로 두고 장기 비동기 확장 시 연결한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "temporalio 파이썬 소프트웨어 개발 키트 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ports/control_ports.py",
          "note": "RunControlPlanePort 소유권 인가 기반 제어 계약",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
        }
      ]
    },
    {
      "id": "tabular-semistructured-and-numeric-libs",
      "domain": "02-ingestion-and-numeric-storage",
      "domain_title": "02. 문서 파싱 · 불변 저장 · 수치 원장",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/02-ingestion-and-numeric-storage.md",
      "name": "PyYAML · pandas · pint (및 표준 csv · json)",
      "version": "pyyaml>=6.0.2 / pandas>=2.2.3 / pint>=0.24.4",
      "category": "정형(CSV/TSV) · 반정형(JSON/JSONL/YAML) · 단위 계산",
      "role": "PDF·바이너리를 제외한 정형 2종(CSV·TSV)과 반정형 3종(JSON·JSONL·YAML safe_load)의 결정론적 파싱 및 격리 샌드박스 내부 수치 비교·차원/단위 정규화",
      "why": "PDF 변환 오차를 원천 배제하고 CSV/TSV·JSON/JSONL/YAML 5종 구조화 파일의 결정론적 파싱과 차원·단위 정규화를 수행하기 위해 채택했다.",
      "how": "PyYAML safe_load와 표준 csv/json 파서가 SHA-256·행/포인터 좌표를 보존하고, pint/pandas가 샌드박스 내 단위 환산과 표 비교를 담당한다.",
      "limit": "YAML은 safe_load만 허용하며 임의 객체 역직렬화나 실행 태그를 차단한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "pyyaml, pandas, pint 의존성 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ingestion/deterministic_parsers.py",
          "note": "CSV·TSV·JSON·JSONL·단순 YAML 순수 파서 및 좌표 보존",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ingestion/deterministic_parsers.py"
        }
      ]
    },
    {
      "id": "markdown-and-plain-text-parser",
      "domain": "02-ingestion-and-numeric-storage",
      "domain_title": "02. 문서 파싱 · 불변 저장 · 수치 원장",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/02-ingestion-and-numeric-storage.md",
      "name": "markdown-it-py (비정형 Markdown · TXT 파싱)",
      "version": ">=3.0.0,<4.0.0",
      "category": "비정형 텍스트 파싱",
      "role": "비정형 평문 텍스트 2종(Markdown·TXT)의 제목 계층, 마크다운 표, 줄 번호 좌표 보존 파싱",
      "why": "비정형 평문 텍스트 2종(Markdown·TXT)의 제목 계층·표·줄 좌표를 손실 없이 구조화하기 위해 채택했다.",
      "how": "토큰 스트림 기반으로 마크다운 표와 문단의 정확한 줄 번호(SourceLocation)를 추출한다.",
      "limit": "스캔 이미지나 PDF 바이너리는 대상이 아니며 외곽 사람 서명 사전 정제 게이트(OPS-01)를 거쳐야 한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "markdown-it-py 비정형 마크다운 파서 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "docs/anatomy/02_ingestion_ledger_and_sandbox.md",
          "note": "PDF 전면 제외 및 7종 입력 파일 파싱 전략 명세",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/docs/anatomy/02_ingestion_ledger_and_sandbox.md"
        }
      ]
    },
    {
      "id": "postgresql-pgvector-alembic",
      "domain": "02-ingestion-and-numeric-storage",
      "domain_title": "02. 문서 파싱 · 불변 저장 · 수치 원장",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/02-ingestion-and-numeric-storage.md",
      "name": "PostgreSQL 16+ · pgvector · psycopg 3 · Alembic",
      "version": "psycopg>=3.2.0 / pgvector>=0.3.6 / alembic>=1.14.0",
      "category": "수치 원장 · 체크포인트 · 검색",
      "role": "LangGraph 체크포인트, 하이브리드 검색 증강 생성, numeric_facts 수치 원장, 계산 기록 및 감사 로그 단일 엔진 저장",
      "why": "향후 다중 테넌트 Tier 1 상용 확장 시 수치 원장·하이브리드 검색·스키마 마이그레이션을 단일 RDBMS로 통합하기 위해 채택했다.",
      "how": "NumericFactLedgerPort 뒤에서 psycopg 3 풀·pgvector 인덱스·Alembic 무파괴 마이그레이션을 연결한다.",
      "limit": "현행 로컬 기본 실행($0)에서는 내장 SQLite 3(WAL, schema v2)를 사용하며 PostgreSQL은 storage 선택 의존성으로 대기한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "psycopg, pgvector, alembic 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ports/control_ports.py",
          "note": "NumericFactLedgerPort 계약",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
        }
      ]
    },
    {
      "id": "gcs-object-store",
      "domain": "02-ingestion-and-numeric-storage",
      "domain_title": "02. 문서 파싱 · 불변 저장 · 수치 원장",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/02-ingestion-and-numeric-storage.md",
      "name": "Google Cloud Storage (불변 WORM Bucket Lock 오브젝트 저장소)",
      "version": ">=2.18.0,<4.0.0",
      "category": "불변 원본 저장소",
      "role": "원본 7종 파일 및 비식별 감사 해시 증적의 SHA-256 내용 주소 불변 저장과 3~5년 Bucket Lock WORM 보존(Apache-2.0, AGPL-3.0 MinIO 서버 비사용)",
      "why": "원본 7종 파일과 비식별 감사 증적을 AGPL 카피레프트 없이 Apache-2.0 클라이언트로 3~5년 WORM(Bucket Lock) 보존하기 위해 채택했다.",
      "how": "ArtifactStorePort를 통해 SHA-256 내용 주소 키로 불변 바이트를 저장한다.",
      "limit": "로컬 전용 실행 시에는 로컬 파일시스템과 SQLite 감사 원장으로 대체되어 클라우드 과금이 0원이다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "google-cloud-storage Apache-2.0 파이썬 클라이언트 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ports/control_ports.py",
          "note": "ArtifactStorePort 불변 바이트 저장 계약",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
        }
      ]
    },
    {
      "id": "fastapi-uvicorn-pydantic",
      "domain": "03-channels-and-realtime-bus",
      "domain_title": "03. 채널 게이트웨이 · 실시간 이벤트 버스",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/03-channels-and-realtime-bus.md",
      "name": "FastAPI · uvicorn · Pydantic 2",
      "version": "fastapi>=0.115.0 / uvicorn>=0.32.0 / pydantic>=2.10.0",
      "category": "웹 게이트웨이 · 스키마 검증",
      "role": "웹 채팅·서버 전송 이벤트 스트리밍, OpenAPI 3.1 계약 자동 생성, 게이트웨이 입출력 스키마 강제",
      "why": "Pydantic 2 엄격 스키마(extra=forbid), OpenAPI 3.1 자동 생성, 비동기 ASGI 미들웨어 및 5대 로컬 워크스페이스 서빙을 단일 경량 스택으로 제공하기 위해 채택했다.",
      "how": "5단계 방어 미들웨어(413/429/401/428/422)와 55개 OpenAPI 경로를 로컬 127.0.0.1:8000에서 직접 서빙한다.",
      "limit": "단일 프로세스 메모리 기반 토큰 버킷을 사용하므로 다중 인스턴스 상용 확장 시 Cloud Armor WAF를 앞단에 배치한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "fastapi, uvicorn, pydantic 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ports/control_ports.py",
          "note": "ChannelGatewayPort 계약",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
        }
      ]
    },
    {
      "id": "typer-rich-cli",
      "domain": "03-channels-and-realtime-bus",
      "domain_title": "03. 채널 게이트웨이 · 실시간 이벤트 버스",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/03-channels-and-realtime-bus.md",
      "name": "Typer · Rich",
      "version": "typer>=0.15.0 / rich>=13.9.0",
      "category": "명령줄 인터페이스",
      "role": "대화형 연구 질의, 수치 비교표 렌더링, 승인 응답용 명령줄 인터페이스 접점",
      "why": "대화형 명령줄 연구 질의와 표 기반 비교 보고서 출력을 일관된 CLI UX로 제공하기 위해 채택했다.",
      "how": "표준 argparse 기반 basisbook CLI(serve/db/ref-packs)에 더해 channels 확장 시 Rich 표 렌더러를 결합한다.",
      "limit": "핵심 로컬 관리 CLI(basisbook.cli)는 외부 패키지 없이 동작하도록 표준 라이브러리 argparse를 기본으로 유지한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "typer 및 rich 의존성 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/models.py",
          "note": "ChannelKind.COMMAND_LINE 채널 정의",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/models.py"
        }
      ]
    },
    {
      "id": "redis-streams",
      "domain": "03-channels-and-realtime-bus",
      "domain_title": "03. 채널 게이트웨이 · 실시간 이벤트 버스",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/03-channels-and-realtime-bus.md",
      "name": "Redis Streams (redis-py)",
      "version": ">=5.2.0,<6.0.0",
      "category": "실시간 이벤트 버스",
      "role": "Temporal 워커와 웹·메신저 게이트웨이 간 실시간 진행·토큰·승인 이벤트 중계 및 재연결 재생",
      "why": "비동기 장기 워크플로 진행 이벤트와 승인 알림을 재연결 재생 가능한 경량 스트림으로 중계하기 위해 채택했다.",
      "how": "EventBusPort 계약으로 소비자 그룹과 이벤트 ID 기반 재구독을 정의한다.",
      "limit": "현행 로컬 동기 HTTP 실행에서는 불필요하므로 storage 선택 의존성으로 분리해 운영 비용을 $0로 유지한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "redis 비동기 클라이언트 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ports/control_ports.py",
          "note": "EventBusPort 발행·구독 계약",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
        }
      ]
    },
    {
      "id": "messenger-adapters",
      "domain": "03-channels-and-realtime-bus",
      "domain_title": "03. 채널 게이트웨이 · 실시간 이벤트 버스",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/03-channels-and-realtime-bus.md",
      "name": "slack-bolt · discord.py · python-telegram-bot · httpx",
      "version": "slack-bolt>=1.22 / discord.py>=2.4 / ptb>=21.9 / httpx>=0.28",
      "category": "메신저 3종 · 외부 수집",
      "role": "Slack·Discord·Telegram 봇 어댑터(승인 버튼·파일 업로드) 및 사설망 차단 외부 HTTP 스냅샷 수집기",
      "why": "웹 외에 Slack·Discord·Telegram 3대 메신저에서 승인 버튼·파일 업로드를 동일 계약으로 연결하기 위해 채택했다.",
      "how": "ChannelGatewayPort 뒤에서 각 메신저 SDK와 httpx 사설망 차단 수집기를 어댑터로 결합한다.",
      "limit": "외부 메신저 연동은 각 플랫폼 토큰·웹훅 서명 검증이 필수이며 로컬 기본 모드에서는 비활성 상태다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "메신저 3종 및 httpx 의존성 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/models.py",
          "note": "ChannelKind.SLACK · DISCORD · TELEGRAM 정의",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/models.py"
        }
      ]
    },
    {
      "id": "microsoft-presidio",
      "domain": "04-security-and-sandbox",
      "domain_title": "04. 보안 가드레일 · 격리 실행 샌드박스",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/04-security-and-sandbox.md",
      "name": "Microsoft Presidio",
      "version": ">=2.2.355,<3.0.0",
      "category": "개인식별정보 가드레일",
      "role": "모델 전송 전·출력 직전 개인식별정보 자동 탐지 및 마스킹 가드레일",
      "why": "정규식 1차 차단 외에 비정형 텍스트 내 개인식별정보를 2차 탐지·마스킹해 모델 전송 전 유출을 방지하기 위해 채택했다.",
      "how": "GuardrailPolicyPort 뒤에서 입력·출력 텍스트의 개인식별정보 엔티티를 마스킹한다.",
      "limit": "핵심 입구 차단(주민번호·계좌·카드·이메일·휴대전화 HTTP 422 비반사)은 외부 의존성 없이 순수 도메인 guard.py가 즉시 강제한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "presidio-analyzer 및 presidio-anonymizer 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ports/control_ports.py",
          "note": "GuardrailPolicyPort 계약",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
        }
      ]
    },
    {
      "id": "docker-gvisor-sandbox",
      "domain": "04-security-and-sandbox",
      "domain_title": "04. 보안 가드레일 · 격리 실행 샌드박스",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/04-security-and-sandbox.md",
      "name": "Docker SDK · gVisor (runsc)",
      "version": "docker>=7.1.0,<8.0.0",
      "category": "격리 실행 샌드박스",
      "role": "네트워크 차단·읽기 전용 루트·비권한 사용자·자원 상한 조건의 일회성 수치 계산 컨테이너 실행",
      "why": "신뢰할 수 없는 계산 스크립트를 네트워크 차단·읽기 전용 루트·비권한 컨테이너에서 격리 실행하기 위해 채택했다.",
      "how": "SandboxExecutionPort 계약으로 일회성 컨테이너 자원 상한과 실행 시간 제한을 적용한다.",
      "limit": "현행 69개 유즈케이스는 모두 검증된 순수 Python Decimal 엔진으로 실행되므로 임의 코드 실행 샌드박스를 켜지 않아도 동작한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "docker 파이썬 클라이언트 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ports/control_ports.py",
          "note": "SandboxExecutionPort 격리 실행 계약",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
        }
      ]
    },
    {
      "id": "opentelemetry-langfuse-structlog",
      "domain": "05-observability-and-quality",
      "domain_title": "05. 관측성 · 감사 · 회귀 평가 · 품질 게이트",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/05-observability-and-quality.md",
      "name": "OpenTelemetry · Langfuse · structlog",
      "version": "otel>=1.29.0 / langfuse>=2.57.0 / structlog>=24.4.0",
      "category": "관측성 · 감사 로그",
      "role": "전 계층 분산 추적, 단계별 토큰·크레딧 비용 집계, 승인·도구·계산 불변 감사 로그 기록",
      "why": "요청 ID·지연·상태 코드·감사 이벤트와 향후 LLM 비용 추적을 구조화 JSON 로그와 분산 추적으로 단일화하기 위해 채택했다.",
      "how": "FastAPI 미들웨어가 모든 요청의 request_id·latency_ms·rate_tier를 구조화 로그로 기록하고 ObservabilityAuditPort가 추적 트리를 확장한다.",
      "limit": "로그에는 입력 본문과 개인식별정보를 절대 기록하지 않는다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "opentelemetry-sdk, langfuse, structlog 선언",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "src/basisbook/domain/ports/control_ports.py",
          "note": "ObservabilityAuditPort 계약",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/src/basisbook/domain/ports/control_ports.py"
        }
      ]
    },
    {
      "id": "pytest-deepeval-ruff-pyright",
      "domain": "05-observability-and-quality",
      "domain_title": "05. 관측성 · 감사 · 회귀 평가 · 품질 게이트",
      "domain_doc_url": "https://github.com/coralstay/basisbook/blob/main/docs/tech-stack/05-observability-and-quality.md",
      "name": "pytest · DeepEval · ruff · pyright · coverage · source-header",
      "version": "pytest>=8.3 / deepeval>=2.1 / ruff>=0.8 / pyright>=1.1.390 / coverage>=7.6",
      "category": "평가 · 정적 품질 · 커버리지 · 헤더 게이트",
      "role": "단위/통합/보안 테스트, 줄·분기 커버리지 측정, 골든 수치 비교 회귀 평가, 정적 린트·타입·4절 헤더 검증",
      "why": "단위/통합/브라우저 E2E, 줄·분기 커버리지(>=80%), 순환 복잡도(<=10), 정적 타입 0오류, 4절 헤더를 CI에서 무우회로 강제하기 위해 채택했다.",
      "how": "ruff·pyright·coverage·unittest·source-header가 로컬 Makefile과 GitHub Actions ci.yml에서 매 PR마다 자동 실행된다.",
      "limit": "정적 분석과 단위 테스트는 런타임 UI 상호작용을 대체하지 못하므로 Headless Chrome CDP E2E 및 3계층 정형명세와 병행한다.",
      "primary_path": "pyproject.toml",
      "primary_github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml",
      "used_in": [
        {
          "path": "pyproject.toml",
          "note": "dev 선택 의존성 및 ruff/pyright/pytest 설정",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/pyproject.toml"
        },
        {
          "path": "Makefile",
          "note": "make lint-headers-code-srs · make test-unit-all · make verify-gates-and-tests 게이트",
          "github_url": "https://github.com/coralstay/basisbook/blob/main/Makefile"
        }
      ]
    }
  ]
};
