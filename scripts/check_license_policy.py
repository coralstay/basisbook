#!/usr/bin/env python3
# ---
# title: scripts.check_license_policy
# description: 'SPDX 표현식(OR·AND·WITH) 파서와 license-policy.json으로 LICENSE·CycloneDX SBOM의 오픈소스 라이선스를 검증하는 게이트'
# authors: [coralstay, ai-antigravity]
# license: MIT
# status: draft
# created_date: '2026-12-28'
# updated_date: '2027-01-01'
# ---
# [왜] settlebook 오픈소스 공급망 라이선스 게이트를 파이썬 프로젝트에 이식해, 전이 의존성에
#   AGPL·GPL·SSPL·BUSL 등 비상용·강한 카피레프트 라이선스가 유입되면 CI·릴리스 단계에서 즉시 차단한다.
# [동작] 입력: --root-license LICENSE, --sbom <*.cdx.json>... ->
#   처리: license-policy.json 로드 -> 루트 LICENSE 공식 본문(MIT·Apache-2.0) SHA-256 확인 -> CycloneDX SBOM 컴포넌트의 SPDX 표현식을
#   OR(관대 우선)/AND(엄격 우선)/WITH 재귀 하강 파싱 및 앱 계층(pkg:pypi/)·OS 계층(pkg:deb/) 분리 판정 ->
#   출력: PASS/FAIL 요약, JSON 리포트, Step Summary 마크다운 및 종료 코드 0/1.
# [확인] python3 -B -m unittest scripts/test_ops_and_rollback.py -v 및 security.yml/deploy-cloudrun.yml.
# [한계] 패키지 메타데이터와 CycloneDX SBOM에 선언된 라이선스 기준으로 검사하며 직접 복사한 미표기 코드는 탐지하지 않는다.

"""Offline SPDX open-source license compliance gate for root LICENSE and CycloneDX SBOMs."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_POLICY_PATH = REPOSITORY_ROOT / "license-policy.json"
APACHE_2_0_END_MARKER = "END OF TERMS AND CONDITIONS"
APACHE_2_0_TERMS_SHA256 = "4bf96504d6e83ce5c6fc7167f1795d9ceaa68e70ab86bc5d08ab93184262bbbe"
MIT_START_MARKER = "Permission is hereby granted, free of charge"
MIT_TERMS_SHA256 = "21a2121221d2a35df2d8d333d00a61ed240446b6107092741ff996941acdc919"

DECISION_RANK = {"ALLOW": 0, "NOTICE": 1, "UNKNOWN": 2, "DENY": 3}

EXACT_NAME_TO_SPDX: dict[str, str] = {
    "apache 2": "Apache-2.0",
    "apache 2.0": "Apache-2.0",
    "apache-2.0": "Apache-2.0",
    "apache license 2.0": "Apache-2.0",
    "apache software license": "Apache-2.0",
    "mit": "MIT",
    "mit license": "MIT",
    "isc": "ISC",
    "bsd": "BSD-3-Clause",
    "bsd license": "BSD-3-Clause",
    "bsd 2-clause": "BSD-2-Clause",
    "bsd-2-clause": "BSD-2-Clause",
    "bsd 3-clause": "BSD-3-Clause",
    "bsd-3-clause": "BSD-3-Clause",
    "python software foundation license": "PSF-2.0",
    "psf-2.0": "PSF-2.0",
    "mpl 2.0": "MPL-2.0",
    "mpl-2.0": "MPL-2.0",
    "lgpl-2.1-only": "LGPL-2.1-only",
    "lgpl-3.0-only": "LGPL-3.0-only",
    "unlicense": "Unlicense",
    "zlib": "Zlib",
}

_TOKEN_RE = re.compile(r"\(|\)|\bAND\b|\bOR\b|\bWITH\b|[^\s()]+", re.IGNORECASE)


def normalize_license_token(raw_license: str) -> str:
    """Map freeform license names to canonical SPDX identifiers."""
    collapsed = " ".join(raw_license.strip().split())
    return EXACT_NAME_TO_SPDX.get(collapsed.lower(), collapsed)


def _evaluate_atomic_license(spdx_id: str, policy: dict[str, Any], is_os_layer: bool) -> str:
    canonical = normalize_license_token(spdx_id)
    if not canonical:
        return "UNKNOWN"
    if is_os_layer:
        for deny_prefix in policy.get("osLayerDenyPrefixes", []):
            if canonical.upper().startswith(str(deny_prefix).upper()):
                return "DENY"
        return "ALLOW"

    if canonical in set(policy.get("deny", [])):
        return "DENY"
    for deny_prefix in policy.get("denyPrefixes", []):
        if canonical.upper().startswith(str(deny_prefix).upper()):
            return "DENY"
    if canonical in set(policy.get("allow", [])):
        return "ALLOW"
    if canonical in set(policy.get("notice", [])):
        return "NOTICE"
    return "UNKNOWN"


class _SpdxExpressionEvaluator:
    """Recursive-descent evaluator for SPDX OR/AND/WITH license expressions."""

    def __init__(self, tokens: list[str], policy: dict[str, Any], *, is_os_layer: bool) -> None:
        self._tokens = tokens
        self._policy = policy
        self._is_os_layer = is_os_layer
        self._index = 0

    def parse_or(self) -> str:
        best = self._parse_and()
        while self._peek_upper() == "OR":
            self._index += 1
            right = self._parse_and()
            if DECISION_RANK[right] < DECISION_RANK[best]:
                best = right
        return best

    def _parse_and(self) -> str:
        worst = self._parse_atom()
        while self._peek_upper() == "AND":
            self._index += 1
            right = self._parse_atom()
            if DECISION_RANK[right] > DECISION_RANK[worst]:
                worst = right
        return worst

    def _parse_atom(self) -> str:
        if self._index >= len(self._tokens):
            return "UNKNOWN"
        token = self._tokens[self._index]
        self._index += 1
        if token == "(":
            inner = self.parse_or()
            if self._peek_upper() == ")":
                self._index += 1
            return inner
        if self._peek_upper() == "WITH" and self._index + 1 < len(self._tokens):
            exception_id = self._tokens[self._index + 1]
            self._index += 2
            return _evaluate_atomic_license(f"{token}-with-{exception_id}", self._policy, self._is_os_layer)
        return _evaluate_atomic_license(token, self._policy, self._is_os_layer)

    def _peek_upper(self) -> str:
        return self._tokens[self._index].upper() if self._index < len(self._tokens) else ""


def evaluate_spdx_expression(expression: str, policy: dict[str, Any], *, is_os_layer: bool = False) -> str:
    """Evaluate an SPDX license expression with OR/AND/WITH precedence."""
    tokens = _TOKEN_RE.findall(expression.strip())
    if not tokens:
        return "UNKNOWN"
    return _SpdxExpressionEvaluator(tokens, policy, is_os_layer=is_os_layer).parse_or()


def _extract_component_license(component: dict[str, Any]) -> str:
    raw_licenses = component.get("licenses") or []
    parts: list[str] = []
    for entry in raw_licenses:
        if not isinstance(entry, dict):
            continue
        if entry.get("expression"):
            parts.append(str(entry["expression"]))
        elif isinstance(entry.get("license"), dict):
            lic_obj = entry["license"]
            value = lic_obj.get("id") or lic_obj.get("name") or ""
            if value:
                parts.append(normalize_license_token(str(value)))
    return " OR ".join(parts)


def audit_cyclonedx_sbom(sbom_data: dict[str, Any], policy: dict[str, Any]) -> dict[str, Any]:
    """Audit all components in a CycloneDX SBOM against license-policy.json."""
    own_prefixes = tuple(policy.get("ownPurlPrefixes", []))
    os_prefixes = tuple(policy.get("osPurlPrefixes", []))
    backfills = policy.get("verifiedMetadataBackfills", {})
    fail_on_unknown = bool(policy.get("failOnUnknownAppLicense", True))

    denied: list[dict[str, str]] = []
    unknown: list[dict[str, str]] = []
    notices: list[dict[str, str]] = []
    checked = 0

    for component in sbom_data.get("components") or []:
        if not isinstance(component, dict):
            continue
        component_type = str(component.get("type") or "")
        if component_type in ("operating-system", "container", "application", "device", "file"):
            continue
        purl = str(component.get("purl") or "")
        name = str(component.get("name") or purl or "unknown")
        if any(purl.startswith(prefix) for prefix in own_prefixes):
            continue
        checked += 1
        is_os = any(purl.startswith(prefix) for prefix in os_prefixes)
        expression = backfills.get(purl, {}).get("spdx") or _extract_component_license(component)
        verdict = evaluate_spdx_expression(expression, policy, is_os_layer=is_os)
        record = {"name": name, "purl": purl, "license": expression or "<missing>", "layer": "os" if is_os else "app"}
        if verdict == "DENY":
            denied.append(record)
        elif verdict == "UNKNOWN" and not is_os and fail_on_unknown:
            unknown.append(record)
        elif verdict == "NOTICE":
            notices.append(record)

    return {
        "passed": not denied and not unknown,
        "checked_components": checked,
        "denied": denied,
        "unknown": unknown,
        "notices": notices,
    }


def _verify_mit_license_content(content: str) -> list[str]:
    errors: list[str] = []
    if "MIT License" not in content or "Copyright" not in content or MIT_START_MARKER not in content:
        return ["Root LICENSE file does not contain canonical MIT License terms"]
    if "non-commercial" in content.lower():
        errors.append("Root LICENSE file contains tampered non-commercial clause")
    terms_start = content.index(MIT_START_MARKER)
    terms_block = content[terms_start:].strip()
    actual_sha256 = hashlib.sha256(terms_block.encode("utf-8")).hexdigest()
    if actual_sha256 != MIT_TERMS_SHA256:
        errors.append(
            f"Root LICENSE MIT terms SHA-256 mismatch: actual={actual_sha256} expected={MIT_TERMS_SHA256}"
        )
    return errors


def _verify_apache_2_0_license_content(content: str) -> list[str]:
    errors: list[str] = []
    if "Apache License" not in content or APACHE_2_0_END_MARKER not in content:
        return ["Root LICENSE file does not contain canonical Apache License 2.0 terms"]
    if "non-commercial" in content.lower():
        errors.append("Root LICENSE file contains tampered non-commercial clause")
    terms_end = content.index(APACHE_2_0_END_MARKER) + len(APACHE_2_0_END_MARKER)
    terms_block = content[:terms_end].strip()
    actual_sha256 = hashlib.sha256(terms_block.encode("utf-8")).hexdigest()
    if actual_sha256 != APACHE_2_0_TERMS_SHA256:
        errors.append(
            f"Root LICENSE Apache-2.0 terms SHA-256 mismatch: actual={actual_sha256} expected={APACHE_2_0_TERMS_SHA256}"
        )
    return errors


def verify_root_license_file(root_license_path: Path, expected_license: str) -> list[str]:
    """Verify root LICENSE exists and matches canonical MIT or Apache-2.0 terms without tampering."""
    if not root_license_path.is_file():
        return [f"Missing root LICENSE file at {root_license_path}"]
    content = root_license_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if expected_license == "MIT":
        return _verify_mit_license_content(content)
    if expected_license == "Apache-2.0":
        return _verify_apache_2_0_license_content(content)
    return [f"Unsupported expected root license identifier: {expected_license}"]


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for open-source license compliance gate."""
    parser = argparse.ArgumentParser(description="basisbook SPDX license compliance gate.")
    parser.add_argument("--policy", default=str(DEFAULT_POLICY_PATH))
    parser.add_argument("--root-license", default=str(REPOSITORY_ROOT / "LICENSE"))
    parser.add_argument("--sbom", action="append", default=[])
    parser.add_argument("--json-out", default="")
    parser.add_argument("--step-summary", default="")
    parsed = parser.parse_args(argv)

    policy = json.loads(Path(parsed.policy).read_text(encoding="utf-8"))
    errors = verify_root_license_file(Path(parsed.root_license), str(policy.get("projectLicense", "MIT")))
    sbom_results: list[dict[str, Any]] = []
    for sbom_path in parsed.sbom:
        result = audit_cyclonedx_sbom(json.loads(Path(sbom_path).read_text(encoding="utf-8")), policy)
        result["file"] = sbom_path
        sbom_results.append(result)
        if not result["passed"]:
            errors.append(f"SBOM {sbom_path}: denied={len(result['denied'])}, unknown={len(result['unknown'])}")

    summary = {"verdict": "PASS" if not errors else "FAIL", "errors": errors, "sboms": sbom_results}
    if parsed.json_out:
        Path(parsed.json_out).write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if parsed.step_summary:
        with Path(parsed.step_summary).open("a", encoding="utf-8") as handle:
            handle.write(f"## Open-Source License Gate: `{summary['verdict']}` (SBOMs={len(sbom_results)}, errors={len(errors)})\n")
    print(f"[{summary['verdict']}] check_license_policy: sboms={len(sbom_results)}, errors={len(errors)}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
