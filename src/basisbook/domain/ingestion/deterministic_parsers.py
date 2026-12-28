# ---
# title: basisbook.domain.ingestion.deterministic_parsers
# description: '정형(CSV/TSV)·반정형(JSON/JSONL/단순 YAML)·비정형(Markdown 표/TXT)에서 원본 좌표와 SHA-256을 보존해 단가 후보를 추출하는 순수 파서'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] PDF 변환 오차를 원천 배제하고, 파일로 직접 주어진 CSV·TSV·JSON·JSONL·YAML·Markdown·TXT에서
#   행 번호·줄 번호·JSON Pointer 좌표를 유지한 채 Decimal 단가 후보(UnitPriceCandidate)를 결정론적으로 추출한다.
# [동작] 입력: 파일명과 원본 바이트 ->
#   처리: input_format_policy 허용 7종 검증 -> SHA-256 해시 계산 -> UTF-8/CP949 디코딩 ->
#   형식별 결정론적 파싱 및 SourceLocation 부착 -> 출력: ParsedUnitPriceBundle 또는 ParsedTextLine 목록.
# [확인] tests/unit/test_input_format_and_parsers.py.
# [한계] 도메인 순수성을 유지하기 위해 YAML은 표준 목록-키값(flat list of mappings) 형식만 stdlib로 처리하며,
#   복합 앵커·다중 문서 YAML 1.2는 외곽 어댑터의 PyYAML(safe_load)을 사용한다.

"""Pure stdlib deterministic file parsers for CSV, TSV, JSON, JSONL, simple YAML, Markdown, and TXT."""

from __future__ import annotations

import csv
import hashlib
import io
import json
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

from basisbook.domain.estimation.models import (
    EvidenceSourceKind,
    TaxInclusionMode,
    UnitPriceCandidate,
)
from basisbook.domain.models import InputDataClass, SourceLocation, SupportedDocumentFormat
from basisbook.domain.policies.input_format_policy import validate_supported_document_format


@dataclass(frozen=True, slots=True)
class ParsedTextLine:
    """Single line extracted from Markdown or plain text with immutable line coordinate."""

    line_number: int
    section_heading: str
    text: str
    source_location: SourceLocation


@dataclass(frozen=True, slots=True)
class ParsedUnitPriceBundle:
    """Deterministic parse result carrying SHA-256 digest, format metadata, and grounded candidates."""

    document_id: str
    document_sha256_hex: str
    data_class: InputDataClass
    document_format: SupportedDocumentFormat
    candidates: tuple[UnitPriceCandidate, ...]
    text_lines: tuple[ParsedTextLine, ...] = ()


def _decode_text_bytes(raw_bytes: bytes) -> str:
    for encoding_name in ("utf-8-sig", "utf-8", "cp949"):
        try:
            return raw_bytes.decode(encoding_name)
        except UnicodeDecodeError:
            continue
    raise ValueError("Unable to decode text file as UTF-8 or CP949")


def _parse_decimal_field(raw_value: Any, field_name: str, coordinate_label: str) -> Decimal:
    cleaned = str(raw_value).strip().replace(",", "")
    if not cleaned:
        raise ValueError(f"Missing required decimal field '{field_name}' at {coordinate_label}")
    try:
        return Decimal(cleaned)
    except InvalidOperation as error:
        raise ValueError(f"Invalid decimal '{raw_value}' for '{field_name}' at {coordinate_label}") from error


def _parse_optional_date(raw_value: Any) -> date | None:
    cleaned = str(raw_value or "").strip()
    return date.fromisoformat(cleaned) if cleaned else None


def _row_mapping_to_candidate(
    row_data: Mapping[str, Any],
    document_id: str,
    sha256_hex: str,
    table_identifier: str,
    row_index: int,
    line_number: int | None,
    json_pointer: str | None,
) -> UnitPriceCandidate:
    coordinate = json_pointer or f"{table_identifier}:line={line_number}"
    candidate_id = str(row_data.get("candidate_id") or f"{document_id}-row-{row_index}").strip()
    vendor_name = str(row_data.get("vendor_or_source_name") or row_data.get("vendor") or "").strip()
    if not vendor_name:
        raise ValueError(f"Missing vendor_or_source_name at {coordinate}")
    unit_name = str(row_data.get("unit_name") or row_data.get("unit") or "").strip()
    if not unit_name:
        raise ValueError(f"Missing unit_name at {coordinate}")
    unit_price = _parse_decimal_field(
        row_data.get("exact_unit_price_decimal", row_data.get("unit_price", "")),
        "unit_price",
        coordinate,
    )
    currency_code = str(row_data.get("currency_code") or row_data.get("currency") or "KRW").strip().upper()
    tax_mode = TaxInclusionMode(str(row_data.get("tax_mode") or TaxInclusionMode.TAX_EXCLUDED.value).strip())
    source_kind = EvidenceSourceKind(str(row_data.get("source_kind") or EvidenceSourceKind.VENDOR_QUOTE.value).strip())
    package_qty = _parse_decimal_field(row_data.get("package_quantity") or "1", "package_quantity", coordinate)
    tax_rate = _parse_decimal_field(row_data.get("tax_rate_percent") or "10", "tax_rate_percent", coordinate)
    quote_preview = f"{vendor_name} | {unit_price} {currency_code}/{unit_name} ({tax_mode.value})"

    return UnitPriceCandidate(
        candidate_id=candidate_id,
        vendor_or_source_name=vendor_name,
        exact_unit_price_decimal=unit_price,
        unit_name=unit_name,
        currency_code=currency_code,
        tax_mode=tax_mode,
        source_kind=source_kind,
        source_location=SourceLocation(
            document_id=document_id,
            document_sha256_hex=sha256_hex,
            exact_quote_text=quote_preview,
            line_number=line_number,
            json_pointer=json_pointer,
            table_identifier=table_identifier,
            row_label=f"row_{row_index}",
            column_label="unit_price",
        ),
        package_quantity=package_qty,
        tax_rate_percent=tax_rate,
        quoted_on_date=_parse_optional_date(row_data.get("quoted_on_date")),
        valid_until_date=_parse_optional_date(row_data.get("valid_until_date")),
    )


def _parse_delimited_candidates(
    text: str,
    delimiter: str,
    document_id: str,
    sha256_hex: str,
    table_identifier: str,
) -> tuple[UnitPriceCandidate, ...]:
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    if not reader.fieldnames:
        raise ValueError(f"Empty {table_identifier} header row")
    candidates: list[UnitPriceCandidate] = []
    for row_index, raw_row in enumerate(reader, start=1):
        normalized_row = {str(key).strip(): value for key, value in raw_row.items() if key is not None}
        if not any(str(value or "").strip() for value in normalized_row.values()):
            continue
        candidates.append(
            _row_mapping_to_candidate(
                normalized_row,
                document_id=document_id,
                sha256_hex=sha256_hex,
                table_identifier=table_identifier,
                row_index=row_index,
                line_number=row_index + 1,
                json_pointer=None,
            )
        )
    return tuple(candidates)


def _parse_json_candidates(
    text: str,
    document_id: str,
    sha256_hex: str,
) -> tuple[UnitPriceCandidate, ...]:
    parsed = json.loads(text)
    if isinstance(parsed, dict) and isinstance(parsed.get("candidates"), list):
        records = parsed["candidates"]
        pointer_prefix = "/candidates"
    elif isinstance(parsed, dict) and isinstance(parsed.get("items"), list):
        records = parsed["items"]
        pointer_prefix = "/items"
    elif isinstance(parsed, list):
        records = parsed
        pointer_prefix = ""
    else:
        raise ValueError("JSON quote file must be a list or an object containing 'candidates' or 'items'")

    candidates: list[UnitPriceCandidate] = []
    for idx, record in enumerate(records):
        if not isinstance(record, Mapping):
            raise ValueError(f"JSON record at {pointer_prefix}/{idx} must be an object")
        candidates.append(
            _row_mapping_to_candidate(
                record,
                document_id=document_id,
                sha256_hex=sha256_hex,
                table_identifier="json",
                row_index=idx + 1,
                line_number=None,
                json_pointer=f"{pointer_prefix}/{idx}",
            )
        )
    return tuple(candidates)


def _parse_jsonl_candidates(
    text: str,
    document_id: str,
    sha256_hex: str,
) -> tuple[UnitPriceCandidate, ...]:
    candidates: list[UnitPriceCandidate] = []
    row_counter = 0
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue
        record = json.loads(stripped)
        if not isinstance(record, Mapping):
            raise ValueError(f"JSONL line {line_number} must be a JSON object")
        row_counter += 1
        candidates.append(
            _row_mapping_to_candidate(
                record,
                document_id=document_id,
                sha256_hex=sha256_hex,
                table_identifier="jsonl",
                row_index=row_counter,
                line_number=line_number,
                json_pointer=f"/line/{line_number}",
            )
        )
    return tuple(candidates)


def _parse_simple_yaml_candidates(
    text: str,
    document_id: str,
    sha256_hex: str,
) -> tuple[UnitPriceCandidate, ...]:
    """Parse bounded flat YAML list-of-mappings (full YAML 1.2 handled by PyYAML safe_load adapter)."""
    records: list[tuple[int, dict[str, str]]] = []
    current_record: dict[str, str] | None = None
    current_start_line = 0
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#") or stripped in ("---", "candidates:", "items:"):
            continue
        if stripped.startswith("- "):
            if current_record is not None:
                records.append((current_start_line, current_record))
            current_record = {}
            current_start_line = line_number
            stripped = stripped[2:].strip()
        if current_record is None or ":" not in stripped:
            continue
        key_part, _, value_part = stripped.partition(":")
        cleaned_value = value_part.strip().strip("'\"")
        current_record[key_part.strip()] = cleaned_value
    if current_record is not None:
        records.append((current_start_line, current_record))

    return tuple(
        _row_mapping_to_candidate(
            record,
            document_id=document_id,
            sha256_hex=sha256_hex,
            table_identifier="yaml",
            row_index=idx,
            line_number=start_line,
            json_pointer=f"/items/{idx - 1}",
        )
        for idx, (start_line, record) in enumerate(records, start=1)
    )


def _parse_markdown_pipe_table_candidates(
    text: str,
    document_id: str,
    sha256_hex: str,
) -> tuple[UnitPriceCandidate, ...]:
    lines = text.splitlines()
    headers: list[str] = []
    candidates: list[UnitPriceCandidate] = []
    row_counter = 0
    for line_number, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            headers = []
            continue
        cells = [cell.strip().strip("`") for cell in stripped[1:-1].split("|")]
        if not headers:
            headers = cells
            continue
        if all(set(cell) <= {"-", ":", " "} for cell in cells):
            continue
        if len(cells) != len(headers):
            continue
        row_map = dict(zip(headers, cells, strict=True))
        if "unit_price" not in row_map and "exact_unit_price_decimal" not in row_map:
            continue
        row_counter += 1
        candidates.append(
            _row_mapping_to_candidate(
                row_map,
                document_id=document_id,
                sha256_hex=sha256_hex,
                table_identifier="markdown_table",
                row_index=row_counter,
                line_number=line_number,
                json_pointer=None,
            )
        )
    return tuple(candidates)


def parse_markdown_or_text_lines(
    filename_or_path: str,
    raw_bytes: bytes,
    document_id: str | None = None,
) -> tuple[ParsedTextLine, ...]:
    """Extract line-indexed provenance lines from Markdown or plain text files."""
    decision = validate_supported_document_format(filename_or_path)
    if decision.data_class is not InputDataClass.UNSTRUCTURED_TEXT:
        raise ValueError("parse_markdown_or_text_lines accepts only Markdown (.md) or plain text (.txt)")
    sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
    effective_doc_id = document_id or filename_or_path
    text = _decode_text_bytes(raw_bytes)
    active_heading = "(root)"
    extracted: list[ParsedTextLine] = []
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            active_heading = stripped.lstrip("#").strip()
        extracted.append(
            ParsedTextLine(
                line_number=line_number,
                section_heading=active_heading,
                text=stripped,
                source_location=SourceLocation(
                    document_id=effective_doc_id,
                    document_sha256_hex=sha256_hex,
                    exact_quote_text=stripped,
                    line_number=line_number,
                    table_identifier=decision.document_format.value if decision.document_format else "text",
                ),
            )
        )
    return tuple(extracted)


def parse_unit_price_candidates_from_bytes(
    filename_or_path: str,
    raw_bytes: bytes,
    document_id: str | None = None,
) -> ParsedUnitPriceBundle:
    """Validate strict 7-format allowlist and deterministically parse unit price candidates with provenance."""
    decision = validate_supported_document_format(filename_or_path)
    assert decision.data_class is not None and decision.document_format is not None
    sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
    effective_doc_id = document_id or filename_or_path
    text = _decode_text_bytes(raw_bytes)
    doc_format = decision.document_format

    if doc_format is SupportedDocumentFormat.CSV:
        candidates = _parse_delimited_candidates(text, ",", effective_doc_id, sha256_hex, "csv")
        return ParsedUnitPriceBundle(effective_doc_id, sha256_hex, decision.data_class, doc_format, candidates)
    if doc_format is SupportedDocumentFormat.TSV:
        candidates = _parse_delimited_candidates(text, "\t", effective_doc_id, sha256_hex, "tsv")
        return ParsedUnitPriceBundle(effective_doc_id, sha256_hex, decision.data_class, doc_format, candidates)
    if doc_format is SupportedDocumentFormat.JSON:
        candidates = _parse_json_candidates(text, effective_doc_id, sha256_hex)
        return ParsedUnitPriceBundle(effective_doc_id, sha256_hex, decision.data_class, doc_format, candidates)
    if doc_format is SupportedDocumentFormat.JSONL:
        candidates = _parse_jsonl_candidates(text, effective_doc_id, sha256_hex)
        return ParsedUnitPriceBundle(effective_doc_id, sha256_hex, decision.data_class, doc_format, candidates)
    if doc_format is SupportedDocumentFormat.YAML:
        candidates = _parse_simple_yaml_candidates(text, effective_doc_id, sha256_hex)
        return ParsedUnitPriceBundle(effective_doc_id, sha256_hex, decision.data_class, doc_format, candidates)

    text_lines = parse_markdown_or_text_lines(filename_or_path, raw_bytes, document_id=effective_doc_id)
    md_candidates = (
        _parse_markdown_pipe_table_candidates(text, effective_doc_id, sha256_hex)
        if doc_format is SupportedDocumentFormat.MARKDOWN
        else ()
    )
    return ParsedUnitPriceBundle(
        document_id=effective_doc_id,
        document_sha256_hex=sha256_hex,
        data_class=decision.data_class,
        document_format=doc_format,
        candidates=md_candidates,
        text_lines=text_lines,
    )
