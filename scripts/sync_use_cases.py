#!/usr/bin/env python3
# ---
# title: scripts.sync_use_cases
# description: '코드 변경과 비즈니스(UC-01~55)·운영(OPS-01~08) 유즈케이스 양방향 일치·AST 지문 드리프트·Mermaid 액터 다이어그램을 검증·동기화하는 결정론적 엔진'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 단방향 심볼 존재 검사만으로는 새 모듈·API 추가(유즈케이스 누락)나 기존 함수 로직 변경(유즈케이스 미갱신),
#   문서·Mermaid 액터 다이어그램 간 불일치를 막을 수 없어 코드와 유즈케이스의 양방향 드리프트를 결정론적으로 차단한다.
# [동작] 입력: docs/use-cases/catalog.json + docs/runbooks/ops-use-cases.json + src/basisbook/·scripts/ 파이썬 AST ->
#   처리: (1) 정방향 심볼·액터·상태 정합성 검증, (2) 도메인 모듈·FastAPI 라우트 100% 역방향 커버리지 검증,
#   (3) 주석·줄번호 제외 정규화 지문 잠금(code-sync.lock.json) 대조,
#   (4) README.md · 완전 명세서 · 비즈니스/운영 Mermaid 액터 다이어그램 2종 자동 생성 ->
#   출력: PASS/FAIL 보고서(텍스트·JSON) 및 종료 코드 0/1.
# [확인] python3 -B scripts/sync_use_cases.py --check --json 및 scripts/test_sync_use_cases.py.
# [한계] 파이썬 AST 구조·시그니처 변경을 감지하며, 외부 데이터 팩의 의미적 타당성은 도메인 골든 테스트로 검증한다.

"""Bidirectional code-to-use-case traceability, reverse coverage, and AST drift gate."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from use_case_diagrams import (  # noqa: E402
    render_business_actor_diagrams_markdown,
    render_ops_actor_diagrams_markdown,
)

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
CATALOG_REL_PATH = Path("docs/use-cases/catalog.json")
LOCK_REL_PATH = Path("docs/use-cases/code-sync.lock.json")
README_REL_PATH = Path("docs/use-cases/README.md")
SPEC_REL_PATH = Path("docs/use-cases/00-complete-user-use-case-specification.md")
ACTOR_DIAGRAM_REL_PATH = Path("docs/use-cases/01-actor-use-case-diagrams.md")
OPS_CATALOG_REL_PATH = Path("docs/runbooks/ops-use-cases.json")
OPS_DIAGRAM_REL_PATH = Path("docs/runbooks/ops-actor-use-case-diagrams.md")

FOUNDATIONAL_DOMAIN_MODULES: frozenset[str] = frozenset({"src/basisbook/domain/ports"})
INFRASTRUCTURE_ROUTES: frozenset[str] = frozenset({
    "GET /",
    "GET /health",
    "GET /ready",
    "GET /api/v1/capabilities",
})
HTTP_ROUTE_METHODS: frozenset[str] = frozenset({"get", "post", "put", "patch", "delete"})


def _consume_string_literal(source_text: str, start_index: int) -> tuple[str, int]:
    quote_char = source_text[start_index]
    triple_quote = source_text[start_index : start_index + 3]
    delimiter = triple_quote if triple_quote in ('"""', "'''") else quote_char
    cursor = start_index + len(delimiter)
    text_length = len(source_text)
    chunks = [delimiter]
    while cursor < text_length:
        if source_text[cursor] == "\\":
            chunks.append(source_text[cursor : cursor + 2])
            cursor += 2
        elif source_text.startswith(delimiter, cursor):
            chunks.append(delimiter)
            cursor += len(delimiter)
            break
        else:
            chunks.append(source_text[cursor])
            cursor += 1
    return "".join(chunks), cursor


def _canonicalize_python_source(source_text: str) -> str:
    """Strip comments and normalize whitespace outside string literals for Python-version-invariant hashing."""
    tokens: list[str] = []
    cursor = 0
    text_length = len(source_text)
    while cursor < text_length:
        char = source_text[cursor]
        if char in ('"', "'"):
            literal_text, cursor = _consume_string_literal(source_text, cursor)
            tokens.append(literal_text)
        elif char == "#":
            while cursor < text_length and source_text[cursor] != "\n":
                cursor += 1
        elif char in " \t\r\n":
            if tokens and tokens[-1] != " ":
                tokens.append(" ")
            cursor += 1
        else:
            tokens.append(char)
            cursor += 1
    return "".join(tokens).strip()


def _collect_docstring_lines(node: ast.AST) -> set[int]:
    excluded_lines: set[int] = set()
    for descendant in ast.walk(node):
        if not isinstance(descendant, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if not descendant.body:
            continue
        first_stmt = descendant.body[0]
        if (
            isinstance(first_stmt, ast.Expr)
            and isinstance(first_stmt.value, ast.Constant)
            and isinstance(first_stmt.value.value, str)
            and first_stmt.end_lineno is not None
        ):
            excluded_lines.update(range(first_stmt.lineno, first_stmt.end_lineno + 1))
    return excluded_lines


def _hash_symbol_node(source_lines: Sequence[str], node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef) -> str:
    end_line = node.end_lineno or node.lineno
    docstring_lines = _collect_docstring_lines(node)
    kept_source = "\n".join(
        source_lines[line_index - 1]
        for line_index in range(node.lineno, end_line + 1)
        if line_index not in docstring_lines
    )
    canonical_source = _canonicalize_python_source(kept_source)
    return hashlib.sha256(canonical_source.encode("utf-8")).hexdigest()


def _format_symbol_signature(node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef) -> str:
    if isinstance(node, ast.ClassDef):
        bases = ", ".join(ast.unparse(base) for base in node.bases)
        return f"class {node.name}({bases})" if bases else f"class {node.name}"
    prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
    args_text = ast.unparse(node.args)
    returns_text = f" -> {ast.unparse(node.returns)}" if node.returns is not None else ""
    return f"{prefix} {node.name}({args_text}){returns_text}"


def extract_symbol_fingerprint(
    repository_root: Path, relative_code_path: str, symbol_name: str
) -> dict[str, Any] | None:
    """Return line number, canonical signature, and Python-version-invariant SHA-256 for a top-level symbol."""
    target_path = repository_root / relative_code_path
    if not target_path.is_file():
        return None
    raw_source = target_path.read_text(encoding="utf-8")
    source_lines = raw_source.splitlines()
    syntax_tree = ast.parse(raw_source)
    for node in syntax_tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == symbol_name:
            return {
                "line_number": int(node.lineno),
                "signature": _format_symbol_signature(node),
                "ast_sha256": _hash_symbol_node(source_lines, node),
            }
    return None


def discover_domain_packages(repository_root: Path) -> set[str]:
    """Discover all domain packages under src/basisbook/domain excluding foundational ports."""
    domain_root = repository_root / "src" / "basisbook" / "domain"
    if not domain_root.is_dir():
        return set()
    packages: set[str] = set()
    for child in sorted(domain_root.iterdir()):
        if not child.is_dir() or child.name.startswith("__"):
            continue
        relative_package = f"src/basisbook/domain/{child.name}"
        if relative_package not in FOUNDATIONAL_DOMAIN_MODULES:
            packages.add(relative_package)
    return packages


def discover_api_business_routes(repository_root: Path) -> dict[str, dict[str, Any]]:
    """Extract all non-infrastructure FastAPI routes and handler fingerprints from api/app.py."""
    app_path = repository_root / "src" / "basisbook" / "api" / "app.py"
    if not app_path.is_file():
        return {}
    raw_source = app_path.read_text(encoding="utf-8")
    source_lines = raw_source.splitlines()
    syntax_tree = ast.parse(raw_source)
    discovered: dict[str, dict[str, Any]] = {}
    for node in ast.walk(syntax_tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in node.decorator_list:
            if not (isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute)):
                continue
            method_lower = decorator.func.attr.lower()
            if method_lower not in HTTP_ROUTE_METHODS or not decorator.args:
                continue
            route_path = ast.literal_eval(decorator.args[0])
            route_key = f"{method_lower.upper()} {route_path}"
            if route_key in INFRASTRUCTURE_ROUTES:
                continue
            discovered[route_key] = {
                "handler": node.name,
                "line_number": int(node.lineno),
                "signature": _format_symbol_signature(node),
                "ast_sha256": _hash_symbol_node(source_lines, node),
            }
    return dict(sorted(discovered.items()))


def _path_exists(repository_root: Path, relative_path: str) -> bool:
    candidate = repository_root / relative_path
    return candidate.is_file() or candidate.is_dir()


def _validate_actor_bindings(
    catalog: Mapping[str, Any], catalog_rel_path: Path
) -> list[dict[str, str]]:
    actors = catalog.get("actors")
    if not isinstance(actors, list) or not actors:
        return []
    findings: list[dict[str, str]] = []
    actor_ids = [str(entry.get("id", "")) for entry in actors if isinstance(entry, dict)]
    actor_id_set = set(actor_ids)
    used_actor_ids: set[str] = set()
    for use_case in catalog.get("use_cases", []):
        if not isinstance(use_case, dict):
            continue
        use_case_id = str(use_case.get("id", ""))
        actor_id = str(use_case.get("actor_id", ""))
        if actor_id not in actor_id_set:
            findings.append({
                "code": "INVALID_ACTOR_ID",
                "path": str(catalog_rel_path),
                "message": f"[{use_case_id}] actor_id '{actor_id}' is not declared in actors list",
            })
        else:
            used_actor_ids.add(actor_id)
    for unused_actor_id in sorted(actor_id_set - used_actor_ids):
        findings.append({
            "code": "ORPHAN_ACTOR",
            "path": str(catalog_rel_path),
            "message": f"Actor '{unused_actor_id}' has zero mapped use cases in {catalog_rel_path}",
        })
    return findings


def _validate_use_case_metadata(
    repository_root: Path, use_case: Mapping[str, Any], *, catalog_rel_path: Path = CATALOG_REL_PATH
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    use_case_id = str(use_case.get("id", ""))
    implementation_state = str(use_case.get("implementation_state", ""))
    primary_module = str(use_case.get("primary_module", ""))
    target_module = str(use_case.get("target_module", ""))
    test_path = str(use_case.get("test_path", ""))

    if implementation_state not in {"IMPLEMENTED", "PLANNED"}:
        findings.append({
            "code": "INVALID_IMPLEMENTATION_STATE",
            "path": str(catalog_rel_path),
            "message": f"[{use_case_id}] implementation_state must be IMPLEMENTED or PLANNED",
        })
    if not primary_module or not _path_exists(repository_root, primary_module):
        findings.append({
            "code": "MISSING_PRIMARY_MODULE",
            "path": primary_module,
            "message": f"[{use_case_id}] Missing primary_module: {primary_module}",
        })
    if not target_module:
        findings.append({
            "code": "MISSING_TARGET_MODULE_FIELD",
            "path": str(catalog_rel_path),
            "message": f"[{use_case_id}] target_module must be explicitly declared",
        })
    elif implementation_state == "IMPLEMENTED" and not _path_exists(repository_root, target_module):
        findings.append({
            "code": "IMPLEMENTED_TARGET_MISSING",
            "path": target_module,
            "message": f"[{use_case_id}] Marked IMPLEMENTED but target_module does not exist: {target_module}",
        })
    elif (
        implementation_state == "PLANNED"
        and target_module != primary_module
        and _path_exists(repository_root, target_module)
    ):
        findings.append({
            "code": "PLANNED_TARGET_ALREADY_EXISTS",
            "path": target_module,
            "message": f"[{use_case_id}] target_module already exists ({target_module}); update implementation_state to IMPLEMENTED",
        })
    if test_path and not (repository_root / test_path).is_file():
        findings.append({
            "code": "MISSING_TEST_PATH",
            "path": test_path,
            "message": f"[{use_case_id}] Missing test_path: {test_path}",
        })
    return findings


def _collect_use_case_symbols(
    repository_root: Path,
    use_case: Mapping[str, Any],
    symbol_records: dict[str, dict[str, Any]],
    covered_modules: set[str],
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    use_case_id = str(use_case.get("id", ""))
    is_implemented = use_case.get("implementation_state") == "IMPLEMENTED"

    for step in use_case.get("logic_flow", []):
        code_path = str(step.get("code_path", ""))
        symbol_name = str(step.get("symbol_name", ""))
        fingerprint = extract_symbol_fingerprint(repository_root, code_path, symbol_name)
        if fingerprint is None:
            findings.append({
                "code": "BROKEN_SYMBOL_REFERENCE",
                "path": code_path,
                "message": f"[{use_case_id}] Symbol '{symbol_name}' not found in {code_path}",
            })
            continue
        if is_implemented and code_path.startswith("src/basisbook/domain/"):
            parts = code_path.split("/")
            if len(parts) >= 5:
                covered_modules.add("/".join(parts[:4]))
        symbol_key = f"{code_path}::{symbol_name}"
        entry = symbol_records.setdefault(
            symbol_key,
            {
                "signature": fingerprint["signature"],
                "ast_sha256": fingerprint["ast_sha256"],
                "use_cases": [],
            },
        )
        if use_case_id not in entry["use_cases"]:
            entry["use_cases"].append(use_case_id)
    return findings


def _validate_use_case_entry(
    repository_root: Path,
    use_case: Mapping[str, Any],
    symbol_records: dict[str, dict[str, Any]],
    covered_modules: set[str],
    covered_routes: dict[str, set[str]],
) -> list[dict[str, str]]:
    findings = _validate_use_case_metadata(repository_root, use_case)
    if use_case.get("implementation_state") == "IMPLEMENTED":
        covered_modules.add(str(use_case.get("primary_module", "")))
        for route_key in use_case.get("api_routes", []):
            covered_routes.setdefault(str(route_key), set()).add(str(use_case.get("id", "")))
    findings.extend(_collect_use_case_symbols(repository_root, use_case, symbol_records, covered_modules))
    return findings


def build_ops_sync_section(
    repository_root: Path, ops_catalog: Mapping[str, Any]
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Validate separated operations use-case catalog and build deterministic script symbol lock."""
    findings = _validate_actor_bindings(ops_catalog, OPS_CATALOG_REL_PATH)
    symbol_records: dict[str, dict[str, Any]] = {}
    dummy_modules: set[str] = set()
    for use_case in ops_catalog.get("use_cases", []):
        if not isinstance(use_case, dict):
            continue
        findings.extend(_validate_use_case_metadata(repository_root, use_case, catalog_rel_path=OPS_CATALOG_REL_PATH))
        for workflow_path in use_case.get("workflows", []):
            if workflow_path and not (repository_root / str(workflow_path)).is_file():
                findings.append({
                    "code": "MISSING_OPS_WORKFLOW",
                    "path": str(workflow_path),
                    "message": f"[{use_case.get('id', '')}] Missing workflow file: {workflow_path}",
                })
        findings.extend(_collect_use_case_symbols(repository_root, use_case, symbol_records, dummy_modules))

    sorted_symbols = {
        key: {
            "signature": value["signature"],
            "ast_sha256": value["ast_sha256"],
            "use_cases": sorted(value["use_cases"]),
        }
        for key, value in sorted(symbol_records.items())
    }
    ops_use_cases = ops_catalog.get("use_cases", [])
    ops_section = {
        "actor_count": len(ops_catalog.get("actors", [])),
        "use_case_count": len(ops_use_cases),
        "implemented_use_case_count": sum(
            1 for entry in ops_use_cases if entry.get("implementation_state") == "IMPLEMENTED"
        ),
        "planned_use_case_count": sum(
            1 for entry in ops_use_cases if entry.get("implementation_state") == "PLANNED"
        ),
        "tracked_symbol_count": len(sorted_symbols),
        "symbols": sorted_symbols,
    }
    return ops_section, findings


def build_code_sync_lock(
    repository_root: Path,
    catalog: Mapping[str, Any],
    *,
    ops_catalog: Mapping[str, Any] | None = None,
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Validate forward/reverse code-use-case bindings and build deterministic AST lock payload."""
    findings = _validate_actor_bindings(catalog, CATALOG_REL_PATH)
    symbol_records: dict[str, dict[str, Any]] = {}
    covered_modules: set[str] = set()
    covered_routes: dict[str, set[str]] = {}

    for use_case in catalog.get("use_cases", []):
        if isinstance(use_case, dict):
            findings.extend(
                _validate_use_case_entry(
                    repository_root, use_case, symbol_records, covered_modules, covered_routes
                )
            )

    discovered_packages = discover_domain_packages(repository_root)
    for missing_package in sorted(discovered_packages - covered_modules):
        findings.append({
            "code": "UNMAPPED_DOMAIN_MODULE",
            "path": missing_package,
            "message": f"Domain package '{missing_package}' is not mapped to any IMPLEMENTED use case in {CATALOG_REL_PATH}",
        })

    discovered_routes = discover_api_business_routes(repository_root)
    for missing_route in sorted(set(discovered_routes) - set(covered_routes)):
        findings.append({
            "code": "UNMAPPED_API_ROUTE",
            "path": "src/basisbook/api/app.py",
            "message": f"FastAPI route '{missing_route}' is not mapped to any IMPLEMENTED use case in {CATALOG_REL_PATH}",
        })
    for stale_route in sorted(set(covered_routes) - set(discovered_routes)):
        findings.append({
            "code": "STALE_API_ROUTE",
            "path": str(CATALOG_REL_PATH),
            "message": f"Catalog route '{stale_route}' does not exist in src/basisbook/api/app.py",
        })

    sorted_symbols = {
        key: {
            "signature": value["signature"],
            "ast_sha256": value["ast_sha256"],
            "use_cases": sorted(value["use_cases"]),
        }
        for key, value in sorted(symbol_records.items())
    }
    sorted_routes = {
        route_key: {
            "handler": meta["handler"],
            "signature": meta["signature"],
            "ast_sha256": meta["ast_sha256"],
            "use_cases": sorted(covered_routes.get(route_key, set())),
        }
        for route_key, meta in sorted(discovered_routes.items())
    }

    lock_payload: dict[str, Any] = {
        "schema_version": 2 if ops_catalog is not None else 1,
        "actor_count": len(catalog.get("actors", [])),
        "use_case_count": len(catalog.get("use_cases", [])),
        "implemented_use_case_count": sum(
            1 for entry in catalog.get("use_cases", []) if entry.get("implementation_state") == "IMPLEMENTED"
        ),
        "planned_use_case_count": sum(
            1 for entry in catalog.get("use_cases", []) if entry.get("implementation_state") == "PLANNED"
        ),
        "covered_domain_modules": sorted(discovered_packages & covered_modules),
        "tracked_symbol_count": len(sorted_symbols),
        "tracked_route_count": len(sorted_routes),
        "symbols": sorted_symbols,
        "api_routes": sorted_routes,
    }
    if ops_catalog is not None:
        ops_section, ops_findings = build_ops_sync_section(repository_root, ops_catalog)
        lock_payload["operations"] = ops_section
        findings.extend(ops_findings)
    return lock_payload, findings


def _compare_symbol_maps(
    committed_symbols: Mapping[str, Any],
    computed_symbols: Mapping[str, Any],
    *,
    code_prefix: str = "",
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for symbol_key, current_entry in computed_symbols.items():
        previous_entry = committed_symbols.get(symbol_key)
        if previous_entry is None:
            findings.append({
                "code": f"{code_prefix}LOCK_SYMBOL_ADDED",
                "path": str(LOCK_REL_PATH),
                "message": f"New symbol '{symbol_key}' missing from {LOCK_REL_PATH} (run make sync-use-cases-and-diagrams)",
            })
            continue
        if (
            previous_entry.get("ast_sha256") != current_entry.get("ast_sha256")
            or previous_entry.get("signature") != current_entry.get("signature")
        ):
            affected = ", ".join(current_entry.get("use_cases", []))
            findings.append({
                "code": f"{code_prefix}CODE_BEHAVIOR_DRIFT",
                "path": symbol_key.split("::", 1)[0],
                "message": (
                    f"Code AST/signature changed in '{symbol_key}' -> review affected use cases [{affected}] "
                    "and run 'make sync-use-cases-and-diagrams'"
                ),
            })
    for removed_key in sorted(set(committed_symbols) - set(computed_symbols)):
        findings.append({
            "code": f"{code_prefix}LOCK_SYMBOL_REMOVED",
            "path": str(LOCK_REL_PATH),
            "message": f"Stale symbol '{removed_key}' in {LOCK_REL_PATH} (run make sync-use-cases-and-diagrams)",
        })
    return findings


def compare_code_sync_lock(
    committed_lock: Mapping[str, Any], computed_lock: Mapping[str, Any]
) -> list[dict[str, str]]:
    """Detect code AST/signature drift or un-synced lock entries against committed code-sync.lock.json."""
    findings = _compare_symbol_maps(
        committed_lock.get("symbols", {}), computed_lock.get("symbols", {})
    )
    committed_routes = committed_lock.get("api_routes", {})
    computed_routes = computed_lock.get("api_routes", {})
    for route_key, current_route in computed_routes.items():
        previous_route = committed_routes.get(route_key)
        if previous_route is None or previous_route.get("ast_sha256") != current_route.get("ast_sha256"):
            affected = ", ".join(current_route.get("use_cases", []))
            findings.append({
                "code": "API_HANDLER_DRIFT",
                "path": "src/basisbook/api/app.py",
                "message": (
                    f"API handler for '{route_key}' changed -> review affected use cases [{affected}] "
                    "and run 'make sync-use-cases-and-diagrams'"
                ),
            })
    if "operations" in computed_lock or "operations" in committed_lock:
        findings.extend(
            _compare_symbol_maps(
                (committed_lock.get("operations") or {}).get("symbols", {}),
                (computed_lock.get("operations") or {}).get("symbols", {}),
                code_prefix="OPS_",
            )
        )
    if not findings and dict(committed_lock) != dict(computed_lock):
        findings.append({
            "code": "LOCK_METADATA_DRIFT",
            "path": str(LOCK_REL_PATH),
            "message": f"{LOCK_REL_PATH} metadata drifted from catalog/code (run make sync-use-cases-and-diagrams)",
        })
    return findings


def _format_symbol_links(use_case: Mapping[str, Any]) -> str:
    rendered_links: list[str] = []
    for step in use_case.get("logic_flow", []):
        code_path = str(step.get("code_path", ""))
        symbol_name = str(step.get("symbol_name", ""))
        file_name = Path(code_path).name
        rendered_links.append(f"[`{file_name}::{symbol_name}`](../../{code_path})")
    return "<br>".join(rendered_links)


def _format_module_cell(use_case: Mapping[str, Any]) -> str:
    primary_module = str(use_case.get("primary_module", ""))
    target_module = str(use_case.get("target_module", ""))
    if use_case.get("implementation_state") == "IMPLEMENTED":
        return f"`{primary_module}`"
    return f"목표: `{target_module}`<br>(기점: `{primary_module}`)"


def _format_routes_cell(use_case: Mapping[str, Any]) -> str:
    active_routes = [f"`{route}`" for route in use_case.get("api_routes", [])]
    planned_routes = [f"`{route}` *(예정)*" for route in use_case.get("target_api_routes", [])]
    combined = active_routes + planned_routes
    return "<br>".join(combined) if combined else "도메인/CLI 전용"


def render_readme_table(catalog: Mapping[str, Any]) -> str:
    """Render deterministic Markdown table mapping all use cases to actors, modules, symbols, routes, and tests."""
    lines = [
        "| ID | 액터 | 영역 | 상태 | 담당 · 목표 모듈 | 핵심 코드 · 심볼 (AST 추적) | API 경로 | 검증 테스트 |",
        "| :---: | :--- | :--- | :---: | :--- | :--- | :--- | :--- |",
    ]
    for use_case in catalog.get("use_cases", []):
        test_path = str(use_case.get("test_path", ""))
        test_cell = f"[`{Path(test_path).name}`](../../{test_path})" if test_path else "-"
        actor_id = str(use_case.get("actor_id", ""))
        actor_cell = f"`{actor_id}` {use_case['actor']}" if actor_id else str(use_case["actor"])
        lines.append(
            f"| `{use_case['id']}` | {actor_cell} | {use_case['category_label']} "
            f"| {use_case['status']} | {_format_module_cell(use_case)} "
            f"| {_format_symbol_links(use_case)} | {_format_routes_cell(use_case)} | {test_cell} |"
        )
    return "\n".join(lines)


def render_spec_traceability_section(
    catalog: Mapping[str, Any], lock_payload: Mapping[str, Any]
) -> str:
    """Render deterministic module/route reverse coverage summary and full UC-to-code table."""
    use_cases = catalog.get("use_cases", [])
    first_id = str(use_cases[0]["id"]) if use_cases else "UC-01"
    last_id = str(use_cases[-1]["id"]) if use_cases else "UC-55"
    lines = [
        f"> 자동 동기화 정본: [`catalog.json`](catalog.json) · 액터 다이어그램: [`01-actor-use-case-diagrams.md`](01-actor-use-case-diagrams.md) · "
        f"AST 지문 잠금: [`code-sync.lock.json`](code-sync.lock.json) · "
        f"비즈니스 총 `{lock_payload['use_case_count']}`건(구현 `{lock_payload['implemented_use_case_count']}` · 명세 확정 `{lock_payload['planned_use_case_count']}`) · "
        f"추적 심볼 `{lock_payload['tracked_symbol_count']}`개 · 추적 API `{lock_payload['tracked_route_count']}`개 · "
        f"도메인 모듈 역방향 커버리지 `{len(lock_payload['covered_domain_modules'])}/{len(lock_payload['covered_domain_modules'])} (100%)`",
        "",
        "### 5.1 도메인 모듈 · API 역방향 추적 표 (Code -> Use Case)",
        "",
        "| 구현 모듈 / API 경로 | 연결된 유즈케이스 (`UC`) | 지문 검증 방식 |",
        "| :--- | :--- | :--- |",
    ]
    module_to_ucs: dict[str, set[str]] = {}
    for use_case in use_cases:
        if use_case.get("implementation_state") == "IMPLEMENTED":
            module_to_ucs.setdefault(str(use_case["primary_module"]), set()).add(str(use_case["id"]))
    for module_path in lock_payload.get("covered_domain_modules", []):
        linked = ", ".join(f"`{uc_id}`" for uc_id in sorted(module_to_ucs.get(module_path, set())))
        lines.append(f"| `{module_path}` | {linked} | AST 심볼 실존 + 정규화 AST SHA-256 잠금 |")
    for route_key, route_meta in lock_payload.get("api_routes", {}).items():
        linked = ", ".join(f"`{uc_id}`" for uc_id in route_meta.get("use_cases", []))
        lines.append(
            f"| `{route_key}` (`app.py::{route_meta['handler']}`) | {linked} | FastAPI 라우트 역방향 커버리지 + 핸들러 AST SHA-256 |"
        )
    lines.extend([
        "",
        f"### 5.2 전 비즈니스 유즈케이스별 담당 모듈 · 핵심 코드 · API · 테스트 매핑 (`{first_id}` ~ `{last_id}`)",
        "",
        render_readme_table(catalog),
    ])
    return "\n".join(lines)


def _replace_sync_slot(content: str, slot_id: str, rendered_block: str) -> str:
    pattern = re.compile(
        rf"(<!-- use-case-sync:start id=\"{re.escape(slot_id)}\" -->\n).*?(\n<!-- use-case-sync:end -->)",
        re.DOTALL,
    )
    if pattern.search(content) is None:
        raise ValueError(f"Missing use-case-sync slot '{slot_id}'")
    return pattern.sub(rf"\g<1>{rendered_block}\g<2>", content, count=1)


def _check_expected_file(
    file_path: Path, expected_content: str, *, code: str, rel_path: Path, label: str
) -> list[dict[str, str]]:
    if not file_path.is_file() or file_path.read_text(encoding="utf-8") != expected_content:
        return [{
            "code": code,
            "path": str(rel_path),
            "message": f"{rel_path} {label} drifted from catalog/code (run make sync-use-cases-and-diagrams)",
        }]
    return []


def _build_sync_summary(lock_payload: Mapping[str, Any]) -> dict[str, Any]:
    ops_section = lock_payload.get("operations") or {}
    return {
        "actor_count": lock_payload.get("actor_count", 0),
        "use_case_count": lock_payload["use_case_count"],
        "implemented_use_case_count": lock_payload["implemented_use_case_count"],
        "planned_use_case_count": lock_payload["planned_use_case_count"],
        "tracked_symbol_count": lock_payload["tracked_symbol_count"],
        "tracked_route_count": lock_payload["tracked_route_count"],
        "covered_domain_modules": len(lock_payload["covered_domain_modules"]),
        "ops_actor_count": ops_section.get("actor_count", 0),
        "ops_use_case_count": ops_section.get("use_case_count", 0),
        "ops_tracked_symbol_count": ops_section.get("tracked_symbol_count", 0),
    }


def sync_or_check_use_cases(repository_root: Path, *, write: bool) -> dict[str, Any]:
    """Run bidirectional code-to-use-case sync gates and Mermaid diagram generation in check or write mode."""
    catalog = json.loads((repository_root / CATALOG_REL_PATH).read_text(encoding="utf-8"))
    ops_catalog_path = repository_root / OPS_CATALOG_REL_PATH
    ops_catalog = (
        json.loads(ops_catalog_path.read_text(encoding="utf-8")) if ops_catalog_path.is_file() else None
    )
    lock_payload, findings = build_code_sync_lock(repository_root, catalog, ops_catalog=ops_catalog)
    readme_table = render_readme_table(catalog)
    spec_section = render_spec_traceability_section(catalog, lock_payload)

    lock_path = repository_root / LOCK_REL_PATH
    readme_path = repository_root / README_REL_PATH
    spec_path = repository_root / SPEC_REL_PATH
    actor_diagram_path = repository_root / ACTOR_DIAGRAM_REL_PATH
    ops_diagram_path = repository_root / OPS_DIAGRAM_REL_PATH

    expected_lock_text = json.dumps(lock_payload, ensure_ascii=False, indent=2) + "\n"
    expected_readme = _replace_sync_slot(readme_path.read_text(encoding="utf-8"), "readme.table", readme_table)
    expected_spec = _replace_sync_slot(spec_path.read_text(encoding="utf-8"), "spec.code-map", spec_section)
    expected_actor_diagram = (
        render_business_actor_diagrams_markdown(catalog) if catalog.get("actors") else None
    )
    expected_ops_diagram = (
        render_ops_actor_diagrams_markdown(ops_catalog) if ops_catalog is not None else None
    )

    if write:
        if findings:
            return {"verdict": "FAIL", "written": False, "findings": findings, "summary": _build_sync_summary(lock_payload)}
        lock_path.write_text(expected_lock_text, encoding="utf-8")
        readme_path.write_text(expected_readme, encoding="utf-8")
        spec_path.write_text(expected_spec, encoding="utf-8")
        if expected_actor_diagram is not None:
            actor_diagram_path.write_text(expected_actor_diagram, encoding="utf-8")
        if expected_ops_diagram is not None:
            ops_diagram_path.parent.mkdir(parents=True, exist_ok=True)
            ops_diagram_path.write_text(expected_ops_diagram, encoding="utf-8")
        return {"verdict": "PASS", "written": True, "findings": [], "summary": _build_sync_summary(lock_payload)}

    if not lock_path.is_file():
        findings.append({
            "code": "MISSING_CODE_SYNC_LOCK",
            "path": str(LOCK_REL_PATH),
            "message": f"Missing {LOCK_REL_PATH} (run make sync-use-cases-and-diagrams)",
        })
    else:
        findings.extend(compare_code_sync_lock(json.loads(lock_path.read_text(encoding="utf-8")), lock_payload))

    findings.extend(_check_expected_file(readme_path, expected_readme, code="README_TABLE_DRIFT", rel_path=README_REL_PATH, label="synced table"))
    findings.extend(_check_expected_file(spec_path, expected_spec, code="SPEC_TRACEABILITY_DRIFT", rel_path=SPEC_REL_PATH, label="code-map section"))
    if expected_actor_diagram is not None:
        findings.extend(_check_expected_file(actor_diagram_path, expected_actor_diagram, code="ACTOR_DIAGRAM_DRIFT", rel_path=ACTOR_DIAGRAM_REL_PATH, label="Mermaid actor diagram"))
    if expected_ops_diagram is not None:
        findings.extend(_check_expected_file(ops_diagram_path, expected_ops_diagram, code="OPS_DIAGRAM_DRIFT", rel_path=OPS_DIAGRAM_REL_PATH, label="Mermaid ops diagram"))

    return {
        "verdict": "PASS" if not findings else "FAIL",
        "written": False,
        "findings": findings,
        "summary": _build_sync_summary(lock_payload),
    }


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for bidirectional code-to-use-case sync and verification."""
    parser = argparse.ArgumentParser(description="basisbook bidirectional code-to-use-case sync gate.")
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--sync", action="store_true", help="Regenerate lockfile, tables, and Mermaid diagrams.")
    mode_group.add_argument("--check", action="store_true", help="Strictly verify forward/reverse coverage and AST drift.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parsed = parser.parse_args(argv)

    result = sync_or_check_use_cases(REPOSITORY_ROOT, write=parsed.sync)
    if parsed.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        summary = result["summary"]
        print(
            f"[{result['verdict']}] sync_use_cases: business_ucs={summary['use_case_count']}, "
            f"ops_ucs={summary['ops_use_case_count']}, symbols={summary['tracked_symbol_count']}, "
            f"ops_symbols={summary['ops_tracked_symbol_count']}, routes={summary['tracked_route_count']}, "
            f"findings={len(result['findings'])}"
        )
        for finding in result["findings"]:
            print(f"  - [{finding['code']}] {finding['path']}: {finding['message']}")
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
