# ---
# title: Makefile
# description: 'basisbook 원시 실측 캡처·docsync 동기화·온보딩 정적 허브·기술 스택·피트니스·Code-as-SSOT·카오스·보안·린트·Terraform 통합 진입점'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-02'
# ---
# [왜] 코드 변경 직후 실측 캡처·docsync·기술 스택·피트니스·Code-as-SSOT·카오스·정적 온보딩 웹 허브·린트·보안 검증을
#   일관된 명령으로 실행해 코드와 문서·GitHub Pages 간 드리프트를 차단한다.
# [동작] 입력: make <타깃> -> 처리: ~/githubs/bin 통합 CLI와 scripts/ 파이썬 빌더·검증기 실행 ->
#   출력: 표준 텍스트/JSON 보고서 및 결정론적 종료 코드(0 PASS, 1 FAIL).
# [확인] make sync-docs-and-evidence && make verify-gates-and-tests.
# [한계] GitHub Pages 원격 배포는 main 브랜치 푸시 시 .github/workflows/pages.yml이 수행한다.

BIN_DIR ?= $(firstword $(wildcard ../bin ../../bin))
SOURCE_HEADER_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/source-header,source-header)
RUFF_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/ruff,ruff)
GITLEAKS_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/gitleaks,gitleaks)
DOCSYNC_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/docsync,docsync)
ACTIONLINT_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/actionlint,actionlint)
REQ_LINT_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/req-lint,req-lint)
TERRAFORM_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/terraform,terraform)
TFLINT_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/tflint,tflint)

.PHONY: help install-git-hooks lint-headers-code-srs lint-typecheck-pyright scan-secrets-gitleaks test-unit-all test-unit-domain test-unit-scripts test-integration-api test-e2e-browser measure-test-coverage update-openapi-contract check-openapi-compat check-web-bundle-budget capture-evidence-snapshots sync-docsync-ledger check-docsync-ledger build-tech-stack-docs check-tech-stack-docs check-tech-stack-links sync-use-cases-and-diagrams check-use-cases-and-ast sync-actor-docs check-actor-docs render-mermaid-diagrams check-mermaid-diagrams check-references-copyright verify-formal-specs check-fitness-functions check-code-doc-ssot check-doc-dedup build-verification-report check-verification-report build-ops-report check-ops-report run-chaos-fast check-chaos-report check-weekly-review check-cutover-readiness simulate-cloud-pricing check-terraform-cost check-spdx-licenses check-terraform-format test-terraform-unit lint-terraform-tflint build-onboarding-site check-onboarding-site sync-docs-and-evidence demo-preliminary-estimate demo-hotel-budget-knapsack demo-hotel-usali-ops serve-onboarding-site serve-local-app check-local-db verify-gates-and-tests

help: ## 사용 가능한 타깃 목록 출력
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-32s %s\n", $$1, $$2}'

install-git-hooks: ## source-header pre-commit 및 공개경계·비밀·verify pre-push git 훅(.githooks) 연결
	git config core.hooksPath .githooks

lint-headers-code-srs: ## 소스 헤더(source-header --strict) · 파이썬 린트(ruff) · 워크플로(actionlint) · 요구사항(req-lint) 검증
	$(SOURCE_HEADER_BIN) lint --strict .
	$(RUFF_BIN) check src tests scripts references infra/terraform/check_cost_guardrails.py .githooks/pre-commit .githooks/pre-push
	@if command -v $(ACTIONLINT_BIN) >/dev/null 2>&1; then $(ACTIONLINT_BIN); fi
	@if command -v $(REQ_LINT_BIN) >/dev/null 2>&1; then $(REQ_LINT_BIN) check --strict docs/requirements/preliminary-estimation-srs.md docs/requirements/hotel-ops-and-remodeling-srs.md docs/requirements/commerce-and-venue-srs.md docs/requirements/operations-and-enterprise-srs.md; fi

scan-secrets-gitleaks: ## 비밀 키 유출 감사(gitleaks) 로컬 실행
	$(GITLEAKS_BIN) detect --source . --no-git --redact --config .gitleaks.toml

test-unit-domain: ## 순수 도메인 정책·포트 단위 테스트 실행
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests/unit -p "test_*.py" -v

test-unit-scripts: ## 온보딩·기술스택·캡처·레퍼런스·파이프라인·거버넌스 스크립트 단위 테스트 실행
	PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s scripts -p "test_*.py" -v
	PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s references -p "test_*.py" -v

test-unit-all: test-unit-domain test-unit-scripts ## 도메인 및 동기화·거버넌스 스크립트 전체 단위 테스트 실행

test-integration-api: ## FastAPI ASGI 미들웨어·SQLite 3 재기동 영속성·전 경로 통합 테스트 실행 (.venv)
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 $(if $(wildcard .venv/bin/python3),.venv/bin/python3,python3) -B -m unittest discover -s tests/integration -p "test_*.py" -v

test-e2e-browser: ## 실제 Headless Chrome(CDP) 기반 5대 워크스페이스(/hub·/shop·/ops·/partner·/audit) 종단간 테스트 실행
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 $(if $(wildcard .venv/bin/python3),.venv/bin/python3,python3) -B -m unittest discover -s tests/e2e -p "test_*.py" -v

lint-typecheck-pyright: ## pyright 표준 모드 정적 타입 검사 실행 (0 오류 강제)
	$(if $(wildcard .venv/bin/pyright),.venv/bin/pyright --pythonpath .venv/bin/python3,pyright)

measure-test-coverage: ## src/basisbook 줄·분기 커버리지 측정 및 docs/reports/raw/coverage.json 갱신 (>= 80%)
	PYTHONDONTWRITEBYTECODE=1 $(if $(wildcard .venv/bin/python3),.venv/bin/python3,python3) -B scripts/measure_coverage.py --min-score 80.0

update-openapi-contract: ## FastAPI 라이브 스키마로 contracts/openapi/basisbook-v1.openapi.json 결정론적 갱신
	PYTHONDONTWRITEBYTECODE=1 $(if $(wildcard .venv/bin/python3),.venv/bin/python3,python3) -B scripts/update_openapi_contract.py

check-openapi-compat: ## OpenAPI 3.1 계약 하위 호환성 Diff(check_openapi_compat) 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/check_openapi_compat.py

check-web-bundle-budget: ## 로컬 워크스페이스 및 GitHub Pages 정적 자산 gzip 예산·외부 CDN 금지 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/check_web_bundle_budget.py

capture-evidence-snapshots: ## 단위 테스트 JUnit XML · 반증 실험 로그 · ruff · source-header · gitleaks 원시 결과 캡처
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/capture_evidence.py

sync-docsync-ledger: ## docsync 단일 사실 원장(facts.v1.json) · VERIFICATION.md · README 슬롯 · SVG 배지 동기화
	$(DOCSYNC_BIN) sync .

check-docsync-ledger: ## docsync 오프라인 재파싱 무결성 · 슬롯 · 배지 · README 형식 엄격 검증
	$(DOCSYNC_BIN) check . --strict

build-tech-stack-docs: ## 기술 스택 정본(docs/tech-stack/catalog.json)에서 4축 마크다운 허브 재생성
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/generate_tech_stack_docs.py

check-tech-stack-docs: ## 기술 스택 정본과 생성 마크다운 · pyproject 매니페스트 1:1 정합성 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/generate_tech_stack_docs.py --check

check-tech-stack-links: ## 기술 스택 외부 공식 문서·오픈소스 URL 라이브 HTTP 200 도달성 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/generate_tech_stack_docs.py --check --verify-links --warn-on-rate-limit

sync-use-cases-and-diagrams: ## 코드 AST 지문 잠금(code-sync.lock.json) 및 유즈케이스 추적 표·Mermaid 다이어그램 자동 동기화
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_use_cases.py --sync

check-use-cases-and-ast: ## 코드-유즈케이스 양방향 커버리지·정규화 AST 지문·문서 드리프트 엄격 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_use_cases.py --check

sync-actor-docs: ## 17대 비즈니스·운영 액터(A01~A17)별 개별 핸드북(docs/specs/actors/) 자동 생성
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_actor_docs.py --sync

check-actor-docs: ## 17대 액터별 핸드북 드리프트·미선언 고아 파일 엄격 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_actor_docs.py --check --json

render-mermaid-diagrams: ## docs/ 전체 Mermaid 블록을 엄격 CSP 호환 정적 SVG(docs/diagrams/)로 사전 렌더링
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/render_mermaid_diagrams.py

check-mermaid-diagrams: ## 사전 렌더링된 정적 Mermaid SVG 보안(무-foreignObject/script) 및 manifest 해시 일치 오프라인 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/render_mermaid_diagrams.py --check

check-references-copyright: ## 참고 도서·공표 기준·공식 문서 매니페스트(references/) 저작권 4등급·정합성·경로 비유출 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B references/sync_references.py --check

verify-formal-specs: ## Alloy 6·TLA+ TLC·Z3 SMT 정형명세 일괄 반증 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/verify_formal_specs.py --write-evidence

check-fitness-functions: ## 아키텍처 피트니스 함수 5중 출처 및 필수 CI 워크플로 역방향 커버리지 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_fitness_functions.py --check --strict

check-code-doc-ssot: ## Code-as-SSOT 리빙 문서 백틱 코드 경로 및 상대 링크 전수 실존 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/code_doc_impact_guard.py --check-refs

check-doc-dedup: ## 폐기 루트 경로 재유입 및 다중 리빙 문서 중복 블록 차단 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/doc_dedup_guard.py --check

build-verification-report: ## docs/reports/raw/ 원시 산출물 SHA-256 봉인 summary.json · VERIFICATION_REPORT.md 생성
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/generate_verification_reports.py --write

check-verification-report: ## 기계 실측 검증 리포트 SHA-256 봉인 무결성 대조
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/generate_verification_reports.py --check

build-ops-report: ## 로컬 운영·클라우드 유휴($0) 스냅샷 OPS_REPORT.md · summary.json 생성
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/generate_ops_report.py --write --skip-http

check-ops-report: ## 서비스 운영 리포트 SHA-256 봉인 무결성 대조
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/generate_ops_report.py --check

run-chaos-fast: ## 4대 도메인 12종 Chaos Toolkit 실험(fast) 실행 및 SHA-256 봉인 CHAOS_REPORT.md 생성
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/run_chaos_suite.py --mode fast --environment ci-ephemeral --write

check-chaos-report: ## 카오스 엔지니어링 봉인 리포트(latest.json · CHAOS_REPORT.md) 무결성 대조
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/run_chaos_suite.py --mode fast --environment ci-ephemeral --check

check-weekly-review: ## docs/reviews/ 주간 코드 리뷰 헤더·MIT 라이선스·포인터 무결성 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/weekly_copilot_review.py --check --license MIT

check-cutover-readiness: ## 로컬 유휴 -> 상용 클라우드 전환 6대 조건 사전 점검
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/check_prod_cutover_readiness.py --json

simulate-cloud-pricing: ## 서울 리전 Cloud Run v2 · Artifact Registry 월간 단위 원가 시뮬레이션
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/live_pricing.py --mode tier0 --markdown

check-terraform-cost: ## Terraform $10 서버리스 정적 비용 가드레일 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B infra/terraform/check_cost_guardrails.py

check-spdx-licenses: ## 루트 LICENSE 및 license-policy.json SPDX 정책 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/check_license_policy.py --root-license LICENSE

check-terraform-format: ## Terraform 코드 포맷 검사(infra/terraform fmt -check -recursive)
	$(TERRAFORM_BIN) -chdir=infra/terraform fmt -check -recursive

test-terraform-unit: ## Terraform 오프라인 목(mock) 단위 테스트 10종 실행
	$(TERRAFORM_BIN) -chdir=infra/terraform validate
	$(TERRAFORM_BIN) -chdir=infra/terraform test

lint-terraform-tflint: ## TFLint 오프라인 권장 규칙셋 정적 검증
	$(TFLINT_BIN) --chdir=infra/terraform

build-onboarding-site: ## 정적 무의존 온보딩 허브 데이터(docs/data.json · docs/data.js) 결정론적 생성
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_site.py

check-onboarding-site: ## 정적 온보딩 웹 보안(OWASP ASVS) · 경로 비유출 · 해부 링크 · 정본 동기화 엄격 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_site.py --check --strict --json
	@if command -v node >/dev/null 2>&1; then node --check docs/app.js src/basisbook/web/workspace.js; fi

sync-docs-and-evidence: build-tech-stack-docs sync-use-cases-and-diagrams sync-actor-docs capture-evidence-snapshots build-verification-report build-ops-report run-chaos-fast sync-docsync-ledger build-onboarding-site ## 코드 기준 기술 스택·유즈케이스·액터 핸드북·실측 캡처·봉인 리포트·카오스·docsync·온보딩 일괄 동기화

demo-preliminary-estimate: ## 재료·노무·경비 가견적 및 2종 가격 기준 비교 마크다운 데모 실행
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/run_estimate_demo.py

demo-hotel-budget-knapsack: ## 호텔 운영 P0/P1 분리·배낭 예산 최적화 및 호텔 리모델링 일위대가 통합 데모 실행
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/run_hotel_budget_demo.py

demo-hotel-usali-ops: ## USALI 12판·2026 관광호텔업 등급지표·노무/4대보험·레지오넬라 150실 4성급 월간 가견적 데모
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/run_hotel_operations_demo.py

serve-onboarding-site: ## 로컬 브라우저에서 온보딩·학습 페이지 미리보기 (http://127.0.0.1:8787)
	python3 -m http.server 8787 --bind 127.0.0.1 --directory docs

serve-local-app: ## 로컬 전용 FastAPI + SQLite 3 워크스페이스 실행 (http://127.0.0.1:8000/hub)
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 $(if $(wildcard .venv/bin/python3),.venv/bin/python3,python3) -B -m basisbook.cli serve --host 127.0.0.1 --port 8000

check-local-db: ## 로컬 SQLite 3 데이터베이스 스키마·해시 체인 무결성 및 2027 기준 팩 만료 감사
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m basisbook.cli db status --json
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m basisbook.cli ref-packs audit --json

verify-gates-and-tests: lint-headers-code-srs check-tech-stack-docs check-use-cases-and-ast check-actor-docs check-mermaid-diagrams check-references-copyright check-openapi-compat check-web-bundle-budget check-fitness-functions check-code-doc-ssot check-doc-dedup check-verification-report check-ops-report check-chaos-report check-weekly-review check-terraform-cost check-spdx-licenses check-terraform-format check-docsync-ledger check-onboarding-site test-unit-all ## 전 오프라인 거버넌스·보안·리포트·카오스·docsync·온보딩·단위 테스트 일괄 검증
