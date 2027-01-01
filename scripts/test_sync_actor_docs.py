#!/usr/bin/env python3
# ---
# title: scripts.test_sync_actor_docs
# description: '17대 액터별 핸드북 자동 생성·드리프트 검증기(scripts/sync_actor_docs.py) 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-02'
# updated_date: '2027-01-02'
# ---
# [왜] 17개 비즈니스·운영 액터(A01~A17) 각각의 핸드북이 유즈케이스·슬라이스 정본과 1:1 일치하고
#   수동 변조나 미선언 고아 파일 유입을 확실히 차단하는지 단위 테스트로 검증한다.
# [동작] 입력: 실저장소 docs/specs/actors/ 및 임시 복사 픽스처 ->
#   처리: build_actor_records 17개 완결성, 실저장소 verify_actor_docs PASS, 드리프트·고아 파일 차단 검증 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_sync_actor_docs.py -v.
# [한계] 생성 마크다운 내부 상대 링크의 실존 여부는 scripts/code_doc_impact_guard.py --check-refs가 교차 검증한다.

"""Unit tests for the 17-actor handbook generator and drift checker."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from sync_actor_docs import (  # noqa: E402
    ACTORS_DIR_REL,
    BIZ_CATALOG_REL,
    OPS_CATALOG_REL,
    SLICE_CATALOG_REL,
    build_actor_records,
    sync_actor_docs,
    verify_actor_docs,
)


class TestSyncActorDocs(unittest.TestCase):
    """Verify 17-actor coverage, real repository parity, and drift/orphan rejection."""

    def test_all_17_actors_have_profiles_and_use_cases(self) -> None:
        records = build_actor_records(REPOSITORY_ROOT)
        self.assertEqual(len(records), 17)
        actor_ids = [item["id"] for item in records]
        self.assertEqual(actor_ids, [f"A{idx:02d}" for idx in range(1, 18)])
        total_ucs = sum(len(item["use_cases"]) for item in records)
        self.assertEqual(total_ucs, 77)
        for item in records:
            self.assertIn(item["jwt_role"], {"shop", "ops", "partner", "audit", "admin"})
            self.assertTrue(item["prohibited_boundaries"])

    def test_real_repository_passes_actor_docs_check(self) -> None:
        report = verify_actor_docs(REPOSITORY_ROOT)
        self.assertEqual(report["verdict"], "PASS", report["findings"])
        self.assertEqual(report["actors"], 17)
        self.assertEqual(report["files_total"], 18)

    def test_detects_drift_and_orphan_files_in_temp_workspace(self) -> None:
        with tempfile.TemporaryDirectory(prefix="basisbook-actors-test-") as temp_dir:
            temp_root = Path(temp_dir)
            for rel_path in (BIZ_CATALOG_REL, OPS_CATALOG_REL, SLICE_CATALOG_REL):
                dest = temp_root / rel_path
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(REPOSITORY_ROOT / rel_path, dest)

            sync_result = sync_actor_docs(temp_root)
            self.assertEqual(sync_result["verdict"], "PASS")
            self.assertEqual(verify_actor_docs(temp_root)["verdict"], "PASS")

            tampered_doc = temp_root / ACTORS_DIR_REL / "a01-procurement-and-rooms.md"
            tampered_doc.write_text("# tampered\n", encoding="utf-8")
            orphan_doc = temp_root / ACTORS_DIR_REL / "stray-actor.md"
            orphan_doc.write_text("# orphan\n", encoding="utf-8")

            failed_report = verify_actor_docs(temp_root)
            self.assertEqual(failed_report["verdict"], "FAIL")
            codes = {item["code"] for item in failed_report["findings"]}
            self.assertIn("ACTOR_DOC_DRIFT", codes)
            self.assertIn("ORPHAN_ACTOR_DOC", codes)


if __name__ == "__main__":
    unittest.main()
