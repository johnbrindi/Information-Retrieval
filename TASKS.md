# Tasks

**Due Friday 18 Dec 2026.** Pick a free task, put your name next to it in the group chat
(or edit this table in your PR), then follow [CONTRIBUTING.md](CONTRIBUTING.md).
One task = one branch = one pull request. Everyone should take about 2 tasks.

| # | Task | File | Needs | Milestone | Who |
|---|---|---|---|---|---|
| T1 | Tokeniser + stop-word list | `ubasearch/textproc.py` | — | M1 | |
| T2 | `normalize()` with Porter stemming | `ubasearch/textproc.py` | T1 | M1 | |
| T3 | Build the positional inverted index | `ubasearch/index.py` | T2 | M2 | |
| T4 | Save / load index + statistics + build script | `ubasearch/index.py`, `scripts/build_index.py` | T3 | M2 | |
| T5 | intersect / union / and_not | `ubasearch/boolean.py` | — | M3 | |
| T6 | Phrase search | `ubasearch/boolean.py` | T3 | M3 | |
| T7 | Boolean query parser | `ubasearch/boolean.py` | T5, T6 | M3 | |
| T8 | tf-idf + cosine ranker | `ubasearch/ranking.py` | T3 | M4 | |
| T9 | BM25 ranker | `ubasearch/ranking.py` | T3 | M4 | |
| T10 | P@10 and nDCG@10 | `ubasearch/metrics.py` | — | M5 | |
| T11 | Evaluation script (225 queries, results table) | `scripts/evaluate.py` | T8, T9, T10 | M5 | |
| T12 | Rocchio pseudo-relevance feedback + its evaluation | `ubasearch/feedback.py` | T9, T11 | M6 | |
| T13 | Snippets + command-line search | `ubasearch/snippets.py`, `scripts/search.py` | T4, T9 | Interface | |
| T14 | Flask web page (optional) | `scripts/app.py` | T13 | Interface | |
| T15 | Check our BM25 against `rank_bm25` | `tests/test_bm25_check.py` | T9 | M4 | |
| T16 | Architecture diagram + report assembly | `report/` | — | Report | |

Tasks with no "Needs" can start **today**. For the others, write the code against the
function names already in the file. You don't have to wait for the earlier task to be merged.

**Rules for every task**
- Don't rename the functions in the stubs. Other people's code calls them.
- Add at least one test in `tests/test_<module>.py` (copy the style of `tests/test_cranfield.py`).
  Use the small `SAMPLE_DOCS` in `tests/conftest.py`.
- Write a 2–3 line note for the report (what you did, parameters chosen) in `report/sections/T<n>.md`.
- You must be able to explain your code in the demo.

---

## T1 — Tokeniser + stop words (M1, Lecture 3)
**What:** `tokenize(text)` lower-cases text and returns a list of words. Add a `STOP_WORDS` set.
**How:** start from `re.findall(r"[a-z0-9]+", text.lower())` (Lecture 2, §2.8). Decide what to do
with hyphens (`boundary-layer`) and numbers. For stop words use `nltk.corpus.stopwords.words("english")`
or a short list of your own (Lecture 3, §3.3).
**Done when:** `tokenize("Heat-Transfer in a WING")` gives sensible tokens, and there's a test.

## T2 — normalize() (M1, Lecture 3)
**What:** `normalize(text, stem=True, remove_stop=True)` returns the index terms.
**How:** tokenize → skip stop words if `remove_stop` → `PorterStemmer().stem(t)` if `stem`
(Lecture 3, §3.8, step 2). The `stem=False` option is needed for the "with vs without stemming" comparison.
**Done when:** `normalize("Wings")` gives `["wing"]`, and `normalize("Wings", stem=False)` gives `["wings"]`.

## T3 — Positional inverted index (M2, Lectures 2, 3)
**What:** `InvertedIndex.build(docs, stem)` fills `postings[term][doc_id] = [positions]`,
`doc_len`, `titles`, `texts`.
**How:** for each doc, index `doc["T"] + " " + doc["W"]` with `normalize(..., remove_stop=False)`
so that phrase positions are correct (Lecture 3, §3.8, step 3). Also add small helpers:
`N`, `avgdl`, `df(term)`, `tf(term, doc_id)`.
**Done when:** on the sample docs, `"slipstream"` is only in doc 1, 3 times.

## T4 — Save/load + statistics (M2, Lecture 5)
**What:** `save(path)`, `load(path)`, `stats()`; `scripts/build_index.py` builds the stemmed
and unstemmed indexes from `data/`, saves them and prints the stats.
**How:** `pickle` is fine (or JSON). For `stats()`, report the vocabulary size, number of postings,
total tokens, average document length and the file size (`os.path.getsize`). These numbers go in the report.
**Done when:** `python -m scripts.build_index` prints the stats for both indexes.

## T5 — Postings merges (M3, Lecture 2)
**What:** `intersect`, `union`, `and_not` on sorted lists of doc ids.
**How:** use two pointers. Translate the INTERSECT algorithm from Lecture 2 (§2.4, §2.8 steps 3–4).
Don't use Python `set`: the marker wants the linear merge.
**Done when:** `intersect([1,2,4],[2,4]) == [2,4]`, `and_not([2,4],[1,2]) == [4]`.

## T6 — Phrase search (M3, Lecture 3)
**What:** `phrase_search(idx, '"flat plate"')` returns the docs where the terms are next to each other.
**How:** strip the quotes, normalize (keep stop words), intersect the docs, then check that the
positions are `p, p+1, p+2…` (Lecture 3, §3.8, step 4).
**Done when:** `"flat plate"` gives `[2, 3]` and `"plate flat"` gives `[]` on the sample.

## T7 — Boolean query parser (M3)
**What:** `boolean_search(idx, query)` handles `AND`, `OR`, `NOT` and quoted phrases.
**How:** split the query into tokens, treating a quoted phrase as one token. Evaluate with precedence
NOT > AND > OR, using T5 for the merges and T6 for the phrases. Parentheses are a bonus.
**Done when:** `plate AND NOT viscosity` gives `[3]` on the sample, and there are 3 or more tests.

## T8 — tf-idf + cosine (M4, Lecture 6)
**What:** `TfIdfRanker(idx).rank(query)` returns all docs as `[(doc_id, score)]`, best first.
**How:** use the lnc.ltc scheme (log tf, idf = log(N/df), cosine normalisation). Precompute the
document vector lengths in `__init__`. State the variant in your report note.
**Done when:** the query `"boundary layer flat plate"` ranks doc 3 first on the sample.

## T9 — BM25 (M4, Lecture 7)
**What:** `BM25Ranker(idx, k1, b).rank(query)`, written by us (not `rank_bm25`).
**How:** score = Σ idf(t) · tf·(k1+1) / (tf + k1·(1 − b + b·|d|/avgdl)). Use the idf formula from
Lecture 7. Try a few values of k1 and b on the real data and report the best ones.
**Done when:** the query `"wing slipstream"` ranks doc 1 first.

## T10 — Metrics (M5, Lecture 8)
**What:** `precision_at_k` and `ndcg_at_k`. (`average_precision` is already given.)
**How:** P@k = relevant docs in the top k ÷ k. nDCG@k: DCG = Σ gain_i / log2(i+1), divided by the ideal DCG.
The graded gains come from `cranfield.parse_graded_qrels` (code 1 → 4 … code 4 → 1).
**Done when:** you have tests with hand-computed values.

## T11 — Evaluation script (M5)
**What:** `scripts/evaluate.py` runs all 225 queries for tf-idf and BM25, each with and without
stemming, and prints a Markdown table of mean P@10, MAP and nDCG@10.
**How:** use `cranfield.load_collection()`. Look up relevance with **`q["qid"]`, not `q["id"]`**
(if MAP is about 0, this is why). Paste the table into README → Results.
**Done when:** the table prints and is in the README.

## T12 — Rocchio PRF (M6, Lecture 9)
**What:** take the top-k BM25 docs as if they were relevant, expand the query, re-rank, and evaluate.
**How:** q′ = α·q + β·centroid(top-k doc vectors). Keep the n best terms. Try k ∈ {5, 10},
β ∈ {0.5, 0.75}. Add a "BM25 + PRF" row to the T11 table.
**Done when:** the PRF row is in the table, with a short comment on why it helped or didn't.

## T13 — Snippets + CLI (Interface)
**What:** `make_snippet` returns about 160 characters around the first query word.
`scripts/search.py` is a loop that reads a query and prints the top 10 as `rank. [doc id] title` plus the snippet.
**How:** if the query contains `AND`/`OR`/`NOT` or quotes, use `boolean_search`; otherwise use BM25.
Load the saved index from T4.
**Done when:** `python -m scripts.search` works for both kinds of query.

## T14 — Flask page (optional)
**What:** one page with a search box that shows the top 10 results with titles and snippets.
**How:** `flask`, one route, `render_template_string`. Reuse T13's functions.

## T15 — BM25 cross-check (M4)
**What:** a test that compares our BM25 ranking with `rank_bm25.BM25Okapi` on the real data
(skip it if `data/` is missing).
**How:** the starter code shows how to use `BM25Okapi`. Their idf formula is slightly different,
so compare the top-10 overlap or the MAP rather than the exact scores.

## T16 — Report (6–8 pages)
**What:** the architecture diagram (parse → process → index → query → rank → evaluate),
plus putting `report/sections/*` together into the final report. See `report/README.md`.
Collect a one-line contribution statement from each member.
