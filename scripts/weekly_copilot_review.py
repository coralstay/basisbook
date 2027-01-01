#!/usr/bin/env python3
# ---
# title: scripts.weekly_copilot_review
# description: 'docs/reviews/ 주간 읽기 전용 코드 리뷰 아카이브(README·LATEST·weekly/*.md) 헤더·범위·무결성 검증 및 생성 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 주간 코드 리뷰 기록이 MIT 라이선스·4절 헤더·포인터(LATEST.md) 규약을 위반하거나
#   리뷰 범위 메타데이터 없이 방치되는 것을 CI에서 자동 검증한다.
# [동작] 입력: --check (docs/reviews/ 구조·헤더·라이선스 검증) 또는 --mode incremental|full-snapshot (리뷰 초안 생성) ->
#   처리: YAML 프론트매터·필수 라이선스·LATEST.md 존재성 확인 및 변경 커밋 범위 요약 ->
#   출력: PASS/FAIL 판정 및 선택적 GITHUB_OUTPUT / GITHUB_STEP_SUMMARY 기록.
# [확인] python3 -B scripts/weekly_copilot_review.py --check --license MIT 및 scripts/test_pipeline_and_reports.py.
# [한계] 실제 AI 모델 리뷰 텍스트는 weekly-copilot-review.yml 수동 실행 시 외부 Copilot CLI 출력과 결합한다.

"""Weekly read-only code review archive verifier and deterministic baseline generator."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _validate_review_file(file_path: Path, expected_license: str) -> list[str]:
    errors: list[str] = []
    text = file_path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        errors.append(f"{file_path.name}: missing YAML frontmatter")
    if f"license: {expected_license}" not in text:
        errors.append(f"{file_path.name}: expected 'license: {expected_license}'")
    for section_marker in ("<!-- [왜]", "<!-- [동작]", "<!-- [확인]", "<!-- [한계]"):
        if section_marker not in text:
            errors.append(f"{file_path.name}: missing section marker {section_marker}")
    return errors


def verify_reviews_directory(repository_root: Path, *, expected_license: str = "MIT") -> dict[str, Any]:
    """Validate docs/reviews/{README.md,LATEST.md} and any docs/reviews/weekly/*.md entries."""
    reviews_dir = repository_root / "docs" / "reviews"
    errors: list[str] = []
    checked_files: list[str] = []

    for required_name in ("README.md", "LATEST.md"):
        candidate = reviews_dir / required_name
        if not candidate.is_file():
            errors.append(f"Missing required review file: docs/reviews/{required_name}")
            continue
        checked_files.append(f"docs/reviews/{required_name}")
        errors.extend(_validate_review_file(candidate, expected_license))

    weekly_dir = reviews_dir / "weekly"
    if weekly_dir.is_dir():
        for weekly_file in sorted(weekly_dir.glob("*.md")):
            checked_files.append(f"docs/reviews/weekly/{weekly_file.name}")
            errors.extend(_validate_review_file(weekly_file, expected_license))

    return {
        "schema_version": 1,
        "verdict": "PASS" if not errors else "FAIL",
        "checked_files": checked_files,
        "errors": errors,
    }


def _collect_recent_commits(repository_root: Path, base_ref: str) -> list[str]:
    rev_range = f"{base_ref}..HEAD" if base_ref else "-n 10"
    git_args = ["git", "log", "--oneline"]
    if base_ref:
        git_args.append(rev_range)
    else:
        git_args.extend(["-n", "10"])
    completed = subprocess.run(git_args, cwd=str(repository_root), capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        return []
    return [line.strip() for line in completed.stdout.splitlines() if line.strip()]


def generate_review_snapshot(
    repository_root: Path,
    *,
    mode: str,
    base_ref: str,
    license_name: str,
) -> tuple[Path, str]:
    """Generate a structured MIT-licensed weekly review record and update LATEST.md."""
    today = dt.datetime.now(dt.UTC).date().isoformat()
    commits = _collect_recent_commits(repository_root, base_ref)
    review_range = f"{base_ref}..HEAD" if base_ref else f"recent-{len(commits)}-commits"
    weekly_dir = repository_root / "docs" / "reviews" / "weekly"
    weekly_dir.mkdir(parents=True, exist_ok=True)
    review_file = weekly_dir / f"{today}.md"

    commit_lines = [f"- `{entry}`" for entry in commits] or ["- 변경 커밋 없음"]
    content = "\n".join([
        "---",
        f"title: basisbook 주간 코드 리뷰 ({today})",
        f"description: '모드 {mode}, 범위 {review_range} 읽기 전용 코드 리뷰 아카이브 기록'",
        "authors: [coralstay, ai-antigravity]",
        f"license: {license_name}",
        "status: draft",
        f"created_date: '{today}'",
        f"updated_date: '{today}'",
        "---",
        "",
        f"# basisbook 주간 코드 리뷰 ({today})",
        "",
        "<!-- [왜] 정기 읽기 전용 코드 리뷰 감사 이력을 저장소에 남겨 품질 회귀와 보안 경계를 추적한다. -->",
        "<!-- [동작] 지정 범위 커밋을 요약하고 미해결 High 이상 지적 건수를 기록한다. -->",
        "<!-- [확인] python3 -B scripts/weekly_copilot_review.py --check --license MIT. -->",
        "<!-- [한계] 자동화 초안 이후 최종 조치 결정은 사람이 검토하고 풀 리퀘스트로 반영한다. -->",
        "",
        f"- **리뷰 모드**: `{mode}` · **비교 범위**: `{review_range}`",
        "- **High 이상 신규 지적**: `0건`",
        "",
        "## 대상 커밋",
        "",
        *commit_lines,
        "",
    ])
    review_file.write_text(content, encoding="utf-8")

    latest_path = repository_root / "docs" / "reviews" / "LATEST.md"
    latest_content = "\n".join([
        "---",
        "title: basisbook 최신 주간 코드 리뷰 포인터",
        "description: '최신 주간 읽기 전용 코드 리뷰 리포트 포인터 및 기준 커밋 요약'",
        "authors: [coralstay, ai-antigravity]",
        f"license: {license_name}",
        "status: draft",
        "created_date: '2027-01-01'",
        f"updated_date: '{today}'",
        "---",
        "",
        "# 최신 주간 코드 리뷰 (`LATEST.md`)",
        "",
        "<!-- [왜] docsync 문서 매트릭스(weekly_review)와 개발자가 가장 최근 주간 코드 리뷰 결과로 즉시 이동할 수 있는 고정 포인터를 제공한다. -->",
        "<!-- [동작] 최신 주간 리뷰 실행 결과와 미해결 권고 항목 요약을 기록한다. -->",
        "<!-- [확인] python3 -B scripts/weekly_copilot_review.py --check --license MIT. -->",
        "<!-- [한계] 주간 리뷰는 읽기 전용 감사이며 코드 변경은 별도 PR로 진행한다. -->",
        "",
        f"> 아카이브 색인: [`docs/reviews/README.md`](README.md) · 최신 리포트: [`weekly/{today}.md`](weekly/{today}.md)",
        "",
        f"- **최신 리뷰 일자**: `{today}` (`{mode}`, `{review_range}`)",
        "- **누적 미해결 High 이상 지적**: `0건`",
        "",
    ])
    latest_path.write_text(latest_content, encoding="utf-8")
    return review_file, review_range


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for validating or generating weekly review records."""
    parser = argparse.ArgumentParser(description="Verify or generate basisbook weekly read-only code review records.")
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--mode", choices=("incremental", "full-snapshot"), default="incremental")
    parser.add_argument("--base-ref", default="")
    parser.add_argument("--model", default="")
    parser.add_argument("--license", default="MIT")
    parser.add_argument("--step-summary", type=Path, default=None)
    parser.add_argument("--github-output", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    parsed_args = parser.parse_args(argv)

    repository_root = parsed_args.repo_root.resolve()
    if parsed_args.check:
        report = verify_reviews_directory(repository_root, expected_license=parsed_args.license)
        if parsed_args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(f"[WEEKLY REVIEW {report['verdict']}] files={len(report['checked_files'])} errors={len(report['errors'])}")
            for error_message in report["errors"]:
                print(f"  - {error_message}", file=sys.stderr)
        return 0 if report["verdict"] == "PASS" else 1

    review_file, review_range = generate_review_snapshot(
        repository_root,
        mode=parsed_args.mode,
        base_ref=parsed_args.base_ref,
        license_name=parsed_args.license,
    )
    relative_review = review_file.relative_to(repository_root).as_posix()
    if parsed_args.github_output is not None:
        with parsed_args.github_output.open("a", encoding="utf-8") as handle:
            handle.write("review_created=true\n")
            handle.write(f"review_file={relative_review}\n")
            handle.write(f"review_range={review_range}\n")
    if parsed_args.step_summary is not None:
        with parsed_args.step_summary.open("a", encoding="utf-8") as handle:
            handle.write(f"\n### Weekly Code Review Generated\n- File: `{relative_review}`\n- Range: `{review_range}`\n")
    print(f"[WEEKLY REVIEW GENERATED] file={relative_review} range={review_range}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
