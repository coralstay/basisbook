# ---
# title: tests.unit.test_input_format_and_parsers
# description: 'PDF·바이너리·XML/HTML 차단 정책과 정형(CSV/TSV)·반정형 3종(JSON/JSONL/YAML)·비정형 2종(Markdown/TXT) 결정론적 파서 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] PDF 변환 오차를 원천 배제하고 정형 2종(CSV·TSV), 반정형 3종(JSON·JSONL·YAML),
#   비정형 2종(Markdown·TXT)만 허용하는 정책과 순수 파서가 원본 SHA-256·좌표·Decimal 단가를
#   0원 오차로 가견적 엔진에 연결하는지 검증한다.
# [동작] 입력: 차단 확장자 8종 및 허용 7종 원시 바이트 ->
#   처리: input_format_policy, deterministic_parsers, compute_preliminary_estimate 호출 ->
#   출력: 차단 예외·허용 분류·추출 단가·좌표·가견적 결과 단언.
# [확인] PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests/unit/test_input_format_and_parsers.py -v.
# [한계] 복합 앵커·다중 문서 YAML 1.2 파싱은 외곽 어댑터의 PyYAML(safe_load) 테스트에서 추가 검증한다.

"""Unit tests for strict 7-format input allowlist (PDF blocked) and deterministic stdlib file parsers."""

from __future__ import annotations

import unittest
from datetime import date
from decimal import Decimal

from basisbook.domain.estimation.engine import compute_preliminary_estimate
from basisbook.domain.estimation.models import (
    CostCategory,
    EstimateLineRequest,
    PricingPolicy,
    UnitPriceSelectionStrategy,
)
from basisbook.domain.ingestion.deterministic_parsers import (
    parse_markdown_or_text_lines,
    parse_unit_price_candidates_from_bytes,
)
from basisbook.domain.models import InputDataClass, SupportedDocumentFormat
from basisbook.domain.policies.input_format_policy import (
    UnsupportedDocumentFormatError,
    evaluate_document_format,
    validate_supported_document_format,
)


class TestInputFormatAndParsers(unittest.TestCase):
    """Verify PDF/XML/HTML/XLSX rejection and deterministic parsing of all 7 allowed formats."""

    def test_011_rejects_pdf_binary_office_xml_and_html_formats(self) -> None:
        pdf_decision = evaluate_document_format("hotel-vendor-quote.pdf")
        self.assertFalse(pdf_decision.is_allowed)
        self.assertEqual(pdf_decision.reason_code, "pdf_conversion_lossy_blocked")
        with self.assertRaises(UnsupportedDocumentFormatError):
            validate_supported_document_format("hotel-vendor-quote.PDF")

        blocked_samples = (
            ("quote.xlsx", "binary_spreadsheet_blocked"),
            ("quote.xls", "binary_spreadsheet_blocked"),
            ("feed.xml", "unbounded_semistructured_xml_blocked"),
            ("page.html", "html_markup_blocked"),
            ("spec.docx", "binary_office_blocked"),
            ("report.hwp", "binary_office_blocked"),
            ("scan.png", "unsupported_extension_blocked"),
        )
        for filename, expected_reason in blocked_samples:
            decision = evaluate_document_format(filename)
            self.assertFalse(decision.is_allowed, f"{filename} must be blocked")
            self.assertEqual(decision.reason_code, expected_reason)

        allowed_samples = (
            ("quotes.csv", InputDataClass.TABULAR, SupportedDocumentFormat.CSV),
            ("quotes.tsv", InputDataClass.TABULAR, SupportedDocumentFormat.TSV),
            ("quotes.json", InputDataClass.SEMI_STRUCTURED, SupportedDocumentFormat.JSON),
            ("quotes.jsonl", InputDataClass.SEMI_STRUCTURED, SupportedDocumentFormat.JSONL),
            ("quotes.ndjson", InputDataClass.SEMI_STRUCTURED, SupportedDocumentFormat.JSONL),
            ("quotes.yaml", InputDataClass.SEMI_STRUCTURED, SupportedDocumentFormat.YAML),
            ("quotes.yml", InputDataClass.SEMI_STRUCTURED, SupportedDocumentFormat.YAML),
            ("notes.md", InputDataClass.UNSTRUCTURED_TEXT, SupportedDocumentFormat.MARKDOWN),
            ("memo.txt", InputDataClass.UNSTRUCTURED_TEXT, SupportedDocumentFormat.PLAIN_TEXT),
        )
        for filename, expected_class, expected_format in allowed_samples:
            decision = validate_supported_document_format(filename)
            self.assertTrue(decision.is_allowed)
            self.assertEqual(decision.data_class, expected_class)
            self.assertEqual(decision.document_format, expected_format)

    def test_012_parses_csv_tsv_json_jsonl_yaml_markdown_and_txt_with_provenance(self) -> None:
        csv_bytes = (
            "candidate_id,vendor_or_source_name,unit_price,unit_name,currency_code,tax_mode,package_quantity,valid_until_date\n"
            "CSV-1,한강린넨,110000,개,KRW,tax_included,10,2027-01-31\n"
        ).encode()
        csv_bundle = parse_unit_price_candidates_from_bytes("linen-quote.csv", csv_bytes)
        self.assertEqual(csv_bundle.document_format, SupportedDocumentFormat.CSV)
        self.assertEqual(len(csv_bundle.candidates), 1)
        self.assertEqual(csv_bundle.candidates[0].exact_unit_price_decimal, Decimal("110000"))
        self.assertEqual(csv_bundle.candidates[0].source_location.line_number, 2)
        self.assertEqual(csv_bundle.candidates[0].source_location.row_label, "row_1")

        tsv_bytes = (
            "candidate_id\tvendor_or_source_name\tunit_price\tunit_name\tcurrency_code\ttax_mode\n"
            "TSV-1\t남산섬유\t9500\t개\tKRW\ttax_excluded\n"
        ).encode()
        tsv_bundle = parse_unit_price_candidates_from_bytes("linen-quote.tsv", tsv_bytes)
        self.assertEqual(tsv_bundle.document_format, SupportedDocumentFormat.TSV)
        self.assertEqual(tsv_bundle.candidates[0].exact_unit_price_decimal, Decimal("9500"))

        json_bytes = (
            '{"items": [{"candidate_id": "JSON-1", "vendor": "서울타월", "unit_price": "9800", '
            '"unit_name": "개", "currency": "KRW", "tax_mode": "tax_excluded"}]}'
        ).encode()
        json_bundle = parse_unit_price_candidates_from_bytes("api-quote.json", json_bytes)
        self.assertEqual(json_bundle.candidates[0].source_location.json_pointer, "/items/0")

        jsonl_bytes = (
            '{"candidate_id": "JL-1", "vendor": "업체A", "unit_price": "10200", "unit": "개"}\n'
            '{"candidate_id": "JL-2", "vendor": "업체B", "unit_price": "9900", "unit": "개"}\n'
        ).encode()
        jsonl_bundle = parse_unit_price_candidates_from_bytes("orders.jsonl", jsonl_bytes)
        self.assertEqual(len(jsonl_bundle.candidates), 2)
        self.assertEqual(jsonl_bundle.candidates[1].source_location.line_number, 2)

        yaml_bytes = (
            "items:\n"
            "  - candidate_id: YML-1\n"
            "    vendor: 제주린넨\n"
            "    unit_price: '9700'\n"
            "    unit_name: 개\n"
            "    tax_mode: tax_excluded\n"
        ).encode()
        yaml_bundle = parse_unit_price_candidates_from_bytes("rates.yaml", yaml_bytes)
        self.assertEqual(yaml_bundle.candidates[0].exact_unit_price_decimal, Decimal("9700"))
        self.assertEqual(yaml_bundle.candidates[0].source_location.line_number, 2)

        md_bytes = (
            "# 거래처 단가 안내\n\n"
            "| candidate_id | vendor | unit_price | unit_name |\n"
            "| :--- | :--- | ---: | :---: |\n"
            "| MD-1 | 부산타월 | 9,600 | 개 |\n"
        ).encode()
        md_bundle = parse_unit_price_candidates_from_bytes("quote.md", md_bytes)
        self.assertEqual(len(md_bundle.candidates), 1)
        self.assertEqual(md_bundle.candidates[0].exact_unit_price_decimal, Decimal("9600"))
        self.assertEqual(md_bundle.candidates[0].source_location.line_number, 5)

        txt_bytes = "2026-12-28 타월 납품 단가 협의 메모\n최소 발주 100장 기준 개당 9,500원 부가세 별도\n".encode()
        txt_lines = parse_markdown_or_text_lines("vendor-memo.txt", txt_bytes)
        self.assertEqual(len(txt_lines), 2)
        self.assertEqual(txt_lines[1].line_number, 2)

        # Feed parsed candidates from CSV + TSV + JSON + YAML straight into the preliminary estimation engine
        combined_candidates = (
            *csv_bundle.candidates,
            *tsv_bundle.candidates,
            *json_bundle.candidates,
            *yaml_bundle.candidates,
        )
        policy = PricingPolicy(
            policy_id="POL-FILE-DIRECT",
            policy_name="허용 파일 직접 파싱 최저가 기준",
            price_selection_strategy=UnitPriceSelectionStrategy.LOWEST_PRICE,
            quote_reference_date=date(2026, 12, 28),
            overhead_rate_percent=Decimal("0"),
            profit_rate_percent=Decimal("0"),
            value_added_tax_rate_percent=Decimal("10"),
            rounding_unit_decimal=Decimal("1"),
        )
        summary = compute_preliminary_estimate(
            estimate_id="EST-FILES-01",
            estimate_title="허용 7종 파일 직접 파싱 가견적",
            line_requests=(
                EstimateLineRequest(
                    line_id="L-TOWEL",
                    category=CostCategory.MATERIAL,
                    item_name="객실 배스타월",
                    specification="면 100% 450g",
                    requested_quantity=Decimal("100"),
                    unit_name="개",
                    candidates=combined_candidates,
                ),
            ),
            pricing_policy=policy,
        )
        # Lowest normalized tax-excluded unit price is TSV-1 (9,500 KRW) -> 100 * 9,500 = 950,000 + 10% VAT = 1,045,000
        self.assertEqual(summary.material_subtotal, Decimal("950000"))
        self.assertEqual(summary.grand_total_amount, Decimal("1045000"))


if __name__ == "__main__":
    unittest.main()
