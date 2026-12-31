#!/usr/bin/env python3
# ---
# title: references.sync_references
# description: 'references/manifest.json 정본·저작권 4등급 위생·미선언 스냅샷·경로 비유출 검증 및 무단 HTML 스크래핑 차단 CLI'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 공개 Apache-2.0 저장소(references/)에 무단 외부 HTML 스크래핑 결과, 공공누리 제2~4유형,
#   민간 DB권·유료 표준 원문, 미선언 로컬 파일, 또는 로컬 사용자 경로가 혼입되는 저작권 침해·라이선스 세탁을 차단한다.
# [동작] 입력: --check [--json] | --docs [--only-missing] ->
#   처리: manifest.json 저작권 4등급·출처 기관·NOTICE 귀속·로컬 스냅샷 실존·양방향 미선언 파일·경로 비유출 검증
#   (--docs 무단 HTML 스크래핑은 ADR-0002 D25에 따라 Fail-Closed 거부) ->
#   출력: 텍스트/JSON 보고서 및 종료 코드(0 PASS, 1 FAIL).
# [확인] python3 -B references/sync_references.py --check --json 및 references/test_sync_references.py.
# [한계] 문서 본문이 실제 원문 저작물과 실질적으로 유사한지 최종 법적 판단은 Pull Request 리뷰로 병행 검증한다.

"""Offline copyright-hygiene verifier and reference hub integrity gate for basisbook/references."""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

REFERENCES_ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = REFERENCES_ROOT.parent
MANIFEST_PATH = REFERENCES_ROOT / "manifest.json"
BOOKS_LIST_PATH = REFERENCES_ROOT / "books" / "curated-book-list.md"
DOCS_SNAPSHOT_DIR = REFERENCES_ROOT / "docs"

ALLOWED_LOCAL_SNAPSHOT_TIERS: frozenset[str] = frozenset({
    "Public-Domain-KR-Copyright-Art7",
    "KOGL-Type-1",
    "Original-Factual-Summary",
})
LINK_ONLY_FORBIDDEN_SNAPSHOT_TIERS: frozenset[str] = frozenset({
    "KOGL-Type-2",
    "KOGL-Type-3",
    "KOGL-Type-4",
    "Private-DB-Rights-Forbidden",
    "Paid-Standard-Forbidden",
    "Link-Only-External",
})
ALL_COPYRIGHT_TIERS: frozenset[str] = ALLOWED_LOCAL_SNAPSHOT_TIERS | LINK_ONLY_FORBIDDEN_SNAPSHOT_TIERS
MAX_ORIGINAL_SUMMARY_BYTES = 25_000

_HOME_PATH_RE = re.compile(r"/(?:Users|home)/[A-Za-z0-9][A-Za-z0-9._-]*")
_PRIVATE_WORKSPACE_PATH_RE = re.compile(r"~/githubs/freeride(?:/|\b)")


def _validate_tier_provenance(
    slug: str,
    copyright_tier: str,
    doc_entry: Mapping[str, Any],
    snapshot_text: str,
    notice_text: str,
) -> list[str]:
    """Validate tier-specific attribution, provenance, and size limits for a local snapshot."""
    errors: list[str] = []
    if copyright_tier == "KOGL-Type-1":
        notice_attribution = str(doc_entry.get("notice_attribution", "")).strip()
        if not notice_attribution or notice_attribution not in notice_text:
            errors.append(
                f"[{slug}] MISSING_KOGL_NOTICE_ATTRIBUTION: KOGL-Type-1 snapshot requires attribution in root NOTICE"
            )
        if "공공누리" not in snapshot_text and "KOGL" not in snapshot_text:
            errors.append(
                f"[{slug}] MISSING_KOGL_HEADER_ATTRIBUTION: KOGL-Type-1 snapshot must state KOGL attribution"
            )
    elif copyright_tier == "Public-Domain-KR-Copyright-Art7":
        if "저작권법 제7조" not in snapshot_text and "Copyright Act" not in snapshot_text:
            errors.append(
                f"[{slug}] MISSING_PUBLIC_DOMAIN_PROVENANCE: Art. 7 snapshot must cite 저작권법 제7조"
            )
    elif copyright_tier == "Original-Factual-Summary":
        snapshot_size_bytes = len(snapshot_text.encode("utf-8"))
        if snapshot_size_bytes > MAX_ORIGINAL_SUMMARY_BYTES:
            errors.append(
                f"[{slug}] ORIGINAL_SUMMARY_SIZE_EXCEEDED: {snapshot_size_bytes} bytes > {MAX_ORIGINAL_SUMMARY_BYTES}"
            )
        if "자체 작성" not in snapshot_text and "복제·배포하지 않으며" not in snapshot_text:
            errors.append(
                f"[{slug}] MISSING_ORIGINAL_SUMMARY_PROVENANCE: summary snapshot must declare non-redistribution provenance"
            )
    return errors


def _validate_snapshot_file_hygiene(
    repository_root: Path,
    slug: str,
    copyright_tier: str,
    local_snapshot: str,
    doc_entry: Mapping[str, Any],
    notice_text: str,
) -> tuple[str | None, list[str]]:
    """Validate path containment, privacy, attribution, and provenance of one local snapshot."""
    errors: list[str] = []
    docs_root = (repository_root / "references" / "docs").resolve()
    normalized_rel = local_snapshot.replace("\\", "/")
    if not normalized_rel.startswith("references/docs/"):
        errors.append(
            f"[{slug}] INVALID_SNAPSHOT_PATH: local_snapshot must stay under references/docs/: {local_snapshot}"
        )
        return None, errors

    candidate_path = (repository_root / normalized_rel).resolve()
    try:
        candidate_path.relative_to(docs_root)
    except ValueError:
        errors.append(f"[{slug}] SNAPSHOT_PATH_TRAVERSAL: {local_snapshot}")
        return None, errors

    if not candidate_path.is_file():
        errors.append(f"[{slug}] missing declared local_snapshot: {local_snapshot}")
        return None, errors

    snapshot_text = candidate_path.read_text(encoding="utf-8")
    if _HOME_PATH_RE.search(snapshot_text):
        errors.append(f"[{slug}] HOME_PATH_LEAK: local home path leaked in {normalized_rel}")
    if _PRIVATE_WORKSPACE_PATH_RE.search(snapshot_text):
        errors.append(
            f"[{slug}] PRIVATE_WORKSPACE_PATH_LEAK: private workspace path leaked in {normalized_rel}"
        )
    errors.extend(_validate_tier_provenance(slug, copyright_tier, doc_entry, snapshot_text, notice_text))
    canonical_rel = candidate_path.relative_to(repository_root.resolve()).as_posix()
    return canonical_rel, errors


def _validate_official_doc_entry(
    repository_root: Path,
    doc_entry: Any,
    seen_slugs: set[str],
    notice_text: str,
) -> tuple[str | None, list[str]]:
    """Validate a single official_docs entry in manifest.json."""
    if not isinstance(doc_entry, Mapping):
        return None, ["manifest.official_docs entries must be JSON objects"]

    errors: list[str] = []
    slug = str(doc_entry.get("slug", "")).strip()
    if not slug or slug in seen_slugs:
        errors.append(f"Invalid or duplicate official_doc slug: {slug}")
    seen_slugs.add(slug)

    if not str(doc_entry.get("url", "")).startswith("https://"):
        errors.append(f"[{slug}] official_doc url must start with https://")

    copyright_tier = str(doc_entry.get("copyright_tier", "")).strip()
    if copyright_tier not in ALL_COPYRIGHT_TIERS:
        errors.append(
            f"[{slug}] MISSING_OR_INVALID_COPYRIGHT_TIER: '{copyright_tier}' not in allowed 4-tier taxonomy"
        )

    source_authority = str(doc_entry.get("source_authority", "")).strip()
    if not source_authority:
        errors.append(f"[{slug}] MISSING_SOURCE_AUTHORITY: official_doc must declare source_authority")

    local_snapshot = str(doc_entry.get("local_snapshot", "")).strip()
    if copyright_tier in LINK_ONLY_FORBIDDEN_SNAPSHOT_TIERS and local_snapshot:
        errors.append(
            f"[{slug}] FORBIDDEN_SNAPSHOT_COPYRIGHT_TIER: tier '{copyright_tier}' is link-only "
            f"and cannot commit local_snapshot '{local_snapshot}'"
        )
        return None, errors

    if not local_snapshot:
        return None, errors

    canonical_rel, snapshot_errors = _validate_snapshot_file_hygiene(
        repository_root=repository_root,
        slug=slug,
        copyright_tier=copyright_tier,
        local_snapshot=local_snapshot,
        doc_entry=doc_entry,
        notice_text=notice_text,
    )
    errors.extend(snapshot_errors)
    return canonical_rel, errors


def _validate_undeclared_snapshots(repository_root: Path, declared_snapshots: set[str]) -> list[str]:
    """Fail-Closed when any file under references/docs/ is omitted from manifest.json."""
    docs_dir = repository_root / "references" / "docs"
    if not docs_dir.is_dir():
        return []
    errors: list[str] = []
    resolved_root = repository_root.resolve()
    for existing_file in sorted(docs_dir.rglob("*")):
        if not existing_file.is_file() or existing_file.name.startswith("."):
            continue
        rel_posix = existing_file.resolve().relative_to(resolved_root).as_posix()
        if rel_posix != "references/docs/README.md" and rel_posix not in declared_snapshots:
            errors.append(
                f"UNDECLARED_LOCAL_SNAPSHOT: {rel_posix} must be declared in references/manifest.json "
                "with an allowed copyright_tier"
            )
    return errors


def _validate_required_index_files(repository_root: Path) -> list[str]:
    """Ensure required index documents exist and do not leak local user home paths."""
    errors: list[str] = []
    required_paths = (
        ("references/docs/README.md", repository_root / "references" / "docs" / "README.md"),
        ("references/books/curated-book-list.md", repository_root / "references" / "books" / "curated-book-list.md"),
    )
    for rel_label, file_path in required_paths:
        if not file_path.is_file():
            errors.append(f"Missing {rel_label}")
        elif _HOME_PATH_RE.search(file_path.read_text(encoding="utf-8")):
            errors.append(f"Local home path leaked inside {rel_label}")
    return errors


def validate_references_hub(repository_root: Path, manifest: Mapping[str, Any]) -> list[str]:
    """Validate manifest entries, 4-tier copyright hygiene, bidirectional snapshots, and path privacy."""
    errors: list[str] = []
    notice_path = repository_root / "NOTICE"
    if not notice_path.is_file():
        errors.append("MISSING_NOTICE_FILE: repository root NOTICE file is required for attribution hygiene")
        notice_text = ""
    else:
        notice_text = notice_path.read_text(encoding="utf-8")

    official_docs = manifest.get("official_docs", [])
    declared_snapshots: set[str] = set()
    if not isinstance(official_docs, list) or not official_docs:
        errors.append("manifest.official_docs must be a non-empty list")
    else:
        seen_slugs: set[str] = set()
        for doc_entry in official_docs:
            canonical_rel, entry_errors = _validate_official_doc_entry(
                repository_root=repository_root,
                doc_entry=doc_entry,
                seen_slugs=seen_slugs,
                notice_text=notice_text,
            )
            errors.extend(entry_errors)
            if canonical_rel is not None:
                declared_snapshots.add(canonical_rel)

    errors.extend(_validate_required_index_files(repository_root))
    errors.extend(_validate_undeclared_snapshots(repository_root, declared_snapshots))
    return errors


def reject_unauthorized_html_scraping(manifest: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Fail-Closed rejection replacing arbitrary external HTML scraping (ADR-0002 D25)."""
    link_only_count = sum(
        1
        for entry in manifest.get("official_docs", [])
        if isinstance(entry, Mapping)
        and str(entry.get("copyright_tier", "")).strip() in LINK_ONLY_FORBIDDEN_SNAPSHOT_TIERS
    )
    return [
        {
            "code": "SCRAPING_FORBIDDEN_BY_COPYRIGHT_POLICY",
            "status": "BLOCKED",
            "link_only_entries": link_only_count,
            "message": (
                "Unauthorized external HTML scraping (--docs) is disabled per ADR-0002 D25. "
                "Register link-only metadata in references/manifest.json, or manually curate "
                "Public-Domain-KR-Copyright-Art7, KOGL-Type-1 (+NOTICE), or Original-Factual-Summary snapshots."
            ),
        }
    ]


def main(argv: Sequence[str] | None = None) -> int:
    """Validate basisbook/references 4-tier copyright hygiene from manifest.json."""
    parser = argparse.ArgumentParser(description="Validate basisbook references hub copyright hygiene.")
    parser.add_argument("--check", action="store_true", help="Validate manifest, 4-tier copyright, and privacy")
    parser.add_argument(
        "--docs",
        action="store_true",
        help="Disabled Fail-Closed flag (unauthorized HTML scraping is blocked per ADR-0002 D25)",
    )
    parser.add_argument("--only-missing", action="store_true", help="Retained for CLI compatibility (unused)")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    parsed_args = parser.parse_args(argv)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    errors = validate_references_hub(REPOSITORY_ROOT, manifest)
    blocked_scraping_items: list[dict[str, Any]] = []
    if parsed_args.docs:
        blocked_scraping_items = reject_unauthorized_html_scraping(manifest)
        errors.append(str(blocked_scraping_items[0]["message"]))

    verdict = "PASS" if not errors else "FAIL"
    payload = {
        "schema_version": 2,
        "tool": "basisbook-references-sync",
        "command": "docs" if parsed_args.docs else "check",
        "verdict": verdict,
        "summary": {
            "official_docs": len(manifest.get("official_docs", [])),
            "oss_repos": len(manifest.get("oss_repos", [])),
            "errors": len(errors),
            "blocked_scraping": len(blocked_scraping_items),
        },
        "items": [{"code": "REF_ERROR", "message": message} for message in errors],
    }
    if parsed_args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"[{verdict}] sync_references: official_docs={payload['summary']['official_docs']}, errors={len(errors)}")
        for message in errors:
            print(f"  - {message}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
