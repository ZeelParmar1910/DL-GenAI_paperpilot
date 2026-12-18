import pytest

from paperpilot.evidence.citation_validator import (
    CitationStatus,
    citation_validity_rate,
    validate_citation,
    validate_citations,
)
from paperpilot.schema import Citation, Passage

FULL_TEXT = "Intro text. We compare against BERT and RoBERTa baselines. More text."
START = FULL_TEXT.index("We compare")
END = FULL_TEXT.index(" More text.")


@pytest.fixture
def index():
    passage = Passage("paper-1", "Experiments", "paper-1:p3", START, END,
                      FULL_TEXT[START:END])
    return {passage.passage_id: passage}


def cite(quote, passage_id="paper-1:p3", paper_id="paper-1", shift=0):
    start = FULL_TEXT.index("BERT and RoBERTa") + shift
    return Citation(paper_id, passage_id, start, start + len("BERT and RoBERTa"), quote)


def test_valid_citation(index):
    assert validate_citation(cite("BERT and RoBERTa"), index).is_valid


def test_invented_passage_is_rejected(index):
    check = validate_citation(cite("BERT and RoBERTa", passage_id="paper-1:p99"), index)
    assert check.status is CitationStatus.PASSAGE_NOT_FOUND


def test_wrong_paper_is_rejected(index):
    check = validate_citation(cite("BERT and RoBERTa", paper_id="paper-2"), index)
    assert check.status is CitationStatus.PAPER_MISMATCH


def test_span_outside_passage_is_rejected(index):
    check = validate_citation(cite("BERT and RoBERTa", shift=40), index)
    assert check.status is CitationStatus.SPAN_OUT_OF_RANGE


def test_altered_quote_is_rejected(index):
    check = validate_citation(cite("BERT and GPT-2 ok"), index)
    assert check.status is CitationStatus.TEXT_MISMATCH


def test_validity_rate(index):
    checks = validate_citations(
        [cite("BERT and RoBERTa"), cite("BERT and RoBERTa", passage_id="missing")], index)
    assert citation_validity_rate(checks) == 0.5
    assert citation_validity_rate([]) == 0.0
