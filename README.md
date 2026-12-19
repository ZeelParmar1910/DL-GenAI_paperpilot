# PaperPilot: Evidence-Aware Research Paper Explorer

Team GenAI_SE_05 · Zeel Parmar · Vighnajit Kailas · Niraj Tilakchand Patil

PaperPilot lets a reader upload research papers, ask questions, and see the exact passage
behind every claim in the answer. Each citation is checked by code against the indexed
paper, and the system says so when a paper does not answer the question.

> **This README is the team's plan of record.** Work, owners and dates below are what we
> follow. To change any of them, open a pull request that all three members approve.

**Final submission: Monday 11 January 2027** (product, report and presentation).

- Full proposal: [docs/proposal.md](docs/proposal.md)
- Weekly log: [PROGRESS.md](PROGRESS.md)

## Contents

1. [Deadlines](#1-deadlines)
2. [Work distribution](#2-work-distribution)
3. [Deliverables per milestone](#3-deliverables-per-milestone)
4. [Decisions needed now](#4-decisions-needed-now)
5. [Team rules](#5-team-rules)
6. [Setup](#6-setup)
7. [Architecture](#7-architecture)
8. [Repository layout](#8-repository-layout)
9. [Current status](#9-current-status)
10. [Results](#10-results)
11. [Known limitations](#11-known-limitations)

## 1. Deadlines

| Date | Milestone | What must be true |
|---|---|---|
| Sun 20 Dec 2026 | Schema agreed | Pull requests #1 and #2 reviewed and merged |
| Mon 21 Dec 2026 | Decisions made | Model API and app framework chosen (section 4) |
| **Sun 27 Dec 2026** | **v0.1: feasibility and baseline** | QASPER imported, both baselines answer questions, first metrics recorded |
| **Sun 3 Jan 2027** | **v0.2: integrated workflow** | Upload, ask, see evidence, compare and save all work end to end in one app |
| Wed 6 Jan 2027 | Feature freeze | No new features after this date; fixes and evaluation only |
| **Fri 8 Jan 2027** | **v1.0: tested product** | All journeys tested, three-way comparison done, usability review done |
| Sat 9 Jan 2027 | Report and slides drafted | Every member has written their sections |
| Sun 10 Jan 2027 | Rehearsal | Full demo run from a clean install; all three can explain the whole system |
| **Mon 11 Jan 2027** | **Final submission** | Product, report and presentation submitted |

Each of v0.1, v0.2 and v1.0 is a Git tag with a short change log and a reproducible test run.

## 2. Work distribution

Each member owns one AI component, one part of the product, one evaluation set and one
process duty.

| | Zeel: evidence and trust | Vighnajit: retrieval and answers | Niraj: ingestion and workspace |
|---|---|---|---|
| **AI component** | Claim-to-evidence verification (supported, partial, contradicted, unsupported); citation validator; refusal on unanswerable or misleading questions | Embedding search, BM25 and hybrid retrieval; bounded multi-turn answers; section summaries | PDF and QASPER import; section detection; chunking with stable IDs and character offsets |
| **Product part** | Evidence page with jump to source; correct a citation, flag an answer, regenerate without losing earlier evidence | Chat page; cross-paper comparison table | App shell and login; library, history, notes, saved questions; import status, duplicate detection, failed-import recovery; dashboard and literature-matrix export |
| **Evaluation set** | 10 refusal cases; citation validity and evidence F1 | 40 held-out questions; full-document and single-pass baselines; cost and latency | 12 cross-paper tasks; six user-journey tests |
| **Process duty** | Evaluation harness and final comparison report | Automated tests and CI on GitHub | Reproducible startup, sample config, tagged releases |
| **Code folders** | `evidence/`, `evaluation/` | `retrieval/`, `generation/` | `ingestion/`, app and database |

**Shared by all three:** the proposal, the passage schema, weekly `PROGRESS.md` entries,
reviewing each other's pull requests, one outside usability tester each, and the final
report and presentation.

### Two agreements that connect the parts

- **Passage format** (`src/paperpilot/schema.py`): paper ID, section, passage ID, character
  offsets, text. Ingestion produces it, retrieval returns it, evidence checks against it.
- **Citation markers:** generated answers mark evidence inline as `[passage_id]`, for example
  `The model is compared with BERT and RoBERTa [paper-1:p3].`

## 3. Deliverables per milestone

### v0.1, due Sun 27 Dec 2026

| Owner | Deliverable |
|---|---|
| Zeel | Citation validator, claim extractor, QASPER loader and metrics, baseline verifier; first model-based verifier; verifier accuracy on QASPER recorded |
| Vighnajit | Embedding retrieval over QASPER passages; Baseline A (full-document prompting) and Baseline B (single-pass retrieval) producing answers with `[passage_id]` markers; 40 held-out questions selected; cost and latency logged |
| Niraj | Database tables; QASPER papers imported in the passage format; PDF upload turned into sections and passages with offsets; app shell that starts locally |
| All | Proposal merged; first answer-accuracy and evidence-F1 numbers for A and B in `PROGRESS.md`; tag `v0.1` |

### v0.2, due Sun 3 Jan 2027

| Owner | Deliverable |
|---|---|
| Zeel | Model-based verifier compared with the baseline; refusal logic; evidence page; flag, correct and regenerate; 10 refusal cases written |
| Vighnajit | BM25 and hybrid retrieval; multi-turn answers; section summaries; chat page; comparison table; tests running on GitHub |
| Niraj | Login and per-user access; library, history and notes; import status, duplicate detection and recovery; incremental indexing; dashboard and export; 12 cross-paper tasks written |
| All | One user can go from upload to cited answer to saved workspace in a single app; tag `v0.2` |

### v1.0, due Fri 8 Jan 2027 (feature freeze Wed 6 Jan)

| Owner | Deliverable |
|---|---|
| Zeel | Evaluation harness run on all three systems; evaluation report with every failure listed |
| Vighnajit | Final baseline runs; cost and latency table; core-component tests passing on GitHub |
| Niraj | Six user-journey tests including failed-import recovery; clean-install instructions verified; sample config without secrets |
| All | Usability review with three outside people (4 to 6 Jan), difficulties logged, at least one fix made; tag `v1.0` |

### Report and presentation, due Sat 9 Jan; rehearsal Sun 10 Jan

| Section | Owner |
|---|---|
| Problem, users, requirements | Niraj |
| Architecture and data flow | Niraj |
| Retrieval, answer generation and baselines | Vighnajit |
| Evidence verification, citation validity and refusal | Zeel |
| Evaluation results and three-way comparison | Zeel |
| Cost, latency and trade-offs | Vighnajit |
| Usability review, limitations and next-version roadmap | All |
| Live demo script | All, one journey each |

Every member presents their own part and must be able to answer questions on the other two.

## 4. Decisions needed now

| Decision | Options to consider | Decide by | Owner |
|---|---|---|---|
| Language model API | One affordable API for the whole team | Mon 21 Dec | Vighnajit |
| App framework | One framework for interface and API | Mon 21 Dec | Niraj |
| Embedding model | A small CPU model | Mon 21 Dec | Vighnajit |
| Database | SQLite proposed | Mon 21 Dec | Niraj |

Record each decision in `docs/proposal.md` and `PROGRESS.md`.

## 5. Team rules

1. **No direct commits to `main`.** Work on a branch, open a pull request, and get one
   approval from another member before merging.
2. **Branch names** start with the area: `evidence/...`, `retrieval/...`, `ingestion/...`, `docs/...`.
3. **Small, frequent commits** with clear messages. No single large upload at the end.
4. **Tests pass before merging.** Run `python -m pytest` locally.
5. **`PROGRESS.md` every week,** each member writing their own dated entry with links to
   commits or pull requests. Entries are added, never rewritten.
6. **No secrets or datasets in Git.** API keys stay in a local `.env` file; QASPER and
   uploaded PDFs are ignored by `.gitignore`.
7. **Nothing depends on one laptop.** If it only runs on your machine, it is not done.
8. **A missed date is raised the same day** in the team chat, with a new date.

## 6. Setup

Requires Python 3.10 or newer.

```
git clone https://github.com/ZeelParmar1910/DL-GenAI_paperpilot.git
cd DL-GenAI_paperpilot
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS or Linux: source .venv/bin/activate
pip install -e ".[dev]"
python -m pytest
```

Download QASPER (saved to `data/qasper/`, not committed) and print its counts:

```
python -m paperpilot.evaluation.qasper
```

Measure the baseline verifier on QASPER:

```
python -m paperpilot.evaluation.verifier_check
```

App start instructions will be added with v0.2.

## 7. Architecture

```mermaid
flowchart LR
    U[User] --> UI[Web interface]
    UI --> API[Application API]
    API --> ING[Ingestion: parse, sections, chunks, IDs]
    ING --> DB[(Database: papers, passages, notes, history)]
    ING --> IDX[(Search indexes: embeddings + BM25)]
    API --> RET[Retrieval: embedding or hybrid]
    RET --> IDX
    RET --> GEN[Answer generation with inline passage markers]
    GEN --> LLM[Language model API]
    GEN --> EV[Evidence layer: claims, citation validation, support verification, refusal]
    EV --> DB
    EV --> UI
```

For one question: retrieval returns passages with IDs, generation writes an answer that
marks each sentence with `[passage_id]`, and the evidence layer splits the answer into
claims, validates every citation, labels each claim's support and decides whether to answer
or refuse.

## 8. Repository layout

```
docs/proposal.md            Project proposal
PROGRESS.md                 Dated weekly log
pyproject.toml              Dependencies and test settings
src/paperpilot/
    schema.py               Shared Passage and Citation formats
    ingestion/              PDF and QASPER import, chunking          (Niraj)
    retrieval/              Embeddings, BM25, hybrid search          (Vighnajit)
    generation/             Answer generation, summaries             (Vighnajit)
    evidence/               Claims, citation validator, verifier     (Zeel)
    evaluation/             QASPER loader, metrics, experiments      (Zeel)
tests/                      Automated tests and fixtures
data/                       Local data only, ignored by Git
```

## 9. Current status

Updated 19 Dec 2026.

| Item | Owner | State |
|---|---|---|
| Proposal and progress log | All | In review, pull request #2 |
| Shared schema and citation validator | Zeel | In review, pull request #1 |
| Claim extractor | Zeel | Done, branch `evidence/claim-extractor` |
| QASPER loader and metrics | Zeel | Done, branch `evidence/qasper-metrics` |
| Baseline evidence verifier | Zeel | In progress |
| Retrieval and baselines | Vighnajit | Not started |
| Ingestion and database | Niraj | Not started |

## 10. Results

To be filled at each release.

| System | Answer accuracy | Evidence F1 | Citation validity | Refusal on unanswerable | Cost per question | Latency |
|---|---|---|---|---|---|---|
| Baseline A: full-document prompting | | | | | | |
| Baseline B: single-pass retrieval | | | | | | |
| PaperPilot | | | | | | |

QASPER validation split as loaded by our code: 281 papers, 13,266 passages, 1,005 questions,
60 of them unanswerable.

## 11. Known limitations

- About 5% of QASPER's text evidence paragraphs do not match a passage exactly and are not
  counted in evidence scoring.
- 253 QASPER evidence items are figures or tables, which a text-only system cannot cite.
- The baseline verifier matches words, not meaning, so paraphrased claims score low.
- QASPER covers single-paper questions only; cross-paper tasks are written by the team.
