# ---
# title: basisbook.domain.policies.input_format_policy
# description: 'PDF·이진 오피스·XML/HTML을 차단하고 정형 2종(CSV/TSV)·반정형 3종(JSON/JSONL/YAML)·비정형 2종(Markdown/TXT)만 허용하는 입력 형식 정책'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] PDF나 이진 문서 변환 과정에서 발생하는 표 깨짐·병합 셀 오류·OCR 오인식은 Decimal 0원 오차 원칙을 파괴한다.
#   또한 반정형 형식을 무제한 허용하면 파싱 예외 표면적이 커지므로 허용 형식을 3개 군 7종으로 엄격히 고정한다.
# [동작] 입력: 파일명/경로 및 선택적 MIME 타입 ->
#   처리: 확장자 정규화 -> 허용 7종 대조 또는 PDF·미지원 형식 명시적 거부 사유 생성 ->
#   출력: DocumentFormatPolicyDecision 또는 UnsupportedDocumentFormatError 예외.
# [확인] tests/unit/test_input_format_and_parsers.py.
# [한계] 파일 내용의 실제 UTF-8/CP949 디코딩과 구문 검증은 파서(domain/ingestion/deterministic_parsers.py)가 이어서 수행한다.

"""Fail-closed input document format allowlist excluding PDF and bounding semi-structured formats."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from basisbook.domain.models import InputDataClass, SupportedDocumentFormat


class UnsupportedDocumentFormatError(ValueError):
    """Raised when an input file violates the strict 7-format allowlist (e.g., PDF, XML, HTML, XLSX)."""


@dataclass(frozen=True, slots=True)
class DocumentFormatPolicyDecision:
    """Result of evaluating a file extension against the strict basisbook input allowlist."""

    is_allowed: bool
    normalized_extension: str
    data_class: InputDataClass | None
    document_format: SupportedDocumentFormat | None
    reason_code: str
    guidance_message: str


ALLOWED_EXTENSION_REGISTRY: dict[str, tuple[InputDataClass, SupportedDocumentFormat]] = {
    # 1. 정형 표 데이터 (2종)
    ".csv": (InputDataClass.TABULAR, SupportedDocumentFormat.CSV),
    ".tsv": (InputDataClass.TABULAR, SupportedDocumentFormat.TSV),
    # 2. 반정형 데이터 (3종으로 엄격 한정: XML·HTML·TOML·INI·Parquet 제외)
    ".json": (InputDataClass.SEMI_STRUCTURED, SupportedDocumentFormat.JSON),
    ".jsonl": (InputDataClass.SEMI_STRUCTURED, SupportedDocumentFormat.JSONL),
    ".ndjson": (InputDataClass.SEMI_STRUCTURED, SupportedDocumentFormat.JSONL),
    ".yaml": (InputDataClass.SEMI_STRUCTURED, SupportedDocumentFormat.YAML),
    ".yml": (InputDataClass.SEMI_STRUCTURED, SupportedDocumentFormat.YAML),
    # 3. 비정형 평문 텍스트 (2종으로 한정)
    ".md": (InputDataClass.UNSTRUCTURED_TEXT, SupportedDocumentFormat.MARKDOWN),
    ".markdown": (InputDataClass.UNSTRUCTURED_TEXT, SupportedDocumentFormat.MARKDOWN),
    ".txt": (InputDataClass.UNSTRUCTURED_TEXT, SupportedDocumentFormat.PLAIN_TEXT),
}

_EXPLICIT_REJECTION_REASONS: dict[str, tuple[str, str]] = {
    ".pdf": (
        "pdf_conversion_lossy_blocked",
        "PDF는 표·숫자 변환 오차로 Decimal 0원 오차 원칙을 해치므로 지원하지 않는다. 원본 시스템에서 CSV, TSV, JSON, JSONL, YAML, Markdown, TXT로 내보내어 제출해야 한다.",
    ),
    ".xlsx": (
        "binary_spreadsheet_blocked",
        "바이너리 Excel(.xlsx)의 병합 셀·숨김 수식 모호성을 차단한다. 시트를 평탄화해 CSV 또는 TSV로 내보내어 제출해야 한다.",
    ),
    ".xls": (
        "binary_spreadsheet_blocked",
        "구형 바이너리 Excel(.xls)은 지원하지 않는다. CSV 또는 TSV로 내보내어 제출해야 한다.",
    ),
    ".xml": (
        "unbounded_semistructured_xml_blocked",
        "반정형 데이터는 JSON, JSONL, YAML 3종으로 한정한다. XML은 지원하지 않는다.",
    ),
    ".html": (
        "html_markup_blocked",
        "HTML 문서는 지원하지 않는다. 필요한 표는 CSV/TSV로, 본문 메모는 Markdown 또는 TXT로 정리해 제출해야 한다.",
    ),
    ".htm": (
        "html_markup_blocked",
        "HTML 문서는 지원하지 않는다. CSV/TSV/Markdown/TXT로 제출해야 한다.",
    ),
    ".docx": (
        "binary_office_blocked",
        "바이너리 문서(.docx)는 지원하지 않는다. Markdown(.md) 또는 TXT(.txt)로 제출해야 한다.",
    ),
    ".hwp": (
        "binary_office_blocked",
        "한글 바이너리 문서(.hwp)는 지원하지 않는다. 표는 CSV/TSV로, 본문은 Markdown/TXT로 내보내어 제출해야 한다.",
    ),
}


def evaluate_document_format(filename_or_path: str) -> DocumentFormatPolicyDecision:
    """Evaluate whether a filename belongs to the strict 7-format allowlist."""
    normalized_extension = Path(filename_or_path.strip()).suffix.lower()
    if normalized_extension in ALLOWED_EXTENSION_REGISTRY:
        data_class, document_format = ALLOWED_EXTENSION_REGISTRY[normalized_extension]
        return DocumentFormatPolicyDecision(
            is_allowed=True,
            normalized_extension=normalized_extension,
            data_class=data_class,
            document_format=document_format,
            reason_code="allowed_format",
            guidance_message=f"허용 형식: {data_class.value} / {document_format.value}",
        )
    if normalized_extension in _EXPLICIT_REJECTION_REASONS:
        reason_code, guidance_message = _EXPLICIT_REJECTION_REASONS[normalized_extension]
    else:
        reason_code = "unsupported_extension_blocked"
        guidance_message = (
            f"확장자 '{normalized_extension or '(없음)'}'은 지원하지 않는다. "
            "허용 형식은 정형(CSV, TSV), 반정형 3종(JSON, JSONL, YAML), 비정형 2종(Markdown, TXT)으로 한정된다."
        )
    return DocumentFormatPolicyDecision(
        is_allowed=False,
        normalized_extension=normalized_extension,
        data_class=None,
        document_format=None,
        reason_code=reason_code,
        guidance_message=guidance_message,
    )


def validate_supported_document_format(filename_or_path: str) -> DocumentFormatPolicyDecision:
    """Validate format and raise UnsupportedDocumentFormatError immediately on blocked formats."""
    decision = evaluate_document_format(filename_or_path)
    if not decision.is_allowed:
        raise UnsupportedDocumentFormatError(f"[{decision.reason_code}] {decision.guidance_message}")
    return decision
