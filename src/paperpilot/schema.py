"""Shared data contracts. Change these only with agreement from all three members."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Passage:
    """One indexed chunk of a paper.

    start/end are character offsets into the paper's stored full text,
    so text == full_text[start:end].
    """

    paper_id: str
    section: str
    passage_id: str
    start: int
    end: int
    text: str


@dataclass(frozen=True)
class Citation:
    """A quote shown to the user as evidence for a claim.

    start/end use the same paper-level offsets as Passage.
    """

    paper_id: str
    passage_id: str
    start: int
    end: int
    quote: str
