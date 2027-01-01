#!/usr/bin/env python3
# ---
# title: scripts.code_doc_impact_guard
# description: 'Code-as-SSOT 기준 리빙 문서 내 코드 경로·상대 링크 실존 감사(--check-refs) 및 PR 코드-문서 동반 갱신 가드(--check-pr-impact/--suggest) CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 코드가 바뀌었는데 연동 리빙 문서가 갱신되지 않거나 문서가 삭제·개명된 코드 경로를 가리키는 드리프트를
#   사람 기억 대신 CI에서 기계적으로 차단한다.
# [동작] 1) --check-refs: 리빙 문서 속 백틱 코드 경로와 상대 마크다운 링크 실존 검증.
#   2) --check-pr-impact / --suggest: slices/catalog.json 및 도메인 규칙으로 영향 문서를 계산하고
#      동반 갱신 또는 명시적 사유(Doc-Impact: none (<사유>))가 없으면 실패 처리.
# [확인] python3 -B scripts/code_doc_impact_guard.py --check-refs --json 및 scripts/test_pipeline_and_reports.py.
# [한계] 문서 문장의 의미적 정확성은 리뷰어가 판단하며 본 도구는 경로 실존과 동반 갱신 계약을 강제한다.

"""Code-as-SSOT living-documentation reference validator and PR co-change impact guard."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SLICE_CATALOG_RELPATH = Path("docs/specs/slices/catalog.json")
LIVING_DOC_ROOTS: tuple[str, ...] = (
    "README.md",
    "START_HERE.md",
    "docs/README.md",
    "docs/GUIDE.md",
    "docs/specs",
    "docs/runbooks",
    "docs/adr",
    "docs/reference",
    "docs/security",
    "docs/legal",
)
IGNORED_DOC_PREFIXES: tuple[str, ...] = (
    "docs/.legacy/",
    "docs/postmortems/",
    "docs/reviews/",
    "docs/reports/",
    "docs/ops-reports/",
    "references/",
)
BACKTICK_REPO_PATH_RE = re.compile(
    r"`((?:src|tests|infra|deploy|scripts|formal|contracts|\.github/workflows|docs)/"
    r"[A-Za-z0-9_.\-\[\]/]+?\.[A-Za-z0-9]{1,8})(?:#L\d+(?:-L?\d+)?)?`"
)
MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
ESCAPE_HATCH_RE = re.compile(r"Doc-Impact:\s*none\s*\(([^)]{10,})\)", re.IGNORECASE)


@dataclass(frozen=True)
class ImpactRule:
    """Maps a source code path prefix to its governing living documentation files."""

    domain: str
    code_prefixes: tuple[str, ...]
    required_doc_candidates: tuple[str, ...]


IMPACT_RULES: tuple[ImpactRule, ...] = (
    ImpactRule(
        domain="domain-core-and-compliance",
        code_prefixes=("src/basisbook/domain/",),
        required_doc_candidates=(
            "docs/use-cases/catalog.json",
            "docs/specs/slices/catalog.json",
            "docs/anatomy/01_pure_domain_core_and_policies.md",
            "docs/reference/SAAS_COMPLIANCE_AND_DELIVERY_STANDARD.md",
        ),
    ),
    ImpactRule(
        domain="local-sqlite-storage",
        code_prefixes=("src/basisbook/storage/",),
        required_doc_candidates=(
            "docs/specs/LOCAL_PERSISTENCE_AND_STORAGE_STRATEGY.md",
            "docs/specs/slices/r1-fastapi-defense-sqlite-and-openapi.md",
            "docs/anatomy/04_local_sqlite_storage_and_api_defense.md",
        ),
    ),
    ImpactRule(
        domain="fastapi-and-openapi",
        code_prefixes=("src/basisbook/api/", "contracts/openapi/basisbook-v1.openapi.json"),
        required_doc_candidates=(
            "contracts/openapi/basisbook-v1.openapi.json",
            "docs/specs/OVERLOAD_AND_RESILIENCE_STRATEGY.md",
            "docs/specs/slices/r1-fastapi-defense-sqlite-and-openapi.md",
            "docs/anatomy/04_local_sqlite_storage_and_api_defense.md",
        ),
    ),
    ImpactRule(
        domain="role-web-workspaces",
        code_prefixes=("src/basisbook/web/",),
        required_doc_candidates=(
            "docs/GUIDE.md",
            "docs/security/owasp-audit-report.md",
            "docs/specs/slices/r2-role-workspaces-and-chrome-e2e.md",
            "docs/anatomy/04_local_sqlite_storage_and_api_defense.md",
        ),
    ),
    ImpactRule(
        domain="terraform-and-deployment",
        code_prefixes=("infra/terraform/", "deploy/"),
        required_doc_candidates=(
            "docs/specs/DEPLOYMENT_STRATEGY.md",
            "docs/reference/SLA_SLO_CONTRACT.md",
            "docs/runbooks/incident-response.md",
            "docs/specs/slices/o2-terraform-cost-guard-and-dual-tag-rollback.md",
        ),
    ),
    ImpactRule(
        domain="github-actions-workflows",
        code_prefixes=(".github/workflows/",),
        required_doc_candidates=(
            "docs/runbooks/cicd-and-code-review.md",
            "docs/runbooks/applied-tools-and-cli-inventory.md",
            "docs/specs/fitness-functions/catalog.json",
            "docs/tech-stack/catalog.json",
        ),
    ),
    ImpactRule(
        domain="formal-and-chaos-verification",
        code_prefixes=(
            "formal/",
            "scripts/verify_formal_specs.py",
            "scripts/run_chaos_suite.py",
            "scripts/sync_fitness_functions.py",
            "docs/specs/chaos/",
        ),
        required_doc_candidates=(
            "formal/README.md",
            "docs/specs/DR_AND_CHAOS_ENGINEERING_STRATEGY.md",
            "docs/specs/fitness-functions/catalog.json",
            "docs/specs/slices/o1-ci-ssot-security-and-formal-gates.md",
        ),
    ),
)


@dataclass(frozen=True)
class ReferenceFinding:
    """Broken backtick code path or relative markdown link found in a living doc."""

    code: str
    doc_path: str
    line_number: int
    reference: str
    detail: str


def iter_living_doc_files(repository_root: Path) -> list[Path]:
    """Return sorted living Markdown files subject to reference validation."""
    discovered_files: list[Path] = []
    for entry in LIVING_DOC_ROOTS:
        candidate_path = repository_root / entry
        if candidate_path.is_file():
            discovered_files.append(candidate_path)
        elif candidate_path.is_dir():
            for markdown_file in sorted(candidate_path.rglob("*.md")):
                relative_posix = markdown_file.relative_to(repository_root).as_posix()
                if any(relative_posix.startswith(prefix) for prefix in IGNORED_DOC_PREFIXES):
                    continue
                discovered_files.append(markdown_file)
    return sorted(set(discovered_files))


def _is_placeholder_path(raw_path: str) -> bool:
    return any(token in raw_path for token in ("*", "{", "}", "<", ">", "...", "YYYY", "NNN", "XX"))


def _audit_backtick_paths_in_line(
    repository_root: Path,
    relative_doc: str,
    line_number: int,
    line_text: str,
) -> list[ReferenceFinding]:
    findings: list[ReferenceFinding] = []
    for match in BACKTICK_REPO_PATH_RE.finditer(line_text):
        referenced_path = match.group(1)
        if _is_placeholder_path(referenced_path):
            continue
        if referenced_path.startswith("docs/") and any(
            marker in line_text for marker in ("예정", "추후", "신규 작성", "planned", "폐기")
        ):
            continue
        if not (repository_root / referenced_path).exists():
            findings.append(
                ReferenceFinding(
                    code="BROKEN_BACKTICK_CODE_PATH",
                    doc_path=relative_doc,
                    line_number=line_number,
                    reference=referenced_path,
                    detail=f"Referenced path '{referenced_path}' does not exist in repository",
                )
            )
    return findings


def _audit_markdown_links_in_line(
    repository_root: Path,
    doc_file: Path,
    relative_doc: str,
    line_number: int,
    line_text: str,
) -> list[ReferenceFinding]:
    findings: list[ReferenceFinding] = []
    for match in MARKDOWN_LINK_RE.finditer(line_text):
        raw_target = match.group(1).strip()
        if not raw_target or raw_target.startswith(("#", "http://", "https://", "mailto:")):
            continue
        target_without_anchor = raw_target.split("#", 1)[0].split("?", 1)[0].strip()
        if not target_without_anchor or _is_placeholder_path(target_without_anchor):
            continue
        resolved_target = (doc_file.parent / target_without_anchor).resolve()
        try:
            resolved_target.relative_to(repository_root.resolve())
        except ValueError:
            findings.append(
                ReferenceFinding(
                    code="LINK_ESCAPES_REPO",
                    doc_path=relative_doc,
                    line_number=line_number,
                    reference=raw_target,
                    detail="Relative markdown link escapes repository root",
                )
            )
            continue
        if not resolved_target.exists():
            findings.append(
                ReferenceFinding(
                    code="BROKEN_RELATIVE_LINK",
                    doc_path=relative_doc,
                    line_number=line_number,
                    reference=raw_target,
                    detail=f"Linked target '{target_without_anchor}' does not exist",
                )
            )
    return findings


def audit_living_doc_references(repository_root: Path) -> list[ReferenceFinding]:
    """Validate that backticked repo paths and relative markdown links in living docs exist."""
    findings: list[ReferenceFinding] = []
    for doc_file in iter_living_doc_files(repository_root):
        relative_doc = doc_file.relative_to(repository_root).as_posix()
        in_code_fence = False
        for line_number, line_text in enumerate(doc_file.read_text(encoding="utf-8").splitlines(), start=1):
            if line_text.strip().startswith("```"):
                in_code_fence = not in_code_fence
                continue
            if in_code_fence:
                continue
            findings.extend(_audit_backtick_paths_in_line(repository_root, relative_doc, line_number, line_text))
            findings.extend(_audit_markdown_links_in_line(repository_root, doc_file, relative_doc, line_number, line_text))
    return findings


def load_slice_code_to_docs_map(repository_root: Path) -> dict[str, set[str]]:
    """Build exact code-file -> living-docs map from docs/specs/slices/catalog.json."""
    catalog_path = repository_root / SLICE_CATALOG_RELPATH
    mapping: dict[str, set[str]] = {}
    if not catalog_path.is_file():
        return mapping
    catalog_data = json.loads(catalog_path.read_text(encoding="utf-8"))
    for slice_item in catalog_data.get("slices", []):
        slug = str(slice_item.get("slug") or "")
        related_docs: set[str] = {SLICE_CATALOG_RELPATH.as_posix()}
        if slug:
            related_docs.add(f"docs/specs/slices/{slug}.md")
        for canonical_doc in slice_item.get("canonical_docs", []):
            related_docs.add(str(canonical_doc))
        for code_file in slice_item.get("code_files", []):
            mapping.setdefault(str(code_file), set()).update(related_docs)
    return mapping


def _is_non_code_change(changed_path: str) -> bool:
    if changed_path.startswith(("docs/", "references/", "tests/")):
        return True
    return changed_path.startswith("scripts/test_")


def compute_impacted_docs(changed_files: list[str], repository_root: Path) -> dict[str, dict[str, Any]]:
    """Map changed source files to impacted governance domains and candidate living docs."""
    slice_map = load_slice_code_to_docs_map(repository_root)
    normalized_files = sorted({path.strip().lstrip("./") for path in changed_files if path.strip()})
    impacts: dict[str, dict[str, Any]] = {}

    for changed_path in normalized_files:
        if _is_non_code_change(changed_path):
            continue
        matched_domains: list[str] = []
        matched_docs: set[str] = set()
        if changed_path in slice_map:
            matched_domains.append("slice-catalog")
            matched_docs.update(slice_map[changed_path])
        for rule in IMPACT_RULES:
            if any(changed_path.startswith(prefix) for prefix in rule.code_prefixes):
                matched_domains.append(rule.domain)
                matched_docs.update(rule.required_doc_candidates)
        for domain_name in matched_domains:
            entry = impacts.setdefault(domain_name, {"code_files": [], "candidate_docs": set()})
            entry["code_files"].append(changed_path)
            entry["candidate_docs"].update(matched_docs)

    return {
        domain_name: {
            "code_files": sorted(set(data["code_files"])),
            "candidate_docs": sorted(data["candidate_docs"]),
        }
        for domain_name, data in sorted(impacts.items())
    }


def evaluate_pr_doc_impact(
    changed_files: list[str],
    repository_root: Path,
    *,
    pr_context_text: str = "",
) -> dict[str, Any]:
    """Check whether code changes include matching living-doc updates or a valid Doc-Impact escape hatch."""
    changed_set = {path.strip().lstrip("./") for path in changed_files if path.strip()}
    impacts = compute_impacted_docs(list(changed_set), repository_root)
    escape_match = ESCAPE_HATCH_RE.search(pr_context_text or "")
    escape_reason = escape_match.group(1).strip() if escape_match else None

    missing_domains: list[dict[str, Any]] = []
    satisfied_domains: list[dict[str, Any]] = []
    for domain_name, detail in impacts.items():
        candidate_docs = detail["candidate_docs"]
        updated_docs = sorted(doc for doc in candidate_docs if doc in changed_set)
        record = {
            "domain": domain_name,
            "code_files": detail["code_files"],
            "candidate_docs": candidate_docs,
            "updated_docs": updated_docs,
        }
        if updated_docs:
            satisfied_domains.append(record)
        else:
            missing_domains.append(record)

    verdict = "FAIL" if (missing_domains and not escape_reason) else "PASS"
    return {
        "verdict": verdict,
        "escape_hatch_reason": escape_reason,
        "impacted_domains_count": len(impacts),
        "satisfied_domains": satisfied_domains,
        "missing_domains": missing_domains,
    }


def collect_git_diff_files(repository_root: Path, base_ref: str) -> list[str]:
    """Collect changed file paths between base_ref...HEAD using git diff."""
    process = subprocess.run(
        ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
        cwd=str(repository_root),
        capture_output=True,
        text=True,
        check=False,
    )
    if process.returncode != 0:
        raise RuntimeError(f"git diff failed for base_ref '{base_ref}': {process.stderr.strip()}")
    return [line.strip() for line in process.stdout.splitlines() if line.strip()]


def collect_git_commit_messages(repository_root: Path, base_ref: str) -> str:
    """Collect commit messages in base_ref..HEAD to detect Doc-Impact escape hatches."""
    process = subprocess.run(
        ["git", "log", "--format=%B", f"{base_ref}..HEAD"],
        cwd=str(repository_root),
        capture_output=True,
        text=True,
        check=False,
    )
    return process.stdout if process.returncode == 0 else ""


def _parse_cli_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Code-as-SSOT living-doc reference and PR co-change impact guard.")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--check-refs", action="store_true", help="Validate backtick paths and relative links")
    parser.add_argument("--check-pr-impact", action="store_true", help="Enforce living-doc co-change on code diffs")
    parser.add_argument("--suggest", action="store_true", help="Suggest impacted living docs without failing")
    parser.add_argument("--base-ref", type=str, default=None, help="Git base ref for diff (e.g. origin/main)")
    parser.add_argument("--changed-file", action="append", default=[], help="Explicit changed file path(s)")
    parser.add_argument("--pr-body-file", type=Path, default=None, help="Optional PR body text file")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    return parser.parse_args(argv)


def _print_text_report(report: dict[str, Any]) -> None:
    print(f"[CODE-DOC SSOT GUARD {report['verdict']}]")
    ref_section = report.get("reference_audit")
    if ref_section:
        print(f"  refs: {ref_section['verdict']} (findings={ref_section['findings_count']})")
        for item in ref_section["findings"][:25]:
            print(f"    - {item['code']} {item['doc_path']}:{item['line_number']} -> {item['reference']}", file=sys.stderr)
    pr_section = report.get("pr_impact")
    if pr_section:
        print(
            f"  pr_impact: {pr_section['verdict']} "
            f"(impacted={pr_section['impacted_domains_count']}, missing={len(pr_section['missing_domains'])})"
        )
        for item in pr_section["missing_domains"]:
            print(
                f"    - domain={item['domain']} code={item['code_files'][:3]} -> "
                f"update one of: {', '.join(item['candidate_docs'][:4])}",
                file=sys.stderr,
            )


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for living-doc reference audit and PR co-change impact checks."""
    args = _parse_cli_args(argv)
    repository_root = args.repo_root.resolve()
    run_refs = args.check_refs or (not args.check_pr_impact and not args.suggest)

    report: dict[str, Any] = {"verdict": "PASS"}
    exit_code = 0

    if run_refs:
        ref_findings = audit_living_doc_references(repository_root)
        report["reference_audit"] = {
            "verdict": "PASS" if not ref_findings else "FAIL",
            "findings_count": len(ref_findings),
            "findings": [
                {
                    "code": item.code,
                    "doc_path": item.doc_path,
                    "line_number": item.line_number,
                    "reference": item.reference,
                    "detail": item.detail,
                }
                for item in ref_findings
            ],
        }
        if ref_findings:
            report["verdict"] = "FAIL"
            exit_code = 1

    if args.check_pr_impact or args.suggest:
        changed_files = list(args.changed_file)
        pr_context_parts: list[str] = [os.environ.get("PR_BODY", "")]
        if args.pr_body_file is not None and args.pr_body_file.is_file():
            pr_context_parts.append(args.pr_body_file.read_text(encoding="utf-8"))
        if args.base_ref:
            changed_files.extend(collect_git_diff_files(repository_root, args.base_ref))
            pr_context_parts.append(collect_git_commit_messages(repository_root, args.base_ref))

        impact_result = evaluate_pr_doc_impact(
            changed_files,
            repository_root,
            pr_context_text="\n".join(pr_context_parts),
        )
        report["pr_impact"] = impact_result
        if args.check_pr_impact and impact_result["verdict"] != "PASS":
            report["verdict"] = "FAIL"
            exit_code = 1

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        _print_text_report(report)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
