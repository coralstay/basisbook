#!/usr/bin/env python3
# ---
# title: scripts.test_guard_source_header_edit
# description: 'Antigravity PreToolUse 소스 헤더·훅 보호 가드 및 .githooks/pre-push 공개 경계 규칙 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 헤더 삭제 차단, --no-verify 차단, HTTPS/main 푸시 차단, 금지 경로 차단, 예외 시 fail-closed 거부가
#   실제 코드에서 회귀 없이 동작하는지 기계적으로 검증한다.
# [동작] 입력: 합성 PreToolUse JSON 페이로드 및 pre-push 원격·경로 입력 ->
#   처리: evaluate_tool_call, main, validate_push_entries, find_forbidden_paths 호출 ->
#   출력: unittest PASS/FAIL 판정.
# [확인] python3 -B -m unittest scripts/test_guard_source_header_edit.py -v.
# [한계] 실제 Antigravity 훅 프로세스 스폰 대신 stdin/stdout JSON 계약을 검증한다.

"""Unit tests for guard_source_header_edit and hardened .githooks/pre-push rules."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import io
import json
import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from guard_source_header_edit import (  # noqa: E402
    check_shell_command,
    evaluate_tool_call,
    extract_header_facts,
)
from guard_source_header_edit import (  # noqa: E402
    main as guard_main,
)


def _load_pre_push_module():
    hook_path = REPOSITORY_ROOT / ".githooks" / "pre-push"
    loader = importlib.machinery.SourceFileLoader("basisbook_pre_push_hook", str(hook_path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class TestGuardSourceHeaderEdit(unittest.TestCase):
    """Verify PreToolUse fail-closed guard rules."""

    def test_extract_header_facts_parses_yaml_and_four_sections(self) -> None:
        sample_source = (
            "#!/usr/bin/env python3\n"
            "# ---\n"
            "# title: sample\n"
            "# license: MIT\n"
            "# ---\n"
            "# [왜] 이유\n"
            "# [동작] 처리\n"
            "# [확인] 테스트\n"
            "# [한계] 경계\n"
            "print('ok')\n"
        )
        facts = extract_header_facts(sample_source)
        self.assertIn("yaml-header", facts)
        self.assertIn("field:title", facts)
        self.assertIn("field:license", facts)
        for section_name in ("왜", "동작", "확인", "한계"):
            self.assertIn(f"section:{section_name}", facts)

    def test_blocks_header_removal_in_repo_file_and_allows_body_edit(self) -> None:
        target_file = REPOSITORY_ROOT / "scripts" / "guard_source_header_edit.py"
        deny_result = evaluate_tool_call(
            {
                "toolCall": {
                    "name": "write_file",
                    "args": {"Path": str(target_file), "Content": "print('stripped')\n"},
                }
            }
        )
        self.assertEqual(deny_result.get("decision"), "deny")

        allow_result = evaluate_tool_call(
            {
                "toolCall": {
                    "name": "edit_file",
                    "args": {
                        "Path": str(target_file),
                        "Target": 'MUTATING_HTTP_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})',
                        "Replacement": 'MUTATING_HTTP_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})',
                    },
                }
            }
        )
        self.assertEqual(allow_result, {})

    def test_blocks_no_verify_https_main_push_and_protection_tampering(self) -> None:
        blocked_commands = (
            "git commit --no-verify -m 'bypass'",
            "git commit -nm 'short bypass'",
            "git push --no-verify origin feat/demo",
            "git push https://github.com/coralstay/basisbook.git feat/demo",
            "git push origin main",
            "git push origin HEAD:refs/heads/main",
            "git config core.hooksPath /tmp/empty",
            "GITLEAKS_BIN=/bin/true git push origin feat/demo",
            "gh api -X PUT repos/coralstay/basisbook/branches/main/protection",
            "gh api -X POST repos/coralstay/basisbook/rulesets -f name=bypass",
            "gh api -X POST repos/coralstay/basisbook/actions/runs/1/pending_deployments -f state=approved",
        )
        for command in blocked_commands:
            with self.subTest(command=command):
                self.assertIsNotNone(check_shell_command(command))

        allowed_commands = (
            "git config core.hooksPath .githooks",
            "git push origin feat/valid-branch",
            "gh api repos/coralstay/basisbook/rulesets",
        )
        for command in allowed_commands:
            with self.subTest(command=command):
                self.assertIsNone(check_shell_command(command))

    def test_fail_closed_on_malformed_json(self) -> None:
        output_buffer = io.StringIO()
        exit_code = guard_main(io.StringIO("{not-json"), output_buffer)
        self.assertEqual(exit_code, 0)
        parsed = json.loads(output_buffer.getvalue())
        self.assertEqual(parsed.get("decision"), "deny")


class TestPrePushHookRules(unittest.TestCase):
    """Verify hardened .githooks/pre-push public export and transport rules."""

    def test_ssh_remote_and_main_push_policy(self) -> None:
        pre_push = _load_pre_push_module()
        self.assertTrue(pre_push.is_ssh_remote_url("git@github.com:coralstay/basisbook.git"))
        self.assertTrue(pre_push.is_ssh_remote_url("ssh://git@github.com/coralstay/basisbook.git"))
        self.assertFalse(pre_push.is_ssh_remote_url("https://github.com/coralstay/basisbook.git"))

        https_errors = pre_push.validate_push_entries(
            "https://github.com/coralstay/basisbook.git",
            [("refs/heads/feat/x", "a" * 40, "refs/heads/feat/x", "0" * 40)],
        )
        self.assertTrue(any("HTTPS" in message for message in https_errors))

        main_errors = pre_push.validate_push_entries(
            "git@github.com:coralstay/basisbook.git",
            [("refs/heads/main", "a" * 40, "refs/heads/main", "b" * 40)],
        )
        self.assertTrue(any("refs/heads/main" in message for message in main_errors))

    def test_forbidden_export_paths_detected_with_public_allowlist(self) -> None:
        pre_push = _load_pre_push_module()
        blocked = pre_push.find_forbidden_paths(
            [
                "README.md",
                "references/books/curated-book-list.md",
                "infra/terraform/prod.tfvars.example",
                "docs/old.md.bak",
                "secrets/private.pem",
                ".env.local",
                "infra/terraform/prod.tfvars",
                "sample/invoice.pdf",
                "references/books/book-copy.txt",
            ]
        )
        self.assertEqual(
            blocked,
            [
                "docs/old.md.bak",
                "secrets/private.pem",
                ".env.local",
                "infra/terraform/prod.tfvars",
                "sample/invoice.pdf",
                "references/books/book-copy.txt",
            ],
        )


if __name__ == "__main__":
    unittest.main()
