# ---
# title: basisbook.domain.ingestion
# description: 'PDF를 제외한 정형(CSV/TSV)·반정형 3종(JSON/JSONL/YAML)·비정형 2종(Markdown/TXT) 결정론적 파서 패키지'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 외부 라이브러리 없이 표준 라이브러리만으로 CSV·TSV·JSON·JSONL·단순 YAML·Markdown 표·TXT 텍스트에서
#   원본 SHA-256과 정확한 줄·행·JSON Pointer 좌표를 유지해 가견적 단가 후보를 추출하는 순수 진입점을 제공한다.
# [동작] deterministic_parsers 모듈의 공개 파서 함수와 결과 모델을 재노출한다.
# [확인] tests/unit/test_input_format_and_parsers.py.
# [한계] 복합 중첩 YAML 1.2 구문은 외곽 어댑터의 PyYAML(safe_load)로 위임하며 PDF·바이너리 형식은 전면 차단한다.

"""Pure stdlib deterministic parsers for bounded CSV/TSV, JSON/JSONL/YAML, and Markdown/TXT inputs."""

from basisbook.domain.ingestion.deterministic_parsers import (
    ParsedTextLine,
    ParsedUnitPriceBundle,
    parse_markdown_or_text_lines,
    parse_unit_price_candidates_from_bytes,
)

__all__ = [
    "ParsedTextLine",
    "ParsedUnitPriceBundle",
    "parse_markdown_or_text_lines",
    "parse_unit_price_candidates_from_bytes",
]
