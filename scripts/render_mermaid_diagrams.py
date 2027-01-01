#!/usr/bin/env python3
# ---
# title: scripts.render_mermaid_diagrams
# description: '온보딩 허브 및 docs/ 마크다운의 Mermaid 블록을 엄격 CSP 호환 정적 SVG(docs/diagrams/)로 사전 렌더링·검증하는 Apache-2.0 CLI'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2027-01-01'
# updated_date: '2027-01-01'
# ---
# [왜] docs/index.html의 엄격 OWASP Content-Security-Policy(script-src 'self', style-src 'self', 무-innerHTML)를
#   완화하지 않으면서도 로컬(127.0.0.1:8787)과 GitHub Pages 온보딩 모달에서 모든 Mermaid 다이어그램을
#   선명한 정적 Scalable Vector Graphics(SVG) 이미지로 렌더링하고 드리프트·위험 태그를 기계 검증한다.
# [동작] 입력: --render [--force] | --check [--json] ->
#   처리: docs/ 마크다운의 ```mermaid 블록 추출 및 SHA-256 해시 -> (--render 시) mermaid-cli(MIT) + Chrome 일괄
#   htmlLabels=false SVG 생성 -> <script>/<foreignObject>/이벤트/외부 URL 0건 검증 -> manifest.json 기록 또는 대조 ->
#   출력: docs/diagrams/mmd-<hash16>.svg, docs/diagrams/manifest.json 및 종료 코드(0 PASS, 1 FAIL).
# [확인] python3 -B scripts/render_mermaid_diagrams.py --check, scripts/test_showcase_site.py, make check-onboarding-site.
# [한계] 신규·변경된 Mermaid SVG 재생성(--render)에는 로컬 Node.js(npx)와 Chrome이 필요하며, --check는 순수 표준 라이브러리로 오프라인 실행된다.

"""Build-time static Mermaid-to-SVG pre-renderer and offline OWASP SVG verifier for basisbook docs."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DIAGRAMS_OUTPUT_DIR = REPOSITORY_ROOT / "docs" / "diagrams"
MANIFEST_FILENAME = "manifest.json"
DEFAULT_CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

MERMAID_FENCE_RE = re.compile(r"```mermaid\r?\n(.*?)```", re.DOTALL | re.IGNORECASE)
_UNSAFE_TAG_OR_ATTR_RE = re.compile(
    r"<\s*(?:script|foreignobject|iframe|object|embed)\b"
    r"|\bon[a-z]+\s*="
    r"|\bjavascript\s*:"
    r"|\bdata\s*:"
    r"|\b(?:xlink:)?(?:href|src)\s*=\s*['\"]?\s*(?:https?:)?//",
    re.IGNORECASE,
)
_CSS_URL_ARG_RE = re.compile(r"\burl\s*\(\s*['\"]?([^)'\"]+?)['\"]?\s*\)", re.IGNORECASE)
_HOME_PATH_RE = re.compile(r"/(?:Users|home)/[A-Za-z0-9][A-Za-z0-9._-]*")

MERMAID_TRACKED_DOC_PATHS: tuple[str, ...] = (
    "docs/use-cases/01-actor-use-case-diagrams.md",
    "docs/runbooks/ops-actor-use-case-diagrams.md",
    "docs/use-cases/16-full-expenditure-taxonomy-and-crawl-boundary.md",
    "docs/DEPLOYMENT_STRATEGY.md",
    "docs/runbooks/incident-response.md",
)

MERMAID_CLI_CONFIG: dict[str, Any] = {
    "htmlLabels": False,
    "flowchart": {"htmlLabels": False, "useMaxWidth": True},
    "sequence": {"useMaxWidth": True},
    "theme": "default",
    "securityLevel": "strict",
}


@dataclass(frozen=True, slots=True)
class MermaidDiagramBlock:
    """Single Mermaid fenced block extracted from a repository Markdown file."""

    source_doc_path: str
    block_index: int
    normalized_source: str
    source_sha256: str
    svg_filename: str


def normalize_mermaid_source(raw_source: str) -> str:
    """Normalize line endings and trailing whitespace for deterministic SHA-256 keying."""
    normalized_lines = [line.rstrip() for line in raw_source.replace("\r\n", "\n").strip().split("\n")]
    return "\n".join(normalized_lines) + "\n"


def compute_mermaid_svg_filename(raw_source: str) -> tuple[str, str]:
    """Return (full_sha256, relative_svg_filename) for a Mermaid source block."""
    normalized = normalize_mermaid_source(raw_source)
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    return digest, f"mmd-{digest[:16]}.svg"


def extract_mermaid_blocks_from_markdown(markdown_text: str, source_doc_path: str) -> list[MermaidDiagramBlock]:
    """Extract all fenced ```mermaid blocks in document order."""
    blocks: list[MermaidDiagramBlock] = []
    for index, match in enumerate(MERMAID_FENCE_RE.finditer(markdown_text), start=1):
        normalized = normalize_mermaid_source(match.group(1))
        digest, filename = compute_mermaid_svg_filename(normalized)
        blocks.append(
            MermaidDiagramBlock(
                source_doc_path=source_doc_path,
                block_index=index,
                normalized_source=normalized,
                source_sha256=digest,
                svg_filename=filename,
            )
        )
    return blocks


def discover_all_mermaid_blocks(repository_root: Path) -> list[MermaidDiagramBlock]:
    """Discover all Mermaid blocks across tracked documentation files."""
    discovered: list[MermaidDiagramBlock] = []
    candidate_paths: list[str] = list(MERMAID_TRACKED_DOC_PATHS)
    anatomy_dir = repository_root / "docs" / "anatomy"
    if anatomy_dir.is_dir():
        for anatomy_file in sorted(anatomy_dir.glob("*.md")):
            candidate_paths.append(anatomy_file.relative_to(repository_root).as_posix())

    seen_paths: set[str] = set()
    for rel_path in candidate_paths:
        if rel_path in seen_paths:
            continue
        seen_paths.add(rel_path)
        abs_path = repository_root / rel_path
        if not abs_path.is_file():
            continue
        content = abs_path.read_text(encoding="utf-8")
        discovered.extend(extract_mermaid_blocks_from_markdown(content, rel_path))
    return discovered


def find_unsafe_diagram_svg_issues(svg_text: str) -> list[str]:
    """Audit a rendered diagram SVG against OWASP static SVG safety rules (zero foreignObject/script/external URL)."""
    issues: list[str] = []
    if "<svg" not in svg_text.lower():
        issues.append("Missing root <svg> element")
    unsafe_match = _UNSAFE_TAG_OR_ATTR_RE.search(svg_text)
    if unsafe_match is not None:
        issues.append(f"Forbidden SVG construct detected: {unsafe_match.group(0).strip()}")
    for url_match in _CSS_URL_ARG_RE.finditer(svg_text):
        target = url_match.group(1).strip()
        if not target.startswith("#"):
            issues.append(f"Non-local SVG url() reference forbidden: {target}")
    if _HOME_PATH_RE.search(svg_text):
        issues.append("Local user home path leaked inside SVG")
    return issues


def _sanitize_svg_text(raw_svg: str) -> str:
    cleaned = re.sub(r"<!--.*?-->", "", raw_svg, flags=re.DOTALL).strip()
    return cleaned + "\n"


def _resolve_npx_and_chrome() -> tuple[str, str]:
    npx_bin = shutil.which("npx") or "/opt/homebrew/bin/npx"
    if not Path(npx_bin).is_file():
        raise RuntimeError("npx binary not found; Node.js is required for --render mode.")
    chrome_path = os.environ.get("PUPPETEER_EXECUTABLE_PATH", DEFAULT_CHROME_PATH)
    if not Path(chrome_path).is_file():
        raise RuntimeError(f"Chrome executable not found at {chrome_path}.")
    return npx_bin, chrome_path


def _render_batch_via_mermaid_cli(blocks_to_render: Sequence[MermaidDiagramBlock], output_dir: Path) -> None:
    if not blocks_to_render:
        return
    npx_bin, chrome_path = _resolve_npx_and_chrome()
    with tempfile.TemporaryDirectory(prefix="basisbook-mermaid-") as temp_dir:
        temp_root = Path(temp_dir)
        batch_md = temp_root / "batch.md"
        batch_out_md = temp_root / "batch_out.md"
        config_json = temp_root / "mermaid-config.json"
        config_json.write_text(json.dumps(MERMAID_CLI_CONFIG, indent=2) + "\n", encoding="utf-8")

        sections = [f"## Diagram {idx}\n\n```mermaid\n{block.normalized_source}```\n" for idx, block in enumerate(blocks_to_render, start=1)]
        batch_md.write_text("\n".join(sections), encoding="utf-8")

        env = dict(os.environ)
        env["PUPPETEER_EXECUTABLE_PATH"] = chrome_path
        proc = subprocess.run(
            [
                npx_bin,
                "-y",
                "@mermaid-js/mermaid-cli@11",
                "-i",
                str(batch_md),
                "-o",
                str(batch_out_md),
                "-e",
                "svg",
                "-c",
                str(config_json),
                "-b",
                "#ffffff",
            ],
            capture_output=True,
            text=True,
            env=env,
            check=False,
            timeout=240,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"mermaid-cli failed (rc={proc.returncode}): {(proc.stderr or proc.stdout).strip()[:800]}")

        output_dir.mkdir(parents=True, exist_ok=True)
        for index, block in enumerate(blocks_to_render, start=1):
            generated_path = temp_root / f"batch_out-{index}.svg"
            if not generated_path.is_file():
                raise RuntimeError(f"Expected rendered SVG missing: {generated_path.name}")
            sanitized = _sanitize_svg_text(generated_path.read_text(encoding="utf-8"))
            svg_issues = find_unsafe_diagram_svg_issues(sanitized)
            if svg_issues:
                raise RuntimeError(f"Rendered SVG {block.svg_filename} failed security audit: {svg_issues}")
            (output_dir / block.svg_filename).write_text(sanitized, encoding="utf-8")


def _build_manifest_payload(blocks: Sequence[MermaidDiagramBlock], output_dir: Path) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    for block in blocks:
        svg_path = output_dir / block.svg_filename
        svg_bytes = svg_path.read_bytes() if svg_path.is_file() else b""
        entries.append({
            "source_doc": block.source_doc_path,
            "block_index": block.block_index,
            "source_sha256": block.source_sha256,
            "svg_path": f"diagrams/{block.svg_filename}",
            "svg_sha256": hashlib.sha256(svg_bytes).hexdigest() if svg_bytes else "",
        })
    return {
        "schema_version": 1,
        "renderer": "@mermaid-js/mermaid-cli@11 (MIT, build-time static SVG, htmlLabels=false)",
        "diagram_count": len(entries),
        "diagrams": entries,
    }


def render_all_diagrams(repository_root: Path, *, force: bool = False) -> dict[str, Any]:
    """Render all missing or changed Mermaid blocks into docs/diagrams/*.svg and write manifest.json."""
    output_dir = repository_root / "docs" / "diagrams"
    output_dir.mkdir(parents=True, exist_ok=True)
    all_blocks = discover_all_mermaid_blocks(repository_root)

    unique_by_filename: dict[str, MermaidDiagramBlock] = {}
    for block in all_blocks:
        unique_by_filename.setdefault(block.svg_filename, block)

    to_render: list[MermaidDiagramBlock] = []
    for filename, block in sorted(unique_by_filename.items()):
        target = output_dir / filename
        if force or not target.is_file() or find_unsafe_diagram_svg_issues(target.read_text(encoding="utf-8")):
            to_render.append(block)

    _render_batch_via_mermaid_cli(to_render, output_dir)

    expected_filenames = set(unique_by_filename.keys())
    removed_orphans = 0
    for existing_svg in output_dir.glob("mmd-*.svg"):
        if existing_svg.name not in expected_filenames:
            existing_svg.unlink()
            removed_orphans += 1

    manifest = _build_manifest_payload(all_blocks, output_dir)
    (output_dir / MANIFEST_FILENAME).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "verdict": "PASS",
        "total_blocks": len(all_blocks),
        "unique_svgs": len(expected_filenames),
        "rendered_now": len(to_render),
        "removed_orphans": removed_orphans,
    }


def verify_rendered_diagrams(repository_root: Path) -> list[dict[str, str]]:
    """Offline pure-stdlib verifier ensuring all Mermaid blocks have safe, up-to-date static SVGs."""
    output_dir = repository_root / "docs" / "diagrams"
    manifest_path = output_dir / MANIFEST_FILENAME
    findings: list[dict[str, str]] = []
    if not manifest_path.is_file():
        return [{"code": "MISSING_DIAGRAM_MANIFEST", "path": str(manifest_path), "message": "docs/diagrams/manifest.json missing"}]

    all_blocks = discover_all_mermaid_blocks(repository_root)
    expected_filenames = {block.svg_filename for block in all_blocks}
    for filename in sorted(expected_filenames):
        svg_path = output_dir / filename
        if not svg_path.is_file():
            findings.append({"code": "MISSING_DIAGRAM_SVG", "path": str(svg_path), "message": f"Missing pre-rendered SVG: {filename}"})
            continue
        svg_text = svg_path.read_text(encoding="utf-8")
        for issue in find_unsafe_diagram_svg_issues(svg_text):
            findings.append({"code": "UNSAFE_DIAGRAM_SVG", "path": str(svg_path), "message": issue})

    for existing_svg in sorted(output_dir.glob("mmd-*.svg")):
        if existing_svg.name not in expected_filenames:
            findings.append({"code": "ORPHAN_DIAGRAM_SVG", "path": str(existing_svg), "message": f"Orphan SVG not referenced by docs: {existing_svg.name}"})

    expected_manifest = _build_manifest_payload(all_blocks, output_dir)
    actual_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if actual_manifest != expected_manifest:
        findings.append({"code": "DIAGRAM_MANIFEST_DRIFT", "path": str(manifest_path), "message": "docs/diagrams/manifest.json drifted; run make render-mermaid-diagrams"})
    return findings


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for static Mermaid SVG rendering and verification."""
    parser = argparse.ArgumentParser(description="Pre-render or verify static Mermaid SVGs for basisbook.")
    parser.add_argument("--check", action="store_true", help="Offline strict verification without Node/Chrome")
    parser.add_argument("--force", action="store_true", help="Force re-render all SVGs")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parsed_args = parser.parse_args(argv)

    if parsed_args.check:
        findings = verify_rendered_diagrams(REPOSITORY_ROOT)
        report = {"verdict": "PASS" if not findings else "FAIL", "findings_count": len(findings), "findings": findings}
        if parsed_args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(f"[{report['verdict']}] render_mermaid_diagrams --check: findings={len(findings)}")
            for item in findings:
                print(f"  - {item['code']}: {item['message']} ({item['path']})")
        return 0 if not findings else 1

    summary = render_all_diagrams(REPOSITORY_ROOT, force=parsed_args.force)
    if parsed_args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(
            f"[PASS] render_mermaid_diagrams: blocks={summary['total_blocks']}, "
            f"unique_svgs={summary['unique_svgs']}, rendered={summary['rendered_now']}, "
            f"removed_orphans={summary['removed_orphans']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
