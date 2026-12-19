"""Load QASPER papers, questions and gold evidence for evaluation.

The Hugging Face `datasets` loader for allenai/qasper relies on a loading
script that current `datasets` versions refuse to run, so this module reads
the official JSON release directly. Nothing from the dataset is committed:
`download_qasper` saves it under data/qasper/, which is ignored by Git.

Run `python -m paperpilot.evaluation.qasper` to download it and print counts.
"""

import json
import tarfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from paperpilot.schema import Passage

QASPER_URL = "https://qasper-dataset.s3.us-west-2.amazonaws.com/qasper-train-dev-v0.3.tgz"
TRAIN_FILE = "qasper-train-v0.3.json"
DEV_FILE = "qasper-dev-v0.3.json"
DEFAULT_DIR = Path("data") / "qasper"

# Evidence that points to a figure or table starts with this text in QASPER.
FLOAT_PREFIX = "FLOAT SELECTED"


@dataclass(frozen=True)
class GoldAnswer:
    """One annotator's answer to a question."""

    unanswerable: bool
    answer_text: str
    evidence_passage_ids: tuple[str, ...]
    float_evidence: int      # evidence items that are figures or tables
    unmatched_evidence: int  # evidence paragraphs not found in the paper text


@dataclass(frozen=True)
class Question:
    question_id: str
    paper_id: str
    text: str
    answers: tuple[GoldAnswer, ...]

    @property
    def is_unanswerable(self) -> bool:
        """True only when every annotator marked the question unanswerable."""
        return bool(self.answers) and all(a.unanswerable for a in self.answers)

    @property
    def gold_evidence_sets(self) -> list[set[str]]:
        return [set(a.evidence_passage_ids) for a in self.answers]


@dataclass(frozen=True)
class Paper:
    paper_id: str
    title: str
    full_text: str
    passages: tuple[Passage, ...]
    questions: tuple[Question, ...]

    @property
    def index(self) -> dict[str, Passage]:
        return {p.passage_id: p for p in self.passages}


def download_qasper(dest: Path = DEFAULT_DIR) -> Path:
    """Download the train/dev release and extract its JSON files into dest."""
    dest.mkdir(parents=True, exist_ok=True)
    wanted = {TRAIN_FILE, DEV_FILE}
    if all((dest / name).exists() for name in wanted):
        return dest

    archive = dest / "qasper-train-dev-v0.3.tgz"
    urllib.request.urlretrieve(QASPER_URL, archive)
    with tarfile.open(archive) as tar:
        for member in tar.getmembers():
            name = Path(member.name).name
            if member.isfile() and name in wanted:
                source = tar.extractfile(member)
                (dest / name).write_bytes(source.read())
    archive.unlink()
    return dest


def _build_passages(paper_id: str, sections: list[dict]) -> tuple[str, list[Passage]]:
    """Join sections into one text and cut one passage per paragraph."""
    parts: list[str] = []
    passages: list[Passage] = []
    position = 0

    def add(text: str) -> None:
        nonlocal position
        parts.append(text)
        position += len(text)

    for section in sections:
        name = (section.get("section_name") or "").strip()
        if name:
            add(name + "\n")
        for paragraph in section.get("paragraphs") or []:
            if not paragraph.strip():
                continue
            start = position
            add(paragraph)
            passages.append(Passage(paper_id, name, f"{paper_id}:p{len(passages)}",
                                    start, position, paragraph))
            add("\n")

    return "".join(parts), passages


def _build_answer(raw: dict, passage_by_text: dict[str, str]) -> GoldAnswer:
    ids: list[str] = []
    floats = unmatched = 0
    for evidence in raw.get("evidence") or []:
        if evidence.strip().startswith(FLOAT_PREFIX):
            floats += 1
        elif evidence.strip() in passage_by_text:
            ids.append(passage_by_text[evidence.strip()])
        else:
            unmatched += 1

    if raw.get("free_form_answer"):
        text = raw["free_form_answer"]
    elif raw.get("extractive_spans"):
        text = ", ".join(raw["extractive_spans"])
    elif raw.get("yes_no") is not None:
        text = "Yes" if raw["yes_no"] else "No"
    else:
        text = ""

    return GoldAnswer(bool(raw.get("unanswerable")), text,
                      tuple(dict.fromkeys(ids)), floats, unmatched)


def parse_papers(raw: dict, limit: int | None = None) -> list[Paper]:
    """Convert the raw QASPER dictionary (paper ID -> record) into Paper objects."""
    papers: list[Paper] = []
    for paper_id, record in raw.items():
        if limit is not None and len(papers) >= limit:
            break
        full_text, passages = _build_passages(paper_id, record.get("full_text") or [])
        passage_by_text: dict[str, str] = {}
        for passage in passages:
            passage_by_text.setdefault(passage.text.strip(), passage.passage_id)

        questions = tuple(
            Question(
                qa["question_id"], paper_id, qa["question"],
                tuple(_build_answer(a["answer"], passage_by_text) for a in qa["answers"]),
            )
            for qa in record.get("qas") or []
        )
        papers.append(Paper(paper_id, record.get("title") or "", full_text,
                            tuple(passages), questions))
    return papers


def load_papers(path: Path, limit: int | None = None) -> list[Paper]:
    with open(path, encoding="utf-8") as handle:
        return parse_papers(json.load(handle), limit)


def summarize(papers: list[Paper]) -> dict[str, int]:
    questions = [q for p in papers for q in p.questions]
    answers = [a for q in questions for a in q.answers]
    return {
        "papers": len(papers),
        "passages": sum(len(p.passages) for p in papers),
        "questions": len(questions),
        "unanswerable_questions": sum(q.is_unanswerable for q in questions),
        "answers": len(answers),
        "evidence_paragraphs_matched": sum(len(a.evidence_passage_ids) for a in answers),
        "evidence_paragraphs_unmatched": sum(a.unmatched_evidence for a in answers),
        "evidence_figures_or_tables": sum(a.float_evidence for a in answers),
    }


if __name__ == "__main__":
    folder = download_qasper()
    for key, value in summarize(load_papers(folder / DEV_FILE)).items():
        print(f"{key}: {value}")
