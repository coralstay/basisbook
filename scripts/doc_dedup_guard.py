#!/usr/bin/env python3
# ---
# title: scripts.doc_dedup_guard
# description: '리빙 문서 내 폐기된 구 루트 경로 재유입 및 다중 파일 연속 6줄(>=260자) 중복 복사 블록을 차단하는 문서 중복 가드 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 동일한 정책 표나 설명을 여러 문서에 복사하거나 폐기된 docs/ 루트 경로를 재참조하면
#   단일 정본(SSOT)이 무너지고 드리프트가 발생하므로 CI 단계에서 기계적으로 차단한다.
# [동작] 입력: 리빙 문서(README.md, START_HERE.md, docs/README.md, docs/GUIDE.md, docs/specs, docs/runbooks,
#   docs/reference, docs/adr, docs/anatomy, docs/security, docs/legal) ->
#   처리: 폐기 경로 정규식 탐지 + 코드 펜스 제외 연속 6줄(>=260자) 블록 해시 교차 중복 탐지 ->
#   출력: PASS/FAIL 판정 및 JSON/텍스트 보고.
# [확인] python3 -B scripts/doc_dedup_guard.py --check --json 및 scripts/test_pipeline_and_reports.py.
# [한계] 표현을 완전히 바꾼 의미적 의역 중복까지는 잡지 않으며 구 경로 재유입과 구조적 복붙 중복을 차단한다.

"""Living-documentation retired-path and cross-file duplicate-block guard."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

LIVING_SCAN_TARGETS: tuple[str, ...] = (
    "README.md",
    "START_HERE.md",
    "docs/README.md",
    "docs/GUIDE.md",
    "docs/specs",
    "docs/runbooks",
    "docs/reference",
    "docs/adr",
    "docs/anatomy",
    "docs/security",
    "docs/legal",
)
DUPLICATE_SKIP_PREFIXES: tuple[str, ...] = (
    "docs/specs/slices/",
    "docs/adr/",
    "docs/anatomy/",
)
MIN_DUPLICATE_BLOCK_LINES = 6
MIN_DUPLICATE_BLOCK_CHARS = 260


@dataclass(frozen=True)
class RetiredPattern:
    """A retired document path that must not reappear in living documentation."""

    code: str
    pattern: re.Pattern[str]
    guidance: str
    exempt_prefixes: tuple[str, ...] = ()


RETIRED_PATTERNS: tuple[RetiredPattern, ...] = (
    RetiredPattern(
        code="RETIRED_ROOT_DOC_PATH",
        pattern=re.compile(
            r"\bdocs/(?:DEPLOYMENT_STRATEGY|SLA_SLO_CONTRACT|SRE_OPERATIONS_STANDARD)\.md\b"
        ),
        guidance="Use docs/specs/DEPLOYMENT_STRATEGY.md or docs/reference/{SLA_SLO_CONTRACT,SRE_OPERATIONS_STANDARD}.md",
        exempt_prefixes=("docs/adr/",),
    ),
)


@dataclass(frozen=True)
class DedupFinding:
    """A retired-path match or cross-file duplicate prose block finding."""

    code: str
    paths: tuple[str, ...]
    detail: str


def iter_scan_files(repository_root: Path) -> list[Path]:
    """Return sorted living Markdown files within scan scope."""
    discovered_files: list[Path] = []
    for relative_target in LIVING_SCAN_TARGETS:
        target_path = repository_root / relative_target
        if target_path.is_file():
            discovered_files.append(target_path)
        elif target_path.is_dir():
            discovered_files.extend(sorted(target_path.rglob("*.md")))
    return sorted(set(discovered_files))


def scan_retired_terms(repository_root: Path) -> list[DedupFinding]:
    """Scan living docs for retired docs/ root document paths."""
    findings: list[DedupFinding] = []
    for markdown_file in iter_scan_files(repository_root):
        relative_path = markdown_file.relative_to(repository_root).as_posix()
        for line_number, line_text in enumerate(markdown_file.read_text(encoding="utf-8").splitlines(), start=1):
            for rule in RETIRED_PATTERNS:
                if any(relative_path.startswith(prefix) for prefix in rule.exempt_prefixes):
                    continue
                match = rule.pattern.search(line_text)
                if match:
                    findings.append(
                        DedupFinding(
                            code=rule.code,
                            paths=(f"{relative_path}:{line_number}",),
                            detail=f"Matched '{match.group(0)}' — {rule.guidance}",
                        )
                    )
    return findings


def _extract_normalized_prose_lines(markdown_text: str) -> list[tuple[int, str]]:
    lines = markdown_text.splitlines()
    normalized_lines: list[tuple[int, str]] = []
    in_frontmatter = bool(lines) and lines[0].strip() == "---"
    in_code_fence = False

    for line_number, raw_line in enumerate(lines, start=1):
        stripped_line = raw_line.strip()
        if in_frontmatter:
            if line_number > 1 and stripped_line == "---":
                in_frontmatter = False
            continue
        if stripped_line.startswith("```"):
            in_code_fence = not in_code_fence
            continue
        if in_code_fence or not stripped_line:
            continue
        if stripped_line.startswith(("<!--", "---", "> 상위 색인:")):
            continue
        if re.fullmatch(r"[\|\s:\-]+", stripped_line):
            continue
        normalized_lines.append((line_number, re.sub(r"\s+", " ", stripped_line)))
    return normalized_lines


def _collect_file_block_hashes(
    relative_path: str,
    normalized_lines: list[tuple[int, str]],
    *,
    min_lines: int,
    min_chars: int,
    occurrences: dict[str, list[tuple[str, int, str]]],
) -> None:
    seen_in_file: set[str] = set()
    for start_index in range(len(normalized_lines) - min_lines + 1):
        window = normalized_lines[start_index : start_index + min_lines]
        joined_text = "\n".join(text for _, text in window)
        if len(joined_text) < min_chars:
            continue
        block_digest = hashlib.sha256(joined_text.encode("utf-8")).hexdigest()[:16]
        if block_digest in seen_in_file:
            continue
        seen_in_file.add(block_digest)
        occurrences.setdefault(block_digest, []).append((relative_path, window[0][0], window[0][1][:80]))


def scan_duplicate_blocks(
    repository_root: Path,
    *,
    min_lines: int = MIN_DUPLICATE_BLOCK_LINES,
    min_chars: int = MIN_DUPLICATE_BLOCK_CHARS,
) -> list[DedupFinding]:
    """Detect identical multi-line blocks duplicated across distinct living docs."""
    block_occurrences: dict[str, list[tuple[str, int, str]]] = {}
    for markdown_file in iter_scan_files(repository_root):
        relative_path = markdown_file.relative_to(repository_root).as_posix()
        if any(relative_path.startswith(prefix) for prefix in DUPLICATE_SKIP_PREFIXES):
            continue
        normalized_lines = _extract_normalized_prose_lines(markdown_file.read_text(encoding="utf-8"))
        if len(normalized_lines) < min_lines:
            continue
        _collect_file_block_hashes(
            relative_path,
            normalized_lines,
            min_lines=min_lines,
            min_chars=min_chars,
            occurrences=block_occurrences,
        )

    findings: list[DedupFinding] = []
    reported_pairs: set[tuple[str, str]] = set()
    for block_digest, locations in sorted(block_occurrences.items()):
        distinct_files = sorted({location[0] for location in locations})
        if len(distinct_files) < 2:
            continue
        pair_key = (distinct_files[0], distinct_files[1])
        if pair_key in reported_pairs:
            continue
        reported_pairs.add(pair_key)
        formatted_locations = tuple(f"{rel}:{line}" for rel, line, _ in locations[:4])
        findings.append(
            DedupFinding(
                code="DUPLICATE_DOC_BLOCK",
                paths=formatted_locations,
                detail=f"Duplicated {min_lines}-line block [{block_digest}] starting with '{locations[0][2]}'",
            )
        )
    return findings


def run_dedup_audit(repository_root: Path) -> dict[str, Any]:
    """Execute both retired-term and cross-file duplicate block checks."""
    retired_findings = scan_retired_terms(repository_root)
    duplicate_findings = scan_duplicate_blocks(repository_root)
    all_findings = retired_findings + duplicate_findings
    return {
        "verdict": "PASS" if not all_findings else "FAIL",
        "summary": {
            "retired_term_findings": len(retired_findings),
            "duplicate_block_findings": len(duplicate_findings),
            "total_findings": len(all_findings),
        },
        "findings": [
            {"code": item.code, "paths": list(item.paths), "detail": item.detail}
            for item in all_findings
        ],
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for living-documentation deduplication guard."""
    parser = argparse.ArgumentParser(description="Enforce living-doc single-home ownership and block retired paths.")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--check", action="store_true", help="Exit non-zero if any violation is found")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parsed_args = parser.parse_args(argv)

    report = run_dedup_audit(parsed_args.repo_root.resolve())
    if parsed_args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        summary = report["summary"]
        print(
            f"[DOC DEDUP GUARD {report['verdict']}] "
            f"retired={summary['retired_term_findings']} duplicates={summary['duplicate_block_findings']}"
        )
        for item in report["findings"]:
            print(f"  - {item['code']} ({', '.join(item['paths'])}): {item['detail']}", file=sys.stderr)
    return 1 if (parsed_args.check and report["verdict"] != "PASS") else 0


if __name__ == "__main__":
    raise SystemExit(main())
