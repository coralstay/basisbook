#!/usr/bin/env python3
# ---
# title: references.sync_references
# description: 'references/manifest.json 정본 검증, 공식 문서 스냅샷 수집, 보유 도서 목록 및 로컬 스냅샷 무결성 검사 CLI'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 참고한 도서·공표 단가·공식 문서의 매니페스트(manifest.json)와 로컬 스냅샷이 코드 변경 과정에서
#   깨지거나 로컬 계정 절대 경로가 유출되지 않도록 단일 CLI로 검증·동기화한다.
# [동작] 입력: --check [--json] | --docs [--only-missing] ->
#   처리: manifest.json 스키마·로컬 스냅샷 파일 실존·curated-book-list.md 경로 비유출 검증 또는 공식 문서 수집 ->
#   출력: 텍스트/JSON 보고서 및 종료 코드(0 PASS, 1 FAIL).
# [확인] python3 -B references/sync_references.py --check --json 및 references/test_sync_references.py.
# [한계] --docs 원격 수집은 외부 네트워크 접근과 대상 사이트의 HTML 구조에 의존한다.

"""Offline integrity verifier and official-doc snapshot synchronizer for basisbook/references."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tempfile
import urllib.error
import urllib.request
from collections.abc import Mapping, Sequence
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

REFERENCES_ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = REFERENCES_ROOT.parent
MANIFEST_PATH = REFERENCES_ROOT / "manifest.json"
BOOKS_LIST_PATH = REFERENCES_ROOT / "books" / "curated-book-list.md"
DOCS_SNAPSHOT_DIR = REFERENCES_ROOT / "docs"
_HOME_PATH_RE = re.compile(r"/(?:Users|home)/[A-Za-z0-9][A-Za-z0-9._-]*")


class _SimpleHtmlTextExtractor(HTMLParser):
    _SKIP_TAGS = frozenset({"script", "style", "noscript", "svg", "nav", "footer", "header"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self.chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in self._SKIP_TAGS:
            self._skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in self._SKIP_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0:
            cleaned = data.strip()
            if cleaned:
                self.chunks.append(cleaned)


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


def validate_references_hub(repository_root: Path, manifest: Mapping[str, Any]) -> list[str]:
    """Validate manifest entries, local snapshots, and absence of local home path leaks."""
    errors: list[str] = []
    official_docs = manifest.get("official_docs", [])
    if not isinstance(official_docs, list) or not official_docs:
        errors.append("manifest.official_docs must be a non-empty list")
    else:
        seen_slugs: set[str] = set()
        for doc_entry in official_docs:
            slug = str(doc_entry.get("slug", ""))
            if not slug or slug in seen_slugs:
                errors.append(f"Invalid or duplicate official_doc slug: {slug}")
            seen_slugs.add(slug)
            if not str(doc_entry.get("url", "")).startswith("https://"):
                errors.append(f"[{slug}] official_doc url must start with https://")
            local_snapshot = str(doc_entry.get("local_snapshot", "")).strip()
            if local_snapshot and not (repository_root / local_snapshot).is_file():
                errors.append(f"[{slug}] missing declared local_snapshot: {local_snapshot}")

    books_path = repository_root / "references" / "books" / "curated-book-list.md"
    if not books_path.is_file():
        errors.append("Missing references/books/curated-book-list.md")
    else:
        books_text = books_path.read_text(encoding="utf-8")
        if _HOME_PATH_RE.search(books_text):
            errors.append("Local home path leaked inside references/books/curated-book-list.md")

    docs_readme = repository_root / "references" / "docs" / "README.md"
    if not docs_readme.is_file():
        errors.append("Missing references/docs/README.md")
    return errors


def fetch_doc_snapshots(manifest: Mapping[str, Any], only_missing: bool) -> list[dict[str, Any]]:
    """Download official documentation pages declared in manifest.json into references/docs/."""
    results: list[dict[str, Any]] = []
    for doc_entry in manifest.get("official_docs", []):
        category = str(doc_entry["category"])
        slug = str(doc_entry["slug"])
        target_path = DOCS_SNAPSHOT_DIR / category / f"{slug}.md"
        if only_missing and target_path.is_file():
            results.append({"slug": slug, "status": "SKIPPED_EXISTS", "path": str(target_path.relative_to(REPOSITORY_ROOT))})
            continue
        request = urllib.request.Request(
            str(doc_entry["url"]),
            headers={"User-Agent": "basisbook-reference-sync/1.0"},
        )
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                raw_bytes = response.read()
            extractor = _SimpleHtmlTextExtractor()
            extractor.feed(raw_bytes.decode("utf-8", errors="ignore"))
            digest = hashlib.sha256(raw_bytes).hexdigest()
            body = "\n\n".join(extractor.chunks)[:200000]
            content = f"# {doc_entry['title']}\n\n- URL: {doc_entry['url']}\n- SHA-256: `{digest}`\n\n{body}\n"
            _atomic_write_text(target_path, content)
            results.append({"slug": slug, "status": "FETCHED", "sha256": digest})
        except (urllib.error.URLError, TimeoutError, OSError) as fetch_error:
            results.append({"slug": slug, "status": "FAILED", "error": str(fetch_error)})
    return results


def main(argv: Sequence[str] | None = None) -> int:
    """Validate or synchronize basisbook/references from manifest.json."""
    parser = argparse.ArgumentParser(description="Validate or sync basisbook references hub.")
    parser.add_argument("--check", action="store_true", help="Validate manifest, local snapshots, and privacy")
    parser.add_argument("--docs", action="store_true", help="Fetch official doc snapshots over HTTPS")
    parser.add_argument("--only-missing", action="store_true", help="Skip already-existing snapshots during --docs")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    parsed_args = parser.parse_args(argv)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    errors = validate_references_hub(REPOSITORY_ROOT, manifest)
    fetched_items: list[dict[str, Any]] = []
    if parsed_args.docs and not errors:
        fetched_items = fetch_doc_snapshots(manifest, only_missing=parsed_args.only_missing)

    verdict = "PASS" if not errors else "FAIL"
    payload = {
        "schema_version": 1,
        "tool": "basisbook-references-sync",
        "command": "docs" if parsed_args.docs else "check",
        "verdict": verdict,
        "summary": {
            "official_docs": len(manifest.get("official_docs", [])),
            "oss_repos": len(manifest.get("oss_repos", [])),
            "errors": len(errors),
            "fetched": len(fetched_items),
        },
        "items": [{"code": "REF_ERROR", "message": message} for message in errors] + fetched_items,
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
