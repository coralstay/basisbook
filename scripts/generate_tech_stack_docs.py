#!/usr/bin/env python3
# ---
# title: scripts.generate_tech_stack_docs
# description: 'docs/tech-stack/catalog.json 정본에서 4축(Why·Where·How·Limit) 마크다운 허브를 결정론적으로 생성하고 pyproject.toml 역방향 커버리지와 외부 공식 문서 링크(--verify-links)를 검증하는 CLI'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-02'
# ---
# [왜] pyproject.toml에 새 의존성을 추가하거나 코드 경로가 바뀔 때 기술 스택 문서가 뒤처지는 드리프트를
#   기계적 역방향 커버리지·4축 근거 필수 검사·1:1 생성물 대조(--check) 및 주간 외부 링크 실측(--verify-links)으로 차단한다.
# [동작] 입력: docs/tech-stack/catalog.json, pyproject.toml ->
#   처리: 스키마·4축(why/how/limit)·경로 탈출 차단·로컬 파일 실존·pyproject.toml 패키지 역방향 커버리지 검증 및 영역별 마크다운 생성,
#   선택적 --verify-links 시 공식 문서·오픈소스 URL HTTP 200 확인 ->
#   출력: docs/tech-stack/README.md 및 영역별 마크다운 파일(또는 --check 시 1:1 일치 판정과 종료 코드 0/1).
# [확인] python3 -B scripts/generate_tech_stack_docs.py --check, scripts/test_tech_stack_docs.py, ~/githubs/bin/source-header lint --strict ..
# [한계] 기본 --check는 오프라인 정본·매니페스트 커버리지·로컬 파일 실존만 검사하며 외부 URL 실측은 --verify-links 주간 워크플로에서 수행한다.

"""Deterministic 4-axis generator, pyproject reverse-coverage verifier, and link checker for basisbook tech stack docs."""

from __future__ import annotations

import argparse
import json
import os
import re
import tempfile
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TECH_DIR = REPOSITORY_ROOT / "docs" / "tech-stack"
DEFAULT_CATALOG_PATH = DEFAULT_TECH_DIR / "catalog.json"

_DEPENDENCY_NAME_RE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
_REQUIRED_TECH_FIELDS: tuple[str, ...] = (
    "id",
    "domain",
    "name",
    "version",
    "category",
    "role",
    "official_doc_root",
    "oss_repo",
    "used_in",
    "why",
    "how",
    "limit",
)


def normalize_package_name(raw_name: str) -> str:
    """Normalize Python package name per PEP 503 for reliable comparison."""
    return re.sub(r"[-_.]+", "-", raw_name.strip()).lower()


def extract_pyproject_packages(pyproject_path: Path) -> set[str]:
    """Extract normalized package names from project.dependencies and optional-dependencies."""
    parsed_toml = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    project_table = parsed_toml.get("project", {})
    package_names: set[str] = set()
    raw_specs: list[str] = []

    dependencies = project_table.get("dependencies", [])
    if isinstance(dependencies, list):
        raw_specs.extend(str(item) for item in dependencies)

    optional_groups = project_table.get("optional-dependencies", {})
    if isinstance(optional_groups, dict):
        for group_specs in optional_groups.values():
            if isinstance(group_specs, list):
                raw_specs.extend(str(item) for item in group_specs)

    for dependency_spec in raw_specs:
        name_match = _DEPENDENCY_NAME_RE.match(dependency_spec)
        if name_match:
            package_names.add(normalize_package_name(name_match.group(1)))
    return package_names


def _validate_relative_repo_path(repository_root: Path, relative_path_text: str) -> str | None:
    if not relative_path_text or relative_path_text.startswith("/") or "\\" in relative_path_text:
        return f"Invalid non-relative used_in path: {relative_path_text}"
    resolved_root = repository_root.resolve()
    resolved_target = (resolved_root / relative_path_text).resolve()
    try:
        resolved_target.relative_to(resolved_root)
    except ValueError:
        return f"Path traversal blocked in used_in: {relative_path_text}"
    if not resolved_target.exists():
        return f"Missing used_in target path: {relative_path_text}"
    return None


def _validate_domains_section(domains: Any) -> tuple[set[str], list[str]]:
    if not isinstance(domains, list) or not domains:
        return set(), ["catalog.domains must be a non-empty list"]
    domain_ids: set[str] = set()
    errors: list[str] = []
    for domain_entry in domains:
        domain_id = str(domain_entry.get("id", ""))
        if not domain_id or not domain_entry.get("filename"):
            errors.append(f"Invalid domain entry: {domain_entry}")
            continue
        domain_ids.add(domain_id)
    return domain_ids, errors


def _validate_single_technology(
    repository_root: Path,
    tech_entry: Mapping[str, Any],
    domain_ids: set[str],
    seen_tech_ids: set[str],
) -> tuple[set[str], list[str]]:
    errors: list[str] = []
    tech_id = str(tech_entry.get("id", ""))
    if tech_id in seen_tech_ids:
        errors.append(f"Duplicate technology id: {tech_id}")
    seen_tech_ids.add(tech_id)
    for required_field in _REQUIRED_TECH_FIELDS:
        if required_field not in tech_entry or tech_entry[required_field] in ("", None):
            errors.append(f"Technology '{tech_id}' missing field '{required_field}'")
    if str(tech_entry.get("domain", "")) not in domain_ids:
        errors.append(f"Technology '{tech_id}' references unknown domain '{tech_entry.get('domain')}'")
    used_in_entries = tech_entry.get("used_in", [])
    if not isinstance(used_in_entries, list) or not used_in_entries:
        errors.append(f"Technology '{tech_id}' must declare at least one used_in path")
    else:
        for usage_entry in used_in_entries:
            path_error = _validate_relative_repo_path(repository_root, str(usage_entry.get("path", "")))
            if path_error:
                errors.append(f"[{tech_id}] {path_error}")
    packages = {normalize_package_name(str(name)) for name in tech_entry.get("manifest_packages", [])}
    return packages, errors


def _validate_manifest_reverse_coverage(
    repository_root: Path,
    coverage_config: Mapping[str, Any],
    cataloged_packages: set[str],
) -> list[str]:
    errors: list[str] = []
    ignored_packages = {
        normalize_package_name(str(name))
        for name in coverage_config.get("ignore_packages", [])
    }
    for pyproject_relpath in coverage_config.get("pyproject_files", []):
        pyproject_path = repository_root / str(pyproject_relpath)
        if not pyproject_path.is_file():
            errors.append(f"Missing pyproject manifest: {pyproject_relpath}")
            continue
        declared_packages = extract_pyproject_packages(pyproject_path) - ignored_packages
        uncovered_packages = sorted(declared_packages - cataloged_packages)
        if uncovered_packages:
            errors.append(f"Uncovered packages in {pyproject_relpath}: {', '.join(uncovered_packages)}")
    return errors


def validate_catalog(repository_root: Path, catalog: Mapping[str, Any]) -> list[str]:
    """Validate catalog schema, 4-axis rationale fields, local paths, and pyproject reverse coverage."""
    domain_ids, validation_errors = _validate_domains_section(catalog.get("domains", []))
    technologies = catalog.get("technologies", [])
    if not isinstance(technologies, list) or not technologies:
        return [*validation_errors, "catalog.technologies must be a non-empty list"]

    seen_tech_ids: set[str] = set()
    cataloged_packages: set[str] = set()
    for tech_entry in technologies:
        entry_packages, entry_errors = _validate_single_technology(
            repository_root, tech_entry, domain_ids, seen_tech_ids
        )
        cataloged_packages.update(entry_packages)
        validation_errors.extend(entry_errors)

    validation_errors.extend(
        _validate_manifest_reverse_coverage(
            repository_root,
            catalog.get("manifest_coverage", {}),
            cataloged_packages,
        )
    )
    return validation_errors


def _probe_external_url(url: str, *, github_token: str = "") -> tuple[int, str]:
    headers = {"User-Agent": "basisbook-tech-stack-link-check/1.0"}
    parsed_host = (urllib.parse.urlparse(url).hostname or "").lower()
    if github_token and parsed_host in {"github.com", "api.github.com"}:
        headers["Authorization"] = f"Bearer {github_token}"
    for attempt in range(2):
        request = urllib.request.Request(url, headers=headers, method="HEAD")
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                return int(response.status), "OK"
        except urllib.error.HTTPError as http_error:
            if http_error.code == 405:
                get_request = urllib.request.Request(url, headers=headers, method="GET")
                try:
                    with urllib.request.urlopen(get_request, timeout=15) as get_response:
                        return int(get_response.status), "OK"
                except urllib.error.HTTPError as get_error:
                    return int(get_error.code), str(get_error.reason)
            if http_error.code == 429 and attempt == 0:
                time.sleep(1.5)
                continue
            return int(http_error.code), str(http_error.reason)
        except OSError as os_error:
            return 0, str(os_error)
    return 429, "Too Many Requests"


def verify_external_links(
    catalog: Mapping[str, Any],
    *,
    warn_on_rate_limit: bool = False,
) -> tuple[list[str], list[str]]:
    """Verify HTTP reachability of official_doc_root and oss_repo URLs across the tech stack catalog."""
    github_token = os.environ.get("GITHUB_TOKEN", "").strip()
    seen_urls: set[str] = set()
    errors: list[str] = []
    warnings: list[str] = []

    for tech_entry in catalog.get("technologies", []):
        for field_name in ("official_doc_root", "oss_repo"):
            target_url = str(tech_entry.get(field_name) or "").strip()
            if not target_url.startswith("https://") or target_url in seen_urls:
                continue
            seen_urls.add(target_url)
            status_code, reason = _probe_external_url(target_url, github_token=github_token)
            if 200 <= status_code < 400:
                continue
            message = f"External link check failed ({status_code} {reason}): {target_url}"
            if status_code in (403, 429) and warn_on_rate_limit:
                warnings.append(message)
            else:
                errors.append(message)
    return errors, warnings


def _escape_markdown_cell(raw_text: str) -> str:
    return raw_text.replace("|", "\\|").replace("\n", " ").strip()


def _render_domain_page(
    domain_entry: Mapping[str, Any],
    domain_items: list[Mapping[str, Any]],
    *,
    license_name: str,
    created_date: str,
    updated_date: str,
) -> str:
    domain_title = str(domain_entry["title"])
    domain_summary = str(domain_entry["summary"])
    page_lines = [
        "---",
        f"title: {domain_title}",
        f"description: '{_escape_markdown_cell(domain_summary)}'",
        "authors: [coralstay, ai-antigravity]",
        f"license: {license_name}",
        "status: draft",
        f"created_date: '{created_date}'",
        f"updated_date: '{updated_date}'",
        "---",
        "",
        f"# {domain_title}",
        "",
        f"<!-- [왜] {domain_title} 영역의 기술 선택 근거(Why·Where·How·Limit)와 실제 코드 사용처를 단일 정본(catalog.json)과 1:1로 동기화한다. -->",
        "<!-- [동작] scripts/generate_tech_stack_docs.py가 catalog.json에서 버전·역할·4축 근거·공식 문서·코드 경로를 렌더링한다. -->",
        "<!-- [확인] python3 -B scripts/generate_tech_stack_docs.py --check. -->",
        "<!-- [한계] 직접 편집 시 --check에서 불일치로 거부되므로 catalog.json 수정 후 재생성한다. -->",
        "",
        "> 상위 허브: [`README.md`](README.md) · 정본: [`catalog.json`](catalog.json)",
        "",
        "| 기술 | 버전 범위 | 분류 | 역할 | 주요 코드 경로 |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for tech_item in domain_items:
        primary_path = str(tech_item["used_in"][0]["path"])
        page_lines.append(
            f"| {_escape_markdown_cell(str(tech_item['name']))} "
            f"| `{_escape_markdown_cell(str(tech_item['version']))}` "
            f"| {_escape_markdown_cell(str(tech_item['category']))} "
            f"| {_escape_markdown_cell(str(tech_item['role']))} "
            f"| [`{primary_path}`](../../{primary_path}) |"
        )
    page_lines.append("")
    for tech_item in domain_items:
        page_lines.extend([
            f"## {tech_item['name']} (`{tech_item['version']}`)",
            "",
            f"- **역할**: {tech_item['role']}",
            f"- **왜 채택했는가 (Why)**: {tech_item['why']}",
            f"- **어떻게 동작하는가 (How)**: {tech_item['how']}",
            f"- **경계와 한계 (Limit)**: {tech_item['limit']}",
            f"- **공식 문서**: {tech_item['official_doc_root']}",
            f"- **오픈소스 저장소**: {tech_item['oss_repo']}",
        ])
        for usage_entry in tech_item["used_in"]:
            usage_path = str(usage_entry["path"])
            usage_note = str(usage_entry["note"])
            page_lines.append(f"- **사용처 (Where)**: [`{usage_path}`](../../{usage_path}) — {usage_note}")
        page_lines.append("")
    return "\n".join(page_lines).rstrip() + "\n"


def render_tech_stack_documents(catalog: Mapping[str, Any]) -> dict[str, str]:
    """Deterministically render README.md and per-domain 4-axis Markdown pages from catalog.json."""
    created_date = str(catalog.get("created_date", "2026-12-28"))
    updated_date = str(catalog.get("updated_date", created_date))
    license_name = str(catalog.get("license", "MIT"))
    domains = list(catalog.get("domains", []))
    technologies = list(catalog.get("technologies", []))
    rendered_files: dict[str, str] = {}

    index_lines = [
        "---",
        f"title: {catalog.get('overview_title', '기술 스택 허브')}",
        f"description: '{catalog.get('overview_description', '')}'",
        "authors: [coralstay, ai-antigravity]",
        f"license: {license_name}",
        "status: draft",
        f"created_date: '{created_date}'",
        f"updated_date: '{updated_date}'",
        "---",
        "",
        f"# {catalog.get('overview_title', '기술 스택 허브')}",
        "",
        "<!-- [왜] 프로젝트 전체 기술 스택과 4축 근거(Why·Where·How·Limit)·공식 문서·실제 코드 사용처를 catalog.json 단일 정본에서 자동 생성해 드리프트를 차단한다. -->",
        "<!-- [동작] scripts/generate_tech_stack_docs.py가 docs/tech-stack/catalog.json을 파싱해 영역별 요약 표와 4축 상세 문서를 렌더링한다. -->",
        "<!-- [확인] python3 -B scripts/generate_tech_stack_docs.py --check 및 make verify-gates-and-tests. -->",
        "<!-- [한계] 본 문서는 자동 생성 산출물이므로 직접 수정하지 않고 docs/tech-stack/catalog.json을 갱신한다. -->",
        "",
        f"> 단일 정본: [`catalog.json`](catalog.json) · 총 영역 `{len(domains)}`개 · 총 기술 `{len(technologies)}`항목 (4축 `Why/Where/How/Limit` 100% 구비)",
        "",
        "| 영역 | 기술 수 | 핵심 범위 |",
        "| :--- | :---: | :--- |",
    ]

    for domain_entry in domains:
        domain_id = str(domain_entry["id"])
        filename = str(domain_entry["filename"])
        domain_title = str(domain_entry["title"])
        domain_summary = str(domain_entry["summary"])
        domain_items = [item for item in technologies if item.get("domain") == domain_id]
        index_lines.append(
            f"| [{_escape_markdown_cell(domain_title)}]({filename}) | `{len(domain_items)}` | {_escape_markdown_cell(domain_summary)} |"
        )
        rendered_files[filename] = _render_domain_page(
            domain_entry,
            domain_items,
            license_name=license_name,
            created_date=created_date,
            updated_date=updated_date,
        )

    index_lines.append("")
    rendered_files["README.md"] = "\n".join(index_lines)
    return rendered_files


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


def _check_or_write_docs(rendered_files: dict[str, str], *, check_only: bool) -> list[str]:
    errors: list[str] = []
    if check_only:
        for filename, expected_content in rendered_files.items():
            target_path = DEFAULT_TECH_DIR / filename
            if not target_path.is_file():
                errors.append(f"Missing generated tech-stack doc: docs/tech-stack/{filename}")
            elif target_path.read_text(encoding="utf-8") != expected_content:
                errors.append(f"Drifted tech-stack doc: docs/tech-stack/{filename}")
        return errors
    for filename, expected_content in rendered_files.items():
        _atomic_write_text(DEFAULT_TECH_DIR / filename, expected_content)
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    """Generate or verify docs/tech-stack Markdown files from catalog.json."""
    parser = argparse.ArgumentParser(description="Generate or verify basisbook tech stack docs.")
    parser.add_argument("--check", action="store_true", help="Verify catalog and generated Markdown parity")
    parser.add_argument("--verify-links", action="store_true", help="Probe external official docs and OSS repos")
    parser.add_argument("--warn-on-rate-limit", action="store_true", help="Treat HTTP 403/429 as warnings during link check")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    parsed_args = parser.parse_args(argv)

    catalog = json.loads(DEFAULT_CATALOG_PATH.read_text(encoding="utf-8"))
    errors = validate_catalog(REPOSITORY_ROOT, catalog)
    warnings: list[str] = []
    rendered_files = render_tech_stack_documents(catalog) if not errors else {}

    if not errors:
        errors.extend(_check_or_write_docs(rendered_files, check_only=parsed_args.check))
    if parsed_args.verify_links:
        link_errors, link_warnings = verify_external_links(catalog, warn_on_rate_limit=parsed_args.warn_on_rate_limit)
        errors.extend(link_errors)
        warnings.extend(link_warnings)

    verdict = "PASS" if not errors else "FAIL"
    if parsed_args.json:
        print(
            json.dumps(
                {
                    "schema_version": 1,
                    "tool": "basisbook-tech-stack-generator",
                    "command": "check" if parsed_args.check else "generate",
                    "verdict": verdict,
                    "summary": {
                        "domains": len(catalog.get("domains", [])),
                        "technologies": len(catalog.get("technologies", [])),
                        "errors": len(errors),
                        "warnings": len(warnings),
                    },
                    "warnings": warnings,
                    "items": [{"code": "TECH_STACK_ERROR", "message": message} for message in errors],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"[{verdict}] generate_tech_stack_docs: errors={len(errors)}, warnings={len(warnings)}, files={len(rendered_files)}")
        for warning_message in warnings:
            print(f"  [WARN] {warning_message}")
        for message in errors:
            print(f"  - {message}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
