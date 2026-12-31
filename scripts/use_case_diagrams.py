#!/usr/bin/env python3
# ---
# title: scripts.use_case_diagrams
# description: '비즈니스(A01~A12 · UC-01~55)와 운영(A13~A14 · OPS-01~08) 카탈로그에서 액터 기반 Mermaid 다이어그램 마크다운을 결정론적으로 렌더링하는 모듈'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] 12대 비즈니스 액터(55개 유즈케이스)와 2대 운영 액터(8개 운영 유즈케이스)를 수동으로 그리면
#   코드·구현 상태 변경 시 다이어그램이 낡아 어긋나므로, JSON 정본에서 Mermaid 마크다운을 자동 생성한다.
# [동작] 입력: 비즈니스 catalog.json 또는 운영 ops-use-cases.json ->
#   처리: 액터 집단별 총괄 flowchart LR 1장 + 액터별 상세 flowchart LR(액터->유즈케이스->모듈->경로/워크플로) 렌더링 ->
#   출력: YAML 헤더와 4절 주석이 포함된 결정론적 마크다운 문자열.
# [확인] scripts/sync_use_cases.py --check 및 scripts/test_sync_use_cases.py.
# [한계] 정적 구조 관계(액터·유즈케이스·모듈·API/워크플로·구현 상태)를 시각화하며 세부 예외 분기 시퀀스는 명세서 본문에 위임한다.

"""Deterministic Mermaid actor-use-case diagram renderer for separated business and operations catalogs."""

from __future__ import annotations

import re
from collections import OrderedDict
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

MERMAID_STYLE_DEFS: tuple[str, ...] = (
    "    classDef groupBox fill:#f8f9fa,stroke:#dadce0,color:#202124;",
    "    classDef actorNode fill:#e8f0fe,stroke:#1a73e8,color:#174ea6,font-weight:bold;",
    "    classDef implemented fill:#e6f4ea,stroke:#1e8e3e,color:#137333;",
    "    classDef plannedP0 fill:#fce8e6,stroke:#d93025,color:#a50e0e;",
    "    classDef planned fill:#fef7e0,stroke:#f9ab00,color:#b06000;",
    "    classDef moduleNode fill:#f1f3f4,stroke:#5f6368,color:#202124;",
    "    classDef routeNode fill:#f3e8fd,stroke:#9334e6,color:#681da8;",
)


def _sanitize_mermaid_text(raw_text: str, *, max_length: int = 0) -> str:
    cleaned = " ".join(str(raw_text).replace('"', "'").replace("->", "→").replace("\n", " ").split())
    if max_length > 0 and len(cleaned) > max_length:
        return f"{cleaned[: max_length - 1].rstrip()}…"
    return cleaned


def _safe_node_id(prefix: str, raw_key: str) -> str:
    normalized = re.sub(r"[^A-Za-z0-9]+", "_", raw_key).strip("_")
    return f"{prefix}_{normalized or 'item'}"


def _status_style_class(use_case: Mapping[str, Any]) -> str:
    if use_case.get("implementation_state") == "IMPLEMENTED":
        return "implemented"
    status_text = str(use_case.get("status", ""))
    if "P0" in status_text:
        return "plannedP0"
    return "planned"


def _short_status_tag(use_case: Mapping[str, Any]) -> str:
    if use_case.get("implementation_state") == "IMPLEMENTED":
        return "구현 완료"
    status_text = str(use_case.get("status", ""))
    if "P0" in status_text:
        return "P0 우선 예정"
    if "3차" in status_text:
        return "3차 예정"
    return "2차 예정"


def _group_use_cases_by_actor(
    actors: Sequence[Mapping[str, Any]], use_cases: Sequence[Mapping[str, Any]]
) -> OrderedDict[str, list[Mapping[str, Any]]]:
    grouped: OrderedDict[str, list[Mapping[str, Any]]] = OrderedDict(
        (str(actor["id"]), []) for actor in actors
    )
    for use_case in use_cases:
        actor_id = str(use_case.get("actor_id", ""))
        if actor_id in grouped:
            grouped[actor_id].append(use_case)
    return grouped


def _group_actors_by_cluster(
    actors: Sequence[Mapping[str, Any]],
) -> OrderedDict[str, tuple[str, list[Mapping[str, Any]]]]:
    clusters: OrderedDict[str, tuple[str, list[Mapping[str, Any]]]] = OrderedDict()
    for actor in actors:
        group_id = str(actor.get("group_id", "default"))
        group_label = str(actor.get("group_label", group_id))
        if group_id not in clusters:
            clusters[group_id] = (group_label, [])
        clusters[group_id][1].append(actor)
    return clusters


def _format_uc_id_range(use_cases: Sequence[Mapping[str, Any]]) -> str:
    if not use_cases:
        return "-"
    ids = [str(entry["id"]) for entry in use_cases]
    if len(ids) <= 4:
        return ", ".join(ids)
    return f"{ids[0]} ~ {ids[-1]} ({len(ids)}건)"


def _append_style_classes(
    lines: list[str], class_groups: Sequence[tuple[str, Sequence[str]]]
) -> None:
    lines.extend(MERMAID_STYLE_DEFS)
    for class_name, node_ids in class_groups:
        if node_ids:
            lines.append(f"    class {','.join(node_ids)} {class_name};")


def _render_overview_mermaid(
    actors: Sequence[Mapping[str, Any]],
    grouped_cases: Mapping[str, Sequence[Mapping[str, Any]]],
    *,
    root_label: str,
) -> list[str]:
    lines = [
        "```mermaid",
        "flowchart LR",
        f'    ROOT["{_sanitize_mermaid_text(root_label)}"]',
    ]
    actor_node_ids: list[str] = []
    summary_buckets: dict[str, list[str]] = {"implemented": [], "plannedP0": [], "planned": []}

    for group_id, (group_label, cluster_actors) in _group_actors_by_cluster(actors).items():
        subgraph_id = _safe_node_id("GRP", group_id)
        lines.append(f'    subgraph {subgraph_id}["{_sanitize_mermaid_text(group_label)}"]')
        for actor in cluster_actors:
            actor_id = str(actor["id"])
            actor_cases = grouped_cases.get(actor_id, ())
            actor_node = _safe_node_id("ACT", actor_id)
            actor_node_ids.append(actor_node)
            actor_label = _sanitize_mermaid_text(f"{actor_id} {actor['label']}")
            lines.append(f'        {actor_node}["{actor_label}<br/>총 {len(actor_cases)}건"]')

            implemented_count = sum(
                1 for entry in actor_cases if entry.get("implementation_state") == "IMPLEMENTED"
            )
            planned_count = len(actor_cases) - implemented_count
            has_p0 = any(_status_style_class(entry) == "plannedP0" for entry in actor_cases)
            summary_node = _safe_node_id("SUM", actor_id)
            id_range_text = _format_uc_id_range(actor_cases)
            lines.append(
                f'        {summary_node}["{id_range_text}<br/>구현 {implemented_count} · 예정 {planned_count}"]'
            )
            lines.append(f"        {actor_node} --> {summary_node}")
            bucket_name = "implemented" if planned_count == 0 else ("plannedP0" if has_p0 else "planned")
            summary_buckets[bucket_name].append(summary_node)
        lines.append("    end")
        lines.append(f"    ROOT --> {subgraph_id}")

    _append_style_classes(
        lines,
        [
            ("moduleNode", ["ROOT"]),
            ("actorNode", actor_node_ids),
            ("implemented", summary_buckets["implemented"]),
            ("plannedP0", summary_buckets["plannedP0"]),
            ("planned", summary_buckets["planned"]),
        ],
    )
    lines.append("```")
    return lines


def _extract_endpoint_targets(
    use_case: Mapping[str, Any], *, endpoint_mode: str
) -> list[tuple[str, str]]:
    if endpoint_mode == "workflows":
        workflows = [str(item) for item in use_case.get("workflows", []) if str(item)]
        return [(wf, Path(wf).name) for wf in workflows] if workflows else [("cli-only", "CLI / 로컬 실행")]
    active = [str(route) for route in use_case.get("api_routes", []) if str(route)]
    planned = [f"{route} (예정)" for route in use_case.get("target_api_routes", []) if str(route)]
    combined = active + planned
    return [(item, item) for item in combined] if combined else [("domain-cli", "도메인 · CLI 전용")]


def _render_actor_detail_mermaid(
    actor: Mapping[str, Any],
    actor_cases: Sequence[Mapping[str, Any]],
    *,
    endpoint_mode: str,
) -> list[str]:
    actor_id = str(actor["id"])
    actor_node = _safe_node_id("ACT", actor_id)
    actor_label = _sanitize_mermaid_text(f"{actor_id}: {actor['label']}")

    lines = [
        "```mermaid",
        "flowchart LR",
        f'    {actor_node}["{actor_label}"]',
    ]

    module_nodes: OrderedDict[str, str] = OrderedDict()
    endpoint_nodes: OrderedDict[str, str] = OrderedDict()
    edge_lines: list[str] = []
    class_buckets: dict[str, list[str]] = {"implemented": [], "plannedP0": [], "planned": []}

    for use_case in actor_cases:
        use_case_id = str(use_case["id"])
        use_case_node = _safe_node_id("ITEM", use_case_id)
        title_text = _sanitize_mermaid_text(str(use_case["title"]), max_length=48)
        status_tag = _short_status_tag(use_case)
        lines.append(f'    {use_case_node}["{use_case_id}: {title_text}<br/>[{status_tag}]"]')
        edge_lines.append(f"    {actor_node} --> {use_case_node}")
        class_buckets[_status_style_class(use_case)].append(use_case_node)

        is_implemented = use_case.get("implementation_state") == "IMPLEMENTED"
        module_path = str(
            use_case["primary_module"] if is_implemented else use_case["target_module"]
        )
        module_prefix = "모듈" if is_implemented else "목표 모듈"
        module_key = f"{module_prefix}:{module_path}"
        if module_key not in module_nodes:
            module_node = _safe_node_id("MOD", f"{actor_id}_{len(module_nodes) + 1}")
            module_nodes[module_key] = module_node
            short_mod = module_path.replace("src/basisbook/", "")
            lines.append(f'    {module_node}["{module_prefix}<br/>{_sanitize_mermaid_text(short_mod)}"]')
        edge_lines.append(f"    {use_case_node} --> {module_nodes[module_key]}")

        for endpoint_key, endpoint_label in _extract_endpoint_targets(use_case, endpoint_mode=endpoint_mode):
            if endpoint_key not in endpoint_nodes:
                endpoint_node = _safe_node_id("EP", f"{actor_id}_{len(endpoint_nodes) + 1}")
                endpoint_nodes[endpoint_key] = endpoint_node
                lines.append(f'    {endpoint_node}["{_sanitize_mermaid_text(endpoint_label, max_length=46)}"]')
            edge_lines.append(f"    {module_nodes[module_key]} --> {endpoint_nodes[endpoint_key]}")

    lines.extend(OrderedDict.fromkeys(edge_lines))
    _append_style_classes(
        lines,
        [
            ("actorNode", [actor_node]),
            ("implemented", class_buckets["implemented"]),
            ("plannedP0", class_buckets["plannedP0"]),
            ("planned", class_buckets["planned"]),
            ("moduleNode", list(module_nodes.values())),
            ("routeNode", list(endpoint_nodes.values())),
        ],
    )
    lines.append("```")
    return lines


def _render_actor_summary_table(
    actor_cases: Sequence[Mapping[str, Any]], *, endpoint_mode: str, relative_prefix: str
) -> list[str]:
    endpoint_header = "워크플로" if endpoint_mode == "workflows" else "API 경로"
    lines = [
        f"| ID | 유즈케이스 | 상태 | 담당 · 목표 모듈 | {endpoint_header} | 검증 테스트 |",
        "| :---: | :--- | :---: | :--- | :--- | :--- |",
    ]
    for use_case in actor_cases:
        is_implemented = use_case.get("implementation_state") == "IMPLEMENTED"
        primary_module = str(use_case.get("primary_module", ""))
        target_module = str(use_case.get("target_module", ""))
        module_cell = (
            f"`{primary_module}`"
            if is_implemented
            else f"목표: `{target_module}`<br>(기점: `{primary_module}`)"
        )
        endpoints = _extract_endpoint_targets(use_case, endpoint_mode=endpoint_mode)
        endpoint_cell = "<br>".join(f"`{label}`" for _, label in endpoints)
        test_path = str(use_case.get("test_path", ""))
        test_cell = f"[`{Path(test_path).name}`]({relative_prefix}{test_path})" if test_path else "-"
        lines.append(
            f"| `{use_case['id']}` | {use_case['title']} | {use_case['status']} "
            f"| {module_cell} | {endpoint_cell} | {test_cell} |"
        )
    return lines


def render_business_actor_diagrams_markdown(catalog: Mapping[str, Any]) -> str:
    """Render complete business actor Mermaid diagram Markdown (A01~A12, UC-01~UC-55)."""
    actors = list(catalog.get("actors", []))
    use_cases = list(catalog.get("use_cases", []))
    grouped_cases = _group_use_cases_by_actor(actors, use_cases)
    implemented_count = sum(1 for entry in use_cases if entry.get("implementation_state") == "IMPLEMENTED")
    planned_count = len(use_cases) - implemented_count
    first_id = str(use_cases[0]["id"]) if use_cases else "UC-01"
    last_id = str(use_cases[-1]["id"]) if use_cases else "UC-55"

    lines = [
        "---",
        f"title: basisbook 비즈니스 액터별 유즈케이스 Mermaid 다이어그램 ({first_id} ~ {last_id})",
        f"description: '12대 비즈니스·감사·외부 전문자격사 액터(A01~A12)의 {len(use_cases)}개 비즈니스 유즈케이스를 catalog.json에서 자동 생성한 Mermaid 다이어그램 정본'",
        "authors: [coralstay, ai-antigravity]",
        "license: Apache-2.0",
        "status: draft",
        "created_date: '2027-01-01'",
        "updated_date: '2027-01-01'",
        "---",
        "",
        f"# `basisbook` 비즈니스 액터별 유즈케이스 다이어그램 (`A01` ~ `A12` · `{first_id}` ~ `{last_id}`)",
        "",
        "<!-- [왜] 12대 비즈니스 액터(구매·총지배인·F&B/OTA·컨시어지·사무/IT·노무·시설·건축/인허가·자금/보험·자산/세무/회계·보안/감사·15개 전문자격사)가 사용하는 55개 유즈케이스를 한눈에 파악하고 코드와 동기화한다. -->",
        "<!-- [동작] scripts/sync_use_cases.py가 docs/use-cases/catalog.json에서 총괄 Mermaid 1장과 액터별 상세 Mermaid 12장(총 13장)을 결정론적으로 자동 생성한다. -->",
        "<!-- [확인] make check-use-cases-and-ast (catalog.json과 본 문서 간 불일치 0건 검증). -->",
        "<!-- [한계] 내부 기준 데이터·플랫폼/SRE 운영 유즈케이스(A13~A14 · OPS-01~OPS-08)는 의도적으로 분리해 docs/runbooks/ops-actor-use-case-diagrams.md에서 별도 관리한다. -->",
        "",
        "> 비즈니스 정본: [`catalog.json`](catalog.json) · 요약 지도: [`README.md`](README.md) · 상세 명세서: [`00-complete-user-use-case-specification.md`](00-complete-user-use-case-specification.md) · 분리된 운영 다이어그램(`A13`~`A14`): [`ops-actor-use-case-diagrams.md`](../runbooks/ops-actor-use-case-diagrams.md)",
        f"> 현황 요약: 비즈니스 액터 **`{len(actors)}`명** · 총 유즈케이스 **`{len(use_cases)}`건** (구현·검증 완료 `{implemented_count}`건 · 명세 확정 예정 `{planned_count}`건) · 색상 범례: 초록(`구현 완료`) · 빨강(`P0 최우선 예정`) · 노랑(`2차/3차 예정`)",
        "",
        "---",
        "",
        "## 1. 비즈니스 전체 액터 총괄 지도 (`4개 집단 · 12대 액터 · 55개 유즈케이스`)",
        "",
    ]
    lines.extend(
        _render_overview_mermaid(
            actors,
            grouped_cases,
            root_label=f"basisbook 비즈니스 영역 ({len(actors)}대 액터 · {len(use_cases)}건)",
        )
    )
    lines.extend(["", "---", "", "## 2. 액터별 상세 유즈케이스 다이어그램 (`A01` ~ `A12`)", ""])

    for actor in actors:
        actor_id = str(actor["id"])
        actor_cases = grouped_cases.get(actor_id, [])
        actor_impl = sum(1 for entry in actor_cases if entry.get("implementation_state") == "IMPLEMENTED")
        lines.extend([
            f"### {actor_id}. {actor['label']} (`{len(actor_cases)}`건 · 구현 `{actor_impl}` / 예정 `{len(actor_cases) - actor_impl}`)",
            "",
            f"- **소속 집단**: {actor['group_label']}",
            f"- **역할 요약**: {actor['role_summary']}",
            "",
        ])
        lines.extend(_render_actor_detail_mermaid(actor, actor_cases, endpoint_mode="api"))
        lines.append("")
        lines.extend(_render_actor_summary_table(actor_cases, endpoint_mode="api", relative_prefix="../../"))
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_ops_actor_diagrams_markdown(ops_catalog: Mapping[str, Any]) -> str:
    """Render separated operations actor Mermaid diagram Markdown (A13~A14, OPS-01~OPS-08)."""
    actors = list(ops_catalog.get("actors", []))
    use_cases = list(ops_catalog.get("use_cases", []))
    grouped_cases = _group_use_cases_by_actor(actors, use_cases)
    implemented_count = sum(1 for entry in use_cases if entry.get("implementation_state") == "IMPLEMENTED")
    planned_count = len(use_cases) - implemented_count
    first_id = str(use_cases[0]["id"]) if use_cases else "OPS-01"
    last_id = str(use_cases[-1]["id"]) if use_cases else "OPS-08"

    lines = [
        "---",
        f"title: basisbook 운영 액터별 유즈케이스 Mermaid 다이어그램 ({first_id} ~ {last_id})",
        f"description: '기준 데이터·외곽 전처리 운영자(A13)와 플랫폼·SRE·릴리스 운영자(A14)의 {len(use_cases)}개 운영 유즈케이스 Mermaid 다이어그램 정본'",
        "authors: [coralstay, ai-antigravity]",
        "license: Apache-2.0",
        "status: draft",
        "created_date: '2027-01-01'",
        "updated_date: '2027-01-01'",
        "---",
        "",
        f"# `basisbook` 운영 액터별 유즈케이스 다이어그램 (`A13` ~ `A14` · `{first_id}` ~ `{last_id}`)",
        "",
        "<!-- [왜] 서비스 이용자(비즈니스) 유즈케이스와 내부 데이터 팩·배포·롤백·비용·거버넌스 운영 유즈케이스를 물리 분리해 책임 경계와 운영 절차를 명확히 한다. -->",
        "<!-- [동작] scripts/sync_use_cases.py가 docs/runbooks/ops-use-cases.json에서 운영 총괄 Mermaid 1장과 운영 액터별 상세 Mermaid 2장(총 3장) 및 코드 추적 표를 자동 생성한다. -->",
        "<!-- [확인] make check-use-cases-and-ast (ops-use-cases.json과 본 문서·스크립트 AST 지문 불일치 0건 검증). -->",
        "<!-- [한계] 비즈니스 이용자 유즈케이스(A01~A12 · UC-01~UC-55)는 docs/use-cases/01-actor-use-case-diagrams.md에서 별도 관리한다. -->",
        "",
        "> 운영 정본: [`ops-use-cases.json`](ops-use-cases.json) · 배포 전략: [`DEPLOYMENT_STRATEGY.md`](../DEPLOYMENT_STRATEGY.md) · SRE 기준: [`SRE_OPERATIONS_STANDARD.md`](../SRE_OPERATIONS_STANDARD.md) · 분리된 비즈니스 다이어그램(`A01`~`A12`): [`01-actor-use-case-diagrams.md`](../use-cases/01-actor-use-case-diagrams.md)",
        f"> 현황 요약: 운영 액터 **`{len(actors)}`명** · 총 운영 유즈케이스 **`{len(use_cases)}`건** (구현·검증 완료 `{implemented_count}`건 · 명세 확정 예정 `{planned_count}`건) · 색상 범례: 초록(`구현 완료`) · 빨강(`P0 보강 예정`) · 노랑(`2차 예정`)",
        "",
        "---",
        "",
        "## 1. 운영 전체 액터 총괄 지도 (`2개 운영 집단 · 2대 운영 액터 · 8개 운영 유즈케이스`)",
        "",
    ]
    lines.extend(
        _render_overview_mermaid(
            actors,
            grouped_cases,
            root_label=f"basisbook 운영 영역 ({len(actors)}대 액터 · {len(use_cases)}건)",
        )
    )
    lines.extend(["", "---", "", "## 2. 운영 액터별 상세 유즈케이스 다이어그램 (`A13` ~ `A14`)", ""])

    for actor in actors:
        actor_id = str(actor["id"])
        actor_cases = grouped_cases.get(actor_id, [])
        actor_impl = sum(1 for entry in actor_cases if entry.get("implementation_state") == "IMPLEMENTED")
        lines.extend([
            f"### {actor_id}. {actor['label']} (`{len(actor_cases)}`건 · 구현 `{actor_impl}` / 예정 `{len(actor_cases) - actor_impl}`)",
            "",
            f"- **소속 집단**: {actor['group_label']}",
            f"- **역할 요약**: {actor['role_summary']}",
            "",
        ])
        lines.extend(_render_actor_detail_mermaid(actor, actor_cases, endpoint_mode="workflows"))
        lines.append("")
        lines.extend(_render_actor_summary_table(actor_cases, endpoint_mode="workflows", relative_prefix="../../"))
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"
