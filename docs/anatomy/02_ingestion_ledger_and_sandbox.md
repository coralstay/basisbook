---
title: 02. 문서 파싱 · 불변 저장 · 수치 원장 · 격리 샌드박스
description: 'PDF 제외 7종 입력 파일(CSV·TSV / JSON·JSONL·YAML / Markdown·TXT) 결정론적 파싱, MinIO SHA-256 불변 아카이빙, PostgreSQL numeric_facts 원장, Docker/gVisor 계산 샌드박스 설계 해부'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2026-12-28'
---

# 02. 문서 파싱 · 불변 저장 · 수치 원장 · 격리 샌드박스

<!-- [왜] 수치 비교 봇의 정확도는 모델 프롬프트보다 앞단의 표·단위 파싱, 원장 정규화, 격리 파이썬 계산 경계에서 결정된다. -->
<!-- [동작] 계층 6~8의 포트 계약(ArtifactStorePort, DocumentIngestionPort, NumericFactLedgerPort, SandboxExecutionPort)과 2단계 구현 규칙을 정리한다. -->
<!-- [확인] src/basisbook/domain/ports/control_ports.py 포트 정의, docs/tech-stack/catalog.json 매핑, ADR-0001. -->
<!-- [한계] 본 장의 어댑터 구현체와 Docker Compose 실측 통합 테스트는 2단계에서 작성한다(현재 미구현). -->

> `PDF`와 바이너리 오피스 변환 오차를 원천 배제하고, 파일로 직접 주어진 **정형 2종(`CSV`·`TSV`) · 반정형 3종(`JSON`·`JSONL`·`YAML`) · 비정형 2종(`Markdown`·`TXT`)**만 `SHA-256` 불변 스냅샷으로 보존해 결정론적으로 파싱한다.

## 1. PDF 전면 제외 및 7종 파일 결정론적 파싱 전략 (`input_format_policy` · `DocumentIngestionPort`)

| 입력 분류 | 허용 형식 (엄격 한정) | 채택 파서 | 보존 좌표 (`SourceLocation`) |
| :--- | :--- | :--- | :--- |
| **정형 표 (`2종`)** | `CSV` (`.csv`), `TSV` (`.tsv`) | Python 표준 `csv` · `pandas` | 파일 `SHA-256`, 행 번호(`row_label`, `line_number`), 열 이름(`column_label`) |
| **반정형 (`3종 한정`)** | `JSON` (`.json`), `JSONL` (`.jsonl`/`.ndjson`), `YAML` (`.yaml`/`.yml`) | Python 표준 `json` · `PyYAML(safe_load)` | 파일 `SHA-256`, JSON Pointer(`/items/0`), 줄 번호(`line_number`) |
| **비정형 평문 (`2종 한정`)** | `Markdown` (`.md`), `Plain Text` (`.txt`) | `markdown-it-py` · 순수 줄 색인기 | 파일 `SHA-256`, 섹션 제목 계층, 마크다운 표 행·열, 줄 번호(`line_number`) |
| **명시적 차단 (`Fail-Closed`)** | `PDF` (`.pdf`), `.xlsx`/`.xls`/`.docx`/`.hwp`, `XML`, `HTML` | 앞단 정책(`input_format_policy.py`) 즉시 거부 | `UnsupportedDocumentFormatError` 반환 및 `CSV`/`TSV`/`JSON`/`YAML`/`MD`/`TXT` 변환 안내 |

- 순수 표준 라이브러리 파서 구현: [`input_format_policy.py`](../../src/basisbook/domain/policies/input_format_policy.py) 및 [`deterministic_parsers.py`](../../src/basisbook/domain/ingestion/deterministic_parsers.py)에서 외부 라이브러리 `0`개로 즉시 동작한다.

## 2. 불변 원본 저장소와 수치 사실 원장 (`ArtifactStorePort` · `NumericFactLedgerPort`)

- **오브젝트 저장소 (`MinIO`)**: 원본 파일 바이트를 `SHA-256` 내용 주소 키로 저장해 동일 문서의 중복 적재를 막고, 추후 원본 인용 검증 시 바이트 단위 무결성을 보장한다.
- **단일 데이터베이스 통합 (`PostgreSQL 16+` + `pgvector`)**:
  - `document_snapshots`: 문서 해시, 버전 라벨, 발행일, 테넌트 소유권.
  - `numeric_facts`: `exact_decimal_value`, `scale_multiplier`, `unit_name`, `currency_code`, `period_start_date`, `period_end_date`, `accounting_basis`, `source_location` JSON.
  - `calculation_records`: 샌드박스 실행 파이썬 코드, 입력 `fact_id` 배열, 출력 지표, `code_sha256_hex`, `output_sha256_hex`.
  - 모든 조회 쿼리는 `tenant_id` 조건을 필수로 강제해 교차 테넌트 검색을 차단한다.

## 3. 격리 실행·결정적 계산 샌드박스 (`SandboxExecutionPort`)

- `Large Language Model (대규모 언어 모델)`의 수치 암산을 금지하고, 합계·차이·증감률·비율·단위 환산·통계 검정은 `Docker` 일회성 컨테이너(리눅스 운영 시 `gVisor` `runsc` 런타임) 내부의 `Decimal`·`pint`·`pandas`·`scipy`로만 실행한다.
- 필수 격리 조건: `--network none`, 읽기 전용 루트 파일시스템(`--read-only`), 비권한 사용자, 중앙처리장치·메모리·시간 상한(`timeout_seconds`, `memory_limit_megabytes`), 실행 종료 즉시 컨테이너 강제 삭제(잔여 `0`건).
- 상세 포트 계약은 [`control_ports.py`](../../src/basisbook/domain/ports/control_ports.py)와 [ADR-0001](../adr/0001-architecture-and-control-layers.md)를 기준으로 구현한다.

- **이전 장**: [01. 순수 도메인 모델 · 수치 비교 정책 · 14개 포트 계약](01_core_numeric_policies_and_ports.md) · **다음 장**: [03. 오케스트레이션 · Temporal 제어 평면 · 채널 · 평가](03_orchestration_temporal_channels_and_eval.md)
