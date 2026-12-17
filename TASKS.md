# Tasks — 8 members, 8 tasks

**Due Friday 18 Dec 2026.** Each member takes **one** task. Write your name in the "Who" column
(in your first pull request), then follow [CONTRIBUTING.md](CONTRIBUTING.md).
When all 8 tasks are merged, the project is complete.

| # | Task | Files | Milestone | Marks | Who |
|---|---|---|---|---|---|
| 1 | Text processing + architecture diagram + report assembly | `ubasearch/textproc.py`, `report/` | M1, Report | 3 (with 2) + 2 | Nkwain Blaise Ngam |
| 2 | Positional inverted index, save/load, statistics | `ubasearch/index.py`, `scripts/build_index.py` | M2 | | Abongwa Benedict |
| 3 | Boolean (AND/OR/NOT) and phrase search | `ubasearch/boolean.py` | M3 | 2 | Joel Tchouamo |
| 4 | tf-idf + cosine ranking | `ubasearch/ranking.py` (`TfIdfRanker`) | M4 | 3 (with 5) | Will Verdze |
| 5 | BM25 ranking + check against `rank_bm25` | `ubasearch/ranking.py` (`BM25Ranker`), `tests/test_bm25_check.py` | M4 | | Harrison Benyela |
| 6 | Metrics + evaluation of all 225 queries | `ubasearch/metrics.py`, `scripts/evaluate.py` | M5 | 3 | Roberta Musi Sambat Nkweti |
| 7 | Improvement: Rocchio pseudo-relevance feedback | `ubasearch/feedback.py`, `scripts/rocchio_experiment.py` | M6 | 2 | Betty Barbarah |
| 8 | Interface: snippets, command-line search, Flask page | `ubasearch/snippets.py`, `ubasearch/engine.py`, `scripts/search.py`, `scripts/app.py` | M3 + Interface | | Mazwewoh John Brindi |

## Start here (updated 9 December)

The lecturer has sent the **real data** (already in `data/`) and a **guide with the numbers each step
must produce**. Those numbers are the "Check" in each task below. **If yours don't match, fix it before
you go on.**

1. Get the latest code and test your setup: [CONTRIBUTING.md](CONTRIBUTING.md), section 1.
2. Read your task below, write the code in the files listed, and run the check.
3. Open a pull request.

| Finish by | Tasks |
|---|---|
| Thu 10 Dec | **Task 1** code; Task 3 merged |
| Fri 11 Dec | **Task 2** (Tasks 3, 4, 5, 7 and 8 need it) |
| Sun 13 Dec | Tasks 4 and 5; the metrics in Task 6 |
| Mon 14 Dec | Task 6 results table; Task 8 |
| Tue 15 Dec | Task 7; **everyone's report note** |
| Wed 16 Dec | Report put together (Task 1) |
| Thu 17 Dec | Demo rehearsal, everyone present |
| **Fri 18 Dec** | **Submit** |

Waiting for another task? Write your code now using the function names in the files,
and test it on the 3 sample documents in `tests/conftest.py`.

### The four indexes (everyone read this)
Task 2 builds four indexes and saves them in `index/` (not committed; built on first use).
Load one with `from ubasearch.index import load_index; idx = load_index("default")`.

| Name | `stem` | `remove_stop` | Used for |
|---|---|---|---|
| `default` | True | True | Ranking with stemming (Tasks 4, 5, 6, 7, 8) |
| `nostem` | False | True | Ranking without stemming (Tasks 4, 5, 6) |
| `phrase` | True | False | Boolean and phrase search in the interface (Task 8) |
| `raw` | False | False | The guide's Boolean test counts and index statistics (Tasks 2, 3) |

**Queries must be processed like the index they search:** always use `idx.normalize_query(query)`.

### Group decisions (don't change them alone)
- Index title + abstract: `doc["T"] + " " + doc["W"]`.
- Keep the empty documents 471 and 995, so N = 1400.
- Relevance codes 1–4 count as relevant; code -1 is ignored. A **small** code means **more** relevant.
- Look up judgments with `q["qid"]`, never `q["id"]`.
- BM25: k1 = 1.2, b = 0.75.

### Rules for every task
- Don't rename the functions in the stub files. Other people's code calls them.
- Add tests in `tests/test_<module>.py` (copy the style of `tests/test_cranfield.py`).
- Write a short report note in `report/sections/task<N>.md`: what you did, your choices, your results.
- You must be able to explain your code, and the rest of the project, in the demo.

---

## Task 1 — Text processing, diagram, report (M1, Lecture 3)
**Files:** `ubasearch/textproc.py`, `report/` · **Needs:** nothing

1. `tokenize(text)`: lower-case, then `re.findall(r"[a-z0-9]+", text)`. Use exactly this pattern, or nobody's numbers will match.
2. Load the stop words from `data/english_stopwords.txt` (build the path from `__file__`, as `cranfield.py` does). No NLTK download needed.
3. `normalize(text, stem=True, remove_stop=True)`: tokenize → remove stop words → Porter stem (`nltk.stem.PorterStemmer`), each only if its switch is on.
4. Remember words already stemmed in a dictionary; it's much faster.
5. Later: draw the architecture diagram and put all the notes together into the report. See `report/README.md`.

**Check:**
- Query 1 becomes `similar law must obey construct aeroelast model heat high speed aircraft`
- Document 1 begins `experiment investig aerodynam wing slipstream`
- All documents together: 242,776 tokens with stop words, 143,833 without

## Task 2 — Inverted index (M2, Lectures 2, 3, 5)
**Files:** `ubasearch/index.py`, `scripts/build_index.py` · **Needs:** Task 1

1. `InvertedIndex.build(docs, stem, remove_stop)`: normalize each document with those switches, number the resulting terms 0, 1, 2…, and fill `postings[term][doc_id] = [positions]`. Also fill `doc_len`, `titles` and `texts`.
2. Give **every** document a `doc_len`, including 471 and 995 (length 0).
3. Add helpers for the ranking tasks: properties `N` and `avgdl`, methods `df(term)` and `tf(term, doc_id)`.
4. `save(path)` and `load(path)` with `pickle`, and `stats()`.
5. `scripts/build_index.py`: build and save the three indexes above, and print their statistics.

**Check:** `python -m scripts.build_index` gives

| Index | Vocabulary | Postings | Tokens | Average length |
|---|---|---|---|---|
| `index_plain.pkl` | 7,467 | 122,680 | 242,776 | 173.4 |
| `index_nostem.pkl` | 7,348 | 92,608 | 143,833 | 102.7 |
| `index_stem.pkl` | 4,706 | 86,562 | 143,833 | 102.7 |

## Task 3 — Boolean and phrase search (M3, Lectures 2, 3)
**Files:** `ubasearch/boolean.py`, `tests/test_boolean.py` · **Needs:** Tasks 1 and 2 for the last step

**The code is written (on Joel's branch).** What's left:
1. Open the pull request and get it merged.
2. Once Task 2 is merged, turn the table below into tests using an index built with `stem=False, remove_stop=False`.

**Check:** number of documents found

| Query | Docs | Query | Docs |
|---|---|---|---|
| `boundary` | 458 | `heat AND transfer` | 183 |
| `layer` | 397 | `supersonic OR hypersonic` | 408 |
| `boundary AND layer` | 358 | `NOT flow` | 698 |
| `boundary OR layer` | 497 | `"boundary layer"` | 352 |
| `boundary AND NOT layer` | 100 | `"mach number"` | 300 |
| `"heat transfer"` | 180 | `"boundary layer" AND NOT laminar` | 173 |

The first five documents for `"heat transfer"` are 12, 21, 22, 23, 24.

## Task 4 — tf-idf + cosine (M4, Lecture 6)
**Files:** `TfIdfRanker` in `ubasearch/ranking.py` · **Needs:** Task 2

1. Weight of a term, in documents and in the query: `(1 + log10(tf)) * log10(N / df)`.
2. In `__init__`, compute each document's vector length once.
3. `rank(query_text)`: for each query term, go through its postings only and add to each document's score. Then divide by the document and query lengths (watch for length 0).
4. Return **all 1,400** documents as `[(doc_id, score)]`, best first. Documents with no match get 0; ties go by document number.

**Check** (using Task 6's script, within about 0.02): MAP **0.254** without stemming, **0.276** with stemming.

## Task 5 — BM25 (M4, Lecture 7)
**Files:** `BM25Ranker` in `ubasearch/ranking.py`, `tests/test_bm25_check.py` · **Needs:** Task 2

1. Score = Σ idf(t) · tf·(k1+1) / (tf + k1·(1 − b + b·doc_len/avgdl)), with idf = ln((N − df + 0.5) / (df + 0.5)).
2. That idf goes **negative** for very common words (here, `flow`). Use `max(0, idf)` and say so in your note.
3. `rank_weighted({term: weight})`: multiply each term's score by its weight. `rank(query_text)` normalizes the query, then calls it. Task 7 needs `rank_weighted`.
4. Return all 1,400 documents, as in Task 4.
5. Test: compare your MAP with `rank_bm25.BM25Okapi(token_lists, k1=1.2, b=0.75)` on the same tokens. The library is **only for checking**; the BM25 we submit must be ours.

**Check** (using Task 6's script, within about 0.02): MAP **0.291** without stemming, **0.314** with stemming.

## Task 6 — Evaluation (M5, Lecture 8)
**Files:** `ubasearch/metrics.py`, `scripts/evaluate.py` · **Needs:** nothing for step 1; Tasks 4 and 5 after that

1. `precision_at_k` and `ndcg_at_k`. You may adapt them from `data/starter.py` if you credit it, but our `ndcg_at_k` receives gains (4, 3, 2, 1), not codes. Test them with values worked out by hand.
2. `scripts/evaluate.py`: run all 225 queries on the four configurations below and print the table. `cranfield.load_collection()` gives you the documents, queries and judgments.
3. Save each query's average precision to `results/ap_per_query.csv`.
4. Copy the table into the README, under Results.
5. Report note: take the 5 queries stemming helped most and the 5 it hurt most, and explain why. **The marks are for this discussion**, not just the table.

**Check:** within about 0.02 of

| Configuration | P@10 | MAP | nDCG@10 |
|---|---|---|---|
| tf-idf, no stemming | 0.204 | 0.254 | 0.310 |
| tf-idf, stemming | 0.221 | 0.276 | 0.337 |
| BM25, no stemming | 0.231 | 0.291 | 0.356 |
| BM25, stemming | 0.238 | 0.314 | 0.372 |

These are the lecturer's numbers. **Report the ones our own code produces.**

## Task 7 — Improvement: Rocchio feedback (M6, Lecture 9)
**Files:** `ubasearch/feedback.py`, plus one row in `scripts/evaluate.py` · **Needs:** Tasks 5 and 6

1. Run BM25 on `index_stem.pkl` and take the top **10** documents.
2. `rocchio_expand(...)`: average those documents' tf-idf vectors and pick the **10** strongest terms not already in the query. Original terms keep weight 1.0 (or their count in the query); new ones get **0.5**.
3. Search again with `BM25Ranker.rank_weighted(...)`.
4. Add a "BM25 + Rocchio" row to the results table, and count how many queries got better and how many got worse.
5. Keep the settings 10, 10 and 0.5. Trying many and reporting the best is not a fair test, and the lecturer warns against it.

**Check:** MAP about **0.336**, against 0.314 for BM25 alone.

## Task 8 — Interface and demo
**Files:** `ubasearch/snippets.py`, `scripts/search.py`, `scripts/app.py` · **Needs:** nothing for step 1; Tasks 2, 3 and 5 after that

1. `make_snippet(text, query_terms)`: about 160 characters (25 words) around the first query word.
2. `scripts/search.py`: read a query and show the top 10 with document number, title and snippet. Let the user choose **ranked** (BM25, `index_stem.pkl`) or **Boolean** (`boolean_search`, `index_plain.pkl`).
3. `scripts/app.py`: the same on a small Flask page. The brief accepts either one, so finish the command line first.
4. Load the indexes once at start-up. Show `(no title)` for documents 471 and 995.
5. Plan the 10-minute demo: 1 min architecture, 4 min live queries (ranked, Boolean, phrase), 3 min results, 2 min questions.

**Check:** query 1 shows 10 results in under a second. An empty query, an unknown word and a mistyped Boolean query each give a message, not a crash.

---

## If your numbers look wrong

| What you see | Likely cause |
|---|---|
| MAP about 0.01 | You used `q["id"]` instead of `q["qid"]` |
| MAP about 0.165 with stemming | The index is stemmed but the queries aren't |
| BM25 MAP about 0.17 | Stop words kept and idf negative: use an index with `remove_stop=True` |
| nDCG a little low | Gains reversed: code 1 must give gain 4 |
| 225 queries take minutes | You loop over all documents instead of only the postings |
| Counts differ from Task 2 or 3 | Different tokeniser or stop words: compare one document word by word |
