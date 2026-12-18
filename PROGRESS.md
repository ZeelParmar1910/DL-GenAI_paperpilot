# Progress log

Updated at least weekly. Newest entry first. Each member writes their own lines.

## 2026-12-18 (week 1)

### Completed
- **Zeel:** created the repository, README and package skeleton
  ([edbc25c](https://github.com/ZeelParmar1910/DL-GenAI_paperpilot/commit/edbc25c)).
- **Zeel:** page-level PDF text extraction with PyMuPDF
  ([5fb20fd](https://github.com/ZeelParmar1910/DL-GenAI_paperpilot/commit/5fb20fd)).
- **Zeel:** shared `Passage` and `Citation` schema, packaging with `pyproject.toml`, and a
  deterministic citation validator with 6 tests
  ([fb3ab63](https://github.com/ZeelParmar1910/DL-GenAI_paperpilot/commit/fb3ab63),
  [PR #1](https://github.com/ZeelParmar1910/DL-GenAI_paperpilot/pull/1)).
- **Zeel:** removed unused placeholder files
  ([d1378d4](https://github.com/ZeelParmar1910/DL-GenAI_paperpilot/commit/d1378d4)).
- **Vighnajit:** _add your entry_
- **Niraj:** _add your entry_

### Experiments and results
- Citation validator: 6 of 6 unit tests pass (valid citation, invented passage, wrong paper,
  span out of range, altered quote, validity rate).

### Design changes
- Agreed a three-way work split: evidence and trust (Zeel), retrieval and answers
  (Vighnajit), ingestion and workspace (Niraj).
- Proposed one shared passage format: paper ID, section, passage ID, character offsets, text.
  Awaiting review in PR #1.
- Dependencies now live in `pyproject.toml`; install with `pip install -e ".[dev]"`.

### Obstacles and fixes
- `import paperpilot` failed on a fresh clone because the project was not installable.
  Fixed by adding `pyproject.toml` (PR #1).
- The first code was committed before `docs/proposal.md`. The proposal is being added now.

### Next
- Merge PR #1 after review.
- Zeel: claim extractor, then evidence verifier.
- All: finish `docs/proposal.md`; choose the model API and the app framework.
