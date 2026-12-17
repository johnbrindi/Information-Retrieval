# UBaSearch — a mini search engine for the Cranfield collection

Group project for **Information Retrieval** (NAHPI, University of Bamenda, 2026/2027).
15% of the course mark · group of 8 · **due Friday 18 December 2026** · 10-minute demo in Week 11/12.

We build an index over the Cranfield collection (1,400 records, 2 of them empty, 225 queries), support
Boolean and phrase search, rank results with tf-idf and BM25 (our own code), evaluate with
P@10, MAP and nDCG@10, and add one improvement (Rocchio pseudo-relevance feedback).

- **Lecturer's documents:** [docs/](docs/): the project brief and the **step-by-step guide** (read the guide!)
- **What to do:** [TASKS.md](TASKS.md) — 8 tasks, one per member
- **How to contribute:** [CONTRIBUTING.md](CONTRIBUTING.md) — clone, branch, pull request
- **Report:** [report/UBaSearch_Report.pdf](report/UBaSearch_Report.pdf) (editable: [.docx](report/UBaSearch_Report.docx)); architecture diagram in [report/figures/](report/figures/) (made with PlantUML from `architecture.puml`)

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
  textproc.py    Task 1
  index.py       Task 2
  boolean.py     Task 3
  ranking.py     Task 4 (tf-idf), Task 5 (BM25)
  metrics.py     Task 6   (average_precision given)
  feedback.py    Task 7 (experiment: scripts/rocchio_experiment.py)
  snippets.py    Task 8
  engine.py      Task 8 (search engine used by the command line and the web page)
scripts/         build_index (Task 2), evaluate (Task 6), search + app (Task 8)
tests/           conftest.py has a 3-document sample; add a test file per module
docs/            lecturer's project brief and step-by-step guide (PDF)
data/            Cranfield files + the lecturer's starter.py and verify_data.py (given)
report/          report sections and figures (Task 1)
```

## Running

```bash
pip install -r requirements.txt
python data/verify_data.py          # check the data files
python -m scripts.build_index       # build and save the four indexes, print their statistics
python -m scripts.search            # command-line search (type :help for examples)
python -m scripts.app               # web page on http://127.0.0.1:5000
python -m scripts.rocchio_experiment --stem   # Rocchio improvement against BM25
python -m scripts.evaluate          # results table (Task 6)
python -m pytest                    # tests
```

## Hosting the web page online (Render, free)

1. Sign in at <https://render.com> with GitHub.
2. **New + → Blueprint**, choose this repository. Render reads `render.yaml`: it installs the
   requirements, builds the indexes and starts `gunicorn scripts.app:app`.
3. After the first deploy (a few minutes) the page is at `https://ubasearch.onrender.com`
   (or the name Render shows). A free service sleeps when unused; the first visit then takes about a minute.

## Results

`python -m scripts.evaluate` prints this table (all 225 queries; codes 1-4 relevant, code -1 left out,
nDCG gains 4, 3, 2, 1; BM25 k1 = 1.2, b = 0.75; title + abstract, stop words removed).

| Configuration | P@10 | MAP | nDCG@10 |
|---|---|---|---|
| tf-idf with cosine, no stemming | 0.2044 | 0.2542 | 0.3096 |
| tf-idf with cosine, Porter stemming | 0.2209 | 0.2764 | 0.3369 |
| BM25, no stemming | 0.2307 | 0.2909 | 0.3557 |
| BM25, Porter stemming | 0.2387 | 0.3146 | 0.3724 |
| **BM25 + Rocchio feedback, Porter stemming** | **0.2573** | **0.3386** | **0.3888** |

Rocchio feedback (k = 10, m = 10, w = 0.5, fixed in advance): 127 queries better, 94 worse, 4 unchanged.

## Acknowledgements
Everything in `data/` comes from the lecturer's project pack. The Cranfield 1400 collection is from the
[University of Glasgow](https://ir.dcs.gla.ac.uk/resources/test_collections/cran/).
`ubasearch/cranfield.py` and `average_precision` in `ubasearch/metrics.py` are adapted
from the lecturer's starter code (IR lecture notes, pp. 173–177).
