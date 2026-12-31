#!/usr/bin/env python3
# ---
# title: references.test_sync_references
# description: 'references/manifest.json 저작권 4등급·NOTICE 귀속·미선언 스냅샷·무단 HTML 스크래핑 차단 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 공개 저장소 참고 자료 허브(references/)의 저작권 4등급 정책, KOGL-Type-1 NOTICE 귀속,
#   미선언 스냅샷 파일 차단, 개인/내부 경로 비유출, 무단 HTML 스크래핑 금지를 반증 테스트로 검증한다.
# [동작] 입력: 실저장소 references/manifest.json 및 임시 저장소 변이 픽스처 ->
#   처리: validate_references_hub, reject_unauthorized_html_scraping, CLI --check/--docs 실행 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest references/test_sync_references.py -v.
# [한계] 오프라인 정합성·정책 차단 검증에 집중하며 원격 URL 생존 여부는 별도 링크 점검으로 분리한다.

"""Unit tests for references/sync_references.py."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

REFERENCES_DIR = Path(__file__).resolve().parent
REPOSITORY_ROOT = REFERENCES_DIR.parent
if str(REFERENCES_DIR) not in sys.path:
    sys.path.insert(0, str(REFERENCES_DIR))

from sync_references import (  # noqa: E402
    LINK_ONLY_FORBIDDEN_SNAPSHOT_TIERS,
    MANIFEST_PATH,
    main,
    reject_unauthorized_html_scraping,
    validate_references_hub,
)


def _create_minimal_reference_workspace(temp_root: Path) -> None:
    """Create minimal NOTICE, books index, and docs README for isolated tests."""
    (temp_root / "NOTICE").write_text(
        "basisbook\nKOGL-Type-1 Attribution: Korea Tourism Organization\n",
        encoding="utf-8",
    )
    (temp_root / "references" / "books").mkdir(parents=True, exist_ok=True)
    (temp_root / "references" / "docs").mkdir(parents=True, exist_ok=True)
    (temp_root / "references" / "books" / "curated-book-list.md").write_text("# Books\n", encoding="utf-8")
    (temp_root / "references" / "docs" / "README.md").write_text("# Docs Index\n", encoding="utf-8")


class TestSyncReferences(unittest.TestCase):
    """Verify references manifest schema, 4-tier copyright hygiene, and scraping block."""

    def test_real_references_hub_passes_check(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(validate_references_hub(REPOSITORY_ROOT, manifest), [])
        self.assertEqual(main(["--check"]), 0)

    def test_blocks_missing_snapshot_and_non_https_url(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        mutated_manifest = copy.deepcopy(manifest)
        mutated_manifest["official_docs"][0]["local_snapshot"] = "references/docs/does-not-exist.md"
        mutated_manifest["official_docs"][0]["url"] = "http://insecure.example"
        errors = validate_references_hub(REPOSITORY_ROOT, mutated_manifest)
        self.assertTrue(any("missing declared local_snapshot" in error for error in errors))
        self.assertTrue(any("must start with https://" in error for error in errors))

    def test_blocks_missing_or_invalid_copyright_tier_and_source_authority(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        mutated_manifest = copy.deepcopy(manifest)
        mutated_manifest["official_docs"][0]["copyright_tier"] = "Unverified-Scraped-Copy"
        mutated_manifest["official_docs"][0]["source_authority"] = ""
        errors = validate_references_hub(REPOSITORY_ROOT, mutated_manifest)
        self.assertTrue(any("MISSING_OR_INVALID_COPYRIGHT_TIER" in error for error in errors))
        self.assertTrue(any("MISSING_SOURCE_AUTHORITY" in error for error in errors))

    def test_blocks_every_forbidden_copyright_tier_from_committing_local_snapshot(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        for forbidden_tier in sorted(LINK_ONLY_FORBIDDEN_SNAPSHOT_TIERS):
            with self.subTest(copyright_tier=forbidden_tier):
                mutated_manifest = copy.deepcopy(manifest)
                mutated_manifest["official_docs"][0]["copyright_tier"] = forbidden_tier
                mutated_manifest["official_docs"][0]["local_snapshot"] = (
                    "references/docs/hotel-operations/usali-12th-and-str-benchmarks.md"
                )
                errors = validate_references_hub(REPOSITORY_ROOT, mutated_manifest)
                self.assertTrue(
                    any("FORBIDDEN_SNAPSHOT_COPYRIGHT_TIER" in error for error in errors),
                    msg=f"Expected FORBIDDEN_SNAPSHOT_COPYRIGHT_TIER for {forbidden_tier}, got {errors}",
                )

    def test_enforces_kogl_notice_attribution_orphan_snapshots_and_path_privacy(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temp_root = Path(temporary_directory)
            _create_minimal_reference_workspace(temp_root)

            kogl_snapshot = temp_root / "references" / "docs" / "kogl-sample.md"
            kogl_snapshot.write_text(
                "# Public Notice\n\n공공누리 제1유형(출처표시): Korea Tourism Organization\n",
                encoding="utf-8",
            )
            valid_manifest = {
                "official_docs": [
                    {
                        "category": "public",
                        "slug": "kogl-sample",
                        "title": "KOGL Type 1 Sample",
                        "url": "https://example.go.kr/kogl",
                        "copyright_tier": "KOGL-Type-1",
                        "source_authority": "Korea Tourism Organization",
                        "notice_attribution": "Korea Tourism Organization",
                        "local_snapshot": "references/docs/kogl-sample.md",
                    }
                ]
            }
            self.assertEqual(validate_references_hub(temp_root, valid_manifest), [])

            # Missing NOTICE attribution fails closed
            missing_notice_manifest = copy.deepcopy(valid_manifest)
            missing_notice_manifest["official_docs"][0]["notice_attribution"] = "Unregistered Agency"
            notice_errors = validate_references_hub(temp_root, missing_notice_manifest)
            self.assertTrue(any("MISSING_KOGL_NOTICE_ATTRIBUTION" in error for error in notice_errors))

            # Undeclared orphan file under references/docs/ fails closed
            orphan_file = temp_root / "references" / "docs" / "sneaky-copy.md"
            orphan_file.write_text("# Copied Text\n", encoding="utf-8")
            orphan_errors = validate_references_hub(temp_root, valid_manifest)
            self.assertTrue(any("UNDECLARED_LOCAL_SNAPSHOT" in error for error in orphan_errors))
            orphan_file.unlink()

            # Private workspace path inside local snapshot fails closed
            kogl_snapshot.write_text(
                "# Public Notice\n\n공공누리 제1유형\n원본: ~/githubs/freeride/private/book.pdf\n",
                encoding="utf-8",
            )
            leak_errors = validate_references_hub(temp_root, valid_manifest)
            self.assertTrue(any("PRIVATE_WORKSPACE_PATH_LEAK" in error for error in leak_errors))

    def test_blocks_unauthorized_html_scraping_via_docs_flag(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        blocked_items = reject_unauthorized_html_scraping(manifest)
        self.assertEqual(len(blocked_items), 1)
        self.assertEqual(blocked_items[0]["code"], "SCRAPING_FORBIDDEN_BY_COPYRIGHT_POLICY")
        self.assertEqual(main(["--docs"]), 1)


if __name__ == "__main__":
    unittest.main()
