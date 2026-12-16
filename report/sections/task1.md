# Task 5 - BM25 ranking

## What I did

I implemented `BM25Ranker` in `ubasearch/ranking.py` using our own Python code
(Lecture 7, pp. 85-86), along with a verification suite in
`tests/test_bm25_check.py`.

- `__init__(self, idx, k1=1.2, b=0.75)` computes the collection size ($N$),
  average processed document length ($\text{avgdl}$), sorted document IDs, and
  each indexed term's inverse document frequency once when the ranker is
  created.
- `rank_weighted(self, weights)` takes a `{term: weight}` mapping and scores
  documents using term-at-a-time accumulation over postings lists only,
  returning all $N = 1{,}400$ documents as `[(doc_id, score)]` sorted by
  descending score with ties broken by ascending `doc_id`.
- `rank(self, query_text)` normalizes the query using the index's own
  settings (`stem=idx.stem, remove_stop=idx.remove_stop`), counts query term
  occurrences, and delegates scoring to `rank_weighted` (which Task 7 also
  calls for Rocchio pseudo-relevance feedback).

## Choices

**Parameters.** We fixed $k_1 = 1.2$ and $b = 0.75$, as agreed by the group and
specified in Lecture 7.

**Flooring negative IDF weights.** For a term $t$ with document frequency
$\text{df}(t)$, the standard Robertson-Sparck Jones IDF is
$$\text{idf}(t) = \ln\!\left(\frac{N - \text{df}(t) + 0.5}{\text{df}(t) + 0.5}\right).$$
Whenever a term appears in more than half of the documents ($\text{df}(t) > 700$),
this formula becomes negative. Even after stop-word removal, the word `flow`
occurs in 702 documents unstemmed (730 stemmed) and appears in 54 of the 225
queries. Without clamping, documents containing `flow` would be penalized
relative to documents that omit it. We therefore floor negative weights at zero:
$$\text{idf}(t) = \max\!\left(0,\; \ln\!\left(\frac{N - \text{df}(t) + 0.5}{\text{df}(t) + 0.5}\right)\right).$$

**Term-at-a-time scoring and empty records.** Instead of iterating over all
1,400 documents for every query term, `rank_weighted` iterates only over the
postings of terms present in the query and accumulates scores in a dictionary.
Documents with no matching terms—including the empty records 471 and 995
($\text{doc\_len} = 0$)—receive a score of `0.0` and appear at the end of the
ranked list ordered by document ID, ensuring full 1,400-document rankings for
TREC-style evaluation without division-by-zero errors.

**Query normalization consistency.** `rank()` calls
`normalize(query_text, stem=self.idx.stem, remove_stop=self.idx.remove_stop)` so
query tokens always match the preprocessing switches used to build the index.

## Results

Running all 225 Cranfield queries (relevance codes 1-4 counted as relevant,
code `-1` ignored) and cross-checking against `rank_bm25.BM25Okapi(k1=1.2, b=0.75)`
on the exact same normalized token lists yields:

| Configuration | Our `BM25Ranker` MAP | `rank_bm25` Reference MAP |
|---|---|---|
| BM25, no stemming (`remove_stop=True`) | 0.291 | 0.289 |
| BM25, Porter stemming (`remove_stop=True`) | 0.314 | 0.314 |

Our implementation matches the lecturer's Table G.4 reference figures (`0.291`
unstemmed, `0.314` stemmed) and aligns closely with `BM25Okapi`, with the small
0.002 unstemmed difference attributable to how `rank_bm25` handles terms where
$\text{df} > N/2$. All 225 queries execute in under one second.