---
title: basisbook 로컬 SQLite 3 영속 저장·스키마 마이그레이션·백업/복원 전략 명세서
description: 'SQLite 3 WAL 모드, 0700/0600 권한 격리, 무파괴 v1->v2 마이그레이션, 비식별 SHA-256 감사 해시 체인, 온라인 백업·무결성 복원 및 향후 Tier 1 PostgreSQL 확장 경계 정본'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 로컬 `SQLite 3` 영속 저장 · 스키마 마이그레이션 · 백업/복원 전략 명세서

<!-- [왜] 로컬 전용 실행 환경에서 계산 이력, 2027 시행일 기준 팩, 비식별 SHA-256 감사 해시 체인을 서버 재기동 이후에도 무손실 보존하고, 스키마 업그레이드와 백업 복원 과정에서 데이터 변조나 손상을 원천 차단해야 한다. -->
<!-- [동작] SQLite 3 WAL/FULL 내구성 설정, 0700/0600 권한 격리, schema_migrations 기반 무파괴 확장(v1->v2), 시나리오 A/B 비교, sqlite3.Connection.backup() + PRAGMA integrity_check + 해시 체인 Fail-Closed 복원 원리를 명세한다. -->
<!-- [확인] tests/unit/test_local_sqlite_storage.py, tests/integration/test_api_http_integration.py, make check-local-db. -->
<!-- [한계] 단일 호스트 로컬 전용 저장소이므로 다중 서버 동시 쓰기가 필요한 상용 SaaS(Tier 1) 전환 시 PostgreSQL 16+ (FORCE RLS)로 어댑터를 교체한다. -->

> 상위 색인: [`docs/specs/README.md`](README.md) · 동시성·결정론 전략: [`CONCURRENCY_AND_DETERMINISM_STRATEGY.md`](CONCURRENCY_AND_DETERMINISM_STRATEGY.md) · 구현 코드: [`src/basisbook/storage/sqlite_store.py`](../../src/basisbook/storage/sqlite_store.py)

## 1. 왜 필요한가 (`Why`)

- 메모리 전용 저장소는 프로세스 재기동 시 모든 시나리오 계산 이력, 동적 등록 기준 팩, 감사 해시 원장이 소실된다.
- 반대로 개인·로컬 단말에서 상시 Docker PostgreSQL을 강제하면 설치·유지 비용이 커지므로 Python 표준 라이브러리 내장 `SQLite 3` (`3.55.0`, 외부 의존성 `0`개)로 즉시 영속성을 보장한다.

## 2. 어떻게 동작하는가 (`How`)

| 계층 · 항목 | 구현 규격 (`src/basisbook/storage/sqlite_store.py`) | 목적 |
| :--- | :--- | :--- |
| **기본 저장 경로 및 권한** | `~/.local/share/basisbook/basisbook.db` (`dir 0700`, `file 0600`) | 로컬 타 계정 파일 열람 차단, Git 저장소 외부 격리 |
| **저널 · 내구성 모드** | `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=FULL`, `PRAGMA foreign_keys=ON`, `busy_timeout=5000` | 읽기/쓰기 동시성 확보 및 전원 차단 시 트랜잭션 원자성 보장 |
| **무파괴 스키마 마이그레이션** | `schema_migrations` 테이블 기반 `v1 -> v2` 멱등 `ALTER TABLE` (`scenario_name`, `tags_json`, `input_payload_json`) | 기존 로컬 DB 파일의 이력을 1건도 잃지 않고 자동 업그레이드 |
| **핵심 4개 테이블** | `schema_migrations`, `audit_hash_entries`, `calculation_runs`, `reference_packs` | 버전 관리, 비식별 해시 체인, 시나리오 A/B 비교, 동적 시행일 기준 팩 주입 |
| **온라인 백업 · 검증 복원** | `basisbook db backup <dest>` (`Connection.backup()`, `0600`, `SHA-256`) / `basisbook db restore <src> --yes` | 복원 전 임시 검증 DB에서 `PRAGMA integrity_check` + `SqliteAuditHashLedger.verify_chain()` 통과 필수(변조 백업 Fail-Closed 거부) |

## 3. 무엇으로 확인하는가 (`Verify`)

- `PYTHONPATH=src python3 -B -m unittest tests/unit/test_local_sqlite_storage.py -v`: 구버전 `v1 -> v2` 자동 마이그레이션, 시나리오 A/B `Decimal` 차액 비교, 정상 백업/복원, 변조 해시 체인 백업 거부 검증.
- `make test-integration-api`: FastAPI 프로세스 재기동 시뮬레이션 후 이력·해시 체인·동적 기준 팩(`INCHEON`) 유지 검증.
- `make check-local-db`: `basisbook db status --json` 및 `basisbook ref-packs audit --json`.

## 4. 적용 경계와 한계 (`Limit`)

- `audit_hash_entries`와 `calculation_runs`에는 개인식별정보를 저장하지 않으며, 입력 본문 요약에도 `PII` 입구 차단(`HTTP 422`)을 선행한다.
- 네트워크 파일시스템(NFS/SMB) 위에서는 `SQLite WAL` 파일 잠금이 불안정하므로 반드시 로컬 디스크 경로(`~/.local/share/basisbook/`)만 사용한다.
