#!/usr/bin/env python3
# ---
# title: scripts.create_verified_pr_commit
# description: 'GitHub GraphQL createCommitOnBranch로 서명 검증(Verified) 커밋을 원자적으로 생성해 주간 자동화 PR 브랜치에 반영하는 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] main 규칙셋에 서명 커밋 강제(required_signatures)가 적용되어 있으므로 주간 리포트·리뷰 자동화 워크플로가
#   미서명 git commit 대신 GitHub 서버 측 서명(Verified) 커밋으로 PR 브랜치를 원자 갱신해야 한다.
# [동작] 입력: --branch, --headline, --allowed-prefix ->
#   처리: 허용 경로 내 변경 파일만 수집 -> 임시 _staging 브랜치 생성 -> createCommitOnBranch 호출 ->
#   대상 브랜치 참조 갱신 -> 임시 브랜치 삭제 -> 출력: commit_created, commit_sha, commit_verified.
# [확인] python3 -B scripts/create_verified_pr_commit.py --dry-run 및 scripts/test_pipeline_and_reports.py.
# [한계] GraphQL 요청 크기 한도 내 텍스트 리포트·문서 커밋 전용이며 대용량 바이너리 파일에는 사용하지 않는다.

"""Atomic GitHub GraphQL createCommitOnBranch verified commit helper for automation PRs."""

from __future__ import annotations

import argparse
import base64
import dataclasses
import json
import os
import re
import secrets
import shutil
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

REPO_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
BRANCH_NAME_RE = re.compile(r"^[A-Za-z0-9._/-]+$")
SHA40_RE = re.compile(r"^[0-9a-f]{40}$")
DEFAULT_API_URL = "https://api.github.com"
DEFAULT_GRAPHQL_URL = "https://api.github.com/graphql"
HTTP_TIMEOUT_SECONDS = 30

CREATE_COMMIT_MUTATION = """
mutation CreateVerifiedCommit($input: CreateCommitOnBranchInput!) {
  createCommitOnBranch(input: $input) {
    commit {
      oid
      url
      signature {
        isValid
      }
    }
  }
}
"""


@dataclasses.dataclass(frozen=True)
class FileChanges:
    """Scoped file additions and deletions within allowed prefixes."""

    additions: tuple[str, ...]
    deletions: tuple[str, ...]

    @property
    def is_empty(self) -> bool:
        return not self.additions and not self.deletions


@dataclasses.dataclass(frozen=True)
class CommitResult:
    """Outcome of an atomic verified commit request."""

    commit_created: bool
    commit_sha: str
    commit_verified: bool
    additions_count: int
    deletions_count: int


def _validate_api_url(url: str, *, allow_localhost_http: bool = False) -> str:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme == "https" and parsed.netloc:
        return url.rstrip("/")
    if allow_localhost_http and parsed.scheme == "http" and parsed.hostname in {"127.0.0.1", "localhost"}:
        return url.rstrip("/")
    raise ValueError(f"Disallowed GitHub API URL: {url}")


def _normalize_prefix(prefix: str) -> str:
    cleaned = prefix.strip().replace("\\", "/")
    if not cleaned or cleaned.startswith("/") or ".." in cleaned.split("/"):
        raise ValueError(f"Invalid allowed prefix: {prefix!r}")
    return cleaned


def _validate_rel_path(relative_path: str, allowed_prefixes: tuple[str, ...]) -> str:
    normalized = relative_path.replace("\\", "/")
    parts = normalized.split("/")
    if not normalized or normalized.startswith("/") or any(part in {"", ".", ".."} for part in parts):
        raise ValueError(f"Unsafe relative path: {relative_path!r}")
    for prefix in allowed_prefixes:
        bare_prefix = prefix.rstrip("/")
        if normalized == bare_prefix or normalized.startswith(f"{bare_prefix}/"):
            return normalized
    raise ValueError(f"Path outside allowed prefixes: {relative_path!r}")


def _run_git_bytes(repository_root: Path, git_args: list[str]) -> bytes:
    git_binary = shutil.which("git")
    if not git_binary:
        raise RuntimeError("git binary not found")
    completed = subprocess.run([git_binary, *git_args], cwd=repository_root, capture_output=True, check=False)
    if completed.returncode != 0:
        error_text = completed.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"git {' '.join(git_args)} failed (exit {completed.returncode}): {error_text}")
    return completed.stdout


def collect_scoped_changes(repository_root: Path, allowed_prefixes: tuple[str, ...]) -> FileChanges:
    """Collect modified, untracked, renamed, and deleted files strictly within allowed prefixes."""
    raw_output = _run_git_bytes(repository_root, ["status", "--porcelain=v1", "-z", "-uall", "--", *allowed_prefixes])
    tokens = [token.decode("utf-8") for token in raw_output.split(b"\0") if token]
    additions: list[str] = []
    deletions: list[str] = []
    index = 0
    while index < len(tokens):
        entry = tokens[index]
        index += 1
        status_code = entry[:2]
        primary_path = entry[3:]
        if status_code[0] in {"R", "C"} and index < len(tokens):
            previous_path = tokens[index]
            index += 1
            additions.append(_validate_rel_path(primary_path, allowed_prefixes))
            if status_code[0] == "R":
                deletions.append(_validate_rel_path(previous_path, allowed_prefixes))
            continue
        validated_path = _validate_rel_path(primary_path, allowed_prefixes)
        if "D" in status_code:
            deletions.append(validated_path)
        else:
            additions.append(validated_path)
    return FileChanges(
        additions=tuple(sorted(set(additions))),
        deletions=tuple(sorted(set(deletions) - set(additions))),
    )


def _encode_additions(repository_root: Path, additions: tuple[str, ...]) -> list[dict[str, str]]:
    encoded_items: list[dict[str, str]] = []
    resolved_root = repository_root.resolve()
    for relative_path in additions:
        target_path = repository_root / relative_path
        if target_path.is_symlink() or not target_path.is_file():
            raise ValueError(f"Not a regular non-symlink file: {relative_path}")
        if resolved_root not in target_path.resolve().parents:
            raise ValueError(f"File escapes repository root: {relative_path}")
        encoded_items.append({"path": relative_path, "contents": base64.b64encode(target_path.read_bytes()).decode("ascii")})
    return encoded_items


class GitHubApiClient:
    """Minimal stdlib urllib GitHub REST and GraphQL client."""

    def __init__(
        self,
        *,
        token: str,
        api_url: str = DEFAULT_API_URL,
        graphql_url: str = DEFAULT_GRAPHQL_URL,
        allow_localhost_http: bool = False,
    ) -> None:
        if not token:
            raise ValueError("GH_TOKEN or GITHUB_TOKEN must not be empty")
        self._token = token
        self._api_url = _validate_api_url(api_url, allow_localhost_http=allow_localhost_http)
        self._graphql_url = _validate_api_url(graphql_url, allow_localhost_http=allow_localhost_http)

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "basisbook-verified-pr-commit/1.0",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def rest(self, method: str, path: str, payload: dict[str, Any] | None = None) -> tuple[int, dict[str, Any]]:
        request_body = json.dumps(payload).encode("utf-8") if payload is not None else None
        request = urllib.request.Request(f"{self._api_url}{path}", data=request_body, headers=self._headers(), method=method)
        try:
            with urllib.request.urlopen(request, timeout=HTTP_TIMEOUT_SECONDS) as response:
                raw_text = response.read().decode("utf-8")
                return int(response.status), json.loads(raw_text) if raw_text.strip() else {}
        except urllib.error.HTTPError as http_error:
            error_body = http_error.read().decode("utf-8", errors="replace")
            if http_error.code == 404 and method in {"GET", "DELETE"}:
                return 404, {"message": error_body}
            raise RuntimeError(f"GitHub REST {method} {path} failed (HTTP {http_error.code}): {error_body}") from http_error

    def graphql(self, query: str, variables: dict[str, Any]) -> dict[str, Any]:
        body_bytes = json.dumps({"query": query, "variables": variables}).encode("utf-8")
        request = urllib.request.Request(self._graphql_url, data=body_bytes, headers=self._headers(), method="POST")
        try:
            with urllib.request.urlopen(request, timeout=HTTP_TIMEOUT_SECONDS) as response:
                parsed = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as http_error:
            error_body = http_error.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"GitHub GraphQL request failed (HTTP {http_error.code}): {error_body}") from http_error
        if parsed.get("errors"):
            raise RuntimeError(f"GitHub GraphQL errors: {json.dumps(parsed['errors'], ensure_ascii=False)}")
        return dict(parsed.get("data") or {})


def create_verified_commit_on_branch(
    *,
    client: GitHubApiClient,
    repository_root: Path,
    repo: str,
    branch: str,
    base_sha: str,
    headline: str,
    changes: FileChanges,
    staging_suffix: str,
) -> CommitResult:
    """Create a verified commit via temporary staging ref and atomically update the target branch."""
    if changes.is_empty:
        return CommitResult(False, "", False, 0, 0)

    safe_branch = re.sub(r"[^A-Za-z0-9._-]+", "-", branch).strip("-")
    safe_suffix = re.sub(r"[^A-Za-z0-9_-]+", "", staging_suffix) or secrets.token_hex(4)
    staging_branch = f"_staging/{safe_branch}-{safe_suffix}"
    encoded_staging = urllib.parse.quote(staging_branch, safe="/")

    file_changes: dict[str, Any] = {}
    if changes.additions:
        file_changes["additions"] = _encode_additions(repository_root, changes.additions)
    if changes.deletions:
        file_changes["deletions"] = [{"path": path} for path in changes.deletions]

    client.rest("POST", f"/repos/{repo}/git/refs", {"ref": f"refs/heads/{staging_branch}", "sha": base_sha})
    try:
        data = client.graphql(
            CREATE_COMMIT_MUTATION,
            {
                "input": {
                    "branch": {"repositoryNameWithOwner": repo, "branchName": staging_branch},
                    "message": {"headline": headline},
                    "fileChanges": file_changes,
                    "expectedHeadOid": base_sha,
                }
            },
        )
        commit_info = (data.get("createCommitOnBranch") or {}).get("commit") or {}
        commit_sha = str(commit_info.get("oid") or "")
        if not SHA40_RE.match(commit_sha):
            raise RuntimeError(f"Invalid commit SHA returned: {commit_info!r}")
        is_verified = bool((commit_info.get("signature") or {}).get("isValid"))
        encoded_target = urllib.parse.quote(branch, safe="/")
        status, _ = client.rest("GET", f"/repos/{repo}/git/ref/heads/{encoded_target}")
        if status == 404:
            client.rest("POST", f"/repos/{repo}/git/refs", {"ref": f"refs/heads/{branch}", "sha": commit_sha})
        else:
            client.rest("PATCH", f"/repos/{repo}/git/refs/heads/{encoded_target}", {"sha": commit_sha, "force": True})
        return CommitResult(True, commit_sha, is_verified, len(changes.additions), len(changes.deletions))
    finally:
        client.rest("DELETE", f"/repos/{repo}/git/refs/heads/{encoded_staging}")


def _write_github_output(output_path: Path | None, result: CommitResult) -> None:
    if output_path is None:
        return
    with output_path.open("a", encoding="utf-8") as handle:
        handle.write(f"commit_created={'true' if result.commit_created else 'false'}\n")
        handle.write(f"commit_sha={result.commit_sha}\n")
        handle.write(f"commit_verified={'true' if result.commit_verified else 'false'}\n")


def _parse_and_validate_args(argv: list[str] | None) -> tuple[argparse.Namespace, Path, str, str, tuple[str, ...]]:
    parser = argparse.ArgumentParser(description="Create verified PR commit via GitHub GraphQL createCommitOnBranch.")
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "coralstay/basisbook"))
    parser.add_argument("--branch", required=True)
    parser.add_argument("--headline", required=True)
    parser.add_argument("--allowed-prefix", action="append", required=True)
    parser.add_argument("--base-sha", default="")
    parser.add_argument("--staging-suffix", default=os.environ.get("GITHUB_RUN_ID", ""))
    parser.add_argument("--github-output", default="")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    repository_root = Path(args.repo_root).resolve()
    repo = str(args.repo).strip()
    branch = str(args.branch).strip()
    if not REPO_NAME_RE.match(repo):
        raise ValueError(f"Invalid --repo format: {repo!r}")
    if not BRANCH_NAME_RE.match(branch) or branch.startswith("/") or ".." in branch:
        raise ValueError(f"Invalid --branch name: {branch!r}")
    if not str(args.headline).strip():
        raise ValueError("--headline must not be empty")
    prefixes = tuple(_normalize_prefix(prefix) for prefix in args.allowed_prefix)
    return args, repository_root, repo, branch, prefixes


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for creating an atomic verified commit on an automation PR branch."""
    args, repository_root, repo, branch, prefixes = _parse_and_validate_args(argv)
    changes = collect_scoped_changes(repository_root, prefixes)
    output_path = Path(args.github_output) if args.github_output else None
    if changes.is_empty:
        print(f"[verified-commit] no scoped changes (prefixes={list(prefixes)})")
        _write_github_output(output_path, CommitResult(False, "", False, 0, 0))
        return 0

    base_sha = args.base_sha.strip() or _run_git_bytes(repository_root, ["rev-parse", "HEAD"]).decode("utf-8").strip()
    if not SHA40_RE.match(base_sha):
        raise ValueError(f"Invalid base SHA: {base_sha!r}")

    if args.dry_run:
        summary = {
            "repo": repo,
            "branch": branch,
            "base_sha": base_sha,
            "headline": args.headline.strip(),
            "additions": list(changes.additions),
            "deletions": list(changes.deletions),
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        _write_github_output(output_path, CommitResult(False, "", False, len(changes.additions), len(changes.deletions)))
        return 0

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    client = GitHubApiClient(
        token=token,
        api_url=os.environ.get("GITHUB_API_URL", DEFAULT_API_URL),
        graphql_url=os.environ.get("GITHUB_GRAPHQL_URL", DEFAULT_GRAPHQL_URL),
    )
    result = create_verified_commit_on_branch(
        client=client,
        repository_root=repository_root,
        repo=repo,
        branch=branch,
        base_sha=base_sha,
        headline=args.headline.strip(),
        changes=changes,
        staging_suffix=str(args.staging_suffix).strip(),
    )
    _write_github_output(output_path, result)
    print(f"[verified-commit] branch={branch} sha={result.commit_sha[:12]} verified={result.commit_verified}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
