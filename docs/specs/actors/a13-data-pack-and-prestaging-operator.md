---
title: 'A13. 기준 데이터 팩 · 외곽 전처리 운영자 액터 핸드북'
description: 'A13(기준 데이터 팩 · 외곽 전처리 운영자)의 JWT RBAC 역할(admin), 진입 워크스페이스(/ops · CLI), 담당 유즈케이스 3건, 호출 API 0건 및 Fail-Closed 금지 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-02'
updated_date: '2027-01-02'
---

# A13. 기준 데이터 팩 · 외곽 전처리 운영자

<!-- [왜] A13(기준 데이터 팩 · 외곽 전처리 운영자)가 basisbook에서 사용하는 워크스페이스, VPC mTLS/JWT 역할 경계, 담당 유즈케이스 3건, 금지 경계를 단일 핸드북으로 명확히 분리한다. -->
<!-- [동작] A13의 역할 메타데이터, 유즈케이스(OPS-01, OPS-02, OPS-03), 호출 API/워크플로, 연결 수직 슬라이스, Fail-Closed 금지 규칙을 정본 JSON에서 자동 합성한다. -->
<!-- [확인] python3 -B scripts/sync_actor_docs.py --check --json 및 python3 -B scripts/code_doc_impact_guard.py --check-refs. -->
<!-- [한계] 본 문서는 A13 관점의 진입·권한·추적 핸드북이며 세부 HTTP 오류·JWT·멱등성 규약 정본은 docs/specs/API_POLICY.md를 따른다. -->

> 상위 색인: [`docs/specs/actors/README.md`](README.md) · API 정책 정본: [`API_POLICY.md`](../API_POLICY.md) · 결정 근거: [`ADR-0003`](../../adr/0003-api-design-and-vpc-jwt-policy.md) · 수직 슬라이스: [`O1`](../slices/o1-ci-ssot-security-and-formal-gates.md) · [`O2`](../slices/o2-terraform-cost-guard-and-dual-tag-rollback.md) · [`P2`](../slices/p2-pure-core-determinism-and-python314.md)

## 1. 역할 개요 · 인증 경계 · 워크스페이스

| 항목 | 확정 기준 |
| :--- | :--- |
| **액터 식별자 · 분류** | `A13` · 운영 · 플랫폼 액터 · 클러스터 `A13~A14` (`ROLE_PLATFORM_SRE`) |
| **핵심 책임** | 외곽 사람 서명 Document Pre-Staging Gate, 시행일 버전 기준 팩 관리·만료 승인, 공공 Open API·저작권 4등급 위생 검증 |
| **진입 워크스페이스** | `/ops · CLI` |
| **JWT RBAC 역할 (`ADR-0003 D34`)** | `admin` (로컬 `local_dev` 무인증 / VPC `mTLS` + `EdDSA`/`RS256` JWT `tid` 격리) |
| **HTTP · 헤더 계약** | `Bearer JWT(admin)` · `POST /api/v1/ref-packs` · `PATCH /api/v1/ref-packs/{pack_id}` (`ETag`/`If-Match` `412`) |
| **담당 규모** | 유즈케이스 `3`건 (`OPS-01, OPS-02, OPS-03`) · 직접 연결 API `0`건 |

## 2. A13 담당 유즈케이스 (3건)

| 유즈케이스 | 제목 | 핵심 모듈 · 진입 경로 | 검증 테스트 |
| :---: | :--- | :--- | :--- |
| `OPS-01` | 외곽 사람 서명 Document Pre-Staging Gate (PDF·비정형 -> 7종 계약 파일 + SHA-256 봉투 정제 반입) | [`scripts/pre_staging_gate.py`](../../../scripts/pre_staging_gate.py) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |
| `OPS-02` | 시행일 버전 기준 팩(effective_from/effective_to: 법령·노임·제비율·세율·조례) 등록·갱신 및 만료 경고 | [`src/basisbook/ref_packs`](../../../src/basisbook/ref_packs) | [`tests/unit/test_stage1_ops_and_analytics.py`](../../../tests/unit/test_stage1_ops_and_analytics.py) |
| `OPS-03` | 공공 Open API 기준 데이터 동기화 및 references/ 저작권 4등급(저작권법 제7조·공공누리 제1유형) 위생 검증 | [`references/sync_references.py`](../../../references/sync_references.py) | [`references/test_sync_references.py`](../../../references/test_sync_references.py) |

## 3. A13 관장 GitHub Actions 워크플로 (2건)

- [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml)
- [`.github/workflows/pages.yml`](../../../.github/workflows/pages.yml)

## 4. A13 연결 수직 슬라이스 및 검증 명령

- [`O1` · O1. 무우회 CI · Code-as-SSOT 양방향 잠금 · 보안 · 정형 검증 게이트](../slices/o1-ci-ssot-security-and-formal-gates.md)
- [`O2` · O2. 로컬 전용 런처 · Tier 0 $10 비용 가드 · 이중 서명 태그 롤백](../slices/o2-terraform-cost-guard-and-dual-tag-rollback.md)
- [`P2` · P2. 외부 의존성 0개 순수 코어 · Decimal 결정론 · Python 3.14 단일 런타임](../slices/p2-pure-core-determinism-and-python314.md)

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B references/sync_references.py --check --json && PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest references/test_sync_references.py -v
PYTHONPATH=src python3 -B -m unittest tests/unit/test_stage1_ops_and_analytics.py -v
```

## 5. A13 Fail-Closed 금지 경계

- 외부 웹사이트 HTML 무단 스크래핑(`--docs`) 및 저작권 4등급 외 비허용 원문 커밋 금지 (`ADR-0002 D25`).
- 사람 서명 검수(`pre_staging_gate.py`) 없이 PDF·비정형 문서를 코어 저장소로 직접 반입 금지.
- 기준 팩 동시 갱신 시 구버전 `ETag`로 최신 기준 팩을 무단 덮어쓰기 금지 (`HTTP 412 Precondition Failed`).

- [전체 17대 액터 색인](README.md) · 이전 액터: [`A12` 외부 협업 15개 국가 전문자격사](a12-statutory-regulated-professionals.md) · 다음 액터: [`A14` 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자](a14-platform-sre-and-release-operator.md)
