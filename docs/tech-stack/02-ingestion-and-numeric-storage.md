---
title: 02. 문서 파싱 · 불변 저장 · 수치 원장
description: '정형(CSV·TSV), 반정형 3종(JSON·JSONL·YAML), 비정형 2종(Markdown·TXT) 결정론적 파싱(PDF 제외), PyYAML·pandas·pint·markdown-it-py, 로컬 SQLite 3 영속 원장 및 선택 PostgreSQL 16+ · Google Cloud Storage 불변 저장'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# 02. 문서 파싱 · 불변 저장 · 수치 원장

<!-- [왜] 02. 문서 파싱 · 불변 저장 · 수치 원장 영역의 기술 선택 근거와 실제 코드 사용처를 단일 정본(catalog.json)과 1:1로 동기화한다. -->
<!-- [동작] scripts/generate_tech_stack_docs.py가 catalog.json에서 버전·역할·공식 문서·코드 경로를 렌더링한다. -->
<!-- [확인] python3 -B scripts/generate_tech_stack_docs.py --check. -->
<!-- [한계] 직접 편집 시 --check에서 불일치로 거부되므로 catalog.json 수정 후 재생성한다. -->

> 상위 허브: [`README.md`](README.md) · 정본: [`catalog.json`](catalog.json)

| 기술 | 버전 범위 | 분류 | 역할 | 주요 코드 경로 |
| :--- | :--- | :--- | :--- | :--- |
| PyYAML · pandas · pint (및 표준 csv · json) | `pyyaml>=6.0.2 / pandas>=2.2.3 / pint>=0.24.4` | 정형(CSV/TSV) · 반정형(JSON/JSONL/YAML) · 단위 계산 | PDF·바이너리를 제외한 정형 2종(CSV·TSV)과 반정형 3종(JSON·JSONL·YAML safe_load)의 결정론적 파싱 및 격리 샌드박스 내부 수치 비교·차원/단위 정규화 | [`pyproject.toml`](../../pyproject.toml) |
| markdown-it-py (비정형 Markdown · TXT 파싱) | `>=3.0.0,<4.0.0` | 비정형 텍스트 파싱 | 비정형 평문 텍스트 2종(Markdown·TXT)의 제목 계층, 마크다운 표, 줄 번호 좌표 보존 파싱 | [`pyproject.toml`](../../pyproject.toml) |
| PostgreSQL 16+ · pgvector · psycopg 3 · Alembic | `psycopg>=3.2.0 / pgvector>=0.3.6 / alembic>=1.14.0` | 수치 원장 · 체크포인트 · 검색 | LangGraph 체크포인트, 하이브리드 검색 증강 생성, numeric_facts 수치 원장, 계산 기록 및 감사 로그 단일 엔진 저장 | [`pyproject.toml`](../../pyproject.toml) |
| Google Cloud Storage (불변 WORM Bucket Lock 오브젝트 저장소) | `>=2.18.0,<4.0.0` | 불변 원본 저장소 | 원본 7종 파일 및 비식별 감사 해시 증적의 SHA-256 내용 주소 불변 저장과 3~5년 Bucket Lock WORM 보존(Apache-2.0, AGPL-3.0 MinIO 서버 비사용) | [`pyproject.toml`](../../pyproject.toml) |

## PyYAML · pandas · pint (및 표준 csv · json) (`pyyaml>=6.0.2 / pandas>=2.2.3 / pint>=0.24.4`)

- **역할**: PDF·바이너리를 제외한 정형 2종(CSV·TSV)과 반정형 3종(JSON·JSONL·YAML safe_load)의 결정론적 파싱 및 격리 샌드박스 내부 수치 비교·차원/단위 정규화
- **공식 문서**: https://pint.readthedocs.io/
- **오픈소스 저장소**: https://github.com/hgrecco/pint
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — pyyaml, pandas, pint 의존성 선언
- **사용처**: [`src/basisbook/domain/ingestion/deterministic_parsers.py`](../../src/basisbook/domain/ingestion/deterministic_parsers.py) — CSV·TSV·JSON·JSONL·단순 YAML 순수 파서 및 좌표 보존

## markdown-it-py (비정형 Markdown · TXT 파싱) (`>=3.0.0,<4.0.0`)

- **역할**: 비정형 평문 텍스트 2종(Markdown·TXT)의 제목 계층, 마크다운 표, 줄 번호 좌표 보존 파싱
- **공식 문서**: https://markdown-it-py.readthedocs.io/
- **오픈소스 저장소**: https://github.com/executablebooks/markdown-it-py
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — markdown-it-py 비정형 마크다운 파서 선언
- **사용처**: [`docs/anatomy/02_ingestion_ledger_and_sandbox.md`](../../docs/anatomy/02_ingestion_ledger_and_sandbox.md) — PDF 전면 제외 및 7종 입력 파일 파싱 전략 명세

## PostgreSQL 16+ · pgvector · psycopg 3 · Alembic (`psycopg>=3.2.0 / pgvector>=0.3.6 / alembic>=1.14.0`)

- **역할**: LangGraph 체크포인트, 하이브리드 검색 증강 생성, numeric_facts 수치 원장, 계산 기록 및 감사 로그 단일 엔진 저장
- **공식 문서**: https://www.psycopg.org/psycopg3/docs/
- **오픈소스 저장소**: https://github.com/pgvector/pgvector
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — psycopg, pgvector, alembic 선언
- **사용처**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — NumericFactLedgerPort 계약

## Google Cloud Storage (불변 WORM Bucket Lock 오브젝트 저장소) (`>=2.18.0,<4.0.0`)

- **역할**: 원본 7종 파일 및 비식별 감사 해시 증적의 SHA-256 내용 주소 불변 저장과 3~5년 Bucket Lock WORM 보존(Apache-2.0, AGPL-3.0 MinIO 서버 비사용)
- **공식 문서**: https://cloud.google.com/python/docs/reference/storage/latest
- **오픈소스 저장소**: https://github.com/googleapis/python-storage
- **사용처**: [`pyproject.toml`](../../pyproject.toml) — google-cloud-storage Apache-2.0 파이썬 클라이언트 선언
- **사용처**: [`src/basisbook/domain/ports/control_ports.py`](../../src/basisbook/domain/ports/control_ports.py) — ArtifactStorePort 불변 바이트 저장 계약
