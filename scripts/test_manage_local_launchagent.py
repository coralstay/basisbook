#!/usr/bin/env python3
# ---
# title: scripts.test_manage_local_launchagent
# description: '로컬 전용 macOS LaunchAgent 도우미(manage_local_launchagent) 루프백 강제·plist 생성·임시 설치/제거 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] LaunchAgent 도우미가 비-루프백 호스트(0.0.0.0) 노출을 차단하고, 0600 권한 plist 생성 및
#   격리된 임시 경로 설치·제거를 안전하게 수행하는지 사용자 홈 디렉터리를 건드리지 않고 검증해야 한다.
# [동작] 입력: 임시 디렉터리 경로와 호스트·포트 매개변수 ->
#   처리: build_launchagent_payload, render_launchagent_xml, install/uninstall(--no-launchctl) 실행 ->
#   출력: XML 파싱 결과, 권한 비트(0600), 비-루프백 ValueError 차단 단언.
# [확인] PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_manage_local_launchagent.py -v.
# [한계] 실제 macOS launchctl bootstrap 시스템 호출은 사용자가 opt-in으로 설치할 때만 실행된다.

"""Unit tests for the opt-in local-only macOS LaunchAgent manager."""

from __future__ import annotations

import plistlib
import stat
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
REPOSITORY_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from manage_local_launchagent import (  # noqa: E402
    DEFAULT_AGENT_LABEL,
    build_launchagent_payload,
    install_launchagent,
    render_launchagent_xml,
    uninstall_launchagent,
)


class TestManageLocalLaunchAgent(unittest.TestCase):
    """Verify loopback enforcement and safe plist lifecycle without touching user LaunchAgents."""

    def test_rejects_non_loopback_hosts_and_privileged_ports(self) -> None:
        with self.assertRaises(ValueError):
            build_launchagent_payload(
                repository_root=REPOSITORY_ROOT,
                python_executable=Path("/usr/bin/python3"),
                host="0.0.0.0",
                port=8000,
            )
        with self.assertRaises(ValueError):
            build_launchagent_payload(
                repository_root=REPOSITORY_ROOT,
                python_executable=Path("/usr/bin/python3"),
                host="127.0.0.1",
                port=80,
            )

    def test_install_render_and_uninstall_in_isolated_temp_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            plist_path = temp_root / "LaunchAgents" / f"{DEFAULT_AGENT_LABEL}.plist"
            log_dir = temp_root / "Logs"
            db_path = temp_root / "basisbook.db"

            payload = build_launchagent_payload(
                repository_root=REPOSITORY_ROOT,
                python_executable=Path("/usr/bin/python3"),
                host="127.0.0.1",
                port=8011,
                log_dir=log_dir,
                db_path=db_path,
            )
            xml_text = render_launchagent_xml(payload)
            reparsed = plistlib.loads(xml_text.encode("utf-8"))
            self.assertEqual(reparsed["Label"], DEFAULT_AGENT_LABEL)
            self.assertIn("127.0.0.1", reparsed["ProgramArguments"])
            self.assertIn("8011", reparsed["ProgramArguments"])
            self.assertEqual(reparsed["EnvironmentVariables"]["BASISBOOK_DB_PATH"], str(db_path.resolve()))

            install_result = install_launchagent(
                plist_path=plist_path,
                payload=payload,
                log_dir=log_dir,
                load_agent=False,
            )
            self.assertEqual(install_result["launchctl"], "skipped")
            self.assertTrue(plist_path.is_file())
            self.assertEqual(stat.S_IMODE(plist_path.stat().st_mode), 0o600)
            self.assertEqual(stat.S_IMODE(log_dir.stat().st_mode), 0o700)

            uninstall_result = uninstall_launchagent(
                plist_path=plist_path,
                label=DEFAULT_AGENT_LABEL,
                unload_agent=False,
            )
            self.assertTrue(uninstall_result["removed_plist"])
            self.assertFalse(plist_path.exists())


if __name__ == "__main__":
    unittest.main()
