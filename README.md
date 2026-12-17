# UBaSearch — a mini search engine for the Cranfield collection

Group project for **Information Retrieval** (Department of Computer Engineering, NAHPI, The University of Bamenda, 2026/2027).

UBaSearch indexes the Cranfield collection (1,400 aeronautics abstracts, 225 queries, 1,837 relevance
judgments), answers Boolean and phrase queries, ranks documents with our own tf-idf and BM25,
evaluates every configuration with P@10, MAP and nDCG@10, and improves BM25 with Rocchio
pseudo-relevance feedback.

- **Live demo:** <https://ubasearch.onrender.com> (free hosting: the first visit after a quiet period takes about a minute)
- **Report:** [report/Group1-UBaSearch-Report.pdf](report/Group1-UBaSearch-Report.pdf) (editable [Word version](report/Group1-UBaSearch-Report.docx))
- **Lecturer's brief and step-by-step guide:** [docs/](docs/)

## Quick start

Python 3.10 or newer.

```bash
git clone https://github.com/johnbrindi/Information-Retrieval.git
cd Information-Retrieval
pip install -r requirements.txt
python data/verify_data.py          # checks the Cranfield files (counts and checksums)
python -m scripts.build_index       # builds and saves the four indexes in index/, prints their statistics
```

## Running queries

**Command line (works without a browser or internet, if the web page is unavailable)**

After the two Quick start commands above, run:

```bash
python -m scripts.search                                     # interactive search; type :help
python -m scripts.search "heat transfer in boundary layers"  # one ranked query, then exit
python -m scripts.search 'wing AND lift AND NOT supersonic'  # one Boolean query
python -m scripts.search '"boundary layer"'                  # one phrase query
```

Inside the interactive search:

| Command | Effect |
|---|---|
| `:auto` | Boolean if the query has AND, OR, NOT or quotes, ranked otherwise (default) |
| `:ranked` | always BM25 ranking |
| `:boolean` | always Boolean search |
| `:feedback` | turn Rocchio feedback on or off for ranked search |
| `:help` / `:quit` | show the examples / leave |

Example session:

```text
auto> :feedback
  Rocchio feedback on
auto+feedback> boundary layer transition
  ... top 10 documents with number, title, score and snippet ...
  10 of 856 matching documents · BM25 + Rocchio · 5 ms
auto+feedback> :quit
```

**Web page**

```bash
python -m scripts.app               # then open http://127.0.0.1:5000
```

Both show the top 10 documents with their number, title and a snippet with the query words highlighted.

**Query syntax**

| Query | Mode chosen in "auto" | Meaning |
|---|---|---|
| `heat transfer in boundary layers` | ranked (BM25) | free text |
| `boundary AND layer` | Boolean | both words |
| `boundary OR layer` | Boolean | either word |
| `boundary AND NOT layer` | Boolean | first word without the second |
| `"boundary layer"` | Boolean | exact phrase, using word positions |
| `(wing OR airfoil) AND supersonic` | Boolean | brackets group operators |

Operators must be in capitals; precedence is NOT, then AND, then OR.

## Reproducing the results

```bash
python -m scripts.evaluate                      # results table for every configuration (below)
python -m scripts.rocchio_experiment --stem     # Rocchio against BM25, per query; --tune for a held-out check
python -m pytest -q                             # 66 tests
```

`scripts/evaluate.py` also writes `results/results_table.md` and `results/ap_per_query.csv`
(average precision of every query in every configuration).

## Results

All 225 queries; relevance codes 1–4 count as relevant, code −1 is left out, nDCG gains are
4, 3, 2, 1 for codes 1–4; BM25 k1 = 1.2, b = 0.75 with negative idf floored at 0; title and
abstract indexed together, stop words removed.

| Configuration | P@10 | MAP | nDCG@10 |
|---|---|---|---|
| tf-idf with cosine, no stemming | 0.2044 | 0.2542 | 0.3096 |
| tf-idf with cosine, Porter stemming | 0.2209 | 0.2764 | 0.3369 |
| BM25, no stemming | 0.2307 | 0.2909 | 0.3557 |
| BM25, Porter stemming (baseline) | 0.2387 | 0.3146 | 0.3724 |
| **BM25 + Rocchio feedback, Porter stemming** | **0.2573** | **0.3386** | **0.3888** |

Rocchio settings were fixed in advance (k = 10 feedback documents, m = 10 added terms, weight 0.5):
127 queries improve, 94 get worse, 4 are unchanged.

## Index statistics

| Index | Stop words | Stemming | Vocabulary | Postings | Tokens | Used for |
|---|---|---|---|---|---|---|
| `default` | removed | Porter | 4,706 | 86,562 | 143,833 | ranked search and evaluation |
| `nostem` | removed | none | 7,348 | 92,608 | 143,833 | evaluation without stemming |
| `phrase` | kept | Porter | 4,817 | 116,464 | 242,776 | Boolean and phrase search in the interface |
| `raw` | kept | none | 7,467 | 122,680 | 242,776 | the lecturer's reference counts (guide, Tables G.2 and G.3) |

## Design choices

- **One text pipeline** (`textproc.normalize`): lower-case, `[a-z0-9]+` tokens, the 198 NLTK stop
  words from `data/english_stopwords.txt`, Porter stemming (cached). Queries always go through the same
  pipeline, with the same switches, as the index they search.
- **Positional inverted index** `term → {doc_id: [positions]}`, built in increasing document order so
  postings can be merged with two pointers; saved as JSON and checked by reloading.
- **Boolean search** uses linear merges (intersect, union, and-not), merges AND chains shortest list
  first, and answers phrases by checking consecutive positions.
- **Ranking** scores term-at-a-time over the query terms' postings only, then returns a complete
  ranking of all 1,400 documents (ties broken by document number) so MAP sees every document.
- **Documents 471 and 995** are empty; they are kept (length 0) so document numbers match the
  judgments, N = 1,400.
- **Query numbers:** judgments are looked up with each query's position in `cran.qry` (1–225), not
  its `.I` number.

## Project layout

```
ubasearch/
  cranfield.py   reads cran.all.1400, cran.qry and cranqrel        (adapted from the starter code)
  textproc.py    tokenising, stop words, Porter stemming          M1  Task 1
  index.py       positional inverted index, save/load, statistics M2  Task 2
  boolean.py     AND / OR / NOT merges, brackets, phrases          M3  Task 3
  ranking.py     tf-idf with cosine (Task 4), BM25 (Task 5)       M4
  metrics.py     P@k, average precision, nDCG@k                    M5  Task 6
  feedback.py    Rocchio pseudo-relevance feedback                 M6  Task 7
  engine.py      search engine used by both interfaces                 Task 8
  snippets.py    snippets with highlighted query words                 Task 8
scripts/
  build_index.py         build and save all indexes
  search.py, app.py      command line and Flask web page
  evaluate.py            results table for every configuration
  rocchio_experiment.py  per-query Rocchio comparison and held-out tuning
tests/           pytest tests for every module (sample documents in conftest.py)
data/            Cranfield files and the lecturer's starter.py and verify_data.py
docs/            lecturer's project brief and step-by-step guide
report/          final report (PDF and Word), figures, and each member's notes in sections/
render.yaml      hosting configuration for Render
```

## Team

| Task | Member | Work |
|---|---|---|
| 1 (M1) | Nkwain Blaise Ngam | Text processing |
| 2 (M2) | Abongwa Benedict | Inverted index and statistics |
| 3 (M3) | Tchouamo Gjomatchoua Joel Bryan | Boolean and phrase search |
| 4 (M4) | Leinyuy-Yefon Will Verdze | tf-idf with cosine similarity |
| 5 (M4) | Foncham Harrison Benyela | BM25 |
| 6 (M5) | Roberta Musi Sambat Nkweti | Evaluation |
| 7 (M6) | Kouamo Noubiengang Betty | Rocchio feedback |
| 8 (M3 + Interface) | Mazwewoh John Brindi N. | Search engine, interfaces, integration |

How the work was split is in [TASKS.md](TASKS.md); how to contribute is in [CONTRIBUTING.md](CONTRIBUTING.md).

## Acknowledgements

The Cranfield 1400 collection is from the [University of Glasgow](https://ir.dcs.gla.ac.uk/resources/test_collections/cran/).
Everything in `data/` comes from the lecturer's project pack. `ubasearch/cranfield.py` and
`average_precision` in `ubasearch/metrics.py` are adapted from the lecturer's starter code
(IR lecture notes, pp. 173–177). `rank_bm25` is used only to check our own BM25.
