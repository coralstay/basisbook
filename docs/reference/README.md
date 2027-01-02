---
title: basisbook 프로젝트 표준·계약·규제·로드맵 참고 문서 허브
description: '코드 커밋마다 동반 변경되지 않고 정책·계약·법령·장기 전략 기준으로 참조하는 프로젝트 표준 문서 색인 및 루트 references/ 외부 원문과의 경계'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-02'
---

# 프로젝트 표준 · 계약 · 규제 · 로드맵 참고 문서 (`docs/reference/`)

<!-- [왜] 프로젝트가 직접 집필한 SLA/SLO 계약, SRE 운영 표준, 법령·컴플라이언스 추적표, 15대 시스템 전략 로드맵, 카오스 참고 가이드는 일반 기능 커밋마다 수정되는 코드 연동 명세(docs/specs/)나 외부 수집 원문(references/)과 성격이 다르므로 별도 디렉터리로 경계를 고정한다. -->
<!-- [동작] 문서 3중 경계(docs/specs/ vs docs/reference/ vs references/)와 프로젝트 표준·참고 문서 5종의 역할 색인을 제공한다. -->
<!-- [확인] ~/githubs/bin/docsync check . --strict, make check-onboarding-site, ~/githubs/bin/source-header lint --strict .. -->
<!-- [한계] 로드맵 항목이 실제 코드·테스트로 구현되면 상세 명세는 docs/specs/에, 아키텍처 결정은 docs/adr/에 기록한다. -->

> 상위 색인: [`docs/README.md`](../README.md) · 코드 연동 명세: [`docs/specs/README.md`](../specs/README.md) · 컴플라이언스 검토 허브: [`docs/legal/README.md`](../legal/README.md) · 외부 1차 원문 허브: [`references/README.md`](../../references/README.md)

## 1. 문서 3중 경계 (`docs/specs/` vs `docs/reference/` vs 루트 `references/`)

| 경로 | 작성 주체 | 갱신 시점 | 대표 문서 |
| :--- | :---: | :--- | :--- |
| **`docs/specs/`** *(+ `adr/`, `anatomy/`, `requirements/`, `use-cases/`, `runbooks/`, `tech-stack/`)* | 프로젝트 직접 집필 | 코드·스키마·테스트 변경 시 같은 Pull Request에서 동반 갱신 | 배포 전략, 로컬 영속성·동시성·과부하·카오스 전략, 피트니스 함수, 11개 수직 슬라이스, EARS 요구사항, 유즈케이스 |
| **`docs/reference/`** *(이 디렉터리)* | 프로젝트 직접 집필 | 계약·SLO·법령 기준·장기 전략 변경 시 갱신 | SLA/SLO 계약, SRE 운영 표준, 규제 준수 추적표, 15대 전략 로드맵, 카오스 개념·도구 가이드 |
| **루트 `references/`** | 외부 1차 출처 저작권 4등급 관리 | `python3 references/sync_references.py --check` 검증 시 관리 | 도서·법령·국가건설기준 색인, 공표 노임·제비율 공공누리·법령 스냅샷 15건 |

## 2. 프로젝트 표준 · 참고 문서 목록

| 문서 | 다루는 범위 | 주요 연계 문서 |
| :--- | :--- | :--- |
| [서비스 수준 계약(SLA)·목표(SLO) 및 용량 한계 명세서](SLA_SLO_CONTRACT.md) | `ISO/IEC 20000-1`·Google SRE·리틀의 법칙 기반 로컬 전용 vs Tier 0 vs Tier 1 가용성·용량 한계, 직렬 가용성 산출, 심각도 대응 SLA | [배포 전략](../specs/DEPLOYMENT_STRATEGY.md) · [과부하·회복탄력성 전략](../specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md) |
| [사이트 신뢰성 공학(SRE) 운영 기준 명세서](SRE_OPERATIONS_STANDARD.md) | Google SRE·DORA Four Keys 기반 4대 황금 신호, `99.5%` SLO, 다중 창 소진율 경보, 오류 예산 배포 동결, SQLite 백업·Cloud Run 롤백 훈련 | [주간 운영 리포트](../ops-reports/OPS_REPORT.md) · [장애 대응 런북](../runbooks/incident-response.md) |
| [규제·법령·납품·개인정보보호·전문업역 준수 표준 명세서](SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md) | 15개 국가 전문자격사 업역법 경계, 개인정보 보호법·인공지능 기본법·저작권법 4등급·MIT 라이선스 1:1 추적표 | [컴플라이언스 허브](../legal/README.md) · [OWASP 보안 감사](../security/owasp-audit-report.md) |
| [전 계층 시스템 아키텍처 전략 로드맵](SYSTEM_STRATEGIES_ROADMAP.md) | `L1~L6` 횡단 15대 시스템 전략(수치 결정론·영속성·동시성·과부하·보안·OpenAPI·번들예산·정형검증·카오스·FinOps·문서 SSOT) 현황 및 확장 기준 | [ADR-0002](../adr/0002-master-decisions-and-v3-architecture.md) · [피트니스 함수](../specs/fitness-functions/README.md) |
| [카오스 엔지니어링 개념 · 산업 사례 · 도구 생태계 참고 가이드](CHAOS_ENGINEERING_CONCEPTS_CASES_AND_TOOLS.md) | `Principles of Chaos Engineering` 본래 개념, 결함 주입 회귀 안전망과의 구분, 6대 산업 사례, 10종 도구 분류 및 `basisbook` 로컬·CI 적용 경계 | [재해 복구·카오스 전략 명세](../specs/DR_AND_CHAOS_ENGINEERING_STRATEGY.md) |
| [settlebook 대비 basisbook 전수 이식 총람](SETTLEBOOK_PARITY_INVENTORY.md) | A·B안 구현 및 `settlebook` 문서·자동화·GitHub Pages 5단계 전수 이식 요소, 고유 자산, 의도적 제외·대체 경계 단일 정본 | [전체 문서 색인](../README.md) · [업무 플레이북](../../START_HERE.md) |
| [다음 세션 인계 메모 및 확정 의사결정 기준서](NEXT_SESSION_HANDOFF.md) | 명령어 암기 없이 세션을 재개하는 `ck` 실행 명령·복붙 문장, `D01~D38` 승계 결정 10항목 및 `ADR-0003` 런타임 3단계 착수 계획 | [ADR-0003](../adr/0003-api-design-and-vpc-jwt-policy.md) · [17개 액터 핸드북](../specs/actors/README.md) |
