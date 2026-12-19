"""Split a generated answer into individual claims with their cited passages.

Rule-based baseline: no LLM call. The answer generator is expected to mark
evidence inline as [passage_id], for example:

    The model is compared with BERT and RoBERTa [paper-1:p3].
"""

import re
from dataclasses import dataclass

# A marker is square brackets around an ID that contains a colon and no spaces.
MARKER = re.compile(r"\[([^\[\]\s]+:[^\[\]\s]+)\]")

# Abbreviations whose full stop does not end a sentence.
ABBREVIATIONS = ("et al.", "e.g.", "i.e.", "Fig.", "Eq.", "Sec.", "vs.", "cf.", "approx.")
_DOT = "\u2024"  # placeholder that looks like a dot, used only while splitting

LEADING_MARKERS = re.compile(r"(?:\s*\[[^\[\]\s]+:[^\[\]\s]+\])+\s*")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z\[\"'(])")


@dataclass(frozen=True)
class Claim:
    index: int
    text: str
    passage_ids: tuple[str, ...]

    @property
    def has_citation(self) -> bool:
        return bool(self.passage_ids)


def _split_sentences(text: str) -> list[str]:
    protected = text
    for abbreviation in ABBREVIATIONS:
        protected = protected.replace(abbreviation, abbreviation.replace(".", _DOT))
    parts = SENTENCE_END.split(protected.strip())
    return [part.replace(_DOT, ".").strip() for part in parts if part.strip()]


def extract_claims(answer: str) -> list[Claim]:
    """Return one Claim per factual sentence, in order.

    Questions are skipped because they assert nothing. A sentence with no
    marker is kept with empty passage_ids so the verifier can flag it.
    """
    raw: list[tuple[str, list[str]]] = []

    for sentence in _split_sentences(answer):
        # Markers written after the previous full stop belong to that claim.
        leading = LEADING_MARKERS.match(sentence)
        if leading and raw:
            raw[-1][1].extend(MARKER.findall(leading.group()))
            sentence = sentence[leading.end():]

        ids = MARKER.findall(sentence)
        text = re.sub(r"\s+([.,;:!?])", r"\1", MARKER.sub("", sentence))
        text = re.sub(r"\s{2,}", " ", text).strip()

        if not re.search(r"\w", text):
            continue
        if text.endswith("?"):
            continue
        raw.append((text, ids))

    return [Claim(i, text, tuple(dict.fromkeys(ids))) for i, (text, ids) in enumerate(raw)]


def uncited_claims(claims: list[Claim]) -> list[Claim]:
    return [claim for claim in claims if not claim.has_citation]
