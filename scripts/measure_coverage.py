#!/usr/bin/env python3
# ---
# title: scripts.measure_coverage
# description: 'src/basisbook 대상 줄·분기 테스트 커버리지를 측정해 결정론적 coverage.py JSON(docs/reports/raw/coverage.json)으로 기록·검증하는 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 테스트 개수만으로는 도메인 코어·저장소·API 분기 커버리지 공백을 확인하기 어렵고,
#   docsync coverage.svg 배지가 실제 실행 결과에서 재파싱 검증되려면 결정론적 coverage.py JSON이 필요하다.
# [동작] 입력: tests/unit + tests/integration 단위·통합 스위트와 최소 통과 기준(--min-score, 기본 80.0%) ->
#   처리: coverage.py 분기 계측으로 src/basisbook 커버리지를 측정하고 비결정적 타임스탬프·절대 경로를 제거해 정규화 ->
#   출력: docs/reports/raw/coverage.json 저장(--check-only 시 디스크 미기록) 및 임계치 미달 시 종료 코드 1.
# [확인] scripts/test_measure_coverage.py, make measure-test-coverage, ~/githubs/bin/docsync check . --strict.
# [한계] coverage 패키지가 설치된 파이썬 환경(.venv 또는 CI)에서 실행해야 하며, E2E 브라우저 JS 커버리지는 별도 영역이다.

"""Deterministic Python line and branch coverage collector emitting docsync-compatible coverage.py JSON."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT_PATH = REPOSITORY_ROOT / "docs" / "reports" / "raw" / "coverage.json"
DEFAULT_MIN_SCORE_PERCENT = 80.0


def normalize_coverage_payload(raw_coverage: dict[str, Any]) -> dict[str, Any]:
    """Strip non-deterministic timestamps and host paths while preserving coverage.py JSON schema."""
    totals = raw_coverage.get("totals") or {}
    statements = int(totals.get("num_statements", 0))
    covered_lines = int(totals.get("covered_lines", 0))
    missing_lines = int(totals.get("missing_lines", max(0, statements - covered_lines)))
    branches = int(totals.get("num_branches", 0))
    covered_branches = int(totals.get("covered_branches", 0))
    partial_branches = int(totals.get("num_partial_branches", 0))
    missing_branches = int(totals.get("missing_branches", max(0, branches - covered_branches)))

    denominator = statements + branches
    combined_percent = round(((covered_lines + covered_branches) / denominator) * 100.0, 2) if denominator else 0.0
    line_percent = round((covered_lines / statements) * 100.0, 2) if statements else 0.0
    branch_percent = round((covered_branches / branches) * 100.0, 2) if branches else 0.0

    normalized_files: dict[str, dict[str, Any]] = {}
    raw_files = raw_coverage.get("files") or {}
    for file_key in sorted(raw_files):
        file_summary = (raw_files[file_key] or {}).get("summary") or {}
        clean_key = str(file_key).replace("\\", "/")
        if "src/basisbook/" in clean_key:
            clean_key = clean_key[clean_key.index("src/basisbook/") :]
        normalized_files[clean_key] = {
            "summary": {
                "num_statements": int(file_summary.get("num_statements", 0)),
                "covered_lines": int(file_summary.get("covered_lines", 0)),
                "num_branches": int(file_summary.get("num_branches", 0)),
                "covered_branches": int(file_summary.get("covered_branches", 0)),
                "percent_covered": round(float(file_summary.get("percent_covered", 0.0)), 2),
            }
        }

    return {
        "meta": {
            "format": 3,
            "branch_coverage": True,
            "source_scope": "src/basisbook",
        },
        "totals": {
            "num_statements": statements,
            "covered_lines": covered_lines,
            "missing_lines": missing_lines,
            "num_branches": branches,
            "covered_branches": covered_branches,
            "num_partial_branches": partial_branches,
            "missing_branches": missing_branches,
            "percent_covered": combined_percent,
            "line_percent": line_percent,
            "branch_percent": branch_percent,
        },
        "files": normalized_files,
    }


def _atomic_write_text(target_path: Path, content: str) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    file_descriptor, temp_name = tempfile.mkstemp(prefix=f".{target_path.name}.", dir=str(target_path.parent))
    try:
        with os.fdopen(file_descriptor, "w", encoding="utf-8") as handle:
            handle.write(content)
        os.chmod(temp_name, 0o644)
        os.replace(temp_name, target_path)
    except Exception:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
        raise


def run_coverage_measurement(repository_root: Path) -> dict[str, Any]:
    """Execute coverage.py across tests/unit and tests/integration and return normalized JSON dict."""
    with tempfile.TemporaryDirectory(prefix="basisbook-cov-") as temp_dir:
        temp_root = Path(temp_dir)
        data_file = temp_root / ".coverage"
        raw_json_path = temp_root / "raw_coverage.json"
        env = {
            **os.environ,
            "PYTHONPATH": str(repository_root / "src"),
            "PYTHONDONTWRITEBYTECODE": "1",
            "COVERAGE_FILE": str(data_file),
        }

        unit_cmd = [
            sys.executable,
            "-B",
            "-m",
            "coverage",
            "run",
            "--branch",
            "--source=src/basisbook",
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests/unit",
            "-p",
            "test_*.py",
        ]
        unit_proc = subprocess.run(unit_cmd, cwd=str(repository_root), env=env, capture_output=True, text=True)
        if unit_proc.returncode != 0:
            raise RuntimeError(f"unit coverage run failed:\n{unit_proc.stderr}\n{unit_proc.stdout}")

        integ_cmd = [
            sys.executable,
            "-B",
            "-m",
            "coverage",
            "run",
            "--append",
            "--branch",
            "--source=src/basisbook",
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests/integration",
            "-p",
            "test_*.py",
        ]
        integ_proc = subprocess.run(integ_cmd, cwd=str(repository_root), env=env, capture_output=True, text=True)
        if integ_proc.returncode != 0:
            raise RuntimeError(f"integration coverage run failed:\n{integ_proc.stderr}\n{integ_proc.stdout}")

        export_cmd = [sys.executable, "-B", "-m", "coverage", "json", "-o", str(raw_json_path)]
        export_proc = subprocess.run(export_cmd, cwd=str(repository_root), env=env, capture_output=True, text=True)
        if export_proc.returncode != 0:
            raise RuntimeError(f"coverage json export failed:\n{export_proc.stderr}")

        raw_payload = json.loads(raw_json_path.read_text(encoding="utf-8"))
        return normalize_coverage_payload(raw_payload)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Measure deterministic line and branch coverage for basisbook.")
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--min-score", type=float, default=DEFAULT_MIN_SCORE_PERCENT)
    parser.add_argument("--check-only", action="store_true", help="Measure and verify threshold without writing file")
    parser.add_argument("--json", action="store_true", help="Print normalized totals JSON to stdout")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    parsed_args = parse_args(argv)
    try:
        normalized = run_coverage_measurement(parsed_args.repo_root.resolve())
    except RuntimeError as error:
        sys.stderr.write(f"[FAIL] measure_coverage: {error}\n")
        return 1

    totals = normalized["totals"]
    combined = float(totals["percent_covered"])
    is_pass = totals["num_statements"] > 0 and combined >= parsed_args.min_score

    if not parsed_args.check_only:
        _atomic_write_text(
            parsed_args.output,
            json.dumps(normalized, ensure_ascii=False, indent=2) + "\n",
        )

    if parsed_args.json:
        print(json.dumps({"verdict": "PASS" if is_pass else "FAIL", "totals": totals}, indent=2))
    else:
        print(
            f"[COVERAGE {'PASS' if is_pass else 'FAIL'}] "
            f"combined={combined:.2f}% (min={parsed_args.min_score:.1f}%) "
            f"lines={totals['covered_lines']}/{totals['num_statements']} ({totals['line_percent']:.2f}%) "
            f"branches={totals['covered_branches']}/{totals['num_branches']} ({totals['branch_percent']:.2f}%)"
        )
    return 0 if is_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
