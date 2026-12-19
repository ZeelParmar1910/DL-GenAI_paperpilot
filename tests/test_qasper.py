from pathlib import Path

import pytest

from paperpilot.evaluation.qasper import load_papers, summarize

SAMPLE = Path(__file__).parent / "fixtures" / "qasper_sample.json"


@pytest.fixture(scope="module")
def paper():
    return load_papers(SAMPLE)[0]


def test_one_passage_per_non_empty_paragraph(paper):
    assert len(paper.passages) == 5
    assert [p.passage_id for p in paper.passages][:2] == ["sample-0001:p0", "sample-0001:p1"]
    assert paper.passages[2].section == "Experiments"
    assert paper.passages[4].section == ""


def test_offsets_reproduce_passage_text(paper):
    for passage in paper.passages:
        assert paper.full_text[passage.start:passage.end] == passage.text


def test_evidence_is_mapped_to_passage_ids(paper):
    first, second = paper.questions[0].answers
    assert first.evidence_passage_ids == ("sample-0001:p2",)
    assert first.answer_text == "BERT, RoBERTa"
    assert second.evidence_passage_ids == ("sample-0001:p2",)
    assert second.float_evidence == 1
    assert second.unmatched_evidence == 1


def test_unanswerable_and_yes_no_questions(paper):
    assert paper.questions[1].is_unanswerable
    assert not paper.questions[0].is_unanswerable
    assert paper.questions[2].answers[0].answer_text == "Yes"


def test_limit_and_summary(paper):
    assert load_papers(SAMPLE, limit=0) == []
    stats = summarize([paper])
    assert stats["questions"] == 3
    assert stats["unanswerable_questions"] == 1
    assert stats["evidence_paragraphs_matched"] == 3
