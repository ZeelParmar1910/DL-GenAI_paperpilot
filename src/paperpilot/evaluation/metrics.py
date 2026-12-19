"""Evaluation metrics for evidence selection and refusal."""

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class EvidenceScore:
    precision: float
    recall: float
    f1: float


def evidence_score(predicted: Iterable[str], gold: Iterable[str]) -> EvidenceScore:
    """Compare predicted passage IDs with one annotator's gold passage IDs.

    When both are empty the prediction is correct (nothing to cite), so the
    score is 1.0. When only one is empty the score is 0.0.
    """
    predicted, gold = set(predicted), set(gold)
    if not predicted and not gold:
        return EvidenceScore(1.0, 1.0, 1.0)
    if not predicted or not gold:
        return EvidenceScore(0.0, 0.0, 0.0)

    overlap = len(predicted & gold)
    if overlap == 0:
        return EvidenceScore(0.0, 0.0, 0.0)
    precision = overlap / len(predicted)
    recall = overlap / len(gold)
    return EvidenceScore(precision, recall, 2 * precision * recall / (precision + recall))


def best_evidence_score(predicted: Iterable[str],
                        gold_sets: list[set[str]]) -> EvidenceScore:
    """Score against each annotator and keep the best F1, as QASPER does."""
    predicted = set(predicted)
    if not gold_sets:
        return evidence_score(predicted, set())
    return max((evidence_score(predicted, gold) for gold in gold_sets),
               key=lambda score: score.f1)


def mean_evidence_f1(scores: list[EvidenceScore]) -> float:
    return sum(s.f1 for s in scores) / len(scores) if scores else 0.0


@dataclass(frozen=True)
class RefusalScore:
    correct_refusals: int   # unanswerable and refused
    missed_refusals: int    # unanswerable but answered
    wrong_refusals: int     # answerable but refused
    correct_answers: int    # answerable and answered

    @property
    def refusal_recall(self) -> float:
        total = self.correct_refusals + self.missed_refusals
        return self.correct_refusals / total if total else 0.0

    @property
    def wrong_refusal_rate(self) -> float:
        total = self.wrong_refusals + self.correct_answers
        return self.wrong_refusals / total if total else 0.0


def refusal_score(refused: list[bool], unanswerable: list[bool]) -> RefusalScore:
    """Compare the system's refuse/answer decisions with the gold labels."""
    if len(refused) != len(unanswerable):
        raise ValueError("refused and unanswerable must have the same length")
    pairs = list(zip(refused, unanswerable))
    return RefusalScore(
        correct_refusals=sum(r and u for r, u in pairs),
        missed_refusals=sum((not r) and u for r, u in pairs),
        wrong_refusals=sum(r and (not u) for r, u in pairs),
        correct_answers=sum((not r) and (not u) for r, u in pairs),
    )
