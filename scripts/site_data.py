#!/usr/bin/env python3
# ---
# title: scripts.site_data
# description: 'basisbook 온보딩 정적 허브 데이터 조립 · AST 포트 추출 · 경로 살균 · OWASP ASVS 정적 보안 감사 순수 코어'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] 실제 파이썬 코드(도메인 모델·정책·AST 포트 계약)·기술 스택 정본·해부 장에서 온보딩 웹 허브 데이터를
#   자동 파생하고, OWASP ASVS 정적 웹 보안·경로 비유출·상대 링크 실존·정적 HTML 폴백 일치를 결정론적으로 감사한다.
# [동작] 입력: repository_root 및 docs/ 자산 ->
#   처리: 실저장소 파일 수·포트 AST 시그니처·catalog.json·docs/anatomy/*.md 파생, /Users·/home 및 비밀 키 스캔,
#   엄격 CSP·위험 JS/CSS/SVG 싱크·DOM ID 배선·정적 HTML 폴백·data.js 무결성·상대 링크 검증 ->
#   출력: 결정론적 데이터 사전 및 위반 Finding 목록.
# [확인] python3 -B scripts/build_site.py --check --strict --json, scripts/test_showcase_site.py.
# [한계] 오프라인 정적 자산·코드 정본 정합성을 감사하며 브라우저 시각 렌더링 스모크는 별도 수행한다.

"""Pure functional core for basisbook onboarding showcase assembly and static security auditing."""

from __future__ import annotations

import ast
import json
import posixpath
import re
from collections.abc import Mapping, Sequence
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from render_mermaid_diagrams import (
    extract_mermaid_blocks_from_markdown,
    verify_rendered_diagrams,
)
from showcase_catalog import (
    BLOB_BASE,
    CONTROL_LAYER_DEFINITIONS,
    FALSIFICATION_EXPERIMENTS,
    PAGES_URL,
    REFERENCE_PILLAR_DEFINITIONS,
    REPO_URL,
)

SCHEMA_VERSION = 1
DATA_JS_PREFIX = '"use strict";\nwindow.BASISBOOK_SHOWCASE_DATA = '

_HOME_PATH_RE = re.compile(r"/(?:Users|home)/[A-Za-z0-9][A-Za-z0-9._-]*")
_SECRET_LEAK_RE = re.compile(
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"
    r"|\bghp_[A-Za-z0-9]{20,}\b"
    r"|\bgithub_pat_[A-Za-z0-9_]{20,}\b"
    r"|\bAKIA[0-9A-Z]{16}\b"
    r"|\bsk-[A-Za-z0-9]{20,}\b"
    r"|\bAIza[0-9A-Za-z_-]{35}\b"
)
_CTRL_WS_RE = re.compile(r"[\x00-\x20]+")
_EXTERNAL_URL_RE = re.compile(r"^(?:https?:)?//", re.IGNORECASE)
_ANY_SCHEME_RE = re.compile(r"^[a-z][a-z0-9+.-]*:", re.IGNORECASE)
_CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
_CSS_BS_NL_RE = re.compile(r"\\\r?\n")
_CSS_HEX_ESC_RE = re.compile(r"\\([0-9a-fA-F]{1,6})\s?")
_CSS_SIMPLE_ESC_RE = re.compile(r"\\([^0-9a-fA-F\r\n])")
_CSS_CALL_RE = re.compile(r"\b(?:url|image-set)\s*\(([^)]*)\)", re.IGNORECASE)
_CSS_IMPORT_RE = re.compile(r"@import\s+(?:url\(\s*)?([^;)\n]+)", re.IGNORECASE)
_CSS_TOKEN_RE = re.compile(r"""["']([^"']*)["']|([^\s,"'()]+)""")
_UNSAFE_JS_RE = re.compile(
    r"\b(?:innerHTML|outerHTML|insertAdjacentHTML|document\.writeln?|createContextualFragment|"
    r"setHTMLUnsafe|parseHTMLUnsafe|eval|DOMParser|srcdoc|Function|Reflect|"
    r"XMLHttpRequest|sendBeacon|WebSocket|EventSource)\b"
    r"|\.constructor\b"
    r"|\[\s*['\"`][^'\"`]*['\"`]\s*\+\s*['\"`][^'\"`]*['\"`]\s*\]"
    r"|\b(?:setTimeout|setInterval)\s*\(\s*['\"`]"
    r"|\blocation(?:\.(?:href|assign|replace))?\s*(?:=|\()"
    r"|\.setAttribute\s*\(\s*['\"`]\s*(?i:on[a-z]+|style|srcdoc)['\"`]"
    r"|\bimport\s*(?:\(|[\w*{])"
)
_JS_FETCH_RE = re.compile(r"\bfetch\b")
_JS_ALLOWED_FETCH_RE = re.compile(r"""fetch\s*\(\s*(?:"\./data\.json"|'\./data\.json')\s*\)""")
_JS_DOM_ID_RE = re.compile(
    r"""(?:document\.getElementById\(\s*["']([a-z][a-z0-9-]+)["']\s*\)"""
    r"""|\bsetText\(\s*["']([a-z][a-z0-9-]+)["']\s*,"""
    r"""|querySelector(?:All)?\(\s*["']#([a-z][a-z0-9-]+)\b)"""
)
_UNSAFE_SVG_RE = re.compile(
    r"<\s*(?:script|foreignobject)\b"
    r"|\bon[a-z]+\s*="
    r"|\bjavascript\s*:"
    r"|\bdata\s*:"
    r"|\b(?:xlink:)?(?:href|src)\s*=\s*['\"]?\s*(?:https?:)?//"
    r"|\burl\s*\(",
    re.IGNORECASE,
)
_MD_LINK_RE = re.compile(r"\[((?:[^\[\]]|\[[^\]]*\])+)\]\(([^)\s]+)\)")
_RAW_MD_META_RE = re.compile(r"`|\*\*|\]\(")

_REQUIRED_CSP: dict[str, tuple[str, ...]] = {
    "default-src": ("'self'",),
    "connect-src": ("'self'",),
    "img-src": ("'self'",),
    "style-src": ("'self'",),
    "script-src": ("'self'",),
    "object-src": ("'none'",),
    "frame-src": ("'none'",),
    "media-src": ("'none'",),
    "worker-src": ("'none'",),
    "manifest-src": ("'none'",),
    "base-uri": ("'none'",),
    "form-action": ("'none'",),
}
_ALLOWED_CSP_TOKENS: frozenset[str] = frozenset({"'self'", "'none'"})
_RESOURCE_URL_ATTRS: frozenset[str] = frozenset({
    "src",
    "action",
    "formaction",
    "poster",
    "data",
    "ping",
    "xlink:href",
    "background",
})
_EXPECTED_DATASET_KEYS: frozenset[str] = frozenset({
    "schema_version",
    "project_name",
    "package_version",
    "license",
    "repo_url",
    "pages_url",
    "counts",
    "verification_summary",
    "use_case_categories",
    "use_cases",
    "references_summary",
    "control_layers",
    "port_contracts",
    "experiments",
    "anatomy_chapters",
    "reference_pillars",
    "tech_domains",
    "tech_stack",
})
_TRACKED_STATIC_TEXT_IDS: frozenset[str] = frozenset({
    "nav-use-cases",
    "nav-layers",
    "nav-experiments",
    "nav-anatomy",
    "nav-ports",
    "nav-tech",
    "nav-references",
    "kpi-use-cases",
    "kpi-layers",
    "kpi-ports",
    "kpi-domain-files",
    "kpi-tech-count",
    "kpi-anatomy-count",
    "ports-total-count",
    "tech-total-count",
    "tech-domain-count",
    "verify-status",
    "verify-tests",
    "verify-ruff",
    "verify-gitleaks",
    "verify-header-rc",
})
_HTML_VOID_TAGS: frozenset[str] = frozenset({
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
})


def sanitize_public_text(raw_text: str) -> str:
    """Replace local user home paths (/Users/<name> or /home/<name>) with ~."""
    return _HOME_PATH_RE.sub("~", raw_text)


def sanitize_public_value(value: Any) -> Any:
    """Recursively sanitize strings inside JSON-compatible structures."""
    if isinstance(value, str):
        return sanitize_public_text(value)
    if isinstance(value, list):
        return [sanitize_public_value(entry) for entry in value]
    if isinstance(value, dict):
        return {str(key): sanitize_public_value(entry) for key, entry in value.items()}
    return value


def _normalize_uri(raw_value: str) -> str:
    return _CTRL_WS_RE.sub("", raw_value).replace("\\", "/")


def _decode_css_hex(match: re.Match[str]) -> str:
    code_point = int(match.group(1), 16)
    return chr(code_point) if 0 < code_point <= 0x10FFFF else ""


def has_unsafe_css_resource(css_text: str) -> bool:
    """Return True when CSS imports or references any external or scheme-qualified URL."""
    without_comments = _CSS_COMMENT_RE.sub("", css_text)
    joined_lines = _CSS_BS_NL_RE.sub("", without_comments)
    decoded = _CSS_SIMPLE_ESC_RE.sub(r"\1", _CSS_HEX_ESC_RE.sub(_decode_css_hex, joined_lines))
    candidates = [match.group(1) for match in _CSS_CALL_RE.finditer(decoded)]
    candidates.extend(match.group(1) for match in _CSS_IMPORT_RE.finditer(decoded))
    for raw_argument in candidates:
        for token_match in _CSS_TOKEN_RE.finditer(raw_argument):
            token = token_match.group(1) if token_match.group(1) is not None else token_match.group(2)
            normalized = _normalize_uri(token or "")
            if normalized and (_EXTERNAL_URL_RE.match(normalized) or _ANY_SCHEME_RE.match(normalized)):
                return True
    return False


def strip_inline_markdown(raw_text: str) -> str:
    """Convert inline Markdown formatting into plain card display text."""
    plain_text = _MD_LINK_RE.sub(r"\1", raw_text)
    plain_text = re.sub(r"`([^`]+)`", r"\1", plain_text)
    plain_text = re.sub(r"\*\*([^*]+)\*\*", r"\1", plain_text)
    plain_text = re.sub(r"\*(?!\s)([^*]+?)(?<!\s)\*", r"\1", plain_text)
    return plain_text.strip()


def has_unsafe_svg(svg_text: str) -> bool:
    """Return True when SVG contains scripts, inline handlers, data/javascript schemes, or external URLs."""
    return bool(_UNSAFE_SVG_RE.search(svg_text))


def has_unsafe_js_sink(script_text: str) -> bool:
    """Return True when JavaScript uses forbidden DOM/eval/network sinks outside local ./data.json fetch."""
    if _UNSAFE_JS_RE.search(script_text):
        return True
    for fetch_match in _JS_FETCH_RE.finditer(script_text):
        if _JS_ALLOWED_FETCH_RE.match(script_text, fetch_match.start()) is None:
            return True
    return False


def is_allowlisted_external_url(raw_url: str) -> bool:
    """Allow only basisbook GitHub repository URLs."""
    normalized = _normalize_uri(raw_url)
    parts = urlsplit(normalized)
    if parts.scheme.lower() != "https":
        return False
    canonical_path = posixpath.normpath(parts.path or "/")
    return parts.netloc.lower() == "github.com" and (
        canonical_path == "/coralstay/basisbook" or canonical_path.startswith("/coralstay/basisbook/")
    )


class StaticHtmlAuditor(HTMLParser):
    """OWASP ASVS static HTML security and DOM wiring auditor."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.csp_contents: list[str] = []
        self.element_ids: set[str] = set()
        self.internal_anchors: list[str] = []
        self.script_srcs: list[str] = []
        self.duplicate_attributes: list[str] = []
        self.forbidden_tags: list[str] = []
        self.external_resources: list[str] = []
        self.unsafe_links: list[str] = []
        self.inline_handlers: list[str] = []
        self.inline_scripts = False
        self.inline_styles = False
        self.unsafe_attributes: list[str] = []
        self.id_texts: dict[str, str] = {}
        self._tracked_stack: list[tuple[str, str]] = []
        self._in_head = False

    def _audit_attributes(self, lowered_tag: str, attrs: list[tuple[str, str | None]]) -> dict[str, str]:
        attr_map: dict[str, str] = {}
        for raw_name, raw_value in attrs:
            attr_name = raw_name.lower()
            attr_value = raw_value or ""
            if attr_name in attr_map:
                self.duplicate_attributes.append(f"<{lowered_tag} {attr_name}>")
            attr_map[attr_name] = attr_value
            if attr_name.startswith("on"):
                self.inline_handlers.append(f"<{lowered_tag} {attr_name}>")
            elif attr_name in ("style", "srcdoc"):
                self.unsafe_attributes.append(f"<{lowered_tag} {attr_name}>")
            elif attr_name in _RESOURCE_URL_ATTRS:
                normalized = _normalize_uri(attr_value)
                if _EXTERNAL_URL_RE.match(normalized) or _ANY_SCHEME_RE.match(normalized):
                    self.external_resources.append(f"<{lowered_tag} {attr_name}={attr_value}>")
        return attr_map

    def _audit_tag_links(self, lowered_tag: str, attr_map: Mapping[str, str]) -> None:
        href_value = attr_map.get("href", "")
        if lowered_tag == "a" and href_value:
            normalized = _normalize_uri(href_value)
            if normalized.startswith("#"):
                self.internal_anchors.append(normalized[1:])
            elif (
                (_EXTERNAL_URL_RE.match(normalized) or _ANY_SCHEME_RE.match(normalized))
                and not is_allowlisted_external_url(normalized)
            ):
                self.unsafe_links.append(href_value)
        elif lowered_tag == "link" and href_value:
            normalized = _normalize_uri(href_value)
            if _EXTERNAL_URL_RE.match(normalized) or _ANY_SCHEME_RE.match(normalized):
                self.external_resources.append(f"<link href={href_value}>")
        elif lowered_tag == "script":
            src_value = attr_map.get("src", "")
            if src_value:
                self.script_srcs.append(src_value)
            else:
                self.inline_scripts = True
        elif lowered_tag == "meta" and self._in_head and attr_map.get("http-equiv", "").lower() == "content-security-policy":
            self.csp_contents.append(attr_map.get("content", ""))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        lowered_tag = tag.lower()
        if lowered_tag == "head":
            self._in_head = True
        if lowered_tag in ("iframe", "object", "embed", "base"):
            self.forbidden_tags.append(lowered_tag)
        if lowered_tag == "style":
            self.inline_styles = True
        attr_map = self._audit_attributes(lowered_tag, attrs)
        element_id = attr_map.get("id", "")
        if element_id:
            self.element_ids.add(element_id)
            if element_id in _TRACKED_STATIC_TEXT_IDS and lowered_tag not in _HTML_VOID_TAGS:
                self._tracked_stack.append((lowered_tag, element_id))
                self.id_texts[element_id] = ""
        self._audit_tag_links(lowered_tag, attr_map)

    def handle_endtag(self, tag: str) -> None:
        lowered_tag = tag.lower()
        if lowered_tag == "head":
            self._in_head = False
        if self._tracked_stack and self._tracked_stack[-1][0] == lowered_tag:
            self._tracked_stack.pop()

    def handle_data(self, data: str) -> None:
        if self._tracked_stack:
            active_id = self._tracked_stack[-1][1]
            self.id_texts[active_id] = self.id_texts.get(active_id, "") + data


def _count_files(base_directory: Path, patterns: Sequence[str]) -> int:
    if not base_directory.is_dir():
        return 0
    matched_paths: set[Path] = set()
    for glob_pattern in patterns:
        for matched_path in base_directory.glob(glob_pattern):
            if matched_path.is_file() and "__pycache__" not in matched_path.parts:
                matched_paths.add(matched_path)
    return len(matched_paths)


def extract_port_contracts(repository_root: Path) -> list[dict[str, Any]]:
    """Extract live Protocol port definitions, docstrings, and method names from control_ports.py AST."""
    ports_file = repository_root / "src" / "basisbook" / "domain" / "ports" / "control_ports.py"
    if not ports_file.is_file():
        return []
    syntax_tree = ast.parse(ports_file.read_text(encoding="utf-8"))
    extracted_ports: list[dict[str, Any]] = []
    for node in syntax_tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        base_names = [ast.unparse(base) for base in node.bases]
        if "Protocol" not in base_names:
            continue
        method_names = [
            child.name
            for child in node.body
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and not child.name.startswith("_")
        ]
        summary_text = (ast.get_docstring(node) or "").strip()
        layer_prefix = summary_text.split(":", 1)[0].strip() if ":" in summary_text else "Core"
        extracted_ports.append({
            "name": node.name,
            "layer_label": layer_prefix,
            "summary": summary_text,
            "methods": method_names,
            "line_number": node.lineno,
            "source_path": "src/basisbook/domain/ports/control_ports.py",
            "github_url": f"{BLOB_BASE}/src/basisbook/domain/ports/control_ports.py#L{node.lineno}",
        })
    return extracted_ports


def collect_codebase_counts(repository_root: Path) -> dict[str, int]:
    """Compute live file counts directly from repository source, test, script, and doc trees."""
    domain_python_files = _count_files(repository_root / "src" / "basisbook" / "domain", ("**/*.py",))
    all_src_python_files = _count_files(repository_root / "src" / "basisbook", ("**/*.py",))
    test_python_files = _count_files(repository_root / "tests", ("**/*.py",))
    script_python_files = _count_files(repository_root / "scripts", ("*.py",))
    adr_markdown_files = _count_files(repository_root / "docs" / "adr", ("*.md",))
    return {
        "domain_python_files": domain_python_files,
        "src_python_files": all_src_python_files,
        "test_python_files": test_python_files,
        "script_python_files": script_python_files,
        "adr_files": adr_markdown_files,
    }


def _strip_yaml_frontmatter(raw_text: str) -> str:
    if not raw_text.startswith("---\n"):
        return raw_text
    closing_index = raw_text.find("\n---\n", 4)
    if closing_index == -1:
        return raw_text
    return raw_text[closing_index + 5 :].lstrip()


def _load_json_dict(file_path: Path) -> dict[str, Any]:
    if not file_path.is_file():
        return {}
    loaded = sanitize_public_value(json.loads(file_path.read_text(encoding="utf-8")))
    return loaded if isinstance(loaded, dict) else {}


def _load_tech_stack(repository_root: Path) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    catalog = _load_json_dict(repository_root / "docs" / "tech-stack" / "catalog.json")
    domains: list[dict[str, str]] = []
    domain_titles: dict[str, str] = {}
    for entry in catalog.get("domains", []):
        if not isinstance(entry, dict):
            continue
        domain_id = str(entry.get("id", ""))
        title = str(entry.get("title", domain_id))
        domain_titles[domain_id] = title
        domains.append({"id": domain_id, "title": title, "summary": str(entry.get("summary", ""))})
    tech_items: list[dict[str, Any]] = []
    for entry in catalog.get("technologies", []):
        if not isinstance(entry, dict):
            continue
        domain_id = str(entry.get("domain", ""))
        used_in = entry.get("used_in", [])
        primary_path = str(used_in[0].get("path", "")) if isinstance(used_in, list) and used_in else ""
        tech_items.append({
            "id": str(entry.get("id", "")),
            "domain": domain_id,
            "domain_title": domain_titles.get(domain_id, domain_id),
            "name": str(entry.get("name", "")),
            "version": str(entry.get("version", "")),
            "category": str(entry.get("category", "")),
            "role": str(entry.get("role", "")),
            "primary_path": primary_path,
            "primary_github_url": f"{BLOB_BASE}/{primary_path}" if primary_path else f"{BLOB_BASE}/docs/tech-stack/README.md",
        })
    return domains, tech_items


def _classify_anatomy_stage(order: int) -> tuple[str, str]:
    if order == 1:
        return "core", "1차 목표 · 순수 도메인 코어와 14개 포트"
    if order == 2:
        return "ingestion-sandbox", "2차 목표 · 4종 파싱 · 불변 저장 · 격리 샌드박스"
    return "control-sync", "3차 목표 · 오케스트레이션 · Temporal · 채널 · 동기화"


def _load_anatomy_chapters(repository_root: Path) -> list[dict[str, Any]]:
    anatomy_dir = repository_root / "docs" / "anatomy"
    chapters: list[dict[str, Any]] = []
    if not anatomy_dir.is_dir():
        return chapters
    for chapter_file in sorted(anatomy_dir.glob("0[1-9]_*.md")):
        raw_text = _strip_yaml_frontmatter(sanitize_public_text(chapter_file.read_text(encoding="utf-8"))).strip()
        title = chapter_file.stem
        summary = ""
        headings: list[str] = []
        for line in raw_text.splitlines():
            if line.startswith("# ") and title == chapter_file.stem:
                title = strip_inline_markdown(line[2:].strip())
            elif line.startswith("> ") and not summary:
                summary = strip_inline_markdown(line[2:].strip())
            elif line.startswith("## "):
                headings.append(strip_inline_markdown(line[3:].strip()))
        order = int(chapter_file.name[:2])
        stage_id, stage_label = _classify_anatomy_stage(order)
        relative_path = f"docs/anatomy/{chapter_file.name}"
        chapters.append({
            "id": chapter_file.stem,
            "order": order,
            "part": stage_id,
            "part_label": stage_label,
            "title": title,
            "summary": summary,
            "headings": headings,
            "path": relative_path,
            "github_url": f"{BLOB_BASE}/{relative_path}",
            "markdown": raw_text,
            "mermaid_svg_paths": [
                f"diagrams/{block.svg_filename}"
                for block in extract_mermaid_blocks_from_markdown(raw_text, relative_path)
            ],
        })
    return chapters


def _build_reference_pillar(repository_root: Path, pillar: Mapping[str, Any]) -> dict[str, Any]:
    entry = {key: value for key, value in pillar.items() if key != "embed_markdown"}
    entry["github_url"] = f"{BLOB_BASE}/{pillar['path']}"
    if pillar.get("embed_markdown"):
        source_path = repository_root / str(pillar["path"])
        if source_path.is_file():
            raw_markdown = sanitize_public_text(source_path.read_text(encoding="utf-8"))
            cleaned_markdown = _strip_yaml_frontmatter(raw_markdown).strip()
            entry["markdown"] = cleaned_markdown
            entry["mermaid_svg_paths"] = [
                f"diagrams/{block.svg_filename}"
                for block in extract_mermaid_blocks_from_markdown(cleaned_markdown, str(pillar["path"]))
            ]
    return entry


def _load_verification_summary(repository_root: Path) -> dict[str, Any]:
    facts = _load_json_dict(repository_root / "docs" / "docsync" / "facts.v1.json")
    snapshots = {
        str(item.get("id")): dict(item.get("metrics", {}))
        for item in facts.get("snapshots", [])
        if isinstance(item, dict) and item.get("id")
    }
    unit_tests = snapshots.get("unit_tests", {})
    ruff_lint = snapshots.get("ruff_lint", {})
    gitleaks = snapshots.get("gitleaks", {})
    source_header = snapshots.get("source_header", {})
    tech_stack = snapshots.get("tech_stack_sync", {})
    return {
        "overall_status": str(facts.get("overall_status", "PENDING")),
        "tests_passed": int(unit_tests.get("passed", 0)),
        "tests_total": int(unit_tests.get("tests", 0)),
        "test_suites": int(unit_tests.get("suites", 0)),
        "ruff_violations": int(ruff_lint.get("violations", 0)),
        "gitleaks_findings": int(gitleaks.get("findings", 0)),
        "source_header_exit_code": int(source_header.get("exit_code", 0)),
        "tech_stack_exit_code": int(tech_stack.get("exit_code", 0)),
        "verification_doc_url": f"{BLOB_BASE}/docs/docsync/VERIFICATION.md",
    }


def resolve_python_symbol_line(repository_root: Path, relative_code_path: str, symbol_name: str) -> int | None:
    """Resolve top-level Python function or class line number via AST, or None if missing."""
    target_path = repository_root / relative_code_path
    if not target_path.is_file():
        return None
    syntax_tree = ast.parse(target_path.read_text(encoding="utf-8"))
    for node in syntax_tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == symbol_name:
            return int(node.lineno)
    return None


def _load_use_cases(repository_root: Path) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    catalog = _load_json_dict(repository_root / "docs" / "use-cases" / "catalog.json")
    categories = [
        {"id": str(item.get("id", "")), "label": str(item.get("label", ""))}
        for item in catalog.get("categories", [])
        if isinstance(item, dict)
    ]
    resolved_use_cases: list[dict[str, Any]] = []
    for entry in catalog.get("use_cases", []):
        if not isinstance(entry, dict):
            continue
        resolved_steps: list[dict[str, Any]] = []
        for step in entry.get("logic_flow", []):
            code_path = str(step.get("code_path", ""))
            symbol_name = str(step.get("symbol_name", ""))
            line_number = resolve_python_symbol_line(repository_root, code_path, symbol_name)
            suffix = f"#L{line_number}" if line_number is not None else ""
            resolved_steps.append({
                "step": int(step.get("step", 0)),
                "label": str(step.get("label", "")),
                "plain_explanation": str(step.get("plain_explanation", "")),
                "code_path": code_path,
                "symbol_name": symbol_name,
                "line_number": line_number,
                "github_url": f"{BLOB_BASE}/{code_path}{suffix}",
            })
        test_path = str(entry.get("test_path", ""))
        resolved_use_cases.append({
            **entry,
            "logic_flow": resolved_steps,
            "test_github_url": f"{BLOB_BASE}/{test_path}" if test_path else f"{BLOB_BASE}/tests/unit",
        })
    return categories, resolved_use_cases


def _load_references_summary(repository_root: Path) -> dict[str, Any]:
    manifest = _load_json_dict(repository_root / "references" / "manifest.json")
    official_docs = []
    for entry in manifest.get("official_docs", []):
        if not isinstance(entry, dict):
            continue
        local_snapshot = str(entry.get("local_snapshot", ""))
        official_docs.append({
            "category": str(entry.get("category", "")),
            "slug": str(entry.get("slug", "")),
            "title": str(entry.get("title", "")),
            "used_for": str(entry.get("used_for", "")),
            "local_snapshot": local_snapshot,
            "snapshot_github_url": (
                f"{BLOB_BASE}/{local_snapshot}" if local_snapshot else f"{BLOB_BASE}/references/README.md"
            ),
        })
    books_path = repository_root / "references" / "books" / "curated-book-list.md"
    books_markdown = ""
    if books_path.is_file():
        books_markdown = _strip_yaml_frontmatter(sanitize_public_text(books_path.read_text(encoding="utf-8"))).strip()
    return {
        "official_docs": official_docs,
        "oss_repo_count": len(manifest.get("oss_repos", [])),
        "books_doc_path": "references/books/curated-book-list.md",
        "books_github_url": f"{BLOB_BASE}/references/books/curated-book-list.md",
        "books_markdown": books_markdown,
        "references_readme_url": f"{BLOB_BASE}/references/README.md",
    }


def _load_captured_experiments(repository_root: Path) -> dict[str, dict[str, Any]]:
    raw_payload = _load_json_dict(repository_root / "docs" / "reports" / "raw" / "experiments.json")
    raw_map = raw_payload.get("experiments", {})
    return raw_map if isinstance(raw_map, dict) else {}


def build_showcase_dataset(repository_root: Path) -> dict[str, Any]:
    """Assemble deterministic, sanitized basisbook onboarding dataset directly from repository SSOTs."""
    code_counts = collect_codebase_counts(repository_root)
    port_contracts = extract_port_contracts(repository_root)
    tech_domains, tech_stack = _load_tech_stack(repository_root)
    anatomy_chapters = _load_anatomy_chapters(repository_root)
    verification_summary = _load_verification_summary(repository_root)
    captured_experiments = _load_captured_experiments(repository_root)
    use_case_categories, use_cases = _load_use_cases(repository_root)
    references_summary = _load_references_summary(repository_root)

    control_layers = [
        {**layer, "github_url": f"{BLOB_BASE}/{layer['source_path']}"}
        for layer in CONTROL_LAYER_DEFINITIONS
    ]
    experiments = []
    for experiment in FALSIFICATION_EXPERIMENTS:
        captured = captured_experiments.get(experiment["id"], {})
        experiments.append({
            **experiment,
            "evidence_url": f"{BLOB_BASE}/{experiment['evidence_path']}",
            "captured_status": str(captured.get("status", "UNCAPTURED")),
            "captured_duration_millis": int(captured.get("duration_millis", 0)),
            "captured_output": sanitize_public_text(str(captured.get("output", ""))).strip(),
        })
    reference_pillars = [_build_reference_pillar(repository_root, pillar) for pillar in REFERENCE_PILLAR_DEFINITIONS]

    counts = {
        **code_counts,
        "use_cases": len(use_cases),
        "references_official_docs": len(references_summary["official_docs"]),
        "control_layers": len(control_layers),
        "port_contracts": len(port_contracts),
        "experiments": len(experiments),
        "anatomy_chapters": len(anatomy_chapters),
        "reference_pillars": len(reference_pillars),
        "tech_domains": len(tech_domains),
        "tech_stack_total": len(tech_stack),
    }
    return {
        "schema_version": SCHEMA_VERSION,
        "project_name": "basisbook",
        "package_version": "0.1.0",
        "license": "Apache-2.0",
        "repo_url": REPO_URL,
        "pages_url": PAGES_URL,
        "counts": counts,
        "verification_summary": verification_summary,
        "use_case_categories": use_case_categories,
        "use_cases": use_cases,
        "references_summary": references_summary,
        "control_layers": control_layers,
        "port_contracts": port_contracts,
        "experiments": experiments,
        "anatomy_chapters": anatomy_chapters,
        "reference_pillars": reference_pillars,
        "tech_domains": tech_domains,
        "tech_stack": tech_stack,
    }


def _validate_csp(csp_contents: Sequence[str], index_path: Path) -> list[dict[str, str]]:
    if not csp_contents:
        return [{"code": "MISSING_CSP", "path": str(index_path), "message": "Missing CSP meta tag inside <head>"}]
    findings: list[dict[str, str]] = []
    if len(csp_contents) != 1 or "," in csp_contents[0]:
        findings.append({"code": "WEAK_CSP", "path": str(index_path), "message": "Expected single comma-free CSP meta tag"})
    directives: dict[str, list[str]] = {}
    for segment in csp_contents[0].split(";"):
        tokens = segment.strip().split()
        if not tokens:
            continue
        directive_name = tokens[0].lower()
        if directive_name in directives:
            findings.append({"code": "WEAK_CSP", "path": str(index_path), "message": f"Duplicate CSP directive: {directive_name}"})
        else:
            directives[directive_name] = [token.lower() for token in tokens[1:]]
    for required_name, required_values in _REQUIRED_CSP.items():
        if directives.get(required_name) != list(required_values):
            findings.append({"code": "WEAK_CSP", "path": str(index_path), "message": f"CSP '{required_name}' must equal {list(required_values)}"})
    for directive_name, directive_values in directives.items():
        if not directive_values or any(token not in _ALLOWED_CSP_TOKENS for token in directive_values):
            findings.append({"code": "WEAK_CSP", "path": str(index_path), "message": f"CSP '{directive_name}' has disallowed token"})
    return findings


def _check_static_site_assets(docs_dir: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    if not (docs_dir / ".nojekyll").is_file():
        findings.append({"code": "MISSING_NOJEKYLL", "path": str(docs_dir / ".nojekyll"), "message": "docs/.nojekyll missing"})
    favicon_path = docs_dir / "favicon.svg"
    if not favicon_path.is_file():
        findings.append({"code": "MISSING_FAVICON", "path": str(favicon_path), "message": "docs/favicon.svg missing"})
    elif has_unsafe_svg(favicon_path.read_text(encoding="utf-8")):
        findings.append({"code": "UNSAFE_FAVICON_SVG", "path": str(favicon_path), "message": "Unsafe content in docs/favicon.svg"})
    styles_path = docs_dir / "styles.css"
    if not styles_path.is_file():
        findings.append({"code": "MISSING_STYLES", "path": str(styles_path), "message": "docs/styles.css missing"})
    elif has_unsafe_css_resource(styles_path.read_text(encoding="utf-8")):
        findings.append({"code": "EXTERNAL_CSS_RESOURCE", "path": str(styles_path), "message": "External CSS resource detected"})
    return findings


def _check_html_auditor_findings(auditor: StaticHtmlAuditor, index_path: Path) -> list[dict[str, str]]:
    findings = _validate_csp(auditor.csp_contents, index_path)
    for anchor_id in sorted(set(auditor.internal_anchors) - auditor.element_ids):
        findings.append({"code": "BROKEN_INTERNAL_ANCHOR", "path": str(index_path), "message": f"Broken anchor '#{anchor_id}'"})
    html_rules = (
        (bool(auditor.duplicate_attributes), "DUPLICATE_HTML_ATTRIBUTE", f"Duplicate attr: {auditor.duplicate_attributes[:1]}"),
        (bool(auditor.forbidden_tags), "UNSAFE_HTML_SINK", f"Forbidden tag: {auditor.forbidden_tags[:1]}"),
        (bool(auditor.external_resources), "EXTERNAL_RESOURCE", f"External resource: {auditor.external_resources[:1]}"),
        (bool(auditor.unsafe_links), "UNSAFE_EXTERNAL_LINK", f"Unsafe link: {auditor.unsafe_links[:1]}"),
        (bool(auditor.inline_handlers), "INLINE_HANDLER", f"Inline handler: {auditor.inline_handlers[:1]}"),
        (bool(auditor.inline_scripts), "INLINE_SCRIPT", "Inline <script> detected"),
        (bool(auditor.inline_styles), "INLINE_STYLE", "Inline <style> detected"),
        (bool(auditor.unsafe_attributes), "UNSAFE_HTML_SINK", f"Unsafe attrs: {auditor.unsafe_attributes[:1]}"),
    )
    findings.extend({"code": code, "path": str(index_path), "message": message} for triggered, code, message in html_rules if triggered)
    return findings


def _check_js_and_dom_wiring(docs_dir: Path, index_path: Path, auditor: StaticHtmlAuditor) -> list[dict[str, str]]:
    script_path = docs_dir / "app.js"
    if not script_path.is_file():
        return [{"code": "MISSING_SCRIPT", "path": str(script_path), "message": "docs/app.js missing"}]
    findings: list[dict[str, str]] = []
    script_text = script_path.read_text(encoding="utf-8")
    if has_unsafe_js_sink(script_text):
        findings.append({"code": "UNSAFE_DOM_SINK", "path": str(script_path), "message": "Unsafe sink in docs/app.js"})
    for required_src in ("data.js", "app.js"):
        if required_src not in auditor.script_srcs:
            findings.append({"code": "MISSING_SCRIPT_TAG", "path": str(index_path), "message": f"Missing <script src='{required_src}'>"})
    referenced_ids = {next(group for group in match.groups() if group) for match in _JS_DOM_ID_RE.finditer(script_text)}
    for missing_id in sorted(referenced_ids - auditor.element_ids):
        findings.append({"code": "MISSING_DOM_ID", "path": str(index_path), "message": f"DOM id '{missing_id}' missing from index.html"})
    return findings


def _check_static_web_security(docs_dir: Path) -> list[dict[str, str]]:
    findings = _check_static_site_assets(docs_dir)
    index_path = docs_dir / "index.html"
    if not index_path.is_file():
        return findings + [{"code": "MISSING_INDEX", "path": str(index_path), "message": "docs/index.html missing"}]
    auditor = StaticHtmlAuditor()
    auditor.feed(index_path.read_text(encoding="utf-8"))
    findings.extend(_check_html_auditor_findings(auditor, index_path))
    findings.extend(_check_js_and_dom_wiring(docs_dir, index_path, auditor))
    return findings


def compute_expected_static_html_texts(reference_dataset: Mapping[str, Any]) -> dict[str, str]:
    """Compute canonical fallback text for tracked DOM ids in docs/index.html."""
    counts = reference_dataset.get("counts", {})
    verify = reference_dataset.get("verification_summary", {})
    return {
        "nav-use-cases": str(counts.get("use_cases", "")),
        "nav-layers": str(counts.get("control_layers", "")),
        "nav-experiments": str(counts.get("experiments", "")),
        "nav-anatomy": str(counts.get("anatomy_chapters", "")),
        "nav-ports": str(counts.get("port_contracts", "")),
        "nav-tech": str(counts.get("tech_stack_total", "")),
        "nav-references": str(counts.get("references_official_docs", "")),
        "kpi-use-cases": str(counts.get("use_cases", "")),
        "kpi-layers": str(counts.get("control_layers", "")),
        "kpi-ports": str(counts.get("port_contracts", "")),
        "kpi-domain-files": str(counts.get("domain_python_files", "")),
        "kpi-tech-count": str(counts.get("tech_stack_total", "")),
        "kpi-anatomy-count": str(counts.get("anatomy_chapters", "")),
        "ports-total-count": str(counts.get("port_contracts", "")),
        "tech-total-count": str(counts.get("tech_stack_total", "")),
        "tech-domain-count": str(counts.get("tech_domains", "")),
        "verify-status": str(verify.get("overall_status", "PENDING")),
        "verify-tests": f"{verify.get('tests_passed', 0)} / {verify.get('tests_total', 0)}",
        "verify-ruff": str(verify.get("ruff_violations", 0)),
        "verify-gitleaks": str(verify.get("gitleaks_findings", 0)),
        "verify-header-rc": str(verify.get("source_header_exit_code", 0)),
    }


def sync_static_html_fallbacks(html_text: str, reference_dataset: Mapping[str, Any]) -> str:
    """Update tracked <span id='...'>...</span> fallback text in docs/index.html deterministically."""
    updated_html = html_text
    for element_id, expected_value in compute_expected_static_html_texts(reference_dataset).items():
        pattern = re.compile(
            rf'(<span\b[^>]*\bid="{re.escape(element_id)}"[^>]*>)([^<]*)(</span>)'
        )
        updated_html = pattern.sub(rf"\g<1>{expected_value}\g<3>", updated_html, count=1)
    return updated_html


def _check_static_html_fallbacks(docs_dir: Path, reference_dataset: Mapping[str, Any]) -> list[dict[str, str]]:
    index_path = docs_dir / "index.html"
    if not index_path.is_file():
        return []
    auditor = StaticHtmlAuditor()
    auditor.feed(index_path.read_text(encoding="utf-8"))
    expected_texts = compute_expected_static_html_texts(reference_dataset)
    findings: list[dict[str, str]] = []
    for element_id in _TRACKED_STATIC_TEXT_IDS:
        expected_value = expected_texts.get(element_id, "")
        actual_value = auditor.id_texts.get(element_id, "").strip()
        if actual_value != expected_value:
            findings.append({
                "code": "STATIC_HTML_DRIFT",
                "path": str(index_path),
                "message": f"Static fallback '#{element_id}' is '{actual_value}', expected '{expected_value}'",
            })
    return findings


def _check_privacy_leaks(docs_dir: Path, strict: bool) -> list[dict[str, str]]:
    targets = [docs_dir / name for name in ("index.html", "app.js", "styles.css", "data.json", "data.js", "favicon.svg")]
    if strict:
        targets.extend(sorted((docs_dir / "anatomy").glob("*.md")))
        targets.extend(sorted((docs_dir / "adr").glob("*.md")))
        targets.extend([docs_dir / "README.md", docs_dir.parent / "README.md"])
    findings: list[dict[str, str]] = []
    for file_path in targets:
        if not file_path.is_file():
            continue
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        if _HOME_PATH_RE.search(content):
            findings.append({"code": "LOCAL_HOME_PATH_LEAK", "path": str(file_path), "message": f"Local home path leaked in {file_path.name}"})
        if _SECRET_LEAK_RE.search(content):
            findings.append({"code": "SECRET_LEAK", "path": str(file_path), "message": f"Potential secret leaked in {file_path.name}"})
    return findings


def _check_data_js_parity(data_js_path: Path, dataset: Mapping[str, Any]) -> list[dict[str, str]]:
    if not data_js_path.is_file():
        return [{"code": "MISSING_DATA_JS", "path": str(data_js_path), "message": "docs/data.js missing"}]
    raw_content = data_js_path.read_text(encoding="utf-8")
    if "</" in raw_content or "<!--" in raw_content or "\u2028" in raw_content or "\u2029" in raw_content:
        return [{"code": "UNSAFE_DATA_JS_BREAKOUT", "path": str(data_js_path), "message": "Unescaped script breakout in docs/data.js"}]
    if not raw_content.startswith(DATA_JS_PREFIX) or not raw_content.rstrip().endswith(";"):
        return [{"code": "INVALID_DATA_JS", "path": str(data_js_path), "message": "Invalid docs/data.js wrapper"}]
    embedded_json = raw_content[len(DATA_JS_PREFIX) :].rstrip()[:-1].replace("<\\/", "</").replace("<\\!--", "<!--")
    try:
        parsed_dataset = json.loads(embedded_json)
    except json.JSONDecodeError as parse_error:
        return [{"code": "INVALID_DATA_JS", "path": str(data_js_path), "message": f"Invalid embedded JSON: {parse_error.msg}"}]
    if parsed_dataset != dataset:
        return [{"code": "DATA_JS_DRIFT", "path": str(data_js_path), "message": "docs/data.js drifted from docs/data.json"}]
    return []


def _check_relative_markdown_links(repository_root: Path) -> list[dict[str, str]]:
    markdown_dirs = (repository_root / "docs" / "anatomy", repository_root / "docs" / "adr")
    findings: list[dict[str, str]] = []
    for markdown_dir in markdown_dirs:
        if not markdown_dir.is_dir():
            findings.append({"code": "MISSING_DOC_DIR", "path": str(markdown_dir), "message": f"Missing {markdown_dir.name}"})
            continue
        for markdown_file in sorted(markdown_dir.glob("*.md")):
            content = markdown_file.read_text(encoding="utf-8")
            for match in _MD_LINK_RE.finditer(content):
                href_target = match.group(2).split("#", 1)[0]
                if not href_target or href_target.startswith(("http://", "https://")):
                    continue
                resolved = (markdown_file.parent / href_target).resolve()
                if not resolved.exists():
                    findings.append({
                        "code": "BROKEN_DOC_LINK",
                        "path": str(markdown_file),
                        "message": f"Broken relative link '{href_target}' in {markdown_file.name}",
                    })
    return findings


def _check_use_case_code_symbols(repository_root: Path, loaded: Mapping[str, Any]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for use_case in loaded.get("use_cases", []):
        use_case_id = str(use_case.get("id", ""))
        test_path = str(use_case.get("test_path", ""))
        if test_path and not (repository_root / test_path).is_file():
            findings.append({
                "code": "MISSING_USE_CASE_TEST",
                "path": test_path,
                "message": f"[{use_case_id}] Missing test_path: {test_path}",
            })
        for step in use_case.get("logic_flow", []):
            code_path = str(step.get("code_path", ""))
            symbol_name = str(step.get("symbol_name", ""))
            if resolve_python_symbol_line(repository_root, code_path, symbol_name) is None:
                findings.append({
                    "code": "BROKEN_USE_CASE_SYMBOL",
                    "path": code_path,
                    "message": f"[{use_case_id}] Symbol '{symbol_name}' not found in {code_path}",
                })
    return findings


def _check_strict_content_gates(
    repository_root: Path, loaded: Mapping[str, Any], data_json_path: Path
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for chapter in loaded.get("anatomy_chapters", []):
        chapter_id = chapter.get("id")
        for field_name in ("title", "summary"):
            if _RAW_MD_META_RE.search(str(chapter.get(field_name, ""))):
                findings.append({
                    "code": "RAW_MARKDOWN_CARD_METADATA",
                    "path": str(data_json_path),
                    "message": f"Raw Markdown token in anatomy_chapters[{chapter_id}].{field_name}",
                })
    for entry_list, path_key, label in (
        (loaded.get("control_layers", []), "source_path", "control layer source"),
        (loaded.get("experiments", []), "evidence_path", "experiment evidence"),
        (loaded.get("anatomy_chapters", []), "path", "anatomy chapter"),
        (loaded.get("reference_pillars", []), "path", "reference pillar"),
    ):
        for entry in entry_list:
            relative_path = str(entry.get(path_key, ""))
            if not (repository_root / relative_path).is_file():
                findings.append({
                    "code": "MISSING_REFERENCED_PATH",
                    "path": str(repository_root / relative_path),
                    "message": f"Missing {label}: {relative_path}",
                })
    findings.extend(_check_use_case_code_symbols(repository_root, loaded))
    findings.extend(_check_relative_markdown_links(repository_root))
    findings.extend(verify_rendered_diagrams(repository_root))
    return findings


def verify_site_artifacts(
    repository_root: Path,
    *,
    expected_dataset: Mapping[str, Any],
    strict: bool = False,
) -> list[dict[str, str]]:
    """Verify OWASP ASVS static security, privacy sanitization, relative doc links, and data SSOT parity."""
    docs_dir = repository_root / "docs"
    findings = _check_static_web_security(docs_dir)
    findings.extend(_check_privacy_leaks(docs_dir, strict=strict))
    data_json_path = docs_dir / "data.json"
    if not data_json_path.is_file():
        return findings + [{"code": "MISSING_DATA_JSON", "path": str(data_json_path), "message": "docs/data.json missing"}]
    try:
        loaded = json.loads(data_json_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as parse_error:
        return findings + [{"code": "INVALID_DATA_JSON", "path": str(data_json_path), "message": f"Malformed JSON: {parse_error.msg}"}]
    if not isinstance(loaded, dict) or set(loaded.keys()) != _EXPECTED_DATASET_KEYS:
        findings.append({"code": "DATASET_SCHEMA_DRIFT", "path": str(data_json_path), "message": "docs/data.json schema drifted"})
        return findings
    findings.extend(_check_static_html_fallbacks(docs_dir, expected_dataset))
    findings.extend(_check_data_js_parity(docs_dir / "data.js", loaded))
    for dataset_key in sorted(_EXPECTED_DATASET_KEYS):
        if loaded.get(dataset_key) != expected_dataset.get(dataset_key):
            findings.append({"code": "DATASET_DRIFT", "path": str(data_json_path), "message": f"docs/data.json '{dataset_key}' drifted from repo SSOT"})
    if strict:
        findings.extend(_check_strict_content_gates(repository_root, loaded, data_json_path))
    return findings
