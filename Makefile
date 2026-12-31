# ---
# title: Makefile
# description: 'basisbook 원시 실측 캡처·docsync 동기화·온보딩 정적 허브·기술 스택·보안·린트 통합 진입점'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 코드 변경 직후 실측 캡처·docsync·기술 스택·정적 온보딩 웹 허브·린트·보안 검증을
#   일관된 명령으로 실행해 코드와 온보딩 문서·GitHub Pages 간 드리프트를 차단한다.
# [동작] 입력: make <타깃> -> 처리: ~/githubs/bin 통합 CLI와 scripts/ 파이썬 빌더·검증기 실행 ->
#   출력: 표준 텍스트/JSON 보고서 및 결정론적 종료 코드(0 PASS, 1 FAIL).
# [확인] make sync-all && make verify-all.
# [한계] GitHub Pages 원격 배포는 main 브랜치 푸시 시 .github/workflows/pages.yml이 수행한다.

BIN_DIR ?= $(firstword $(wildcard ../bin ../../bin))
SOURCE_HEADER_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/source-header,source-header)
RUFF_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/ruff,ruff)
GITLEAKS_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/gitleaks,gitleaks)
DOCSYNC_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/docsync,docsync)
ACTIONLINT_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/actionlint,actionlint)
REQ_LINT_BIN ?= $(if $(BIN_DIR),$(BIN_DIR)/req-lint,req-lint)

.PHONY: help hooks lint security test test-domain test-scripts capture docsync-sync docsync-check tech-stack tech-stack-check use-cases-sync use-cases-check references-check formal-check cost-check license-check tf-validate site site-check sync-all estimate-demo hotel-demo hotel-ops-demo serve-onboarding verify-all

help: ## 사용 가능한 타깃 목록 출력
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-22s %s\n", $$1, $$2}'

hooks: ## source-header pre-commit 및 verify-all pre-push git 훅(.githooks) 연결
	git config core.hooksPath .githooks

lint: ## 소스 헤더(source-header --strict) · 파이썬 린트(ruff) · 워크플로(actionlint) · 요구사항(req-lint) 검증
	$(SOURCE_HEADER_BIN) lint --strict .
	$(RUFF_BIN) check src tests scripts references infra/terraform/check_cost_guardrails.py .githooks/pre-commit .githooks/pre-push
	@if command -v $(ACTIONLINT_BIN) >/dev/null 2>&1; then $(ACTIONLINT_BIN); fi
	@if command -v $(REQ_LINT_BIN) >/dev/null 2>&1; then $(REQ_LINT_BIN) check --strict docs/requirements/preliminary-estimation-srs.md docs/requirements/hotel-ops-and-remodeling-srs.md docs/requirements/commerce-and-venue-srs.md; fi

security: ## 비밀 키 유출 감사(gitleaks) 로컬 실행
	$(GITLEAKS_BIN) detect --source . --no-git --redact

test-domain: ## 순수 도메인 정책·포트 단위 테스트 실행
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests/unit -p "test_*.py" -v

test-scripts: ## 온보딩 쇼케이스·기술 스택·캡처·레퍼런스 스크립트 단위 테스트 실행
	PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s scripts -p "test_*.py" -v
	PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s references -p "test_*.py" -v

test: test-domain test-scripts ## 도메인 및 동기화 스크립트 전체 단위 테스트 실행

capture: ## 단위 테스트 JUnit XML · 반증 실험 로그 · ruff · source-header · gitleaks 원시 결과 캡처
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/capture_evidence.py

docsync-sync: ## docsync 단일 사실 원장(facts.v1.json) · VERIFICATION.md · README 슬롯 · SVG 배지 동기화
	$(DOCSYNC_BIN) sync .

docsync-check: ## docsync 오프라인 재파싱 무결성 · 슬롯 · 배지 · README 형식 엄격 검증
	$(DOCSYNC_BIN) check . --strict

tech-stack: ## 기술 스택 정본(docs/tech-stack/catalog.json)에서 마크다운 허브 재생성
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/generate_tech_stack_docs.py

tech-stack-check: ## 기술 스택 정본과 생성 마크다운 · pyproject 매니페스트 1:1 정합성 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/generate_tech_stack_docs.py --check

use-cases-sync: ## 코드 AST 지문 잠금(code-sync.lock.json) 및 유즈케이스 추적 표 자동 동기화
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_use_cases.py --sync

use-cases-check: ## 코드-유즈케이스 양방향 커버리지·정규화 AST 지문·문서 드리프트 엄격 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_use_cases.py --check

references-check: ## 참고 도서·공표 기준·공식 문서 매니페스트(references/) 정합성 및 경로 비유출 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B references/sync_references.py --check

formal-check: ## Alloy 6·TLA+ TLC·Z3 SMT 정형명세 일괄 반증 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/verify_formal_specs.py --write-evidence

cost-check: ## Terraform $10 서버리스 정적 비용 가드레일 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B infra/terraform/check_cost_guardrails.py

license-check: ## 루트 LICENSE 및 license-policy.json SPDX 정책 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/check_license_policy.py --root-license LICENSE

tf-validate: ## Terraform 포맷·구문 검증(백엔드 비활성 오프라인)
	$(if $(BIN_DIR),$(BIN_DIR)/terraform,terraform) -chdir=infra/terraform fmt -check -recursive

site: ## 정적 무의존 온보딩 허브 데이터(docs/data.json · docs/data.js) 결정론적 생성
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_site.py

site-check: ## 정적 온보딩 웹 보안(OWASP ASVS) · 경로 비유출 · 해부 링크 · 정본 동기화 엄격 검증
	PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_site.py --check --strict --json
	@if command -v node >/dev/null 2>&1; then node --check docs/app.js src/basisbook/web/workspace.js; fi

sync-all: tech-stack use-cases-sync capture docsync-sync site ## 코드 기준 기술 스택 · 유즈케이스 · 실측 캡처 · docsync · 온보딩 페이지 일괄 동기화

estimate-demo: ## 재료·노무·경비 가견적 및 2종 가격 기준 비교 마크다운 데모 실행
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/run_estimate_demo.py

hotel-demo: ## 호텔 운영 P0/P1 분리·배낭 예산 최적화 및 호텔 리모델링 일위대가 통합 데모 실행
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/run_hotel_budget_demo.py

hotel-ops-demo: ## USALI 12판·2026 관광호텔업 등급지표·노무/4대보험·레지오넬라 150실 4성급 월간 가견적 데모
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/run_hotel_operations_demo.py

serve-onboarding: ## 로컬 브라우저에서 온보딩·학습 페이지 미리보기 (http://127.0.0.1:8787)
	python3 -m http.server 8787 --bind 127.0.0.1 --directory docs

verify-all: lint tech-stack-check use-cases-check references-check cost-check license-check tf-validate docsync-check site-check test ## 린트·기술스택·유즈케이스·레퍼런스·비용·라이선스·Terraform·docsync·온보딩·테스트 일괄 검증
