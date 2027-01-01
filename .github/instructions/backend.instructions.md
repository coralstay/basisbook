---
applyTo: "src/**,tests/**,contracts/**,scripts/**"
---

# basisbook 애플리케이션 · 계약 · 스크립트 코드 리뷰 기준

- `src/basisbook/domain/*` 순수 코어에 외부 써드파티 패키지 임포트나 형제 도메인 교차 임포트가 없는지, 금액·비율 계산에 부동소수점(`float`) 대신 `Decimal`과 `SourceLocation` 근거 추적을 지키는지 최우선 점검합니다.
- 모든 계산 API 응답의 `ComplianceGuardedArtifact`(15개 국가 전문자격사 면책·금지명칭 차단), `PDF`·개인정보·고영향 AI HTTP `422` 비반사 차단, HTTP `428` 사전 고지 게이트, `SQLite 3` 무결성·해시 체인 검증 약화를 `High` 이상으로 지적합니다.
- 포맷·취향 제안은 `ruff`·`pyright`·`source-header` 결정적 린터에 위임하고, 실제 결함이나 회귀 위험만 파일 경로·줄 번호·검증 명령과 함께 한국어 풀 네임으로 제시합니다.
