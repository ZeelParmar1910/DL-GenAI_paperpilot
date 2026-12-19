"""Decide whether each claim in an answer is supported by its cited passages.

This file holds the shared result types and the baseline verifier, which uses
word overlap only (no model, no API key). A model-based verifier can be added
later by writing another class with the same `verify` method, so the two can
be compared on the same data.

Known limits of the baseline: it matches words, not meaning. Paraphrases score
low, and its contradiction check only catches differing numbers and negation.
"""

import re
from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Protocol

from paperpilot.evidence.citation_validator import CitationCheck, validate_citation
from paperpilot.evidence.claim_extractor import Claim, extract_claims
from paperpilot.schema import Citation, Passage


class SupportLabel(str, Enum):
    SUPPORTED = "supported"
    PARTIALLY_SUPPORTED = "partially_supported"
    CONTRADICTED = "contradicted"
    UNSUPPORTED = "unsupported"


@dataclass(frozen=True)
class Verdict:
    claim: Claim
    label: SupportLabel
    score: float                 # share of the claim's content words found in the evidence
    reason: str
    evidence: Citation | None    # the best supporting sentence, with its source locator


class Verifier(Protocol):
    def verify(self, claim: Claim, index: Mapping[str, Passage]) -> Verdict: ...


STOPWORDS = frozenset("""
a an the and or but if of in on at to for from by with as is are was were be been being
this that these those it its their there which who whom what when where how than then
we our they he she you i do does did has have had can could may might will would should
also such very more most some any each both into over under between about during using
used use uses paper authors author study work show shows shown report reports reported
""".split())

NEGATIONS = frozenset({"not", "no", "never", "without", "neither", "nor", "cannot", "none"})

_TOKEN = re.compile(r"[a-z0-9]+(?:\.[0-9]+)?")
_SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


def _stem(token: str) -> str:
    if token[0].isdigit() or len(token) <= 4:
        return token
    for suffix in ("ing", "ed", "es", "s"):
        if token.endswith(suffix) and len(token) - len(suffix) >= 3:
            token = token[: -len(suffix)]
            break
    # "compare" and "compared" should meet at "compar"
    return token[:-1] if token.endswith("e") and len(token) > 4 else token


def _words(text: str) -> list[str]:
    text = text.lower().replace("n't", " not")
    text = re.sub(r"(?<=\d),(?=\d)", "", text)  # 5,049 -> 5049
    return _TOKEN.findall(text)


def content_tokens(text: str) -> set[str]:
    """Lower-cased, lightly stemmed words without stopwords or negation words."""
    return {_stem(w) for w in _words(text) if w not in STOPWORDS and w not in NEGATIONS}


def _numbers(text: str) -> set[str]:
    return {w for w in _words(text) if w[0].isdigit()}


def _is_negated(text: str) -> bool:
    return any(w in NEGATIONS for w in _words(text))


def _sentence_spans(text: str) -> list[tuple[int, int]]:
    """Start and end offsets of each sentence inside a passage."""
    spans, start = [], 0
    for match in _SENTENCE_BREAK.finditer(text):
        spans.append((start, match.start()))
        start = match.end()
    spans.append((start, len(text)))
    return [(s, e) for s, e in spans if text[s:e].strip()]


def _coverage(claim_tokens: set[str], text: str) -> float:
    return len(claim_tokens & content_tokens(text)) / len(claim_tokens)


def _best_sentence(claim_tokens: set[str], passage: Passage) -> tuple[float, Citation]:
    best_score, best_span = -1.0, (0, len(passage.text))
    for start, end in _sentence_spans(passage.text):
        score = _coverage(claim_tokens, passage.text[start:end])
        if score > best_score:
            best_score, best_span = score, (start, end)
    start, end = best_span
    citation = Citation(passage.paper_id, passage.passage_id,
                        passage.start + start, passage.start + end,
                        passage.text[start:end])
    return best_score, citation


class OverlapVerifier:
    """Baseline: label a claim by how many of its content words the evidence contains."""

    def __init__(self, supported_at: float = 0.7, partial_at: float = 0.4):
        if not 0 < partial_at < supported_at <= 1:
            raise ValueError("need 0 < partial_at < supported_at <= 1")
        self.supported_at = supported_at
        self.partial_at = partial_at

    def verify(self, claim: Claim, index: Mapping[str, Passage]) -> Verdict:
        if not claim.passage_ids:
            return Verdict(claim, SupportLabel.UNSUPPORTED, 0.0, "the claim has no citation", None)

        passages = [index[i] for i in claim.passage_ids if i in index]
        missing = [i for i in claim.passage_ids if i not in index]
        if not passages:
            return Verdict(claim, SupportLabel.UNSUPPORTED, 0.0,
                           f"cited passage not found: {', '.join(missing)}", None)

        claim_tokens = content_tokens(claim.text)
        if not claim_tokens:
            return Verdict(claim, SupportLabel.UNSUPPORTED, 0.0,
                           "the claim has no content words to check", None)

        evidence_text = " ".join(p.text for p in passages)
        score = _coverage(claim_tokens, evidence_text)
        _, evidence = max((_best_sentence(claim_tokens, p) for p in passages),
                          key=lambda pair: pair[0])

        wrong_numbers = sorted(_numbers(claim.text) - _numbers(evidence_text))
        negation_differs = _is_negated(claim.text) != _is_negated(evidence.quote)
        notes = []
        if wrong_numbers:
            notes.append(f"numbers not in the evidence: {', '.join(wrong_numbers)}")
        if negation_differs:
            notes.append("negation differs between claim and evidence")
        if missing:
            notes.append(f"cited passage not found: {', '.join(missing)}")

        if score >= self.supported_at:
            label = SupportLabel.CONTRADICTED if (wrong_numbers or negation_differs) \
                else SupportLabel.SUPPORTED
        elif score >= self.partial_at:
            label = SupportLabel.PARTIALLY_SUPPORTED
        else:
            label = SupportLabel.UNSUPPORTED

        reason = f"{score:.0%} of the claim's content words appear in the cited evidence"
        if notes:
            reason += "; " + "; ".join(notes)
        return Verdict(claim, label, round(score, 3), reason, evidence)


@dataclass(frozen=True)
class AnswerReport:
    verdicts: tuple[Verdict, ...]
    citation_checks: tuple[CitationCheck, ...]

    def count(self, label: SupportLabel) -> int:
        return sum(v.label is label for v in self.verdicts)

    @property
    def supported_rate(self) -> float:
        """Share of claims that are fully supported. 0.0 when there are no claims."""
        if not self.verdicts:
            return 0.0
        return self.count(SupportLabel.SUPPORTED) / len(self.verdicts)

    @property
    def all_citations_valid(self) -> bool:
        return all(check.is_valid for check in self.citation_checks)


def verify_answer(answer: str, index: Mapping[str, Passage],
                  verifier: Verifier | None = None) -> AnswerReport:
    """Split an answer into claims, verify each, and validate every evidence span."""
    verifier = verifier or OverlapVerifier()
    verdicts = tuple(verifier.verify(claim, index) for claim in extract_claims(answer))
    checks = tuple(validate_citation(v.evidence, index) for v in verdicts if v.evidence)
    return AnswerReport(verdicts, checks)
