# basisbook 주간 서비스 운영 리포트 (`OPS_REPORT.md`)

> 본 리포트는 로컬 전용 기본 운영(`http://127.0.0.1:8000/hub`) 및 클라우드 유휴(`$0.00/월`) 상태의 기계 봉인 스냅샷입니다 (`SHA-256: 50bf59b4cb0c875c`).

| 항목 | 현재 상태 | 비고 |
| :--- | :---: | :--- |
| **종합 운영 판정** | `PASS` | `scripts/generate_ops_report.py --check` 무결성 검증 |
| **운영 모드** | `local-only` | `127.0.0.1:8000` FastAPI + 로컬 `SQLite 3` (`schema v2`) |
| **클라우드 프로젝트 (`basisbook-coralstay`)** | `IDLE_ZERO_COST` | 사용자 명시 요청 전까지 클라우드 배포 비활성 |
| **월 추정 클라우드 정가 / 실부담** | `$0.00 / $0.00 USD` | Tier 0 오프라인 `$10` 비용 가드레일 유지 |
| **OpenAPI 3.1 계약 경로 수** | `55개` | `contracts/openapi/basisbook-v1.openapi.json` SHA-256 추적 |
| **비밀 · 라이선스 정책** | `MIT · Gitleaks 0건` | `LICENSE` SHA-256 원문 보호 및 공급망 스캔 통과 |
