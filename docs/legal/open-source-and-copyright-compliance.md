---
title: basisbook 오픈소스 라이선스 · 외부 참고 자료 저작권 4등급 준수 증명서
description: 'MIT 루트 라이선스 무결성, 프로덕션 25/25 허용 라이선스 감사, 선택 의존성 LGPL-3.0/GCS 경계, 빌드 도구 경계 및 ADR-0002 D25 저작권 4등급 감사 요약'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 오픈소스 라이선스 · 외부 자료 저작권 4등급 준수 증명서

<!-- [왜] 오픈소스 공급망 카피레프트 오염, 외부 문서·표준품셈 저작권 침해, 빌드 도구 라이선스 혼입을 정량 실측 근거와 자동 CI 게이트로 증명하고 지속 통제한다. -->
<!-- [동작] 프로젝트 라이선스, 프로덕션 런타임 의존성, 선택 어댑터 정책, 외부 빌드·CI 도구 경계, references/ 저작권 4등급 정책을 표로 요약한다. -->
<!-- [확인] scripts/check_license_policy.py, references/sync_references.py --check, security.yml CycloneDX SBOM 게이트. -->
<!-- [한계] CycloneDX SBOM은 패키지 메타데이터 기준으로 검증하며, 수동 외부 코드 복사는 코드 리뷰와 source-header 감사를 병행한다. -->

> 상위 허브: [`docs/legal/README.md`](README.md) · 루트 라이선스: [`LICENSE`](../../LICENSE) · 고지 파일: [`NOTICE`](../../NOTICE) · 정책 정본: [`license-policy.json`](../../license-policy.json)

## 1. 프로젝트 및 프로덕션 런타임 라이선스 감사 결과

| 계층 | 대상 범위 | 라이선스 현황 | 검증 게이트 |
| :--- | :--- | :--- | :--- |
| 자체 소스 코드 | `src/`, `scripts/`, `tests/`, `docs/`, `infra/` | `100%` `MIT` (`LICENSE` 공식 본문 SHA-256 검증 통과 · 2027-01-01 이전 공개 커밋은 기존 `Apache-2.0` 유지) | `make check-spdx-licenses`, `source-header lint --strict` |
| 순수 도메인 코어 | `src/basisbook/domain/*` (`22`개 패키지) | 서드파티 외부 의존성 `0`개 (Python 3.14 표준 라이브러리 전용) | `tests/unit/test_domain_policies.py` |
| 프로덕션 컨테이너 런타임 | [`Dockerfile`](../../Dockerfile) 설치 `25`개 패키지 (`fastapi`, `pydantic`, `uvicorn`, `starlette`, `PyYAML`, `markdown-it-py`, `structlog` 등) | `25/25` 허용 라이선스 (`MIT`, `BSD-3-Clause`, `Apache-2.0`, `PSF-2.0`) · 카피레프트 `0`건 | `security.yml` CycloneDX Software Bill of Materials (소프트웨어 자재 명세서, SBOM) + `check_license_policy.py` |
| 정적 웹 자산 | `docs/` (GitHub Pages) 및 `src/basisbook/web/` | 서드파티 자바스크립트·외부 폰트·외부 이미지 `0`개, 자체 작성 자산 및 자체 다이어그램 정적 SVG `25`장만 포함 | `make check-onboarding-site`, `make check-mermaid-diagrams` |

## 2. 선택 의존성 (`pyproject.toml` optional-dependencies) 및 빌드 도구 경계

| 구분 | 대상 패키지 · 도구 | 라이선스 | 적용 경계 및 의무 |
| :--- | :--- | :---: | :--- |
| 불변 오브젝트 저장소 | `google-cloud-storage` (`pyproject.toml` `[storage]`) | `Apache-2.0` | 자체 호스팅 `AGPL-3.0` MinIO 서버 의존을 제거하고 관리형 Google Cloud Storage(Bucket Lock WORM)로 일원화 |
| 선택 어댑터 (`NOTICE` 등급) | `psycopg` (`[storage]`), `python-telegram-bot` (`[channels]`) | `LGPL-3.0` | 기본 프로덕션 이미지 미포함. 향후 실제 활성화 시 [`NOTICE`](../../NOTICE) 고지 및 동적 링크(표준 파이썬 패키지 임포트) 유지 |
| 빌드 타임 다이어그램 도구 | `@mermaid-js/mermaid-cli@11` ([`render_mermaid_diagrams.py`](../../scripts/render_mermaid_diagrams.py)) | `MIT` | 로컬 빌드 시점에만 호출해 자체 Mermaid 문법을 정적 SVG로 변환하며, 런타임·배포물에 JS 번들을 포함하지 않음. 워크스페이스 `AGPL-3.0-only` `build-diagrams` 코드는 일절 복사하지 않음 |
| 외부 CI 실행 도구 | `coralstay/canary-rollout-lab` | `AGPL-3.0-only` | GitHub Actions 워크플로에서 외부 CLI로만 실행하며 `basisbook` 패키지·컨테이너 이미지에 포함하지 않음([`NOTICE`](../../NOTICE) 제4절) |

## 3. 외부 참고 자료 저작권 4등급 위생 (`ADR-0002 D25`)

- 정본 매니페스트: [`references/manifest.json`](../../references/manifest.json) (공식 기준 `15`건 등록)
- **커밋 허용 등급**: 대한민국 저작권법 제7조 보호 제외 행정 공표 기준(`Public-Domain-KR-Copyright-Art7`), 공공누리 제1유형(`KOGL-Type-1`, 출처 명시), 자체 작성 사실·수식 요약(`Original-Factual-Summary`)만 허용
- **원문 커밋 영구 금지 등급**: `KOGL-Type-2`~`4`, 민간 데이터베이스권(`Private-DB-Rights-Forbidden`, 예: 한국건설기술연구원 표준품셈), 유료 표준(`Paid-Standard-Forbidden`), 외부 문서(`Link-Only-External`)는 URL 링크 메타데이터만 유지하고 원문·HTML 스크래핑을 자동 차단(`references/sync_references.py --check`)
