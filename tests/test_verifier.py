from pathlib import Path

import pytest

from paperpilot.evaluation.qasper import load_papers
from paperpilot.evaluation.verifier_check import build_pairs, evaluate
from paperpilot.evidence.claim_extractor import Claim
from paperpilot.evidence.verifier import (
    OverlapVerifier,
    SupportLabel,
    content_tokens,
    verify_answer,
)

SAMPLE = Path(__file__).parent / "fixtures" / "qasper_sample.json"
BASELINES = "sample-0001:p2"   # "We compare against BERT and RoBERTa baselines."
RESULT = "sample-0001:p3"      # "Our model improves F1 by 2.4 points on the test set."


@pytest.fixture(scope="module")
def paper():
    return load_papers(SAMPLE)[0]


@pytest.fixture(scope="module")
def index(paper):
    return paper.index


def verify(text, ids, index):
    return OverlapVerifier().verify(Claim(0, text, ids), index)


def test_supported_claim_returns_a_valid_evidence_span(paper, index):
    verdict = verify("The model is compared against BERT and RoBERTa baselines.", (BASELINES,), index)
    assert verdict.label is SupportLabel.SUPPORTED
    span = verdict.evidence
    assert paper.full_text[span.start:span.end] == span.quote
    assert "BERT and RoBERTa" in span.quote


def test_wrong_number_is_contradicted(index):
    verdict = verify("The model improves F1 by 3.1 points on the test set.", (RESULT,), index)
    assert verdict.label is SupportLabel.CONTRADICTED
    assert "3.1" in verdict.reason


def test_negation_is_contradicted(index):
    verdict = verify("The model does not improve F1 by 2.4 points on the test set.", (RESULT,), index)
    assert verdict.label is SupportLabel.CONTRADICTED


def test_partial_support(index):
    verdict = verify("BERT and RoBERTa baselines were trained on Wikipedia data.", (BASELINES,), index)
    assert verdict.label is SupportLabel.PARTIALLY_SUPPORTED


def test_wrong_passage_is_unsupported(index):
    verdict = verify("The model is compared against BERT and RoBERTa baselines.", (RESULT,), index)
    assert verdict.label is SupportLabel.UNSUPPORTED


def test_missing_or_invented_citation_is_unsupported(index):
    assert verify("Training used Adam.", (), index).label is SupportLabel.UNSUPPORTED
    invented = verify("Training used Adam.", ("sample-0001:p99",), index)
    assert invented.label is SupportLabel.UNSUPPORTED
    assert "not found" in invented.reason


def test_tokens_ignore_stopwords_and_stem_lightly():
    assert content_tokens("The models are improving 5,049 results") == {"model", "improv", "5049", "result"}


def test_verify_answer_reports_every_claim(index):
    answer = ("The model is compared against BERT and RoBERTa baselines [sample-0001:p2]. "
              "It was trained on eight GPUs.")
    report = verify_answer(answer, index)
    assert [v.label for v in report.verdicts] == [SupportLabel.SUPPORTED, SupportLabel.UNSUPPORTED]
    assert report.supported_rate == 0.5
    assert report.all_citations_valid
    assert verify_answer("", index).supported_rate == 0.0


def test_invalid_thresholds_are_rejected():
    with pytest.raises(ValueError):
        OverlapVerifier(supported_at=0.3, partial_at=0.5)


def test_verifier_check_runs_on_the_sample(paper):
    pairs = build_pairs([paper])
    assert len(pairs) == 2  # two annotators for q1; the yes/no answer is skipped
    results = evaluate(OverlapVerifier(), pairs)
    assert results["real_evidence_accepted"] == 1.0
    assert results["wrong_evidence_rejected"] == 1.0
