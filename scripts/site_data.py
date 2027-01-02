#!/usr/bin/env python3
# ---
# title: scripts.site_data
# description: 'basisbook 온보딩 정적 허브 데이터 조립 · C4 슬라이스·OpenAPI 3.1·정형증명·4축 기술스택·AST 포트 추출 · OWASP ASVS 강화 정적 보안 감사 순수 코어'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-02'
# ---
# [왜] 실제 파이썬 코드·11개 수직 슬라이스·55경로 OpenAPI 3.1 계약·3계층 정형명세·4축 기술 스택·6장 해부 문서에서
#   GitHub Pages 쇼케이스 데이터를 자동 파생하고, settlebook 동급 OWASP ASVS 정적 웹 보안·줄 범위·인라인 파일·docs 루트 분류를 감사한다.
# [동작] 입력: repository_root 및 docs/·contracts/·references/ 자산 ->
#   처리: 코드 실측·AST 포트·유즈케이스·온보딩 슬라이스·OpenAPI·4축 기술스택 조립, 경로/비밀 살균,
#   강화 StaticHtmlAuditor(noopener/form/refresh/srcset/inert depth/html.escape)·줄 범위·인라인 코드 파일·docs 루트 분류 감사 ->
#   출력: 결정론적 데이터 사전 및 위반 Finding 목록.
# [확인] python3 -B scripts/build_site.py --check --strict --json, scripts/test_showcase_site.py.
# [한계] 오프라인 정적 자산·코드 정본 정합성을 감사하며 브라우저 시각 렌더링 스모크는 Headless Chrome E2E로 보완한다.

"""Pure functional core for basisbook GitHub Pages showcase assembly and strict OWASP ASVS static auditing."""

from __future__ import annotations

import ast
import html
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
from sync_actor_docs import build_actor_records

SCHEMA_VERSION = 2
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
_MD_LINE_RANGE_FRAGMENT_RE = re.compile(r"^L(\d+)(?:-L?(\d+))?$")
_INLINE_CODE_SPAN_RE = re.compile(r"`([^`\n]+)`")
_INLINE_REPO_FILE_RE = re.compile(
    r"^(?:src|tests|scripts|infra|formal|contracts|\.github/workflows|docs)/"
    r"[A-Za-z0-9_.\-/]+\.(?:py|tf|hcl|yml|yaml|json|md|als|tla|cfg|html|css|js|svg)$"
)
_RAW_MD_META_RE = re.compile(r"`|\*\*|\]\(")
_SKIPPED_REPO_WALK_DIRS: frozenset[str] = frozenset({".git", ".venv", ".terraform", "__pycache__", "node_modules"})
_ALLOWED_DOCS_ROOT_MARKDOWN: frozenset[str] = frozenset({"README.md", "GUIDE.md"})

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
    "onboarding",
    "openapi_operations",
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
    "nav-onboarding",
    "nav-use-cases",
    "nav-experiments",
    "nav-anatomy",
    "nav-openapi",
    "nav-tech",
    "hero-openapi-paths",
    "hero-openapi-ops",
    "hero-tech-count",
    "kpi-use-cases",
    "kpi-domain-files",
    "kpi-coverage",
    "kpi-openapi-paths",
    "kpi-openapi-ops",
    "kpi-ports",
    "kpi-tech-count",
    "kpi-anatomy-count",
    "verify-status",
    "verify-tests",
    "verify-coverage",
    "verify-ruff",
    "verify-gitleaks",
    "verify-header-rc",
    "heading-onboarding-slices",
    "onboarding-pill-all",
    "onboarding-pill-business",
    "onboarding-pill-runtime",
    "onboarding-pill-ops",
    "onboarding-pill-policy",
    "openapi-total-paths",
    "openapi-total-ops",
    "ports-total-count",
    "tech-total-count",
    "tech-domain-count",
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
_INERT_CONTAINER_TAGS: frozenset[str] = frozenset({"template", "noscript", "svg"})
_FORBIDDEN_HTML_TAGS: frozenset[str] = frozenset({"iframe", "object", "embed", "base", "form"})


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
    """OWASP ASVS static HTML security, CSP, inert-container, rel-noopener, srcset, and DOM wiring auditor."""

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
        self._inert_depth = 0

    def _check_resource_url(self, lowered_tag: str, attr_name: str, attr_value: str) -> None:
        normalized = _normalize_uri(attr_value)
        if not normalized or normalized.startswith("#"):
            return
        if _EXTERNAL_URL_RE.match(normalized) or _ANY_SCHEME_RE.match(normalized):
            self.external_resources.append(f"<{lowered_tag} {attr_name}={normalized}>")

    def _audit_attributes(self, lowered_tag: str, attrs: list[tuple[str, str | None]]) -> dict[str, str]:
        attr_map: dict[str, str] = {}
        for raw_name, raw_value in attrs:
            attr_name = raw_name.lower()
            attr_value = raw_value or ""
            if attr_name in attr_map:
                self.duplicate_attributes.append(f"<{lowered_tag} {attr_name}>")
            else:
                attr_map[attr_name] = attr_value
            if attr_name.startswith("on"):
                self.inline_handlers.append(f"<{lowered_tag} {attr_name}>")
            if attr_name in ("style", "srcdoc"):
                self.unsafe_attributes.append(f"<{lowered_tag} {attr_name}>")
            if attr_name in _RESOURCE_URL_ATTRS or (attr_name == "href" and lowered_tag != "a"):
                self._check_resource_url(lowered_tag, attr_name, attr_value)
            elif attr_name == "srcset":
                for srcset_item in attr_value.split(","):
                    parts = srcset_item.strip().split()
                    if parts:
                        self._check_resource_url(lowered_tag, "srcset", parts[0])
        return attr_map

    def _audit_anchor_tag(self, attr_map: Mapping[str, str]) -> None:
        normalized = _normalize_uri(attr_map.get("href", ""))
        if not normalized:
            return
        if normalized.startswith("#"):
            if len(normalized) > 1:
                self.internal_anchors.append(normalized[1:])
            return
        if is_allowlisted_external_url(normalized):
            rel_tokens = set(attr_map.get("rel", "").lower().split())
            if not {"noopener", "noreferrer"}.issubset(rel_tokens):
                self.unsafe_links.append(f"<a href={normalized}> missing rel='noopener noreferrer'")
            return
        self.unsafe_links.append(f"<a href={normalized}> outside allowlisted origins")

    def _audit_meta_and_script(self, lowered_tag: str, attr_map: Mapping[str, str]) -> None:
        if lowered_tag == "script":
            src_value = attr_map.get("src", "")
            if src_value:
                self.script_srcs.append(src_value)
            else:
                self.inline_scripts = True
            return
        if lowered_tag != "meta":
            return
        http_equiv = attr_map.get("http-equiv", "").strip().lower()
        if http_equiv == "refresh":
            self.forbidden_tags.append("meta[http-equiv=refresh]")
        elif http_equiv == "content-security-policy" and self._in_head and self._inert_depth == 0:
            self.csp_contents.append(attr_map.get("content", ""))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        lowered_tag = tag.lower()
        if lowered_tag == "head":
            self._in_head = True
        if lowered_tag in _INERT_CONTAINER_TAGS:
            self._inert_depth += 1
        if lowered_tag in _FORBIDDEN_HTML_TAGS:
            self.forbidden_tags.append(lowered_tag)
        if lowered_tag == "style":
            self.inline_styles = True
        attr_map = self._audit_attributes(lowered_tag, attrs)
        element_id = attr_map.get("id", "").strip()
        if element_id:
            self.element_ids.add(element_id)
            if element_id in _TRACKED_STATIC_TEXT_IDS and lowered_tag not in _HTML_VOID_TAGS:
                self._tracked_stack.append((lowered_tag, element_id))
                self.id_texts[element_id] = ""
        if lowered_tag == "a":
            self._audit_anchor_tag(attr_map)
        else:
            self._audit_meta_and_script(lowered_tag, attr_map)

    def handle_endtag(self, tag: str) -> None:
        lowered_tag = tag.lower()
        if lowered_tag == "head":
            self._in_head = False
        if lowered_tag in _INERT_CONTAINER_TAGS and self._inert_depth > 0:
            self._inert_depth -= 1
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
    return {
        "domain_python_files": _count_files(repository_root / "src" / "basisbook" / "domain", ("**/*.py",)),
        "src_python_files": _count_files(repository_root / "src" / "basisbook", ("**/*.py",)),
        "test_python_files": _count_files(repository_root / "tests", ("**/*.py",)),
        "script_python_files": _count_files(repository_root / "scripts", ("*.py",)),
        "adr_files": _count_files(repository_root / "docs" / "adr", ("*.md",)),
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
    domain_filenames: dict[str, str] = {}
    for entry in catalog.get("domains", []):
        if not isinstance(entry, dict):
            continue
        domain_id = str(entry.get("id", ""))
        title = str(entry.get("title", domain_id))
        filename = str(entry.get("filename", "README.md"))
        domain_titles[domain_id] = title
        domain_filenames[domain_id] = filename
        domains.append({
            "id": domain_id,
            "title": title,
            "summary": str(entry.get("summary", "")),
            "filename": filename,
        })
    tech_items: list[dict[str, Any]] = []
    for entry in catalog.get("technologies", []):
        if not isinstance(entry, dict):
            continue
        domain_id = str(entry.get("domain", ""))
        raw_used_in = entry.get("used_in", [])
        used_in_items: list[dict[str, str]] = []
        if isinstance(raw_used_in, list):
            for usage in raw_used_in:
                if not isinstance(usage, dict):
                    continue
                usage_path = str(usage.get("path", ""))
                used_in_items.append({
                    "path": usage_path,
                    "note": str(usage.get("note", "")),
                    "github_url": f"{BLOB_BASE}/{usage_path}" if usage_path else f"{BLOB_BASE}/docs/tech-stack/README.md",
                })
        primary_path = used_in_items[0]["path"] if used_in_items else ""
        domain_filename = domain_filenames.get(domain_id, "README.md")
        tech_items.append({
            "id": str(entry.get("id", "")),
            "domain": domain_id,
            "domain_title": domain_titles.get(domain_id, domain_id),
            "domain_doc_url": f"{BLOB_BASE}/docs/tech-stack/{domain_filename}",
            "name": str(entry.get("name", "")),
            "version": str(entry.get("version", "")),
            "category": str(entry.get("category", "")),
            "role": str(entry.get("role", "")),
            "why": str(entry.get("why", "")),
            "how": str(entry.get("how", "")),
            "limit": str(entry.get("limit", "")),
            "primary_path": primary_path,
            "primary_github_url": f"{BLOB_BASE}/{primary_path}" if primary_path else f"{BLOB_BASE}/docs/tech-stack/README.md",
            "used_in": used_in_items,
        })
    return domains, tech_items


def _classify_anatomy_stage(order: int) -> tuple[str, str]:
    if order <= 3:
        return "core", "1단계 · 순수 도메인 · 7종 파서 · 제어 평면"
    return "runtime-ops", "2단계 · 로컬 SQLite/API · 적대적 반증 · 복원 자가 점검"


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
    formal_raw = _load_json_dict(repository_root / "docs" / "reports" / "raw" / "formal-verification.json")
    coverage_raw = _load_json_dict(repository_root / "docs" / "reports" / "raw" / "coverage.json")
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
    cov_totals = coverage_raw.get("totals") or {}
    engines = formal_raw.get("engines") or {}
    return {
        "overall_status": str(facts.get("overall_status", "PENDING")),
        "tests_passed": int(unit_tests.get("passed", 0)),
        "tests_total": int(unit_tests.get("tests", 0)),
        "test_suites": int(unit_tests.get("suites", 0)),
        "ruff_violations": int(ruff_lint.get("violations", 0)),
        "gitleaks_findings": int(gitleaks.get("findings", 0)),
        "source_header_exit_code": int(source_header.get("exit_code", 0)),
        "tech_stack_exit_code": int(tech_stack.get("exit_code", 0)),
        "coverage_line_percent": round(float(cov_totals.get("percent_covered_lines") or 0.0), 2),
        "coverage_branch_percent": round(float(cov_totals.get("percent_covered_branches") or 0.0), 2),
        "coverage_combined_percent": round(float(cov_totals.get("percent_covered") or 0.0), 2),
        "alloy_checks_passed": int((engines.get("alloy") or {}).get("checks_passed") or 0),
        "tla_distinct_states": int((engines.get("tla_tlc") or {}).get("distinct_states") or 0),
        "z3_properties_checked": int((engines.get("z3") or {}).get("properties_checked") or 0),
        "verification_doc_url": f"{BLOB_BASE}/docs/docsync/VERIFICATION.md",
    }


def _classify_openapi_auth_scope(path_text: str) -> str:
    if path_text in ("/", "/health", "/ready", "/hub", "/shop", "/ops", "/partner", "/audit", "/api/v1/capabilities", "/api/v1/compliance/notice"):
        return "로컬 공개 · 프로브"
    if path_text.startswith("/api/v1/audit"):
        return "감사 경계 (선택 Bearer · 428)"
    if path_text.startswith("/api/v1/ref-packs"):
        return "기준 팩 관리 (선택 Bearer · 428)"
    return "계산 · 영속 API (선택 Bearer · 428 · 422)"


def _load_openapi_operations(repository_root: Path) -> tuple[int, list[dict[str, str]]]:
    contract_path = repository_root / "contracts" / "openapi" / "basisbook-v1.openapi.json"
    spec = _load_json_dict(contract_path)
    paths_obj = spec.get("paths") or {}
    operations: list[dict[str, str]] = []
    if isinstance(paths_obj, dict):
        for route_path in sorted(paths_obj.keys()):
            path_item = paths_obj.get(route_path) or {}
            if not isinstance(path_item, dict):
                continue
            for method_name in ("get", "post", "put", "patch", "delete"):
                op_spec = path_item.get(method_name)
                if not isinstance(op_spec, dict):
                    continue
                tags = op_spec.get("tags") or ["basisbook"]
                operations.append({
                    "method": method_name.upper(),
                    "path": str(route_path),
                    "tag": str(tags[0]) if tags else "basisbook",
                    "operation_id": str(op_spec.get("operationId") or f"{method_name}_{route_path}"),
                    "summary": str(op_spec.get("summary") or ""),
                    "auth_scope": _classify_openapi_auth_scope(str(route_path)),
                })
    return len(paths_obj) if isinstance(paths_obj, dict) else 0, operations


def _load_actor_handbooks(repository_root: Path) -> list[dict[str, Any]]:
    actor_handbooks: list[dict[str, Any]] = []
    for actor in build_actor_records(repository_root):
        relative_path = str(actor["path"])
        handbook_file = repository_root / relative_path
        cleaned_markdown = ""
        if handbook_file.is_file():
            cleaned_markdown = _strip_yaml_frontmatter(
                sanitize_public_text(handbook_file.read_text(encoding="utf-8"))
            ).strip()
        actor_handbooks.append({
            "id": str(actor["id"]),
            "slug": str(actor["slug"]),
            "cluster_code": str(actor["cluster_code"]),
            "title": f"{actor['id']}. {actor['label']}",
            "label": str(actor["label"]),
            "scope": str(actor["scope"]),
            "jwt_role": str(actor["jwt_role"]),
            "workspace_path": str(actor["workspace_path"]),
            "role_summary": str(actor["role_summary"]),
            "auth_boundary": str(actor["auth_boundary"]),
            "use_case_count": len(actor["use_cases"]),
            "use_case_ids": list(actor["use_case_ids"]),
            "api_route_count": len(actor["api_routes"]),
            "slices": [str(item["id"]) for item in actor["slices"]],
            "path": relative_path,
            "github_url": f"{BLOB_BASE}/{relative_path}",
            "markdown": cleaned_markdown,
        })
    return actor_handbooks


def _load_onboarding_hub(repository_root: Path, verification_summary: Mapping[str, Any]) -> dict[str, Any]:
    slices_dir = repository_root / "docs" / "specs" / "slices"
    catalog = _load_json_dict(slices_dir / "catalog.json")
    hydrated_slices: list[dict[str, Any]] = []
    for raw_slice in catalog.get("slices", []):
        if not isinstance(raw_slice, dict):
            continue
        filename = str(raw_slice.get("filename") or f"{raw_slice.get('slug', '')}.md")
        relative_path = f"docs/specs/slices/{filename}"
        slice_file = repository_root / relative_path
        cleaned_markdown = ""
        mermaid_svgs: list[str] = []
        if slice_file.is_file():
            cleaned_markdown = _strip_yaml_frontmatter(sanitize_public_text(slice_file.read_text(encoding="utf-8"))).strip()
            mermaid_svgs = [
                f"diagrams/{block.svg_filename}"
                for block in extract_mermaid_blocks_from_markdown(cleaned_markdown, relative_path)
            ]
        code_entries = [
            {"path": str(code_path), "github_url": f"{BLOB_BASE}/{code_path}"}
            for code_path in (raw_slice.get("code_files") or [])
        ]
        hydrated_slices.append({
            "id": str(raw_slice.get("id", "")),
            "slug": str(raw_slice.get("slug", "")),
            "viewpoint": str(raw_slice.get("viewpoint", "")),
            "title": str(raw_slice.get("title", "")),
            "summary": str(raw_slice.get("summary", "")),
            "actors": [str(actor) for actor in (raw_slice.get("actors") or [])],
            "use_cases": [str(uc) for uc in (raw_slice.get("use_cases") or [])],
            "routes": [str(route) for route in (raw_slice.get("routes") or [])],
            "code_files": code_entries,
            "formal_checks": [str(check) for check in (raw_slice.get("formal_checks") or [])],
            "flow_steps": [str(step) for step in (raw_slice.get("flow_steps") or [])],
            "verify_command": str(raw_slice.get("verify_command", "")),
            "path": relative_path,
            "github_url": f"{BLOB_BASE}/{relative_path}",
            "markdown": cleaned_markdown,
            "mermaid_svg_paths": mermaid_svgs,
        })

    formal_guarantees = [
        {
            "id": "reverse-ast-coverage",
            "badge": "AST 양방향 100%",
            "title": "69 비즈니스 + 8 운영 유즈케이스 AST 잠금",
            "metric": "69/69 + 8/8 IMPLEMENTED · 0 drift",
            "detail": "도메인 패키지·FastAPI 라우트 역방향 100% 커버리지 및 Python 3.9/3.14 버전 무관 정규화 지문 잠금.",
            "verify_command": "make check-use-cases-and-ast",
        },
        {
            "id": "alloy-formal",
            "badge": "Alloy 6 관계 모델",
            "title": "상품 10군 × 연계 장소 8군 규제 불변식",
            "metric": f"Checks {verification_summary['alloy_checks_passed']}/9 UNSAT · 0 반례",
            "detail": "비전통주 온라인 배송·동물용 의약품·의료 표방·우천 미대체 조합을 관계 논리로 전수 반증.",
            "verify_command": "make verify-formal-specs",
        },
        {
            "id": "tla-tlc-formal",
            "badge": "TLA+ TLC 3종 상태 머신",
            "title": "승인·정산 · API 멱등성 · VPC JWT 키 회전 검증",
            "metric": f"{verification_summary['tla_distinct_states']:,} 고유 상태 · 0 위반",
            "detail": "승인 우회·이중 정산, Idempotency 3상태(TLC 8단계 Dirty-Read 반례 교정), VPC JWT/JWKS 3단계 회전을 TLC로 전수 검증.",
            "verify_command": "make verify-formal-specs",
        },
        {
            "id": "z3-smt-formal",
            "badge": "Z3 SMT · CI 상시 실행",
            "title": "K-IFRS 1115 · 리파이낸싱 · 취득세 산술 보존",
            "metric": f"{verification_summary['z3_properties_checked']}/6 unsat · 커버리지 {verification_summary['coverage_combined_percent']}%",
            "detail": "매 PR CI에서 Z3 SMT 6대 산술 보존식과 pyright 0오류·커버리지 80%+ 게이트를 자동 강제.",
            "verify_command": "python3 -B scripts/verify_formal_specs.py --z3-only",
        },
    ]

    return {
        "reader_personas": list(catalog.get("reader_personas") or []),
        "actors": list(catalog.get("actors") or []),
        "actor_handbooks": _load_actor_handbooks(repository_root),
        "viewpoints": list(catalog.get("viewpoints") or []),
        "slices": hydrated_slices,
        "formal_guarantees": formal_guarantees,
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
    """Assemble deterministic, sanitized basisbook GitHub Pages showcase dataset from repository SSOTs."""
    code_counts = collect_codebase_counts(repository_root)
    port_contracts = extract_port_contracts(repository_root)
    tech_domains, tech_stack = _load_tech_stack(repository_root)
    anatomy_chapters = _load_anatomy_chapters(repository_root)
    verification_summary = _load_verification_summary(repository_root)
    onboarding = _load_onboarding_hub(repository_root, verification_summary)
    openapi_paths_count, openapi_operations = _load_openapi_operations(repository_root)
    captured_experiments = _load_captured_experiments(repository_root)
    use_case_categories, use_cases = _load_use_cases(repository_root)
    references_summary = _load_references_summary(repository_root)
    fitness_catalog = _load_json_dict(repository_root / "docs" / "specs" / "fitness-functions" / "catalog.json")
    chaos_catalog = _load_json_dict(repository_root / "docs" / "specs" / "chaos" / "experiments.json")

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
        "onboarding_slices": len(onboarding["slices"]),
        "actor_handbooks": len(onboarding["actor_handbooks"]),
        "openapi_paths": openapi_paths_count,
        "openapi_operations": len(openapi_operations),
        "fitness_functions": len(fitness_catalog.get("functions") or []),
        "chaos_experiments": len(chaos_catalog.get("experiments") or []),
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
        "license": "MIT",
        "repo_url": REPO_URL,
        "pages_url": PAGES_URL,
        "counts": counts,
        "verification_summary": verification_summary,
        "onboarding": onboarding,
        "openapi_operations": openapi_operations,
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
    slices = list((reference_dataset.get("onboarding") or {}).get("slices") or [])
    by_viewpoint = {
        "business": sum(1 for item in slices if item.get("viewpoint") == "business"),
        "runtime_data": sum(1 for item in slices if item.get("viewpoint") == "runtime_data"),
        "operations_cicd": sum(1 for item in slices if item.get("viewpoint") == "operations_cicd"),
        "cross_cutting_policies": sum(1 for item in slices if item.get("viewpoint") == "cross_cutting_policies"),
    }
    return {
        "nav-onboarding": str(counts.get("onboarding_slices", len(slices))),
        "nav-use-cases": str(counts.get("use_cases", "")),
        "nav-experiments": str(counts.get("experiments", "")),
        "nav-anatomy": str(counts.get("anatomy_chapters", "")),
        "nav-openapi": str(counts.get("openapi_paths", 0)),
        "nav-tech": str(counts.get("tech_stack_total", "")),
        "hero-openapi-paths": str(counts.get("openapi_paths", 0)),
        "hero-openapi-ops": str(counts.get("openapi_operations", 0)),
        "hero-tech-count": str(counts.get("tech_stack_total", "")),
        "kpi-use-cases": str(counts.get("use_cases", "")),
        "kpi-domain-files": str(counts.get("domain_python_files", "")),
        "kpi-coverage": f"{verify.get('coverage_combined_percent', 0.0)}%",
        "kpi-openapi-paths": str(counts.get("openapi_paths", 0)),
        "kpi-openapi-ops": str(counts.get("openapi_operations", 0)),
        "kpi-ports": str(counts.get("port_contracts", "")),
        "kpi-tech-count": str(counts.get("tech_stack_total", "")),
        "kpi-anatomy-count": str(counts.get("anatomy_chapters", "")),
        "verify-status": str(verify.get("overall_status", "PENDING")),
        "verify-tests": f"{verify.get('tests_passed', 0)} / {verify.get('tests_total', 0)}",
        "verify-coverage": f"{verify.get('coverage_line_percent', 0.0)}% / {verify.get('coverage_branch_percent', 0.0)}%",
        "verify-ruff": str(verify.get("ruff_violations", 0)),
        "verify-gitleaks": str(verify.get("gitleaks_findings", 0)),
        "verify-header-rc": str(verify.get("source_header_exit_code", 0)),
        "heading-onboarding-slices": str(len(slices)),
        "onboarding-pill-all": str(len(slices)),
        "onboarding-pill-business": str(by_viewpoint["business"]),
        "onboarding-pill-runtime": str(by_viewpoint["runtime_data"]),
        "onboarding-pill-ops": str(by_viewpoint["operations_cicd"]),
        "onboarding-pill-policy": str(by_viewpoint["cross_cutting_policies"]),
        "openapi-total-paths": str(counts.get("openapi_paths", 0)),
        "openapi-total-ops": str(counts.get("openapi_operations", 0)),
        "ports-total-count": str(counts.get("port_contracts", "")),
        "tech-total-count": str(counts.get("tech_stack_total", "")),
        "tech-domain-count": str(counts.get("tech_domains", "")),
    }


def sync_static_html_fallbacks(html_text: str, reference_dataset: Mapping[str, Any]) -> str:
    """Update tracked element fallback text in docs/index.html with HTML entity escaping."""
    updated_html = html_text
    for element_id, expected_value in compute_expected_static_html_texts(reference_dataset).items():
        escaped_value = html.escape(expected_value, quote=False)
        pattern = re.compile(
            rf'(<(?P<tag>[a-z][a-z0-9]*)\b[^>]*\bid="{re.escape(element_id)}"[^>]*>)([^<]*)(</(?P=tag)>)'
        )
        updated_html = pattern.sub(lambda match, val=escaped_value: f"{match.group(1)}{val}{match.group(4)}", updated_html, count=1)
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
        targets.extend([docs_dir / "README.md", docs_dir / "GUIDE.md", docs_dir.parent / "README.md"])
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


def _index_repository_source_files(repository_root: Path) -> set[str]:
    relative_paths: set[str] = set()
    for candidate_path in repository_root.rglob("*"):
        if (
            not candidate_path.is_file()
            or candidate_path.name.endswith(".bak")
            or any(part in _SKIPPED_REPO_WALK_DIRS for part in candidate_path.parts)
        ):
            continue
        relative_paths.add(candidate_path.relative_to(repository_root).as_posix())
    return relative_paths


def _check_markdown_line_range(
    markdown_file: Path,
    href_target: str,
    fragment: str,
    resolved_target: Path,
    line_count_cache: dict[Path, int],
) -> dict[str, str] | None:
    range_match = _MD_LINE_RANGE_FRAGMENT_RE.match(fragment)
    if not range_match or not resolved_target.is_file():
        return None
    start_line = int(range_match.group(1))
    end_line = int(range_match.group(2)) if range_match.group(2) else start_line
    total_lines = line_count_cache.get(resolved_target)
    if total_lines is None:
        total_lines = len(resolved_target.read_text(encoding="utf-8", errors="ignore").splitlines())
        line_count_cache[resolved_target] = total_lines
    if start_line < 1 or end_line < start_line or end_line > total_lines:
        return {
            "code": "BROKEN_ANATOMY_LINE_RANGE",
            "path": str(markdown_file),
            "message": f"Out-of-bounds line range '{href_target}#{fragment}' (target has {total_lines} lines) in {markdown_file.name}",
        }
    return None


def _check_anatomy_inline_code_files(
    markdown_file: Path,
    markdown_content: str,
    repo_relative_paths: set[str],
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    in_code_fence = False
    reported_tokens: set[str] = set()
    for line_text in markdown_content.splitlines():
        if line_text.strip().startswith("```"):
            in_code_fence = not in_code_fence
            continue
        if in_code_fence:
            continue
        for code_token in _INLINE_CODE_SPAN_RE.findall(line_text):
            if code_token in reported_tokens or not _INLINE_REPO_FILE_RE.match(code_token):
                continue
            if code_token not in repo_relative_paths:
                reported_tokens.add(code_token)
                findings.append({
                    "code": "MISSING_INLINE_CODE_FILE",
                    "path": str(markdown_file),
                    "message": f"Referenced inline source file '{code_token}' not found in repository ({markdown_file.name})",
                })
    return findings


def _check_docs_root_classification(docs_dir: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    if not docs_dir.is_dir():
        return findings
    for markdown_file in sorted(docs_dir.glob("*.md")):
        if markdown_file.name not in _ALLOWED_DOCS_ROOT_MARKDOWN:
            findings.append({
                "code": "UNCLASSIFIED_ROOT_DOC",
                "path": str(markdown_file),
                "message": f"Unclassified Markdown '{markdown_file.name}' in docs/ root; move under docs/specs/ or docs/reference/",
            })
    return findings


def _audit_links_in_markdown_file(
    markdown_file: Path,
    content: str,
    line_count_cache: dict[Path, int],
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for match in _MD_LINK_RE.finditer(content):
        href_target, _, fragment = match.group(2).partition("#")
        if not href_target or href_target.startswith(("http://", "https://")):
            continue
        resolved = (markdown_file.parent / href_target).resolve()
        if not resolved.exists():
            findings.append({
                "code": "BROKEN_DOC_LINK",
                "path": str(markdown_file),
                "message": f"Broken relative link '{href_target}' in {markdown_file.name}",
            })
            continue
        if fragment:
            range_finding = _check_markdown_line_range(markdown_file, href_target, fragment, resolved, line_count_cache)
            if range_finding is not None:
                findings.append(range_finding)
    return findings


def _check_relative_markdown_links(repository_root: Path) -> list[dict[str, str]]:
    markdown_dirs = (repository_root / "docs" / "anatomy", repository_root / "docs" / "adr")
    findings: list[dict[str, str]] = []
    line_count_cache: dict[Path, int] = {}
    repo_relative_paths = _index_repository_source_files(repository_root)
    for markdown_dir in markdown_dirs:
        if not markdown_dir.is_dir():
            findings.append({"code": "MISSING_DOC_DIR", "path": str(markdown_dir), "message": f"Missing {markdown_dir.name}"})
            continue
        for markdown_file in sorted(markdown_dir.glob("*.md")):
            content = markdown_file.read_text(encoding="utf-8")
            findings.extend(_audit_links_in_markdown_file(markdown_file, content, line_count_cache))
            if markdown_dir.name == "anatomy":
                findings.extend(_check_anatomy_inline_code_files(markdown_file, content, repo_relative_paths))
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
    findings: list[dict[str, str]] = _check_docs_root_classification(repository_root / "docs")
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
        ((loaded.get("onboarding") or {}).get("slices", []), "path", "onboarding slice"),
        ((loaded.get("onboarding") or {}).get("actor_handbooks", []), "path", "actor handbook"),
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
    allow_snapshot_drift: bool = False,
) -> list[dict[str, str]]:
    """Verify OWASP ASVS static security, privacy sanitization, relative links, docs root classification, and SSOT parity."""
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
    fallback_reference = loaded if allow_snapshot_drift else expected_dataset
    findings.extend(_check_static_html_fallbacks(docs_dir, fallback_reference))
    findings.extend(_check_data_js_parity(docs_dir / "data.js", loaded))
    if not allow_snapshot_drift:
        for dataset_key in sorted(_EXPECTED_DATASET_KEYS):
            if loaded.get(dataset_key) != expected_dataset.get(dataset_key):
                findings.append({"code": "DATASET_DRIFT", "path": str(data_json_path), "message": f"docs/data.json '{dataset_key}' drifted from repo SSOT"})
    if strict:
        findings.extend(_check_strict_content_gates(repository_root, loaded, data_json_path))
    return findings
