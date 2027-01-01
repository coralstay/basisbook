---
title: basisbook 동시성 제어 및 수치 결정론(Decimal · SHA-256) 전략 명세서
description: '부동소수점 0건 Decimal 결정론, 10회 반복 SHA-256 동일성, SQLite WAL 직렬 쓰기 경계, 무상태 순수 코어 및 정형명세 불변식 전략 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 동시성 제어 및 수치 결정론(`Decimal` · `SHA-256`) 전략 명세서

<!-- [왜] 금액·세율·단가·시나리오 차액 계산에 부동소수점 오차나 비결정적 순서·시각 의존이 섞이면 동일 입력에 대해 다른 산출물과 해시가 생성되어 감사 재현성이 무너진다. -->
<!-- [동작] 순수 도메인 코어의 Decimal 고정 정밀도·정렬 키·SHA-256 재현성, SQLite WAL 동시 읽기/직렬 쓰기(busy_timeout 5s), 그리고 Alloy/TLA+/Z3 불변식 검증 경계를 명세한다. -->
<!-- [확인] tests/unit/test_domain_policies.py, tests/unit/test_estimation_engine.py, scripts/verify_formal_specs.py. -->
<!-- [한계] 다중 프로세스 분산 락이 필요한 클라우드 수평 확장 시에는 PostgreSQL Advisory Lock 및 트랜잭션 격리로 전환한다. -->

> 상위 색인: [`docs/specs/README.md`](README.md) · 로컬 영속성 전략: [`LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md`](LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md) · 정형명세 허브: [`formal/README.md`](../../formal/README.md)

## 1. 수치 결정론 4대 불변식 (`Zero-Float Determinism`)

1. **부동소수점 배제**: `src/basisbook/domain/*`의 모든 금액·비율·세액·단가·차액 계산은 `decimal.Decimal`과 명시적 반올림(`ROUND_HALF_UP` / 법정 절사 `ROUND_FLOOR`)만 사용한다.
2. **표준 라이브러리 순수 코어**: `src/basisbook/domain/*` 22개 패키지는 Python 3.14 표준 라이브러리만 임포트하며(`test_domain_core_imports_only_stdlib_and_domain_modules` AST 강제), 전역 가변 상태나 비결정적 난수를 사용하지 않는다.
3. **정규화 해시 재현성**: 동일 입력과 동일 기준 팩에 대해 `10`회 이상 반복 실행해도 동일한 `64`자 `SHA-256` 아티팩트 해시가 산출된다(`test_estimation_engine.py`).
4. **기호·모델 정형 증명**: `Alloy 6` (관계·규제 불변식 9건), `TLA+ TLC` (승인·정산·우천 상태 전이 1,600상태), `Z3 SMT` (회계·세무·리파이낸싱 보존식 6건)가 반례 `0`건임을 검증한다.

## 2. 로컬 동시성 제어 경계

| 구간 | 동시성 메커니즘 | 보호 대상 |
| :--- | :--- | :--- |
| **HTTP 요청 속도 제한** (`src/basisbook/api/security.py`) | `threading.Lock` + `OrderedDict` LRU(`10,000 IP`) | 다중 코루틴·스레드 동시 요청 시 토큰 버킷 경합 및 메모리 폭주 차단 |
| **로컬 `SQLite 3` 저장** (`src/basisbook/storage/sqlite_store.py`) | `journal_mode=WAL`, `busy_timeout=5000`, `check_same_thread=False` + 쓰기 `threading.Lock` | 동시 계산 기록 시 `audit_hash_entries` 직전 해시(`prev_chain_sha256`) 분기(fork) 방지 |
| **시나리오 A/B 비교** (`compare_calculation_runs`) | 불변 스냅샷 행(`run_id`) 읽기 + `Decimal` 키별 차액 산출 | 과거 계산 기록의 사후 변조 없이 재현 가능한 차액 비교 보장 |
