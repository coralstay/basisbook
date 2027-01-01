#!/usr/bin/env python3
# ---
# title: scripts.check_openapi_compat
# description: 'OpenAPI 3.1(JSON Schema 2020-12) 요청 반공변·응답 공변 하위 호환성(Breaking Change) 자동 Diff 게이트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 백엔드 라우트·Pydantic 스키마 변경이 기존 워크스페이스 UI나 외부 호출자를 깨뜨리는 파괴적 계약 변경
#   (경로 삭제, 필수 요청 필드 추가, 응답 필드 삭제, 비널 필드의 null 허용 전환 등)을 PR 단계에서 자동 차단한다.
# [동작] 입력: 기준(base 또는 git --base-ref)과 대상(head) OpenAPI 3.1 JSON 및 허용 목록 ->
#   처리: $ref 해소 및 JSON Schema 2020-12 type 배열 정규화 후 요청(반공변)·응답(공변) 10대 규칙 대조 ->
#   출력: PASS/FAIL 판정 및 JSON/텍스트 파괴적 변경 목록.
# [확인] scripts/test_openapi_contracts.py 및 python3 -B scripts/check_openapi_compat.py --json.
# [한계] 런타임 도메인 의미 변경(예: 동일 문자열 필드의 단위 변경)은 정적 스키마 비교만으로 판별할 수 없어 통합 테스트와 병행한다.

"""OpenAPI 3.1 / JSON Schema 2020-12 backward-compatibility diff gate for basisbook."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

HTTP_METHODS: tuple[str, ...] = ("get", "post", "put", "patch", "delete", "head", "options", "trace")
DEFAULT_SPEC_REL_PATH = Path("contracts/openapi/basisbook-v1.openapi.json")
DEFAULT_ALLOWLIST_REL_PATH = Path("contracts/openapi/breaking-allowlist.json")


@dataclass(frozen=True)
class BreakingChange:
    """Single backward-incompatible OpenAPI contract change."""

    rule: str
    location: str
    detail: str


def _resolve_ref(
    document: dict[str, Any],
    schema: Any,
    visited_refs: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """Resolve local JSON Pointer $ref definitions safely with cycle protection."""
    if not isinstance(schema, dict):
        return {}
    ref_pointer = schema.get("$ref")
    if not isinstance(ref_pointer, str) or not ref_pointer.startswith("#/") or ref_pointer in visited_refs:
        return schema
    current_node: Any = document
    for segment in ref_pointer[2:].split("/"):
        unescaped_segment = segment.replace("~1", "/").replace("~0", "~")
        if not isinstance(current_node, dict) or unescaped_segment not in current_node:
            return schema
        current_node = current_node[unescaped_segment]
    resolved_target = _resolve_ref(document, current_node, visited_refs | {ref_pointer})
    merged_schema = dict(resolved_target)
    for key, value in schema.items():
        if key != "$ref":
            merged_schema[key] = value
    return merged_schema


def _collect_raw_type_tokens(raw_type: Any) -> tuple[set[str], bool]:
    discovered_types: set[str] = set()
    is_nullable = False
    type_items = [raw_type] if isinstance(raw_type, str) else (raw_type if isinstance(raw_type, list) else [])
    for entry in type_items:
        if entry == "null":
            is_nullable = True
        elif isinstance(entry, str):
            discovered_types.add(entry)
    return discovered_types, is_nullable


def _extract_schema_types(schema: dict[str, Any]) -> tuple[frozenset[str], bool]:
    """Normalize OpenAPI 3.1 type / nullable / anyOf / oneOf into (non_null_types, is_nullable)."""
    discovered_types, is_nullable = _collect_raw_type_tokens(schema.get("type"))
    is_nullable = is_nullable or bool(schema.get("nullable", False))
    for union_key in ("anyOf", "oneOf"):
        variants = schema.get(union_key)
        if not isinstance(variants, list):
            continue
        for variant in variants:
            if isinstance(variant, dict):
                nested_types, nested_nullable = _extract_schema_types(variant)
                discovered_types.update(nested_types)
                is_nullable = is_nullable or nested_nullable
    return frozenset(discovered_types), is_nullable


def _collect_properties_and_required(
    document: dict[str, Any],
    schema: dict[str, Any],
) -> tuple[dict[str, dict[str, Any]], set[str]]:
    """Collect effective object properties and required field names including allOf composition."""
    resolved_schema = _resolve_ref(document, schema)
    properties_map: dict[str, dict[str, Any]] = {}
    required_fields: set[str] = set()

    if isinstance(resolved_schema.get("allOf"), list):
        for member in resolved_schema["allOf"]:
            nested_props, nested_req = _collect_properties_and_required(
                document, _resolve_ref(document, member)
            )
            properties_map.update(nested_props)
            required_fields.update(nested_req)

    if isinstance(resolved_schema.get("properties"), dict):
        for prop_name, prop_schema in resolved_schema["properties"].items():
            if isinstance(prop_schema, dict):
                properties_map[str(prop_name)] = _resolve_ref(document, prop_schema)

    if isinstance(resolved_schema.get("required"), list):
        required_fields.update(str(field_name) for field_name in resolved_schema["required"])

    return properties_map, required_fields


def _check_type_variance(
    base_schema: dict[str, Any],
    head_schema: dict[str, Any],
    location: str,
    direction: str,
    findings: list[BreakingChange],
) -> None:
    base_types, base_nullable = _extract_schema_types(base_schema)
    head_types, head_nullable = _extract_schema_types(head_schema)
    if not base_types or not head_types:
        return

    if direction == "request":
        removed_types = base_types - head_types
        if removed_types and not (removed_types == {"integer"} and "number" in head_types):
            findings.append(
                BreakingChange(
                    rule="REQUEST_TYPE_NARROWED",
                    location=location,
                    detail=f"accepted request types narrowed: {sorted(base_types)} -> {sorted(head_types)}",
                )
            )
        if base_nullable and not head_nullable:
            findings.append(
                BreakingChange(
                    rule="REQUEST_NULLABLE_REMOVED",
                    location=location,
                    detail="request field no longer accepts null",
                )
            )
        return

    added_types = head_types - base_types
    if added_types:
        findings.append(
            BreakingChange(
                rule="RESPONSE_TYPE_CHANGED",
                location=location,
                detail=f"response types widened/changed: {sorted(base_types)} -> {sorted(head_types)}",
            )
        )
    if not base_nullable and head_nullable:
        findings.append(
            BreakingChange(
                rule="RESPONSE_NULLABLE_ADDED",
                location=location,
                detail="previously non-null response field became nullable",
            )
        )


def _check_enum_variance(
    base_schema: dict[str, Any],
    head_schema: dict[str, Any],
    location: str,
    direction: str,
    findings: list[BreakingChange],
) -> None:
    base_enum = base_schema.get("enum")
    head_enum = head_schema.get("enum")
    if not (isinstance(base_enum, list) and isinstance(head_enum, list)):
        return
    base_values = {json.dumps(item, sort_keys=True) for item in base_enum}
    head_values = {json.dumps(item, sort_keys=True) for item in head_enum}
    if direction == "request":
        removed_values = base_values - head_values
        if removed_values:
            findings.append(
                BreakingChange(
                    rule="REQUEST_ENUM_NARROWED",
                    location=location,
                    detail=f"request enum values removed: {sorted(removed_values)}",
                )
            )
    else:
        added_values = head_values - base_values
        if added_values:
            findings.append(
                BreakingChange(
                    rule="RESPONSE_ENUM_WIDENED",
                    location=location,
                    detail=f"unexpected response enum values added: {sorted(added_values)}",
                )
            )


def _compare_schema(
    base_doc: dict[str, Any],
    head_doc: dict[str, Any],
    base_raw: Any,
    head_raw: Any,
    location: str,
    *,
    direction: str,
    findings: list[BreakingChange],
    depth: int = 0,
) -> None:
    """Compare two schemas with variance: request is contravariant, response is covariant."""
    if depth > 14:
        return
    base_schema = _resolve_ref(base_doc, base_raw)
    head_schema = _resolve_ref(head_doc, head_raw)
    if not base_schema or not head_schema:
        return

    _check_type_variance(base_schema, head_schema, location, direction, findings)
    _check_enum_variance(base_schema, head_schema, location, direction, findings)

    base_props, base_required = _collect_properties_and_required(base_doc, base_schema)
    head_props, head_required = _collect_properties_and_required(head_doc, head_schema)

    if base_props or head_props:
        _check_object_property_variance(
            base_props, base_required, head_props, head_required, location, direction, findings
        )
        for shared_field in sorted(set(base_props) & set(head_props)):
            _compare_schema(
                base_doc,
                head_doc,
                base_props[shared_field],
                head_props[shared_field],
                f"{location}.{shared_field}",
                direction=direction,
                findings=findings,
                depth=depth + 1,
            )

    if "items" in base_schema and "items" in head_schema:
        _compare_schema(
            base_doc,
            head_doc,
            base_schema["items"],
            head_schema["items"],
            f"{location}[]",
            direction=direction,
            findings=findings,
            depth=depth + 1,
        )


def _check_object_property_variance(
    base_props: dict[str, dict[str, Any]],
    base_required: set[str],
    head_props: dict[str, dict[str, Any]],
    head_required: set[str],
    location: str,
    direction: str,
    findings: list[BreakingChange],
) -> None:
    if direction == "request":
        for added_required_field in sorted(head_required - base_required):
            findings.append(
                BreakingChange(
                    rule="REQUEST_REQUIRED_FIELD_ADDED",
                    location=f"{location}.{added_required_field}",
                    detail=f"new required request field '{added_required_field}' breaks existing callers",
                )
            )
        return

    for removed_field in sorted(set(base_props) - set(head_props)):
        findings.append(
            BreakingChange(
                rule="RESPONSE_FIELD_REMOVED",
                location=f"{location}.{removed_field}",
                detail=f"response property '{removed_field}' removed",
            )
        )
    for relaxed_required_field in sorted((base_required - head_required) & set(head_props)):
        findings.append(
            BreakingChange(
                rule="RESPONSE_REQUIRED_REMOVED",
                location=f"{location}.{relaxed_required_field}",
                detail=f"previously required response field '{relaxed_required_field}' became optional",
            )
        )


def _index_parameters(
    document: dict[str, Any],
    path_item: dict[str, Any],
    operation: dict[str, Any],
) -> dict[tuple[str, str], dict[str, Any]]:
    indexed: dict[tuple[str, str], dict[str, Any]] = {}
    for source in (path_item.get("parameters", []), operation.get("parameters", [])):
        if not isinstance(source, list):
            continue
        for raw_param in source:
            resolved_param = _resolve_ref(document, raw_param)
            param_in = str(resolved_param.get("in", ""))
            param_name = str(resolved_param.get("name", ""))
            if param_in and param_name:
                indexed[(param_in, param_name)] = resolved_param
    return indexed


def _compare_operation_parameters(
    base_doc: dict[str, Any],
    head_doc: dict[str, Any],
    base_params: dict[tuple[str, str], dict[str, Any]],
    head_params: dict[tuple[str, str], dict[str, Any]],
    op_location: str,
    findings: list[BreakingChange],
) -> None:
    for param_key, base_param in sorted(base_params.items()):
        param_location = f"{op_location} param({param_key[0]}:{param_key[1]})"
        if param_key not in head_params:
            findings.append(
                BreakingChange(
                    rule="PARAMETER_REMOVED",
                    location=param_location,
                    detail=f"Parameter '{param_key[1]}' ({param_key[0]}) was removed",
                )
            )
            continue
        head_param = head_params[param_key]
        if not bool(base_param.get("required", False)) and bool(head_param.get("required", False)):
            findings.append(
                BreakingChange(
                    rule="PARAMETER_MADE_REQUIRED",
                    location=param_location,
                    detail=f"Optional parameter '{param_key[1]}' became required",
                )
            )
        _compare_schema(
            base_doc,
            head_doc,
            base_param.get("schema"),
            head_param.get("schema"),
            param_location,
            direction="request",
            findings=findings,
        )

    for param_key, head_param in sorted(head_params.items()):
        if param_key not in base_params and bool(head_param.get("required", False)):
            findings.append(
                BreakingChange(
                    rule="REQUIRED_PARAMETER_ADDED",
                    location=f"{op_location} param({param_key[0]}:{param_key[1]})",
                    detail=f"New required parameter '{param_key[1]}' ({param_key[0]}) added",
                )
            )


def _compare_request_body(
    base_doc: dict[str, Any],
    head_doc: dict[str, Any],
    base_op: dict[str, Any],
    head_op: dict[str, Any],
    op_location: str,
    findings: list[BreakingChange],
) -> None:
    base_body = _resolve_ref(base_doc, base_op.get("requestBody"))
    head_body = _resolve_ref(head_doc, head_op.get("requestBody"))
    if head_body and bool(head_body.get("required", False)) and not bool(base_body.get("required", False)):
        findings.append(
            BreakingChange(
                rule="REQUEST_BODY_MADE_REQUIRED",
                location=f"{op_location} requestBody",
                detail="Request body became required",
            )
        )
    base_content = base_body.get("content", {}) if isinstance(base_body, dict) else {}
    head_content = head_body.get("content", {}) if isinstance(head_body, dict) else {}
    for media_type, base_media in sorted(base_content.items()):
        if media_type not in head_content:
            findings.append(
                BreakingChange(
                    rule="REQUEST_CONTENT_TYPE_REMOVED",
                    location=f"{op_location} requestBody[{media_type}]",
                    detail=f"Request media type '{media_type}' removed",
                )
            )
            continue
        _compare_schema(
            base_doc,
            head_doc,
            base_media.get("schema"),
            head_content[media_type].get("schema"),
            f"{op_location} requestBody[{media_type}]",
            direction="request",
            findings=findings,
        )


def _compare_success_responses(
    base_doc: dict[str, Any],
    head_doc: dict[str, Any],
    base_op: dict[str, Any],
    head_op: dict[str, Any],
    op_location: str,
    findings: list[BreakingChange],
) -> None:
    base_responses = base_op.get("responses", {})
    head_responses = head_op.get("responses", {})
    for status_code, base_resp_raw in sorted(base_responses.items()):
        if not str(status_code).startswith("2"):
            continue
        if status_code not in head_responses:
            findings.append(
                BreakingChange(
                    rule="RESPONSE_STATUS_REMOVED",
                    location=f"{op_location} response[{status_code}]",
                    detail=f"Success response status '{status_code}' removed",
                )
            )
            continue
        base_resp = _resolve_ref(base_doc, base_resp_raw)
        head_resp = _resolve_ref(head_doc, head_responses[status_code])
        base_content = base_resp.get("content", {}) if isinstance(base_resp, dict) else {}
        head_content = head_resp.get("content", {}) if isinstance(head_resp, dict) else {}
        for media_type, base_media in sorted(base_content.items()):
            if media_type not in head_content:
                findings.append(
                    BreakingChange(
                        rule="RESPONSE_CONTENT_TYPE_REMOVED",
                        location=f"{op_location} response[{status_code}][{media_type}]",
                        detail=f"Response media type '{media_type}' removed",
                    )
                )
                continue
            _compare_schema(
                base_doc,
                head_doc,
                base_media.get("schema"),
                head_content[media_type].get("schema"),
                f"{op_location} response[{status_code}][{media_type}]",
                direction="response",
                findings=findings,
            )


def compare_openapi_specs(
    base_doc: dict[str, Any],
    head_doc: dict[str, Any],
    *,
    allowlist_entries: Sequence[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Compare base vs head OpenAPI 3.1 documents and return breaking-change audit report."""
    findings: list[BreakingChange] = []
    base_paths = base_doc.get("paths", {})
    head_paths = head_doc.get("paths", {})

    for path_key in sorted(base_paths):
        base_path_item = base_paths[path_key]
        if path_key not in head_paths:
            findings.append(
                BreakingChange(rule="PATH_REMOVED", location=path_key, detail=f"API path '{path_key}' was removed")
            )
            continue
        head_path_item = head_paths[path_key]
        for method in HTTP_METHODS:
            if method not in base_path_item:
                continue
            op_location = f"{method.upper()} {path_key}"
            if method not in head_path_item:
                findings.append(
                    BreakingChange(
                        rule="OPERATION_REMOVED",
                        location=op_location,
                        detail=f"Operation '{op_location}' was removed",
                    )
                )
                continue
            base_op = base_path_item[method]
            head_op = head_path_item[method]
            _compare_operation_parameters(
                base_doc,
                head_doc,
                _index_parameters(base_doc, base_path_item, base_op),
                _index_parameters(head_doc, head_path_item, head_op),
                op_location,
                findings,
            )
            _compare_request_body(base_doc, head_doc, base_op, head_op, op_location, findings)
            _compare_success_responses(base_doc, head_doc, base_op, head_op, op_location, findings)

    allowed_pairs = {
        (str(entry.get("rule", "")), str(entry.get("location", "")))
        for entry in (allowlist_entries or [])
        if entry.get("reason")
    }
    active_findings: list[dict[str, str]] = []
    allowlisted_findings: list[dict[str, str]] = []
    for item in findings:
        serialized = {"rule": item.rule, "location": item.location, "detail": item.detail}
        if (item.rule, item.location) in allowed_pairs:
            allowlisted_findings.append(serialized)
        else:
            active_findings.append(serialized)

    return {
        "verdict": "PASS" if not active_findings else "FAIL",
        "summary": {
            "base_paths": len(base_paths),
            "head_paths": len(head_paths),
            "breaking_changes": len(active_findings),
            "allowlisted_changes": len(allowlisted_findings),
        },
        "breaking_changes": active_findings,
        "allowlisted_changes": allowlisted_findings,
    }


def load_spec_from_git_ref(repository_root: Path, git_ref: str, spec_rel_path: Path) -> dict[str, Any] | None:
    """Load an OpenAPI JSON snapshot from a given Git ref, or return None if absent in base ref."""
    git_object = f"{git_ref}:{spec_rel_path.as_posix()}"
    process = subprocess.run(
        ["git", "show", git_object],
        cwd=str(repository_root),
        capture_output=True,
        text=True,
        check=False,
    )
    if process.returncode != 0:
        if "does not exist" in process.stderr or "exists on disk, but not in" in process.stderr:
            return None
        raise RuntimeError(f"git show {git_object} failed: {process.stderr.strip()}")
    return json.loads(process.stdout)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Enforce OpenAPI 3.1 backward compatibility between base and head contracts."
    )
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--base", type=Path, default=None, help="Path to base OpenAPI 3.1 JSON file")
    parser.add_argument("--base-ref", type=str, default=None, help="Git ref for base OpenAPI snapshot")
    parser.add_argument("--head", type=Path, default=DEFAULT_SPEC_REL_PATH, help="Path to head OpenAPI 3.1 JSON file")
    parser.add_argument("--allowlist", type=Path, default=DEFAULT_ALLOWLIST_REL_PATH)
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    parsed_args = parse_args(argv)
    repository_root = parsed_args.repo_root.resolve()
    head_path = parsed_args.head if parsed_args.head.is_absolute() else repository_root / parsed_args.head
    head_doc = json.loads(head_path.read_text(encoding="utf-8"))

    if parsed_args.base is not None:
        base_path = parsed_args.base if parsed_args.base.is_absolute() else repository_root / parsed_args.base
        base_doc = json.loads(base_path.read_text(encoding="utf-8"))
    elif parsed_args.base_ref:
        spec_rel = head_path.relative_to(repository_root)
        loaded_base = load_spec_from_git_ref(repository_root, parsed_args.base_ref, spec_rel)
        base_doc = loaded_base if loaded_base is not None else head_doc
    else:
        base_doc = head_doc

    allowlist_path = (
        parsed_args.allowlist if parsed_args.allowlist.is_absolute() else repository_root / parsed_args.allowlist
    )
    allowlist_entries: list[dict[str, Any]] = []
    if allowlist_path.is_file():
        allowlist_entries = json.loads(allowlist_path.read_text(encoding="utf-8")).get("allowlist", [])

    report = compare_openapi_specs(base_doc, head_doc, allowlist_entries=allowlist_entries)
    if parsed_args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        summary = report["summary"]
        print(
            f"[OPENAPI COMPAT {report['verdict']}] "
            f"paths={summary['base_paths']}->{summary['head_paths']} "
            f"breaking={summary['breaking_changes']} "
            f"allowlisted={summary['allowlisted_changes']}"
        )
        for item in report["breaking_changes"]:
            print(f"  - {item['rule']} [{item['location']}]: {item['detail']}", file=sys.stderr)
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
