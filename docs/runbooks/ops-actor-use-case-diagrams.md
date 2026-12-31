---
title: basisbook 운영 액터별 유즈케이스 Mermaid 다이어그램 (OPS-01 ~ OPS-08)
description: '기준 데이터·외곽 전처리 운영자(A13)와 플랫폼·SRE·릴리스 운영자(A14)의 8개 운영 유즈케이스 Mermaid 다이어그램 정본'
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# `basisbook` 운영 액터별 유즈케이스 다이어그램 (`A13` ~ `A14` · `OPS-01` ~ `OPS-08`)

<!-- [왜] 서비스 이용자(비즈니스) 유즈케이스와 내부 데이터 팩·배포·롤백·비용·거버넌스 운영 유즈케이스를 물리 분리해 책임 경계와 운영 절차를 명확히 한다. -->
<!-- [동작] scripts/sync_use_cases.py가 docs/runbooks/ops-use-cases.json에서 운영 총괄 Mermaid 1장과 운영 액터별 상세 Mermaid 2장(총 3장) 및 코드 추적 표를 자동 생성한다. -->
<!-- [확인] make use-cases-check (ops-use-cases.json과 본 문서·스크립트 AST 지문 불일치 0건 검증). -->
<!-- [한계] 비즈니스 이용자 유즈케이스(A01~A12 · UC-01~UC-55)는 docs/use-cases/01-actor-use-case-diagrams.md에서 별도 관리한다. -->

> 운영 정본: [`ops-use-cases.json`](ops-use-cases.json) · 배포 전략: [`DEPLOYMENT_STRATEGY.md`](../DEPLOYMENT_STRATEGY.md) · SRE 기준: [`SRE_OPERATIONS_STANDARD.md`](../SRE_OPERATIONS_STANDARD.md) · 분리된 비즈니스 다이어그램(`A01`~`A12`): [`01-actor-use-case-diagrams.md`](../use-cases/01-actor-use-case-diagrams.md)
> 현황 요약: 운영 액터 **`2`명** · 총 운영 유즈케이스 **`8`건** (구현·검증 완료 `5`건 · 명세 확정 예정 `3`건) · 색상 범례: 초록(`구현 완료`) · 빨강(`P0 보강 예정`) · 노랑(`2차 예정`)

---

## 1. 운영 전체 액터 총괄 지도 (`2개 운영 집단 · 2대 운영 액터 · 8개 운영 유즈케이스`)

```mermaid
flowchart LR
    ROOT["basisbook 운영 영역 (2대 액터 · 8건)"]
    subgraph GRP_data_and_reference_ops["운영 집단 1. 기준 데이터 팩 · 외곽 전처리 운영"]
        ACT_A13["A13 기준 데이터 팩 · 외곽 전처리 운영자<br/>총 3건"]
        SUM_A13["OPS-01, OPS-02, OPS-03<br/>구현 0 · 예정 3"]
        ACT_A13 --> SUM_A13
    end
    ROOT --> GRP_data_and_reference_ops
    subgraph GRP_platform_sre_release_ops["운영 집단 2. 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영"]
        ACT_A14["A14 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자<br/>총 5건"]
        SUM_A14["OPS-04 ~ OPS-08 (5건)<br/>구현 5 · 예정 0"]
        ACT_A14 --> SUM_A14
    end
    ROOT --> GRP_platform_sre_release_ops
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ROOT moduleNode;
    class ACT_A13,ACT_A14 actorNode;
    class SUM_A14 implemented;
    class SUM_A13 plannedP0;
```

---

## 2. 운영 액터별 상세 유즈케이스 다이어그램 (`A13` ~ `A14`)

### A13. 기준 데이터 팩 · 외곽 전처리 운영자 (`3`건 · 구현 `0` / 예정 `3`)

- **소속 집단**: 운영 집단 1. 기준 데이터 팩 · 외곽 전처리 운영
- **역할 요약**: 외곽 사람 서명 Document Pre-Staging Gate, 시행일 버전 기준 팩 관리·만료 승인, 공공 Open API·저작권 4등급 위생 검증

```mermaid
flowchart LR
    ACT_A13["A13: 기준 데이터 팩 · 외곽 전처리 운영자"]
    ITEM_OPS_01["OPS-01: 외곽 사람 서명 Document Pre-Staging Gate (PDF·비정형 → 7…<br/>[2차 예정]"]
    MOD_A13_1["목표 모듈<br/>scripts/pre_staging_gate.py"]
    EP_A13_1["CLI / 로컬 실행"]
    ITEM_OPS_02["OPS-02: 시행일 버전 기준 팩(effective_from/effective_to: 법령·노임·…<br/>[2차 예정]"]
    MOD_A13_2["목표 모듈<br/>ref_packs"]
    ITEM_OPS_03["OPS-03: 공공 Open API 기준 데이터 동기화 및 references/ 저작권 4등급(저작…<br/>[P0 우선 예정]"]
    MOD_A13_3["목표 모듈<br/>references/sync_references.py"]
    EP_A13_2["ci.yml"]
    EP_A13_3["pages.yml"]
    ACT_A13 --> ITEM_OPS_01
    ITEM_OPS_01 --> MOD_A13_1
    MOD_A13_1 --> EP_A13_1
    ACT_A13 --> ITEM_OPS_02
    ITEM_OPS_02 --> MOD_A13_2
    MOD_A13_2 --> EP_A13_1
    ACT_A13 --> ITEM_OPS_03
    ITEM_OPS_03 --> MOD_A13_3
    MOD_A13_3 --> EP_A13_2
    MOD_A13_3 --> EP_A13_3
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A13 actorNode;
    class ITEM_OPS_03 plannedP0;
    class ITEM_OPS_01,ITEM_OPS_02 planned;
    class MOD_A13_1,MOD_A13_2,MOD_A13_3 moduleNode;
    class EP_A13_1,EP_A13_2,EP_A13_3 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | 워크플로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `OPS-01` | 외곽 사람 서명 Document Pre-Staging Gate (PDF·비정형 -> 7종 계약 파일 + SHA-256 봉투 정제 반입) | 명세 확정 (2차 구현 예정) | 목표: `scripts/pre_staging_gate.py`<br>(기점: `src/basisbook/domain/ingestion`) | `CLI / 로컬 실행` | [`test_input_format_and_parsers.py`](../../tests/unit/test_input_format_and_parsers.py) |
| `OPS-02` | 시행일 버전 기준 팩(effective_from/effective_to: 법령·노임·제비율·세율·조례) 등록·갱신 및 만료 경고 | 명세 확정 (2차 구현 예정) | 목표: `src/basisbook/ref_packs`<br>(기점: `src/basisbook/domain/hotel_operations`) | `CLI / 로컬 실행` | [`test_hotel_operations_engine.py`](../../tests/unit/test_hotel_operations_engine.py) |
| `OPS-03` | 공공 Open API 기준 데이터 동기화 및 references/ 저작권 4등급(저작권법 제7조·공공누리 제1유형) 위생 검증 | 명세 확정 (P0-3 위생 보강 예정) | 목표: `references/sync_references.py`<br>(기점: `references/sync_references.py`) | `ci.yml`<br>`pages.yml` | [`test_sync_references.py`](../../references/test_sync_references.py) |

### A14. 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자 (`5`건 · 구현 `5` / 예정 `0`)

- **소속 집단**: 운영 집단 2. 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영
- **역할 요약**: Tier 0 Cloud Run 카나리/블루-그린 배포, 이중 서명 Git 태그 롤백(app-prod-*/infra-prod-*), 고아 과금 자원·비용 가드·거버넌스 감사

```mermaid
flowchart LR
    ACT_A14["A14: 플랫폼 · 사이트 신뢰성 공학(SRE) · 릴리스 운영자"]
    ITEM_OPS_04["OPS-04: Tier 0 Cloud Run 카나리(1→5→25→50→100%)·블루-그린(0% g…<br/>[구현 완료]"]
    MOD_A14_1["모듈<br/>scripts/report_workflow_incident.py"]
    EP_A14_1["deploy-cloudrun.yml"]
    EP_A14_2["rollout-control.yml"]
    ITEM_OPS_05["OPS-05: 서명 앱 태그(app-prod-*) 봉인, 10~20초 즉시 롤백 및 30분 카나리…<br/>[구현 완료]"]
    MOD_A14_2["모듈<br/>scripts/app_tag_rollback.py"]
    EP_A14_3["canary-watchdog.yml"]
    ITEM_OPS_06["OPS-06: 서명 인프라 태그(infra-prod-*) 봉인 및 격리 워크트리 terraform…<br/>[구현 완료]"]
    MOD_A14_3["모듈<br/>scripts/terraform_tag_rollback.py"]
    EP_A14_4["terraform-ref-rollback.yml"]
    ITEM_OPS_07["OPS-07: 라이브 Cloud Run 프로브·보안 헤더·고아 과금 자원 5종·월 $10 비용 가드…<br/>[구현 완료]"]
    MOD_A14_4["모듈<br/>scripts/check_deploy_status.py"]
    EP_A14_5["drift-check.yml"]
    EP_A14_6["cost.yml"]
    ITEM_OPS_08["OPS-08: 브랜치 보호·SPDX 라이선스/공급망·코드-유즈케이스 양방향 드리프트·온보딩 허브 거…<br/>[구현 완료]"]
    MOD_A14_5["모듈<br/>scripts/sync_use_cases.py"]
    EP_A14_7["ci.yml"]
    EP_A14_8["security.yml"]
    EP_A14_9["pages.yml"]
    ACT_A14 --> ITEM_OPS_04
    ITEM_OPS_04 --> MOD_A14_1
    MOD_A14_1 --> EP_A14_1
    MOD_A14_1 --> EP_A14_2
    ACT_A14 --> ITEM_OPS_05
    ITEM_OPS_05 --> MOD_A14_2
    MOD_A14_2 --> EP_A14_2
    MOD_A14_2 --> EP_A14_3
    ACT_A14 --> ITEM_OPS_06
    ITEM_OPS_06 --> MOD_A14_3
    MOD_A14_3 --> EP_A14_4
    ACT_A14 --> ITEM_OPS_07
    ITEM_OPS_07 --> MOD_A14_4
    MOD_A14_4 --> EP_A14_5
    MOD_A14_4 --> EP_A14_6
    ACT_A14 --> ITEM_OPS_08
    ITEM_OPS_08 --> MOD_A14_5
    MOD_A14_5 --> EP_A14_7
    MOD_A14_5 --> EP_A14_8
    MOD_A14_5 --> EP_A14_9
    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;
    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;
    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;
    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;
    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;
    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;
    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;
    class ACT_A14 actorNode;
    class ITEM_OPS_04,ITEM_OPS_05,ITEM_OPS_06,ITEM_OPS_07,ITEM_OPS_08 implemented;
    class MOD_A14_1,MOD_A14_2,MOD_A14_3,MOD_A14_4,MOD_A14_5 moduleNode;
    class EP_A14_1,EP_A14_2,EP_A14_3,EP_A14_4,EP_A14_5,EP_A14_6,EP_A14_7,EP_A14_8,EP_A14_9 routeNode;
```

| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | 워크플로 | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `OPS-04` | Tier 0 Cloud Run 카나리(1->5->25->50->100%)·블루-그린(0% green) 배포 승격 및 장애 보고 | 구현·검증 완료 | `scripts/report_workflow_incident.py` | `deploy-cloudrun.yml`<br>`rollout-control.yml` | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) |
| `OPS-05` | 서명 앱 태그(app-prod-*) 봉인, 10~20초 즉시 롤백 및 30분 카나리 워치독 자동 롤백 | 구현·검증 완료 | `scripts/app_tag_rollback.py` | `rollout-control.yml`<br>`canary-watchdog.yml` | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) |
| `OPS-06` | 서명 인프라 태그(infra-prod-*) 봉인 및 격리 워크트리 terraform plan/apply 안전 롤백 | 구현·검증 완료 | `scripts/terraform_tag_rollback.py` | `terraform-ref-rollback.yml` | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) |
| `OPS-07` | 라이브 Cloud Run 프로브·보안 헤더·고아 과금 자원 5종·월 $10 비용 가드 일간 감사 | 구현·검증 완료 | `scripts/check_deploy_status.py` | `drift-check.yml`<br>`cost.yml` | [`test_ops_and_rollback.py`](../../scripts/test_ops_and_rollback.py) |
| `OPS-08` | 브랜치 보호·SPDX 라이선스/공급망·코드-유즈케이스 양방향 드리프트·온보딩 허브 거버넌스 검증 | 구현·검증 완료 | `scripts/sync_use_cases.py` | `ci.yml`<br>`security.yml`<br>`pages.yml` | [`test_sync_use_cases.py`](../../scripts/test_sync_use_cases.py) |
