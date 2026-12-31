---
title: basisbook 통합 레퍼런스 허브
description: '보유 도서·법령·국가건설기준 선별 목록, 2026 공표 단가·제비율 스냅샷, 공식 문서·오픈소스 동기화 단일 허브'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-28'
updated_date: '2027-01-01'
---

# `basisbook` 통합 레퍼런스 허브 (`references/`)

<!-- [왜] 가견적 엔진·호텔 운영·호텔 리모델링·파이썬 에이전트 아키텍처에 참고한 모든 도서·법령·공표 단가·공식 문서를 프로젝트 아래 한곳에 모아 근거 없는 추측과 출처 유실을 차단한다. -->
<!-- [동작] manifest.json 단일 정본, books/curated-book-list.md 보유 자료 색인, docs/ 로컬 공표 기준 스냅샷, sync_references.py 검증·동기화 스크립트로 구성한다. -->
<!-- [확인] python3 -B references/sync_references.py --check, make verify-gates-and-tests. -->
<!-- [한계] 오픈소스 얕은 클론(oss/)은 Git 추적에서 제외하며 필요 시 sync_references.py --oss로 재현한다. -->

`basisbook`를 설계하고 구현할 때 참고한 **보유 도서·법령·국가건설기준, 한국 공표 노임·제비율 기준, 파이썬 기술 스택 공식 문서**를 한곳에 모아 관리한다. (`settlebook/references/`의 파이썬 판)

## 1. 디렉터리 구조

```text
references/
├── README.md                         # 전체 안내 및 갱신 방법
├── manifest.json                     # 공식 문서 · 공표 기준 · 오픈소스 저장소 단일 정본
├── sync_references.py                # 매니페스트 검사 · 공식 문서 스냅샷 수집 · 오픈소스 링크 CLI
├── test_sync_references.py           # 매니페스트 스키마 및 로컬 스냅샷 무결성 단위 테스트
├── books/
│   └── curated-book-list.md          # ~/githubs/freeride 보유 도서·법령·국가건설기준 선별 매핑표
├── docs/                             # 로컬 보관 핵심 공표 기준 · 공식 문서 스냅샷
│   ├── README.md
│   ├── hotel-operations/
│   │   ├── usali-12th-and-str-benchmarks.md
│   │   ├── korea-2026-hotel-rating-and-safety.md
│   │   └── korea-2026-payroll-and-housekeeping-standards.md
│   └── korea-public-rates/
│       ├── cak-2026-h2-labor-rates.md
│       └── pps-2026-building-overhead.md
└── oss/                              # 선택적 오픈소스 클론·로컬 미러 (Git 제외)
```

## 2. 영역별 참고 자료 바로가기

- **보유 도서 · 법령 · 국가건설기준 목록**: [books/curated-book-list.md](books/curated-book-list.md)
  - 호텔 경영·시설관리·`USALI` 호텔회계·2026 관광호텔 등급지표·레지오넬라 위생지침
  - 실내건축기사·건축기사·가치공학(`LCC`)·국가건설기준(`KCS-41` 방수·도장·타일·수장·천장·해체)·2026 화재안전기준(`NFPC`/`NFTC`)
  - 한국 법령(건축법·건설산업기본법·소방기본법·공중위생관리법·산업안전보건법·부가가치세법·4대 보험법)
  - 파이썬·대규모 언어 모델·정보검색·추천시스템·알고리즘·데이터베이스·분산 아키텍처
- **로컬 공표 기준 스냅샷**: [docs/README.md](docs/README.md)
  - [USALI 12판 · STR 경영지표 및 호텔 운영 벤치마크 기준](docs/hotel-operations/usali-12th-and-str-benchmarks.md)
  - [2026 관광호텔업 등급평가지표 · 레지오넬라 지침 · 공정위 내용연수](docs/hotel-operations/korea-2026-hotel-rating-and-safety.md)
  - [2026 노무·4대보험 요율 및 호텔 하우스키핑·린넨 PAR 기준](docs/hotel-operations/korea-2026-payroll-and-housekeeping-standards.md)
  - [대한건설협회 2026 하반기 시중노임단가](docs/korea-public-rates/cak-2026-h2-labor-rates.md)
  - [조달청 2026 건축공사 원가계산 제비율 기준](docs/korea-public-rates/pps-2026-building-overhead.md)

## 3. 검증 및 동기화 명령

```bash
# 오프라인 정본·저작권 4등급·미선언 스냅샷·경로 비유출 검증
python3 -B references/sync_references.py --check --json

# 단위 반증 테스트 실행 (무단 HTML 스크래핑 차단 및 저작권 4등급 검증)
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest references/test_sync_references.py -v
```

> `ADR-0002 D25`에 따라 무단 외부 HTML 스크래핑(`--docs`)은 Fail-Closed 비활성화되어 있다. `Public-Domain-KR-Copyright-Art7`, `KOGL-Type-1`(+`NOTICE` 출처 표기), `Original-Factual-Summary`(25KB 이하 자체 사실 요약) 외 자료(`KOGL-Type-2~4`, `Private-DB-Rights-Forbidden`, `Paid-Standard-Forbidden`, `Link-Only-External`)는 `references/manifest.json` 링크 메타데이터로만 등록한다.
