#!/usr/bin/env python3
# ---
# title: scripts.guard_source_header_edit
# description: 'Antigravity PreToolUse 훅: 소스 헤더 YAML 필드·4절([왜][동작][확인][한계]) 삭제 및 --no-verify·비-SSH/main 푸시·보호 규칙 변조 API 호출을 실행 전 차단'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 자동 편집이나 주석 정리 도구가 source-header 4절 헤더를 지우거나 git --no-verify, HTTPS/main 푸시,
#   GitHub 보호 규칙·배포 승인 API 우회 명령을 실행하는 사고를 에이전트 실행 직전에 확정적으로 차단한다.
# [동작] 입력: stdin PreToolUse JSON(toolCall.name·args) ->
#   처리: edit_file·write_file이면 저장소 대상 파일의 수정 전후 헤더 사실 집합 비교,
#   run_command면 훅 우회·core.hooksPath 변경·비-SSH/main 푸시·GitHub 보호 변조 탐지 ->
#   출력: 위반 또는 판정 예외 시 {"decision": "deny", "reason": ...}, 정상 시 {}.
# [확인] python3 -B -m unittest scripts/test_guard_source_header_edit.py -v.
# [한계] run_command 내부에서 직접 파일을 덮어쓰는 우회는 .githooks/pre-commit 및 ci.yml source-header 잡이 보완한다.

"""Fail-closed Antigravity PreToolUse hook protecting source headers, Git hooks, and GitHub protection boundaries."""

from __future__ import annotations

import json
import re
import shlex
import sys
import urllib.parse
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
REQUIRED_SECTIONS: tuple[str, ...] = ("왜", "동작", "확인", "한계")
COMMENT_PREFIXES: tuple[str, ...] = ("//", "#", "--", ";")
HEADER_FIELD_PATTERN = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*:")
SECTION_HEADING_PATTERN = re.compile(r"^\[(" + "|".join(REQUIRED_SECTIONS) + r")\]")
SHELL_SEGMENT_SPLIT_PATTERN = re.compile(r"&&|\|\||[;|&\n]")
SHORT_FLAGS_TAKING_VALUE = frozenset("mFcCtu")
MAIN_BRANCH_REFS = frozenset({"main", "refs/heads/main"})
MUTATING_API_FLAGS = frozenset(
    {
        "-f",
        "-F",
        "--field",
        "--raw-field",
        "--input",
        "-d",
        "--data",
        "--data-raw",
        "--data-binary",
        "--data-urlencode",
        "--json",
        "-T",
        "--upload-file",
    }
)
MUTATING_API_PREFIXES: tuple[str, ...] = (
    "--field=",
    "--raw-field=",
    "--input=",
    "--data=",
    "--data-raw=",
    "--data-binary=",
    "--data-urlencode=",
    "--json=",
    "--upload-file=",
)
MUTATING_HTTP_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def _strip_comment_prefix(raw_line: str, comment_prefix: str) -> str | None:
    stripped_line = raw_line.strip()
    if not comment_prefix:
        return stripped_line
    if stripped_line.startswith(comment_prefix):
        return stripped_line[len(comment_prefix) :].strip()
    return None


def _detect_header_comment_prefix(first_header_line: str) -> str | None:
    stripped_line = first_header_line.strip()
    if stripped_line == "---":
        return ""
    for candidate_prefix in COMMENT_PREFIXES:
        if stripped_line.startswith(candidate_prefix) and stripped_line[len(candidate_prefix) :].strip() == "---":
            return candidate_prefix
    return None


def _extract_yaml_block_facts(
    lines: list[str],
    start_index: int,
    comment_prefix: str,
) -> tuple[set[str], int | None]:
    facts: set[str] = set()
    closing_index: int | None = None
    for line_index in range(start_index + 1, len(lines)):
        body = _strip_comment_prefix(lines[line_index], comment_prefix)
        if body is None:
            break
        if body == "---":
            closing_index = line_index
            break
        field_match = HEADER_FIELD_PATTERN.match(body)
        if field_match:
            facts.add(f"field:{field_match.group(1)}")
    return facts, closing_index


def extract_header_facts(file_text: str | None) -> frozenset[str]:
    """Collect protected YAML frontmatter fields and 4-section markers from a file header."""
    if not file_text:
        return frozenset()
    lines = file_text.splitlines()
    start_index = 1 if lines and lines[0].startswith("#!") else 0
    if start_index >= len(lines):
        return frozenset()
    comment_prefix = _detect_header_comment_prefix(lines[start_index])
    if comment_prefix is None:
        return frozenset()

    facts, closing_index = _extract_yaml_block_facts(lines, start_index, comment_prefix)
    if closing_index is None:
        return frozenset()
    facts.add("yaml-header")

    if comment_prefix:
        for line_index in range(closing_index + 1, len(lines)):
            body = _strip_comment_prefix(lines[line_index], comment_prefix)
            if body is None:
                break
            section_match = SECTION_HEADING_PATTERN.match(body)
            if section_match:
                facts.add(f"section:{section_match.group(1)}")
    return frozenset(facts)


def _read_existing_text(target_path: Path) -> str | None:
    try:
        return target_path.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return None


def _simulate_edit_file(before_text: str, tool_args: dict[str, Any]) -> str | None:
    edit_operations = tool_args.get("Edits")
    if not edit_operations:
        edit_operations = [{"Target": tool_args.get("Target"), "Replacement": tool_args.get("Replacement", "")}]
    updated_text = before_text
    for operation in edit_operations:
        target_snippet = operation.get("Target")
        if not target_snippet or target_snippet not in updated_text:
            return None
        updated_text = updated_text.replace(target_snippet, operation.get("Replacement") or "")
    return updated_text


def _is_inside_repository(target_path: Path) -> bool:
    try:
        target_path.resolve().relative_to(REPOSITORY_ROOT)
    except ValueError:
        return False
    return True


def check_file_modification_tool(tool_name: str, tool_args: dict[str, Any]) -> str | None:
    """Deny edit_file or write_file calls that remove YAML header fields or 4-section markers."""
    raw_path = tool_args.get("Path")
    if not raw_path:
        return None
    target_path = Path(str(raw_path))
    if not _is_inside_repository(target_path):
        return None
    before_text = _read_existing_text(target_path)
    if before_text is None:
        return None
    if tool_name == "edit_file":
        after_text = _simulate_edit_file(before_text, tool_args)
        if after_text is None:
            return None
    elif tool_args.get("Append"):
        after_text = before_text + str(tool_args.get("Content") or "")
    else:
        after_text = str(tool_args.get("Content") or "")

    lost_facts = sorted(extract_header_facts(before_text) - extract_header_facts(after_text))
    if not lost_facts:
        return None
    return (
        f"{raw_path}: removing source-header fields or 4-section markers is forbidden "
        f"(removed: {', '.join(lost_facts)}). Keep YAML fields and [왜][동작][확인][한계] sections intact."
    )


def _find_binary_index(tokens: list[str], binary_name: str) -> int | None:
    for token_index, token in enumerate(tokens):
        if Path(token).name == binary_name:
            return token_index
    return None


def _has_no_verify_commit_flag(commit_args: list[str]) -> bool:
    for token in commit_args:
        if token == "--no-verify":
            return True
        if token.startswith("-") and not token.startswith("--"):
            for short_flag in token[1:]:
                if short_flag == "n":
                    return True
                if short_flag in SHORT_FLAGS_TAKING_VALUE:
                    break
    return False


def _skips_commit_hooks(tokens: list[str]) -> bool:
    git_index = _find_binary_index(tokens, "git")
    if git_index is None:
        return False
    after_git = tokens[git_index + 1 :]
    if "commit" not in after_git:
        return False
    return _has_no_verify_commit_flag(after_git[after_git.index("commit") + 1 :])


def _targets_main_branch(push_args: list[str]) -> bool:
    for token in push_args:
        if token in ("--all", "--mirror"):
            return True
        if token.startswith("-"):
            continue
        refspec = token.lstrip("+")
        destination_ref = refspec.split(":", 1)[1] if ":" in refspec else refspec
        if destination_ref in MAIN_BRANCH_REFS:
            return True
    return False


def _check_git_push_tokens(tokens: list[str]) -> str | None:
    git_index = _find_binary_index(tokens, "git")
    if git_index is None:
        return None
    after_git = tokens[git_index + 1 :]
    if "push" not in after_git:
        return None
    push_index = after_git.index("push")
    pre_push_args = after_git[:push_index]
    push_args = after_git[push_index + 1 :]
    if "--no-verify" in push_args:
        return "git push --no-verify is forbidden. Pass .githooks/pre-push checks before pushing."
    if any("credential.helper" in arg.lower() or "insteadof" in arg.lower() for arg in pre_push_args) or any(
        arg.startswith(("https://", "http://")) for arg in push_args
    ):
        return "HTTPS bypass push is forbidden. Push only via SSH remote (git@github.com:...) through enclave-ssh-queue."
    if _targets_main_branch(push_args):
        return "Direct push to main is forbidden. Push to a feature branch and open a Pull Request."
    return None


def _is_single_mutating_token(tokens: list[str], index: int) -> bool:
    token = tokens[index]
    if token in MUTATING_API_FLAGS or token.startswith(MUTATING_API_PREFIXES):
        return True
    if len(token) > 2 and token[0] == "-" and token[1] in ("f", "F", "d", "T"):
        return True
    if token in ("-X", "--method", "--request") and index + 1 < len(tokens):
        return tokens[index + 1].upper() in MUTATING_HTTP_METHODS
    if token.startswith(("--method=", "--request=")):
        return token.split("=", 1)[1].upper() in MUTATING_HTTP_METHODS
    return token.startswith("-X") and len(token) > 2 and token[2:].upper() in MUTATING_HTTP_METHODS


def _is_mutating_api_call(tokens: list[str]) -> bool:
    return any(_is_single_mutating_token(tokens, idx) for idx in range(len(tokens)))


def _check_github_protection_bypass(tokens: list[str]) -> str | None:
    """Block mutating GitHub API calls that tamper with approvals, environments, branch protection, or rulesets."""
    joined_command = urllib.parse.unquote(" ".join(tokens))
    is_mutating = _is_mutating_api_call(tokens)
    if "pending_deployments" in joined_command and (
        is_mutating or re.search(r"\b(?:approve|approved|reject|rejected)\b", joined_command, re.IGNORECASE)
    ):
        return "GitHub Environment pending_deployments approval/rejection API calls require human action."
    if re.search(r"environments/production\b", joined_command, re.IGNORECASE) and is_mutating:
        return "Mutating GitHub Environment(production) protection rules via API is forbidden."
    if re.search(r"branches/main/protection\b", joined_command, re.IGNORECASE) and is_mutating:
        return "Mutating main branch protection rules via API is forbidden."
    if re.search(r"(?:^|/)rulesets(?:/|\b)", joined_command, re.IGNORECASE) and is_mutating:
        return "Mutating GitHub repository rulesets via API is forbidden."
    if (
        re.search(r"\bgraphql\b", joined_command, re.IGNORECASE)
        and is_mutating
        and re.search(r"(?:mutation|protection|ruleset|environment|deployment)", joined_command, re.IGNORECASE)
    ):
        return "Mutating GitHub protection rules or deployment approval boundaries via GraphQL is forbidden."
    return None


def _check_shell_segment(segment: str) -> str | None:
    if "hookspath" in segment.lower() and not re.search(
        r"^\s*(?:\S*/)?git\s+config(?:\s+--local)?\s+core\.hooksPath\s+\.githooks\s*$",
        segment,
        re.IGNORECASE,
    ):
        return "Changing core.hooksPath outside .githooks is forbidden."
    try:
        tokens = shlex.split(segment)
    except ValueError:
        tokens = segment.split()
    if _skips_commit_hooks(tokens):
        return "git commit --no-verify / -n is forbidden. Pass .githooks/pre-commit before committing."
    return _check_git_push_tokens(tokens) or _check_github_protection_bypass(tokens)


def check_shell_command(command_line: str) -> str | None:
    """Inspect shell command line for hook overrides, --no-verify, HTTPS/main push, or GitHub protection tampering."""
    if re.search(
        r"\b(?:SOURCE_HEADER_BIN|GITLEAKS_BIN|GIT_CONFIG_COUNT|GIT_CONFIG_KEY_\d+|GIT_CONFIG_PARAMETERS)\s*=",
        command_line,
    ):
        return "Overriding hook binary or Git config environment variables is forbidden."
    for segment in SHELL_SEGMENT_SPLIT_PATTERN.split(command_line):
        denial_reason = _check_shell_segment(segment)
        if denial_reason:
            return denial_reason
    return None


def evaluate_tool_call(payload: dict[str, Any]) -> dict[str, str]:
    """Evaluate incoming PreToolUse JSON payload and return {} (allow) or {'decision': 'deny', 'reason': ...}."""
    tool_call = payload.get("toolCall") or {}
    tool_name = str(tool_call.get("name") or "")
    tool_args = tool_call.get("args") or {}
    if tool_name in ("edit_file", "write_file"):
        denial_reason = check_file_modification_tool(tool_name, tool_args)
    elif tool_name == "run_command":
        denial_reason = check_shell_command(str(tool_args.get("CommandLine") or ""))
    else:
        denial_reason = None
    if denial_reason:
        return {"decision": "deny", "reason": denial_reason}
    return {}


def main(stdin_stream: Any = None, stdout_stream: Any = None) -> int:
    """Read PreToolUse payload from stdin and emit fail-closed allow/deny decision JSON."""
    input_stream = stdin_stream or sys.stdin
    output_stream = stdout_stream or sys.stdout
    try:
        decision = evaluate_tool_call(json.loads(input_stream.read() or "{}"))
    except Exception as exc:  # noqa: BLE001
        decision = {"decision": "deny", "reason": f"guard_source_header_edit fail-closed error: {exc!r}"}
    output_stream.write(json.dumps(decision, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
