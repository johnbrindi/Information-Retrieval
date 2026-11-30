# UBaSearch — a mini search engine for the Cranfield collection

Group project for **Information Retrieval** (NAHPI, University of Bamenda, 2026/2027).
15% of the course mark · group of 8 · **due Friday 18 December 2026** · 10-minute demo in Week 11/12.

We build an index over the Cranfield collection (1,398 abstracts, 225 queries), support
Boolean and phrase search, rank results with tf-idf and BM25 (our own code), evaluate with
P@10, MAP and nDCG@10, and add one improvement (Rocchio pseudo-relevance feedback).

- **What to do:** [TASKS.md](TASKS.md) — pick a task
- **How to contribute:** [CONTRIBUTING.md](CONTRIBUTING.md) — clone, branch, pull request

## Milestones (from the project brief)

| | Milestone | Marks |
|---|---|---|
| M1 | Text processing: tokenise, lower-case, stop words, Porter stemming | 3 (M1+M2) |
| M2 | Positional inverted index, save/load, statistics | |
| M3 | Boolean (AND/OR/NOT) and phrase queries | 2 |
| M4 | tf-idf + cosine and BM25 (own code) | 3 |
| M5 | Evaluate all 225 queries: P@10, MAP, nDCG@10, with/without stemming | 3 |
| M6 | Improvement (Rocchio PRF), evaluated against the baseline | 2 |
| | Report (6–8 pages), README, code quality, demo | 2 |

## Project layout

```
ubasearch/
  cranfield.py   reads the Cranfield files               (given, from the starter code)
  textproc.py    T1, T2
  index.py       T3, T4
  boolean.py     T5, T6, T7
  ranking.py     T8, T9
  metrics.py     T10   (average_precision given)
  feedback.py    T12
  snippets.py    T13
scripts/         build_index (T4), evaluate (T11), search (T13), app (T14)
tests/           conftest.py has a 3-document sample; add a test file per module
data/            Cranfield files from the LMS (not committed)
report/          report sections and figures (T16)
starter.py       the lecturer's starter program
```

## Running (once the tasks are done)

```bash
python starter.py              # sanity check: MAP = 0.778
python -m scripts.build_index  # build and save the index, print the statistics
python -m scripts.search       # search from the command line
python -m scripts.evaluate     # results table
python -m pytest               # tests
```

## Results

| Configuration | P@10 | MAP | nDCG@10 |
|---|---|---|---|
| tf-idf (stemmed) | | | |
| tf-idf (no stemming) | | | |
| BM25 (stemmed) | | | |
| BM25 (no stemming) | | | |
| BM25 + Rocchio PRF | | | |

## Acknowledgements
`starter.py`, `ubasearch/cranfield.py` and `average_precision` in `ubasearch/metrics.py` are adapted
from the lecturer's starter code (IR lecture notes, pp. 173–177).
