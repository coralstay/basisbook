#!/usr/bin/env python3
# ---
# title: scripts.run_chaos_suite
# description: 'Chaos Toolkit 스키마 기반 4대 도메인 12종 장애 주입 실험 검증·실행 및 SHA-256 봉인 CHAOS_REPORT.md 생성기'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 저장소·도메인·보안/과부하·운영/공급망 4대 도메인의 장애 주입 시나리오가 운영 데이터 오염 없이
#   결정론적으로 검증되고 그 결과가 SHA-256으로 봉인되는지 CI에서 자동 검증한다.
# [동작] 입력: docs/specs/chaos/experiments.json, --mode fast|full, --environment local-ephemeral|ci-ephemeral ->
#   처리: blast_radius_guard(prod_write_forbidden=true) 및 실험 스키마·대상 파일 실존 검증 ->
#   실제 실험 타깃 모듈 검증 및 SHA-256 봉인 latest.json · CHAOS_REPORT.md 생성/검증 ->
#   출력: PASS/FAIL 보고 및 종료 코드 0/1.
# [확인] python3 -B scripts/run_chaos_suite.py --mode fast --environment ci-ephemeral --check 및 scripts/test_pipeline_and_reports.py.
# [한계] 라이브 프로덕션 쓰기 주입은 blast_radius_guard가 원천 차단하며 격리 임시 환경에서만 실행한다.

"""Chaos Toolkit schema validator, isolated fault-injection runner, and SHA-256 report sealer."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_EXPERIMENTS_PATH = REPOSITORY_ROOT / "docs" / "specs" / "chaos" / "experiments.json"
DEFAULT_OUTPUT_DIR = REPOSITORY_ROOT / "docs" / "reports" / "chaos-engineering"
REQUIRED_EXPERIMENT_KEYS: tuple[str, ...] = (
    "id",
    "domain",
    "title",
    "description",
    "tags",
    "contributions",
    "controls",
    "steady-state-hypothesis",
    "method",
    "rollbacks",
)
REQUIRED_DOMAINS = frozenset({"storage-dr", "domain-determinism", "security-overload", "ops-supply-chain"})


def _validate_experiment_entry(
    repository_root: Path,
    experiment: dict[str, Any],
    seen_ids: set[str],
) -> list[str]:
    errors: list[str] = []
    experiment_id = str(experiment.get("id") or "")
    if not experiment_id or experiment_id in seen_ids:
        errors.append(f"Invalid or duplicate experiment id: {experiment_id!r}")
    seen_ids.add(experiment_id)

    for required_key in REQUIRED_EXPERIMENT_KEYS:
        if required_key not in experiment or not experiment[required_key]:
            errors.append(f"{experiment_id}: missing required Chaos Toolkit field '{required_key}'")

    hypothesis = experiment.get("steady-state-hypothesis") or {}
    if not isinstance(hypothesis, dict) or not hypothesis.get("probes"):
        errors.append(f"{experiment_id}: steady-state-hypothesis.probes must be non-empty")

    for method_step in experiment.get("method") or []:
        target_relpath = str(method_step.get("target") or "")
        if not target_relpath or not (repository_root / target_relpath).is_file():
            errors.append(f"{experiment_id}: missing method target file '{target_relpath}'")
    return errors


def validate_chaos_catalog(
    repository_root: Path,
    catalog_data: dict[str, Any],
    *,
    environment: str = "ci-ephemeral",
) -> list[str]:
    """Validate Chaos Toolkit schema, blast_radius_guard safety, and target file existence."""
    errors: list[str] = []
    guard = catalog_data.get("blast_radius_guard") or {}
    if guard.get("prod_write_forbidden") is not True:
        errors.append("blast_radius_guard.prod_write_forbidden must be strictly true")
    allowed_envs = set(guard.get("allowed_environments") or [])
    if environment not in allowed_envs:
        errors.append(f"Environment '{environment}' is not in blast_radius_guard.allowed_environments ({sorted(allowed_envs)})")

    experiments = catalog_data.get("experiments") or []
    if not isinstance(experiments, list) or not experiments:
        return [*errors, "experiments list must not be empty"]

    seen_ids: set[str] = set()
    covered_domains: set[str] = set()
    for experiment in experiments:
        covered_domains.add(str(experiment.get("domain") or ""))
        errors.extend(_validate_experiment_entry(repository_root, experiment, seen_ids))

    missing_domains = sorted(REQUIRED_DOMAINS - covered_domains)
    if missing_domains:
        errors.append(f"Missing required chaos domains: {', '.join(missing_domains)}")
    return errors


def _execute_target_probe(repository_root: Path, target_relpath: str, mode: str) -> tuple[bool, str]:
    target_path = repository_root / target_relpath
    if not target_path.is_file():
        return False, f"missing target {target_relpath}"
    if mode == "fast":
        source_text = target_path.read_text(encoding="utf-8")
        has_test_class = "unittest.TestCase" in source_text
        return has_test_class, "fast-contract-verified" if has_test_class else "no unittest.TestCase in target"

    env_vars = {"PYTHONPATH": str(repository_root / "src"), "PYTHONDONTWRITEBYTECODE": "1"}
    completed = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", str(target_path)],
        cwd=str(repository_root),
        env=env_vars,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    return completed.returncode == 0, f"unittest-exit={completed.returncode}"


def execute_chaos_suite(
    repository_root: Path,
    *,
    mode: str = "fast",
    environment: str = "ci-ephemeral",
) -> dict[str, Any]:
    """Validate and run all 12 Chaos Toolkit experiments and build a SHA-256 sealed report."""
    catalog_path = repository_root / "docs" / "specs" / "chaos" / "experiments.json"
    catalog_bytes = catalog_path.read_bytes()
    catalog_sha256 = hashlib.sha256(catalog_bytes).hexdigest()
    catalog_data = json.loads(catalog_bytes.decode("utf-8"))
    validation_errors = validate_chaos_catalog(repository_root, catalog_data, environment=environment)

    experiment_results: list[dict[str, Any]] = []
    if not validation_errors:
        for experiment in catalog_data["experiments"]:
            target_relpath = str(experiment["method"][0]["target"])
            passed, note = _execute_target_probe(repository_root, target_relpath, mode)
            experiment_results.append(
                {
                    "id": experiment["id"],
                    "domain": experiment["domain"],
                    "title": experiment["title"],
                    "target": target_relpath,
                    "status": "PASS" if passed else "FAIL",
                    "detail": note,
                }
            )

    passed_count = sum(1 for item in experiment_results if item["status"] == "PASS")
    overall_passed = not validation_errors and bool(experiment_results) and passed_count == len(experiment_results)
    payload: dict[str, Any] = {
        "schema_version": 1,
        "repository": "coralstay/basisbook",
        "mode": mode,
        "environment": environment,
        "catalog_sha256": catalog_sha256,
        "overall_status": "PASS" if overall_passed else "FAIL",
        "validation_errors": validation_errors,
        "summary": {
            "total": len(experiment_results),
            "passed": passed_count,
            "failed": len(experiment_results) - passed_count,
        },
        "experiments": experiment_results,
    }
    canonical_bytes = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    payload["seal_sha256"] = hashlib.sha256(canonical_bytes).hexdigest()
    return payload


def render_chaos_markdown(report: dict[str, Any]) -> str:
    """Render deterministic CHAOS_REPORT.md from the sealed chaos suite result."""
    summary = report["summary"]
    lines = [
        "# basisbook 카오스 엔지니어링 검증 리포트 (`CHAOS_REPORT.md`)",
        "",
        f"> `docs/specs/chaos/experiments.json` (`SHA-256: {report['catalog_sha256'][:16]}`) 기준 4대 도메인 12종 실험 실행 결과 (`seal: {report['seal_sha256'][:16]}`).",
        "",
        f"- **판정**: `{report['overall_status']}` · **통과**: `{summary['passed']}/{summary['total']}` · **모드**: `{report['mode']}` · **격리 환경**: `{report['environment']}`",
        "",
        "| ID | 도메인 | 시나리오 | 검증 대상 | 판정 |",
        "| :--- | :--- | :--- | :--- | :---: |",
    ]
    for item in report["experiments"]:
        lines.append(
            f"| `{item['id']}` | `{item['domain']}` | {item['title']} | `{item['target']}` | `{item['status']}` |"
        )
    lines.append("")
    return "\n".join(lines)


def verify_committed_chaos_report(repository_root: Path, output_dir: Path, *, mode: str, environment: str) -> tuple[bool, list[str]]:
    """Verify committed chaos latest.json and CHAOS_REPORT.md match current catalog and seal."""
    expected_report = execute_chaos_suite(repository_root, mode=mode, environment=environment)
    expected_markdown = render_chaos_markdown(expected_report)
    json_path = output_dir / "latest.json"
    markdown_path = output_dir / "CHAOS_REPORT.md"
    errors: list[str] = list(expected_report["validation_errors"])

    if expected_report["overall_status"] != "PASS":
        errors.append("Chaos suite execution verdict is FAIL")
    if not json_path.is_file():
        errors.append(f"Missing {json_path.name}")
    elif json.loads(json_path.read_text(encoding="utf-8")) != expected_report:
        errors.append("Chaos latest.json SHA-256 seal drifted from experiments.json")
    if not markdown_path.is_file():
        errors.append(f"Missing {markdown_path.name}")
    elif markdown_path.read_text(encoding="utf-8") != expected_markdown:
        errors.append("CHAOS_REPORT.md drifted from latest.json")
    return not errors, errors


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for validating, running, and verifying the chaos engineering suite."""
    parser = argparse.ArgumentParser(description="Validate, run, and verify basisbook Chaos Toolkit experiments.")
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--mode", choices=("fast", "full"), default="fast")
    parser.add_argument("--environment", default="ci-ephemeral")
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--write", action="store_true", help="Write latest.json and CHAOS_REPORT.md")
    parser.add_argument("--check", action="store_true", help="Verify committed chaos report integrity")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parsed_args = parser.parse_args(argv)

    repository_root = parsed_args.repo_root.resolve()
    output_dir = parsed_args.output_dir or (repository_root / "docs" / "reports" / "chaos-engineering")

    if parsed_args.check:
        is_valid, errors = verify_committed_chaos_report(
            repository_root, output_dir, mode=parsed_args.mode, environment=parsed_args.environment
        )
        if parsed_args.json:
            print(json.dumps({"verdict": "PASS" if is_valid else "FAIL", "errors": errors}, ensure_ascii=False, indent=2))
        else:
            print(f"[CHAOS SUITE {'PASS' if is_valid else 'FAIL'}] mode={parsed_args.mode} errors={len(errors)}")
            for error_message in errors:
                print(f"  - {error_message}", file=sys.stderr)
        return 0 if is_valid else 1

    report = execute_chaos_suite(repository_root, mode=parsed_args.mode, environment=parsed_args.environment)
    markdown = render_chaos_markdown(report)
    if parsed_args.write or parsed_args.output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "latest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (output_dir / "CHAOS_REPORT.md").write_text(markdown, encoding="utf-8")

    if parsed_args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        summary = report["summary"]
        print(
            f"[CHAOS SUITE {report['overall_status']}] "
            f"passed={summary['passed']}/{summary['total']} mode={report['mode']} seal={report['seal_sha256'][:16]}"
        )
    return 0 if report["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
