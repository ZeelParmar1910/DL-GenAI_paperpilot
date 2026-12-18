"""Deterministic citation checks. No LLM is involved here.

A citation is valid only if the cited passage exists in the index and the
locator (paper_id, passage_id, start, end) reproduces the displayed quote.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Mapping

from paperpilot.schema import Citation, Passage


class CitationStatus(str, Enum):
    VALID = "valid"
    PASSAGE_NOT_FOUND = "passage_not_found"
    PAPER_MISMATCH = "paper_mismatch"
    SPAN_OUT_OF_RANGE = "span_out_of_range"
    TEXT_MISMATCH = "text_mismatch"


@dataclass(frozen=True)
class CitationCheck:
    citation: Citation
    status: CitationStatus
    detail: str = ""

    @property
    def is_valid(self) -> bool:
        return self.status is CitationStatus.VALID


def validate_citation(citation: Citation, index: Mapping[str, Passage]) -> CitationCheck:
    """Check one citation against the passage index (passage_id -> Passage)."""
    passage = index.get(citation.passage_id)
    if passage is None:
        return CitationCheck(citation, CitationStatus.PASSAGE_NOT_FOUND,
                             f"no passage {citation.passage_id!r} in index")

    if passage.paper_id != citation.paper_id:
        return CitationCheck(citation, CitationStatus.PAPER_MISMATCH,
                             f"passage belongs to {passage.paper_id!r}")

    inside = passage.start <= citation.start < citation.end <= passage.end
    if not inside:
        return CitationCheck(citation, CitationStatus.SPAN_OUT_OF_RANGE,
                             f"span {citation.start}-{citation.end} is outside "
                             f"passage {passage.start}-{passage.end}")

    source = passage.text[citation.start - passage.start:citation.end - passage.start]
    if source != citation.quote:
        return CitationCheck(citation, CitationStatus.TEXT_MISMATCH,
                             f"source text is {source!r}")

    return CitationCheck(citation, CitationStatus.VALID)


def validate_citations(citations: list[Citation],
                       index: Mapping[str, Passage]) -> list[CitationCheck]:
    return [validate_citation(c, index) for c in citations]


def citation_validity_rate(checks: list[CitationCheck]) -> float:
    """Share of citations that are valid. Returns 0.0 for an empty list."""
    if not checks:
        return 0.0
    return sum(c.is_valid for c in checks) / len(checks)
