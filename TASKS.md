# Tasks — 8 members, 8 tasks

**Due Friday 18 Dec 2026.** Each member takes **one** task. Write your name in the "Who" column
(in your first pull request), then follow [CONTRIBUTING.md](CONTRIBUTING.md).
When all 8 tasks are merged, the project is complete.

| # | Task | Files | Milestone | Marks | Who |
|---|---|---|---|---|---|
| 1 | Text processing + architecture diagram + report assembly | `ubasearch/textproc.py`, `report/` | M1, Report | 3 (with 2) + 2 | |
| 2 | Positional inverted index, save/load, statistics | `ubasearch/index.py`, `scripts/build_index.py` | M2 | | |
| 3 | Boolean (AND/OR/NOT) and phrase search | `ubasearch/boolean.py` | M3 | 2 | Joel Tchouamo |
| 4 | tf-idf + cosine ranking | `ubasearch/ranking.py` (`TfIdfRanker`) | M4 | 3 (with 5) | |
| 5 | BM25 ranking + check against `rank_bm25` | `ubasearch/ranking.py` (`BM25Ranker`), `tests/test_bm25_check.py` | M4 | | |
| 6 | Metrics + evaluation of all 225 queries | `ubasearch/metrics.py`, `scripts/evaluate.py` | M5 | 3 | |
| 7 | Improvement: Rocchio pseudo-relevance feedback | `ubasearch/feedback.py` | M6 | 2 | |
| 8 | Interface: snippets, command-line search, Flask page | `ubasearch/snippets.py`, `scripts/search.py`, `scripts/app.py` | Interface | | |

### Order of work
```
Task 1 ──► Task 2 ──► Task 3
                 ├──► Task 4 ──┐
                 └──► Task 5 ──┼──► Task 6 ──► Task 7
                               └──► Task 8
```
Tasks 1, 3 (the merges part), 6 (the metrics part) and 8 (the snippets part) can start **today**.
Everyone else writes their code against the function names already in the files; you don't have
to wait for the earlier task to be merged. Just test it once that task is in `main`.

### Rules for every task
- Don't rename the functions in the stub files. Other people's code calls them.
- Add tests in `tests/test_<module>.py` (copy the style of `tests/test_cranfield.py`; the 3-document sample is in `tests/conftest.py`).
- Write a short report note in `report/sections/task<N>.md`: what you did, choices and parameters, results.
- You must be able to explain your code in the demo.

---

## Task 1 — Text processing (M1) + architecture diagram + report (Lecture 3)
**Code:** `ubasearch/textproc.py`
- `tokenize(text)`: lower-case the text and split it into words. Start from `re.findall(r"[a-z0-9]+", text.lower())`
  (Lecture 2, §2.8) and decide how to handle hyphens and numbers.
- A `STOP_WORDS` set, from `nltk.corpus.stopwords.words("english")` or your own list (Lecture 3, §3.3).
- `normalize(text, stem=True, remove_stop=True)`: tokenize → drop stop words if `remove_stop` →
  `PorterStemmer().stem()` if `stem` (Lecture 3, §3.8, step 2).

**Report:** draw the architecture diagram (parse → process → index → query → rank → evaluate), then
put everyone's `report/sections/*` notes together into the 6–8 page report, including each member's contribution line.
**Done when:** `normalize("Wings")` gives `["wing"]`, `normalize("Wings", stem=False)` gives `["wings"]`, the tests pass, and the report PDF is in `report/`.

## Task 2 — Positional inverted index (M2, Lectures 2, 3, 5)
**Code:** `ubasearch/index.py`, `scripts/build_index.py`
- `InvertedIndex.build(docs, stem)`: for each doc, process `doc["T"] + " " + doc["W"]` with
  `normalize(..., remove_stop=False)` and fill `postings[term][doc_id] = [positions]`, plus `doc_len`, `titles`
  and `texts` (Lecture 3, §3.8, step 3).
- Helpers for the ranking tasks: `N`, `avgdl`, `df(term)`, `tf(term, doc_id)`.
- `save(path)` / `load(path)` with `pickle`, and `stats()`: vocabulary size, number of postings, total tokens,
  average document length, file size.
- `scripts/build_index.py`: build the stemmed and unstemmed indexes from `data/`, save them, and print the stats (these go in the report).

**Done when:** on the sample, `"slipstream"` is only in doc 1, 3 times; save → load gives the same index; and `python -m scripts.build_index` works.

## Task 3 — Boolean and phrase search (M3, Lectures 2, 3)
**Code:** `ubasearch/boolean.py`
- `intersect`, `union`, `and_not`: two-pointer merges on sorted lists, **no Python sets** (Lecture 2, §2.4, §2.8).
- `phrase_search(idx, '"flat plate"')`: find the docs that contain every term, then check for positions `p, p+1, …` (Lecture 3, §3.8, step 4).
- `boolean_search(idx, query)`: split the query into tokens (a quoted phrase is one token) and evaluate with precedence NOT > AND > OR. Parentheses are a bonus.

**Done when:** on the sample, `plate AND NOT viscosity` gives `[3]`, `"flat plate"` gives `[2, 3]` and `"plate flat"` gives `[]`.

## Task 4 — tf-idf + cosine (M4, Lecture 6)
**Code:** `TfIdfRanker` in `ubasearch/ranking.py`
- `rank(query)` returns **all** docs as `[(doc_id, score)]`, best first.
- Use lnc.ltc weighting: log tf, idf = log(N/df) on the query side, cosine normalisation. Precompute the document vector lengths in `__init__`.
- Normalise the query with the same `normalize` used for the documents.

**Done when:** on the sample, `"boundary layer flat plate"` ranks doc 3 first. Name the weighting variant in your report note.

## Task 5 — BM25 + check (M4, Lecture 7)
**Code:** `BM25Ranker` in `ubasearch/ranking.py`, `tests/test_bm25_check.py`
- score(d, q) = Σ idf(t) · tf·(k1+1) / (tf + k1·(1 − b + b·|d|/avgdl)). Write it yourself; no library.
- Try a few k1 values (1.2–2.0) and b values (0.5–0.9) on the real data, and report the best ones.
- Test: compare against `rank_bm25.BM25Okapi` on the real data. Its idf is slightly different, so compare the top-10 overlap or the MAP, not the exact scores. Skip the test if `data/` is missing.

**Done when:** on the sample, `"wing slipstream"` ranks doc 1 first, and the check test passes.

## Task 6 — Metrics + evaluation (M5, Lecture 8)
**Code:** `ubasearch/metrics.py`, `scripts/evaluate.py`
- `precision_at_k`, and `ndcg_at_k` (DCG = Σ gain_i / log2(i+1) ÷ ideal DCG). `average_precision` is already given.
- `scripts/evaluate.py`: load the data with `cranfield.load_collection()`, run all 225 queries for
  tf-idf and BM25, **with and without stemming**, and print a Markdown table of mean P@10, MAP and nDCG@10.
- ⚠ Look up relevance with **`q["qid"]`, not `q["id"]`**. If MAP is about 0, this is the reason.
- Paste the table into the README → Results.

**Done when:** you have metric tests with hand-calculated values, and the full table is in the README.

## Task 7 — Rocchio pseudo-relevance feedback (M6, Lecture 9)
**Code:** `ubasearch/feedback.py`, plus a "BM25 + PRF" row added to `scripts/evaluate.py`
- Run BM25 and treat the top-k docs as relevant.
- q′ = α·q + β·centroid(top-k doc term vectors). Keep the n highest-weighted terms and re-rank with BM25 using those weights.
- Try k ∈ {5, 10}, β ∈ {0.5, 0.75} and n ∈ {10, 20}, and report the best setting.

**Done when:** the PRF row is in the results table, and your note explains why it helped or didn't.

## Task 8 — Interface (deliverable 2)
**Code:** `ubasearch/snippets.py`, `scripts/search.py`, `scripts/app.py`
- `make_snippet(text, query_terms)`: about 160 characters around the first query word.
- `scripts/search.py`: a loop that reads a query and prints the top 10 as `rank. [doc id] title` plus the snippet.
  If the query has `AND`/`OR`/`NOT`/quotes, use `boolean_search`; otherwise use BM25. Load the saved index from Task 2.
- `scripts/app.py`: a Flask page with a search box that shows the same top 10 (`render_template_string`, one route).
- You'll also drive the 10-minute demo.

**Done when:** both `python -m scripts.search` and `python -m scripts.app` work with Boolean, phrase and free-text queries.
