---
title: basisbook 규제·법령·납품·개인정보보호·전문업역 준수 표준 명세서
description: '15개 국가 전문자격사 업역법 경계, 개인정보 보호법·신용정보법·인공지능 기본법·저작권법 4등급·MIT 오픈소스 라이선스 1:1 코드 게이트 추적표'
authors: [coralstay, ai-antigravity]
license: MIT
status: draft
created_date: '2027-01-01'
updated_date: '2027-01-01'
---

# 규제 · 법령 · 개인정보보호 · 전문업역 준수 표준 명세서 (`basisbook`)

<!-- [왜] 15개 국가 전문자격사 업역법, 개인정보 보호법, 인공지능 기본법, 저작권법 및 MIT 오픈소스 배포 경계가 코드·테스트·법무 초안 문서와 1:1로 맞물려 있는지 단일 기준표로 감사할 수 있어야 한다. -->
<!-- [동작] 4대 규제 영역(전문업역법·개인/신용정보·인공지능 기본법·저작권/오픈소스)별 법령 근거, 코드 강제 게이트, 단위/통합 테스트 및 연계 문서를 매핑한다. -->
<!-- [확인] tests/unit/test_privacy_and_compliance.py, tests/integration/test_api_http_integration.py, references/sync_references.py --check, scripts/check_license_policy.py. -->
<!-- [한계] 본 명세서는 기술적·설계적 법령 추적표이며 법률 의견서를 대체하지 않는다. 상용 서비스 대외 개방 전 변호사·전문자격사 검토가 필요하다. -->

> 상위 색인: [`docs/reference/README.md`](README.md) · 법무 초안 허브: [`docs/legal/README.md`](../legal/README.md) · 이용약관·면책 초안: [`docs/legal/terms-and-disclaimer-draft.md`](../legal/terms-and-disclaimer-draft.md) · 개인정보·AI 거버넌스 초안: [`docs/legal/privacy-and-ai-governance-draft.md`](../legal/privacy-and-ai-governance-draft.md) · 오픈소스·저작권 증명: [`docs/legal/open-source-and-copyright-compliance.md`](../legal/open-source-and-copyright-compliance.md)

## 1. 대한민국 주요 법령 · 기술 게이트 1:1 추적 매트릭스

| 규제 영역 | 적용 법령 · 기준 | 구현된 코드 게이트 (Fail-Closed) | 자동 검증 테스트 · 게이트 |
| :--- | :--- | :--- | :--- |
| **15개 국가 전문자격사 업역 경계** | 감정평가법·세무사법·공인회계사법·공인노무사법·건축사법·변호사법·보험업법·자본시장법·수의사법·약사법·의료법·의료기기법 등 15개 업역 | 모든 계산 응답에 `ComplianceGuardedArtifact` 면책·전문가 핸드오프 강제, 금지 법정 문서 명칭 차단, 반려동물 동물용 의약품·웰니스 질병 치료 표방 차단 | `tests/unit/test_privacy_and_compliance.py`, `tests/unit/test_commerce_and_venue_engine.py`, `formal/alloy/CommerceAndVenueModel.als` |
| **사전 고지 · 참고 시뮬레이션 고지** | 전자상거래법·약관규제법·표시광고법 | `GET /api/v1/compliance/notice` 버전 정본 제공, `X-Basisbook-Notice-Ack` 누락 시 HTTP `428 Precondition Required` 차단 | `tests/integration/test_api_http_integration.py`, `src/basisbook/web/workspace.js` |
| **개인정보 · 신용정보 원천 배제** | 개인정보 보호법(안전성 확보조치 기준)·신용정보법 | 주민등록번호·계좌번호·카드번호·이메일·휴대전화 패턴 입구 탐지 시 HTTP `422` **원문 비반사(Non-Echoing)** 차단, 로컬 `SQLite 3` 파일 `0700/0600` 격리 및 비식별 해시 원장만 저장 | `src/basisbook/api/app.py`, `src/basisbook/storage/sqlite_store.py`, `tests/unit/test_privacy_and_compliance.py` |
| **고영향 인공지능 차단 · 투명성** | 인공지능 발전과 신뢰 기반 조성 등에 관한 기본법 (제2조·제31조) | 개인 대출 심사·채용·신용평가·의료 진단·범죄 예측 등 고영향 AI 키워드 입구 HTTP `422` 차단 및 참고용 산출물 사전 고지 | `src/basisbook/domain/compliance/guard.py`, `tests/unit/test_privacy_and_compliance.py` |
| **저작권 4등급 위생 · 공공누리** | 저작권법 제7조(법령·고시 보호제외)·제24조의2(공공누리 제1유형) | `references/manifest.json` 4등급 분류 강제, 외부 무단 HTML 스크래핑(`--docs`) 영구 차단, 공공누리 제1유형 출처 표기 `NOTICE` 강제 | `references/sync_references.py --check`, `references/test_sync_references.py` |
| **오픈소스 라이선스 · 공급망** | `MIT License` · `SPDX` · `CycloneDX SBOM` | 루트 `LICENSE` 정규 `MIT` SHA-256 변조 차단, `license-policy.json` 강한 카피레프트(AGPL/GPL/SSPL) 런타임 유입 차단, 외부 CI 도구(`docsync`, `canary-rollout-lab`) 물리 분리 `NOTICE` 제4절 명시 | `scripts/check_license_policy.py`, `security.yml` |

## 2. 로컬 전용 기본 실행과 상용 전환 시 추가 법적 선결 요건

1. **현행 로컬 전용 실행 (`http://127.0.0.1:8000`)**: 개인·법인 내부 단말에서 외부 네트워크 전송 없이 로컬 `SQLite 3`에만 비식별 계산 이력을 보관하므로 제3자 개인정보 위탁·국외 이전 위험이 발생하지 않는다.
2. **외부 다중 테넌트 SaaS 전환 시 선결 조건**: 실제 불특정 다수 고객사 대상 상용 호스팅을 개방할 경우 ① 변호사·세무사·감정평가사 등 관련 업역 법률 검토 완료, ② 개인정보 처리방침·이용약관 확정 게시, ③ 다중 테넌트 인증(`RS256` + `MFA`)·PostgreSQL 행 수준 보안(`FORCE RLS`)·접속기록 월간 점검 체계 활성화가 선행되어야 한다.
