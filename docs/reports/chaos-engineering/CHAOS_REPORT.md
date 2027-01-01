# basisbook 카오스 엔지니어링 검증 리포트 (`CHAOS_REPORT.md`)

> `docs/specs/chaos/experiments.json` (`SHA-256: 541ff0ff1551fc4c`) 기준 4대 도메인 12종 실험 실행 결과 (`seal: 2bc6a9ec716aa6d2`).

- **판정**: `PASS` · **통과**: `12/12` · **모드**: `fast` · **격리 환경**: `ci-ephemeral`

| ID | 도메인 | 시나리오 | 검증 대상 | 판정 |
| :--- | :--- | :--- | :--- | :---: |
| `CHAOS-DB-01` | `storage-dr` | Corrupted SQLite backup and tampered audit hash chain fail-closed rejection | `tests/unit/test_local_sqlite_storage.py` | `PASS` |
| `CHAOS-DB-02` | `storage-dr` | Legacy v1 SQLite database idempotent upgrade to v2 without data loss | `tests/unit/test_local_sqlite_storage.py` | `PASS` |
| `CHAOS-DB-03` | `storage-dr` | Expired reference pack detection and fail-closed audit alert | `tests/unit/test_stage1_ops_and_analytics.py` | `PASS` |
| `CHAOS-DOM-01` | `domain-determinism` | Cross-currency, period mismatch, and hallucinated claim rejection | `tests/unit/test_domain_policies.py` | `PASS` |
| `CHAOS-DOM-02` | `domain-determinism` | Exhaustive 4,096 venue combination and formal Alloy/TLA+/Z3 counterexample search | `tests/unit/test_commerce_and_venue_engine.py` | `PASS` |
| `CHAOS-DOM-03` | `domain-determinism` | Forbidden PDF, XML, HTML, and binary format upload rejection | `tests/unit/test_input_format_and_parsers.py` | `PASS` |
| `CHAOS-SEC-01` | `security-overload` | Non-echoing HTTP 422 block on PII, credit data, and high-impact AI inputs | `tests/unit/test_privacy_and_compliance.py` | `PASS` |
| `CHAOS-SEC-02` | `security-overload` | Token-bucket rate limit burst exhaustion (429) and LRU IP memory DoS bound | `tests/unit/test_api_security.py` | `PASS` |
| `CHAOS-SEC-03` | `security-overload` | Static web XSS sink, external CDN, and Mermaid SVG foreignObject rejection | `scripts/test_web_bundle_budget.py` | `PASS` |
| `CHAOS-OPS-01` | `ops-supply-chain` | OpenAPI 3.1 breaking contract regression detection | `scripts/test_openapi_contracts.py` | `PASS` |
| `CHAOS-OPS-02` | `ops-supply-chain` | Terraform $10 cost guardrail breach and protected resource deletion rejection | `scripts/test_ops_and_rollback.py` | `PASS` |
| `CHAOS-OPS-03` | `ops-supply-chain` | MIT LICENSE tamper, copyleft runtime dependency, and cross-tag rollback rejection | `scripts/test_ops_and_rollback.py` | `PASS` |
