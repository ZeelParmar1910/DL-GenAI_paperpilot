"""Measure a verifier on QASPER without any generated answers.

For every answerable gold answer that has text evidence, two claims are built
from the gold answer text:

  positive: cited to its real evidence paragraph  -> should NOT be "unsupported"
  negative: cited to a different paragraph of the same paper -> should be "unsupported"

This checks whether the verifier can tell real evidence from wrong evidence.

Run: python -m paperpilot.evaluation.verifier_check
"""

import random
from collections import Counter

from paperpilot.evaluation.qasper import DEFAULT_DIR, DEV_FILE, Paper, download_qasper, load_papers
from paperpilot.evidence.claim_extractor import Claim
from paperpilot.evidence.verifier import OverlapVerifier, SupportLabel, Verifier


def build_pairs(papers: list[Paper], seed: int = 0) -> list[tuple[dict, Claim, Claim]]:
    """Return (paper index, positive claim, negative claim) for each usable gold answer."""
    rng = random.Random(seed)
    pairs = []
    for paper in papers:
        all_ids = [p.passage_id for p in paper.passages]
        for question in paper.questions:
            for answer in question.answers:
                gold = answer.evidence_passage_ids
                others = [i for i in all_ids if i not in gold]
                if answer.unanswerable or not gold or not answer.answer_text or not others:
                    continue
                if answer.answer_text in ("Yes", "No"):
                    continue  # a bare yes/no has no content to match
                positive = Claim(0, answer.answer_text, gold)
                negative = Claim(0, answer.answer_text, (rng.choice(others),))
                pairs.append((paper.index, positive, negative))
    return pairs


def evaluate(verifier: Verifier, pairs: list[tuple[dict, Claim, Claim]]) -> dict:
    positive_labels, negative_labels = Counter(), Counter()
    for index, positive, negative in pairs:
        positive_labels[verifier.verify(positive, index).label.value] += 1
        negative_labels[verifier.verify(negative, index).label.value] += 1

    total = len(pairs)
    unsupported = SupportLabel.UNSUPPORTED.value
    accepted_real = total - positive_labels[unsupported]
    rejected_wrong = negative_labels[unsupported]
    return {
        "pairs": total,
        "real_evidence_accepted": accepted_real / total if total else 0.0,
        "wrong_evidence_rejected": rejected_wrong / total if total else 0.0,
        "balanced_accuracy": (accepted_real + rejected_wrong) / (2 * total) if total else 0.0,
        "labels_on_real_evidence": dict(positive_labels),
        "labels_on_wrong_evidence": dict(negative_labels),
    }


if __name__ == "__main__":
    folder = download_qasper(DEFAULT_DIR)
    results = evaluate(OverlapVerifier(), build_pairs(load_papers(folder / DEV_FILE)))
    for key, value in results.items():
        print(f"{key}: {value:.3f}" if isinstance(value, float) else f"{key}: {value}")
