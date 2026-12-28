---
title: 로컬 공식 기준 및 문서 스냅샷 색인
description: 'basisbook 코드에 직접 인용된 공표 단가·제비율 기준 및 공식 문서 로컬 스냅샷 목차'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2026-12-28'
---

# 로컬 공식 기준 및 문서 스냅샷 색인 (`references/docs/`)

<!-- [왜] 코드에 반영된 외부 공표 단가와 제비율의 원문 수치·시행일·적용 한계를 저장소 내부에 보관해 사후 감사와 재현을 보장한다. -->
<!-- [동작] 분야별 로컬 스냅샷 파일 링크 표를 유지한다. -->
<!-- [확인] python3 -B references/sync_references.py --check. -->
<!-- [한계] 신규 공식 문서 수집은 python3 -B references/sync_references.py --docs로 추가한다. -->

| 영역 | 문서 | 시행 기준 | 연결 코드 |
| :--- | :--- | :---: | :--- |
| 호텔 회계·지표 | [USALI 12판 · STR 경영지표 및 호텔 운영 벤치마크 기준](hotel-operations/usali-12th-and-str-benchmarks.md) | `2026-01-01` | [`standards_2026.py`](../../src/basisbook/domain/hotel_operations/standards_2026.py) |
| 호텔 등급·안전·내용연수 | [2026 관광호텔업 등급평가지표 · 레지오넬라 지침 · 공정위 내용연수](hotel-operations/korea-2026-hotel-rating-and-safety.md) | `2025-12-18` ~ `2026` | [`engine.py`](../../src/basisbook/domain/hotel_operations/engine.py) |
| 호텔 노무·하우스키핑·PAR | [2026 노무·4대보험 요율 및 호텔 하우스키핑·린넨 PAR 기준](hotel-operations/korea-2026-payroll-and-housekeeping-standards.md) | `2026-01-01` | [`standards_2026.py`](../../src/basisbook/domain/hotel_operations/standards_2026.py) |
| 한국 공표 노임 | [대한건설협회 2026년 하반기 시중노임단가](korea-public-rates/cak-2026-h2-labor-rates.md) | `2026-09-01` | [`korea_public_rates.py`](../../src/basisbook/domain/remodeling/korea_public_rates.py) |
| 한국 공표 제비율 | [조달청 2026년 건축공사 원가계산 제비율 기준](korea-public-rates/pps-2026-building-overhead.md) | `2026-01-01` ~ `2026-04` | [`composite_unit_price.py`](../../src/basisbook/domain/remodeling/composite_unit_price.py) |
