# PaperPilot: project proposal

Team GenAI_SE_05: Zeel Parmar, Vighnajit Kailas, Niraj Tilakchand Patil

> **Draft.** Items marked **TO DECIDE** need a team decision before this is final.

## 1. Problem statement

Language models answer questions about research papers fluently, but they mix what a paper
actually reports with what the model infers, and they can cite passages that do not exist or
do not support the claim. A reader cannot tell the difference without rereading the paper.

PaperPilot is a research-paper explorer in which every factual statement in an answer points
to the exact passage it came from, every citation is checked by code against the indexed
source, and the system says so when the paper does not answer the question.

## 2. Intended users

- **Primary:** postgraduate students reading papers for a literature review or thesis.
- **Secondary:** researchers comparing methods and results across several papers.

They need answers they can verify quickly, a place to keep papers, notes and saved questions,
and a comparison table they can export.

## 3. Functional requirements

| ID | Requirement | Owner |
|---|---|---|
| F1 | Import structured paper text with section metadata (QASPER) and uploaded PDFs | Niraj |
| F2 | Ingestion with status, duplicate detection, failed-import recovery, incremental indexing | Niraj |
| F3 | Semantic passage search and section navigation | Vighnajit |
| F4 | Two retrieval strategies (embedding search; hybrid BM25 + embedding) | Vighnajit |
| F5 | Multi-turn question answering over selected passages, with a bounded workflow | Vighnajit |
| F6 | Section-level summaries with citations | Vighnajit |
| F7 | Evidence span shown for every factual claim, with jump to the source section | Zeel |
| F8 | Claims labelled supported, partially supported, contradicted or unsupported | Zeel |
| F9 | Unsupported or misleading questions are refused or clarified | Zeel |
| F10 | Reader can save a question, correct a citation, flag an answer and regenerate it without losing earlier evidence | Zeel |
| F11 | Cross-paper comparison table: task, dataset, methods, reported results | Vighnajit |
| F12 | Workspace: collections, reading history, notes tied to paper IDs | Niraj |
| F13 | Dashboard: paper coverage, source utilisation, saved insights, exportable literature matrix | Niraj |

## 4. Non-functional requirements

- **Provenance:** every passage keeps its paper ID, section label, passage ID and character
  offsets. See `src/paperpilot/schema.py`.
- **Citation validity is defined by code:** a citation is valid only if the cited passage
  exists in the index and its locator reproduces the displayed text. Invalid citations are
  never shown as evidence.
- **Long documents:** only retrieved passages are sent to the model, within a fixed token budget.
- **Durable state:** documents, conversations, annotations and citations are stored separately
  in a database and survive a restart.
- **Access control:** each user sees only their own papers, notes and history.
- **Limits:** upload type and size limits; indexing errors are retryable.
- **No GPU:** CPU embeddings and an API language model.
- **Separate error categories** for extraction, retrieval and synthesis.
- **Reproducible:** one documented local startup, sample configuration without secrets,
  automated tests, and a documented API-cost budget.

## 5. Dataset access and licence review

- **Dataset:** QASPER, https://huggingface.co/datasets/allenai/qasper
- **Content:** questions about NLP research papers, with answers and evidence paragraphs
  written by annotators, including questions marked unanswerable.
- **Use here:** single-paper question answering and evidence evaluation.
- **Limits:** it does not cover cross-paper comparison or summary quality, so the 12
  cross-paper tasks and their evidence are written and checked by the team.
- **Licence:** CC BY 4.0, as stated on the dataset card. Attribution is given in the report.
  No dataset copy is committed to the repository; a script downloads it.
- **Access:** read from the official JSON release, because the Hugging Face loading script is
  no longer supported by current versions of the `datasets` library.
- **Uploaded PDFs:** stay on the user's machine and are excluded from Git.

## 6. Architecture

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
    GEN --> EV[Evidence layer: claim extraction, citation validation, support verification, refusal]
    EV --> DB
    EV --> UI
```

**Data flow for one question:** the question goes to retrieval, which returns passages with
IDs. Generation writes an answer that marks each sentence with `[passage_id]`. The evidence
layer splits the answer into claims, validates every citation against the index, labels each
claim's support, and decides whether to answer or refuse. The interface shows the answer with
its evidence.

**Technology (TO DECIDE):** language model API; app framework for the interface and API;
embedding model; database (SQLite proposed).

## 7. Baseline and improved pipeline

| System | Description |
|---|---|
| Baseline A | Full-document prompting: the whole paper is sent to the model |
| Baseline B | Single-pass retrieval: top passages from embedding search, one model call |
| PaperPilot | Hybrid retrieval, cited generation, claim-level verification, citation validation and refusal |

## 8. Evaluation plan

**Test sets**

| Set | Size | Owner |
|---|---|---|
| Held-out evidence questions across multiple sections | 40 | Vighnajit |
| Cross-paper comparison tasks with manually checked evidence | 12 | Niraj |
| Unanswerable or deliberately misleading questions | 10 | Zeel |

**Metrics**, reported for all three systems: answer accuracy, evidence F1, citation validity
rate, refusal rate on unanswerable questions, cost per question and latency. All failures are
reported, not only successes.

**Usability:** at least three people outside the team use the product; their difficulties are
logged and at least one improvement is made or a decision not to change is justified.

## 9. User journeys and success criteria

Targets are initial and will be confirmed after the v0.1 baseline results.

| # | Journey | Success criterion |
|---|---|---|
| 1 | Upload a paper, wait for indexing, ask a question, open the evidence | Answer returned; every displayed citation passes validation; one click reaches the source section |
| 2 | Ask two follow-up questions about the same paper | Follow-ups use the same paper without re-upload; the history is kept after a restart |
| 3 | Select two papers and build a comparison table, then export it | Table has task, dataset, methods and results for both papers, each cell with a source passage or marked missing |
| 4 | Ask a question the paper does not answer | The system refuses or asks for clarification and shows the passages it considered; target at least 8 of 10 refusal cases |
| 5 | Flag an answer, correct a citation and regenerate | The correction and the earlier evidence are both kept and visible |
| 6 | Failure and recovery: import a corrupt or duplicate file | Import shows a failed or duplicate status, a retry succeeds with a valid file, and no existing data is lost |

## 10. Milestones

| Release | Content | Date |
|---|---|---|
| v0.1 | Feasibility and baseline: QASPER import, passage schema, Baselines A and B, citation validator, first metrics | Sun 27 Dec 2026 |
| v0.2 | Integrated end-to-end workflow: upload, retrieval, cited answers, evidence view, workspace | Sun 3 Jan 2027 |
| v1.0 | Tested product and final evidence: all journeys tested, three-way comparison, usability review, report | Fri 8 Jan 2027 |

Each release has a short change log and a reproducible test run. Feature freeze is Wed 6 Jan
2027, and the final submission with report and presentation is Mon 11 Jan 2027.

## 11. Risks

| Risk | Mitigation |
|---|---|
| PDF extraction loses section structure or offsets | Start from QASPER structured text; treat PDF upload as a second import path |
| Modules do not fit together at integration | Shared schema and fixture passages agreed in week 1; pull requests reviewed by another member |
| The model writes answers without usable citation markers | Uncited claims are detected and reported; the answer is regenerated or flagged |
| The verifier disagrees with human judgement | Measure against QASPER evidence and a manually checked sample; report the disagreement |
| API cost or rate limits | Fixed token budget per question; cache responses during evaluation |
| One member's part blocks the others | Fixtures allow independent work; tests run on GitHub, not on one laptop |

## 12. Responsibilities

| Member | AI component | Product part | Evaluation | Process |
|---|---|---|---|---|
| Zeel | Claim-to-evidence verification, citation validator, refusal | Evidence inspection page; correct, flag, regenerate | 10 refusal cases; citation validity and evidence F1 | Evaluation harness and final comparison report |
| Vighnajit | Embedding, BM25 and hybrid retrieval; multi-turn answers; summaries | Chat page; comparison table | 40 held-out questions; baselines; cost and latency | Automated tests and CI |
| Niraj | Import, sections, chunking, stable IDs and offsets | App shell and login; library, history, notes; import status and recovery; dashboard and export | 12 cross-paper tasks; journey tests | Reproducible startup, sample config, releases |

**Shared:** this proposal, the passage schema, weekly `PROGRESS.md` entries, reviewing each
other's pull requests, and one outside usability tester each. All three members can explain
the full system.
