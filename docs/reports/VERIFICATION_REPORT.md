# basisbook 기계 실측 검증 리포트 (`VERIFICATION_REPORT.md`)

> 본 리포트는 `docs/reports/raw/` 원시 산출물에서 자동 생성되며, `scripts/generate_verification_reports.py --check`가 `summary.json`의 `SHA-256` 봉인(`8ab36b293eee6ac9`)을 검증합니다.

- **종합 판정**: `PASS` · **원시 파일 해시 봉인**: `8`건

| 검증 영역 | 원시 산출물 | 판정 | 요약 |
| :--- | :--- | :---: | :--- |
| 단위 테스트 (JUnit XML) | `docs/reports/raw/unit-tests.xml` | `PASS` | `116/116` 통과 (`3` 스위트) |
| 줄 · 분기 커버리지 | `docs/reports/raw/coverage.json` | `PASS` | 줄 `88.91%` · 분기 `0.0%` · 통합 `88.91%` (`>= 80%`) |
| 3계층 정형명세 | `docs/reports/raw/formal-verification.json` | `PASS` | `Alloy 6` 9건 + `TLA+ TLC` 31,277상태 + `Z3` 6건 `unsat` |
| 정적 린트 (`ruff`) | `docs/reports/raw/ruff.json` | `PASS` | 위반 `0건` (`CC <= 10`) |
| 비밀 유출 감사 (`gitleaks`) | `docs/reports/raw/gitleaks.json` | `PASS` | 유출 `0건` |
| 4절 소스 헤더 (`source-header`) | `docs/reports/raw/source-header.json` | `PASS` | 종료 코드 `0` |
| 기술 스택 역방향 커버리지 | `docs/reports/raw/tech-stack.json` | `PASS` | 종료 코드 `0` |
