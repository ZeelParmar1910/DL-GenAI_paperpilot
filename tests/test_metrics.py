import pytest

from paperpilot.evaluation.metrics import (
    best_evidence_score,
    evidence_score,
    mean_evidence_f1,
    refusal_score,
)


def test_exact_match_scores_one():
    assert evidence_score(["p1", "p2"], ["p2", "p1"]).f1 == 1.0


def test_partial_overlap():
    score = evidence_score(["p1", "p2", "p3", "p4"], ["p1", "p9"])
    assert score.precision == 0.25
    assert score.recall == 0.5
    assert score.f1 == pytest.approx(1 / 3)


def test_empty_cases():
    assert evidence_score([], []).f1 == 1.0
    assert evidence_score(["p1"], []).f1 == 0.0
    assert evidence_score([], ["p1"]).f1 == 0.0
    assert evidence_score(["p1"], ["p2"]).f1 == 0.0


def test_best_score_over_annotators():
    score = best_evidence_score(["p1"], [{"p5"}, {"p1"}, {"p1", "p2"}])
    assert score.f1 == 1.0
    assert best_evidence_score([], []).f1 == 1.0


def test_mean_f1():
    scores = [evidence_score(["p1"], ["p1"]), evidence_score(["p1"], ["p2"])]
    assert mean_evidence_f1(scores) == 0.5
    assert mean_evidence_f1([]) == 0.0


def test_refusal_score():
    score = refusal_score(refused=[True, False, True, False],
                          unanswerable=[True, True, False, False])
    assert (score.correct_refusals, score.missed_refusals,
            score.wrong_refusals, score.correct_answers) == (1, 1, 1, 1)
    assert score.refusal_recall == 0.5
    assert score.wrong_refusal_rate == 0.5
    with pytest.raises(ValueError):
        refusal_score([True], [])
