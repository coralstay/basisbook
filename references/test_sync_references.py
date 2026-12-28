#!/usr/bin/env python3
# ---
# title: references.test_sync_references
# description: 'references/manifest.json 정본 검증·로컬 스냅샷 실존·홈 경로 비유출 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 참고 자료 허브(references/)의 매니페스트 스키마, 로컬 공표 기준 스냅샷 실존, 개인 홈 경로 비유출을 자동 검증한다.
# [동작] 입력: 실저장소 references/manifest.json 및 변이 픽스처 ->
#   처리: validate_references_hub 및 CLI --check 실행 -> 출력: unittest PASS/FAIL 판정.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest references/test_sync_references.py -v.
# [한계] 오프라인 정합성 검증만 수행하며 원격 HTTPS 수집은 별도 네트워크 환경에서 실행한다.

"""Unit tests for references/sync_references.py."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

REFERENCES_DIR = Path(__file__).resolve().parent
REPOSITORY_ROOT = REFERENCES_DIR.parent
if str(REFERENCES_DIR) not in sys.path:
    sys.path.insert(0, str(REFERENCES_DIR))

from sync_references import MANIFEST_PATH, main, validate_references_hub  # noqa: E402


class TestSyncReferences(unittest.TestCase):
    """Verify references manifest schema, snapshot files, and error detection."""

    def test_real_references_hub_passes_check(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(validate_references_hub(REPOSITORY_ROOT, manifest), [])
        self.assertEqual(main(["--check"]), 0)

    def test_blocks_missing_snapshot_and_non_https_url(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        mutated = copy.deepcopy(manifest)
        mutated["official_docs"][0]["local_snapshot"] = "references/docs/does-not-exist.md"
        mutated["official_docs"][0]["url"] = "http://insecure.example"
        errors = validate_references_hub(REPOSITORY_ROOT, mutated)
        self.assertTrue(any("missing declared local_snapshot" in error for error in errors))
        self.assertTrue(any("must start with https://" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
