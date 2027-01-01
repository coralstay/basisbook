#!/usr/bin/env python3
# ---
# title: scripts.manage_local_launchagent
# description: '로컬 전용(127.0.0.1:8000) basisbook SQLite FastAPI 서버용 옵트인 macOS LaunchAgent 생성·설치·제거·상태 점검 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 사용자가 macOS 재부팅 후에도 수동으로 uvicorn을 띄우지 않고 http://127.0.0.1:8000/hub에
#   즉시 접속하길 원할 때만 안전하게 선택(opt-in) 설치할 수 있는 표준 LaunchAgent 관리 도구가 필요하다.
# [동작] 입력: print | status | install | uninstall 서브커맨드와 루프백 호스트/포트 옵션 ->
#   처리: 비-루프백 바인딩을 fail-closed로 차단하고 plistlib으로 표준 macOS plist XML을 생성하며,
#   install/uninstall 시 0600 권한으로 ~/Library/LaunchAgents/에 기록 및 launchctl 제어 ->
#   출력: plist XML 또는 JSON/텍스트 상태 보고서.
# [확인] scripts/test_manage_local_launchagent.py에서 plist 생성·루프백 강제·임시 경로 설치/제거 검증.
# [한계] macOS launchd 전용 도구이며 리눅스 systemd는 다루지 않는다. 테스트·CI에서는 자동 설치하지 않는다.

"""Opt-in macOS LaunchAgent helper binding basisbook strictly to localhost (127.0.0.1)."""

from __future__ import annotations

import argparse
import json
import os
import plistlib
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_AGENT_LABEL = "com.coralstay.basisbook.local"
DEFAULT_PLIST_PATH = Path.home() / "Library" / "LaunchAgents" / f"{DEFAULT_AGENT_LABEL}.plist"
DEFAULT_LOG_DIR = Path.home() / "Library" / "Logs" / "basisbook"
LOOPBACK_HOSTS: frozenset[str] = frozenset({"127.0.0.1", "localhost", "::1"})


def build_launchagent_payload(
    *,
    repository_root: Path,
    python_executable: Path,
    host: str = "127.0.0.1",
    port: int = 8000,
    log_dir: Path = DEFAULT_LOG_DIR,
    label: str = DEFAULT_AGENT_LABEL,
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Construct a macOS LaunchAgent plist dictionary strictly enforcing loopback host binding."""
    normalized_host = host.strip().lower()
    if normalized_host not in LOOPBACK_HOSTS:
        raise ValueError(
            f"LaunchAgent refuses non-loopback host '{host}'; only {sorted(LOOPBACK_HOSTS)} are permitted."
        )
    if not (1024 <= port <= 65535):
        raise ValueError(f"LaunchAgent port must be an unprivileged port in 1024..65535, got {port}")

    environment_vars: dict[str, str] = {
        "PYTHONPATH": str((repository_root / "src").resolve()),
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    if db_path is not None:
        environment_vars["BASISBOOK_DB_PATH"] = str(db_path.expanduser().resolve())

    return {
        "Label": label,
        "ProgramArguments": [
            str(python_executable),
            "-B",
            "-m",
            "basisbook.cli",
            "serve",
            "--host",
            normalized_host,
            "--port",
            str(port),
        ],
        "WorkingDirectory": str(repository_root.resolve()),
        "EnvironmentVariables": environment_vars,
        "RunAtLoad": True,
        "KeepAlive": {"SuccessfulExit": False},
        "StandardOutPath": str(log_dir / "local-server.stdout.log"),
        "StandardErrorPath": str(log_dir / "local-server.stderr.log"),
        "ProcessType": "Background",
    }


def render_launchagent_xml(payload: dict[str, Any]) -> str:
    """Serialize plist payload as canonical UTF-8 XML."""
    return plistlib.dumps(payload, fmt=plistlib.FMT_XML, sort_keys=True).decode("utf-8")


def _default_python_executable(repository_root: Path) -> Path:
    venv_python = repository_root / ".venv" / "bin" / "python3"
    if venv_python.exists():
        return venv_python
    return Path(sys.executable)


def _run_launchctl(arguments: Sequence[str]) -> tuple[int, str, str]:
    launchctl_bin = shutil.which("launchctl")
    if launchctl_bin is None:
        return 127, "", "launchctl binary not found (non-macOS environment)"
    completed = subprocess.run(
        [launchctl_bin, *arguments],
        capture_output=True,
        text=True,
        check=False,
    )
    return completed.returncode, completed.stdout.strip(), completed.stderr.strip()


def install_launchagent(
    *,
    plist_path: Path,
    payload: dict[str, Any],
    log_dir: Path,
    load_agent: bool = True,
) -> dict[str, Any]:
    """Write 0600 LaunchAgent plist and optionally bootstrap it via launchctl."""
    plist_path.parent.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(log_dir, 0o700)

    xml_bytes = plistlib.dumps(payload, fmt=plistlib.FMT_XML, sort_keys=True)
    plist_path.write_bytes(xml_bytes)
    os.chmod(plist_path, 0o600)

    launchctl_status = "skipped"
    if load_agent:
        domain_target = f"gui/{os.getuid()}"
        _run_launchctl(["bootout", f"{domain_target}/{payload['Label']}"])
        code, _stdout, stderr = _run_launchctl(["bootstrap", domain_target, str(plist_path)])
        launchctl_status = "loaded" if code == 0 else f"bootstrap_failed:{stderr}"

    return {
        "action": "install",
        "label": payload["Label"],
        "plist_path": str(plist_path),
        "launchctl": launchctl_status,
    }


def uninstall_launchagent(*, plist_path: Path, label: str, unload_agent: bool = True) -> dict[str, Any]:
    """Unload and remove the local LaunchAgent plist cleanly."""
    launchctl_status = "skipped"
    if unload_agent:
        domain_target = f"gui/{os.getuid()}"
        code, _stdout, stderr = _run_launchctl(["bootout", f"{domain_target}/{label}"])
        launchctl_status = "unloaded" if code == 0 else f"not_loaded_or_failed:{stderr}"
    removed = False
    if plist_path.is_file():
        plist_path.unlink()
        removed = True
    return {
        "action": "uninstall",
        "label": label,
        "plist_path": str(plist_path),
        "removed_plist": removed,
        "launchctl": launchctl_status,
    }


def inspect_launchagent_status(*, plist_path: Path, label: str) -> dict[str, Any]:
    """Inspect whether the local LaunchAgent plist is installed and currently loaded."""
    installed = plist_path.is_file()
    loaded = False
    if shutil.which("launchctl"):
        code, _stdout, _stderr = _run_launchctl(["print", f"gui/{os.getuid()}/{label}"])
        loaded = code == 0
    return {
        "action": "status",
        "label": label,
        "plist_path": str(plist_path),
        "installed": installed,
        "loaded": loaded,
    }


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Manage opt-in macOS LaunchAgent for local basisbook server.")
    parser.add_argument("action", choices=("print", "status", "install", "uninstall"))
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--python", type=Path, default=None)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--plist-path", type=Path, default=DEFAULT_PLIST_PATH)
    parser.add_argument("--log-dir", type=Path, default=DEFAULT_LOG_DIR)
    parser.add_argument("--db-path", type=Path, default=None)
    parser.add_argument("--no-launchctl", action="store_true", help="Write/remove plist without calling launchctl")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    parsed_args = parse_args(argv)
    repository_root = parsed_args.repo_root.resolve()
    python_exec = parsed_args.python or _default_python_executable(repository_root)

    if parsed_args.action == "status":
        print(json.dumps(inspect_launchagent_status(plist_path=parsed_args.plist_path, label=DEFAULT_AGENT_LABEL), indent=2))
        return 0
    if parsed_args.action == "uninstall":
        result = uninstall_launchagent(
            plist_path=parsed_args.plist_path,
            label=DEFAULT_AGENT_LABEL,
            unload_agent=not parsed_args.no_launchctl,
        )
        print(json.dumps(result, indent=2))
        return 0

    payload = build_launchagent_payload(
        repository_root=repository_root,
        python_executable=python_exec,
        host=parsed_args.host,
        port=parsed_args.port,
        log_dir=parsed_args.log_dir,
        db_path=parsed_args.db_path,
    )
    if parsed_args.action == "print":
        print(render_launchagent_xml(payload))
        return 0

    result = install_launchagent(
        plist_path=parsed_args.plist_path,
        payload=payload,
        log_dir=parsed_args.log_dir,
        load_agent=not parsed_args.no_launchctl,
    )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
