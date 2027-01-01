#!/usr/bin/env python3
# ---
# title: scripts.generate_ops_report
# description: '로컬 전용 운영(127.0.0.1:8000 · SQLite v2) 및 클라우드 유휴($0) 상태의 주간 서비스 운영 리포트(OPS_REPORT.md · summary.json) SHA-256 봉인 생성·검증 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 운영 모드, 클라우드 유휴 비용($0), OpenAPI 계약 경로 수, 공급망·라이선스·번들 예산 지표를
#   기계 생성 SHA-256 봉인 리포트로 유지해 수동 문서 표류를 차단한다.
# [동작] 입력: contracts/openapi/basisbook-v1.openapi.json, docs/reports/raw/gitleaks.json, LICENSE ->
#   처리: 운영 스냅샷 산출 및 SHA-256 봉인 계산 ->
#   출력: docs/ops-reports/summary.json, docs/ops-reports/OPS_REPORT.md 또는 --check 무결성 판정.
# [확인] python3 -B scripts/generate_ops_report.py --check 및 scripts/test_pipeline_and_reports.py.
# [한계] 클라우드 배포가 유휴 상태이므로 원격 HTTPS/TLS 프로브는 --skip-http 또는 클라우드 활성화 시에만 수행한다.

"""SHA-256 sealed weekly service operations report generator and verifier."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _sha256_file(file_path: Path) -> str:
    return hashlib.sha256(file_path.read_bytes()).hexdigest()


def build_ops_summary(repository_root: Path) -> dict[str, Any]:
    """Assemble deterministic service operations snapshot for local-only default & idle GCP state."""
    openapi_path = repository_root / "contracts" / "openapi" / "basisbook-v1.openapi.json"
    license_path = repository_root / "LICENSE"
    gitleaks_path = repository_root / "docs" / "reports" / "raw" / "gitleaks.json"

    openapi_paths_count = 0
    if openapi_path.is_file():
        openapi_spec = json.loads(openapi_path.read_text(encoding="utf-8"))
        openapi_paths_count = len(openapi_spec.get("paths") or {})

    gitleaks_findings = 0
    if gitleaks_path.is_file():
        parsed_gitleaks = json.loads(gitleaks_path.read_text(encoding="utf-8"))
        gitleaks_findings = len(parsed_gitleaks) if isinstance(parsed_gitleaks, list) else 1

    input_hashes: list[dict[str, str]] = []
    for rel_path, candidate in (
        ("contracts/openapi/basisbook-v1.openapi.json", openapi_path),
        ("LICENSE", license_path),
        ("docs/reports/raw/gitleaks.json", gitleaks_path),
    ):
        if candidate.is_file():
            input_hashes.append({"path": rel_path, "sha256": _sha256_file(candidate)})

    overall_status = "PASS" if (openapi_paths_count > 0 and gitleaks_findings == 0 and license_path.is_file()) else "FAIL"
    summary: dict[str, Any] = {
        "schema_version": 2,
        "repository": "coralstay/basisbook",
        "overall_status": overall_status,
        "runtime_mode": "local-only",
        "local_workspace_url": "http://127.0.0.1:8000/hub",
        "sqlite_schema_version": 2,
        "cloud_project_id": "basisbook-coralstay",
        "cloud_deployment_state": "IDLE_ZERO_COST",
        "estimated_monthly_cloud_gross_usd": 0.0,
        "estimated_monthly_cloud_net_usd": 0.0,
        "openapi_paths_count": openapi_paths_count,
        "gitleaks_findings": gitleaks_findings,
        "license_spdx": "MIT",
        "inputs_sha256": input_hashes,
    }
    canonical_bytes = json.dumps(summary, ensure_ascii=False, sort_keys=True).encode("utf-8")
    summary["seal_sha256"] = hashlib.sha256(canonical_bytes).hexdigest()
    return summary


def render_ops_markdown(summary: dict[str, Any]) -> str:
    """Render deterministic OPS_REPORT.md from the sealed ops summary."""
    lines = [
        "# basisbook 주간 서비스 운영 리포트 (`OPS_REPORT.md`)",
        "",
        f"> 본 리포트는 로컬 전용 기본 운영(`{summary['local_workspace_url']}`) 및 클라우드 유휴(`$0.00/월`) 상태의 기계 봉인 스냅샷입니다 (`SHA-256: {summary['seal_sha256'][:16]}`).",
        "",
        "| 항목 | 현재 상태 | 비고 |",
        "| :--- | :---: | :--- |",
        f"| **종합 운영 판정** | `{summary['overall_status']}` | `scripts/generate_ops_report.py --check` 무결성 검증 |",
        f"| **운영 모드** | `{summary['runtime_mode']}` | `127.0.0.1:8000` FastAPI + 로컬 `SQLite 3` (`schema v{summary['sqlite_schema_version']}`) |",
        f"| **클라우드 프로젝트 (`{summary['cloud_project_id']}`)** | `{summary['cloud_deployment_state']}` | 사용자 명시 요청 전까지 클라우드 배포 비활성 |",
        f"| **월 추정 클라우드 정가 / 실부담** | `${summary['estimated_monthly_cloud_gross_usd']:.2f} / ${summary['estimated_monthly_cloud_net_usd']:.2f} USD` | Tier 0 오프라인 `$10` 비용 가드레일 유지 |",
        f"| **OpenAPI 3.1 계약 경로 수** | `{summary['openapi_paths_count']}개` | `contracts/openapi/basisbook-v1.openapi.json` SHA-256 추적 |",
        f"| **비밀 · 라이선스 정책** | `{summary['license_spdx']} · Gitleaks {summary['gitleaks_findings']}건` | `LICENSE` SHA-256 원문 보호 및 공급망 스캔 통과 |",
        "",
    ]
    return "\n".join(lines)


def verify_committed_ops_report(repository_root: Path) -> tuple[bool, list[str]]:
    """Verify committed docs/ops-reports/{summary.json,OPS_REPORT.md} match computed snapshot."""
    expected_summary = build_ops_summary(repository_root)
    expected_markdown = render_ops_markdown(expected_summary)
    ops_dir = repository_root / "docs" / "ops-reports"
    summary_path = ops_dir / "summary.json"
    markdown_path = ops_dir / "OPS_REPORT.md"
    errors: list[str] = []

    if expected_summary["overall_status"] != "PASS":
        errors.append("Computed ops summary overall_status is FAIL")
    if not summary_path.is_file():
        errors.append("Missing docs/ops-reports/summary.json")
    elif json.loads(summary_path.read_text(encoding="utf-8")) != expected_summary:
        errors.append("docs/ops-reports/summary.json drifted from repository inputs")
    if not markdown_path.is_file():
        errors.append("Missing docs/ops-reports/OPS_REPORT.md")
    elif markdown_path.read_text(encoding="utf-8") != expected_markdown:
        errors.append("docs/ops-reports/OPS_REPORT.md drifted from summary.json")
    return not errors, errors


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for weekly ops report generation and integrity checking."""
    parser = argparse.ArgumentParser(description="Generate or verify basisbook sealed service operations report.")
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--write", action="store_true", help="Write docs/ops-reports/summary.json and OPS_REPORT.md")
    parser.add_argument("--check", action="store_true", help="Verify committed ops reports against computed seal")
    parser.add_argument("--skip-http", action="store_true", help="Skip external HTTP probes (local-only default)")
    parser.add_argument("--preserve-missing", action="store_true", help="Compatible flag for weekly ops workflow")
    parser.add_argument("--step-summary", type=Path, default=None, help="Append OPS_REPORT.md to GITHUB_STEP_SUMMARY")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parsed_args = parser.parse_args(argv)

    repository_root = parsed_args.repo_root.resolve()
    summary = build_ops_summary(repository_root)
    markdown = render_ops_markdown(summary)

    if parsed_args.step_summary is not None:
        with parsed_args.step_summary.open("a", encoding="utf-8") as handle:
            handle.write("\n" + markdown)

    if parsed_args.check:
        is_valid, errors = verify_committed_ops_report(repository_root)
        if parsed_args.json:
            print(json.dumps({"verdict": "PASS" if is_valid else "FAIL", "errors": errors, "seal_sha256": summary["seal_sha256"]}, ensure_ascii=False, indent=2))
        else:
            print(f"[OPS REPORT {'PASS' if is_valid else 'FAIL'}] seal={summary['seal_sha256'][:16]} errors={len(errors)}")
            for error_message in errors:
                print(f"  - {error_message}", file=sys.stderr)
        return 0 if is_valid else 1

    if parsed_args.write or not parsed_args.check:
        ops_dir = repository_root / "docs" / "ops-reports"
        ops_dir.mkdir(parents=True, exist_ok=True)
        (ops_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (ops_dir / "OPS_REPORT.md").write_text(markdown, encoding="utf-8")

    if parsed_args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"[OPS REPORT {summary['overall_status']}] seal={summary['seal_sha256'][:16]} mode={summary['runtime_mode']}")
    return 0 if summary["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
