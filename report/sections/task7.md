# Task 7 - Improvement: Rocchio pseudo-relevance feedback (M6)

## What was implemented
- `ubasearch/feedback.py`: `rocchio_expand()` and `RocchioRanker`, which wrap
  the team's BM25 (`BM25Ranker.rank_weighted`).
- `scripts/rocchio_experiment.py`: a stand-alone experiment with its own BM25,
  used to measure the improvement against the baseline.

## Method (Lecture 9)
1. Rank with BM25 (k1 = 1.2, b = 0.75, stop words removed, Porter stemming).
2. Assume the top k = 10 documents are relevant.
3. Take the centroid of their length-normalised tf-idf vectors (Rocchio with
   gamma = 0, since pseudo-relevance feedback has no known non-relevant documents).
4. Add the m = 10 strongest centroid terms that are not in the query, each with
   weight w = 0.5; the query terms keep weight 1.
5. Rank again with BM25.

The settings were **fixed in advance** (the lecturer's suggested values), not
tuned on the 225 queries we report, so the gain is not overstated.

## Results (all 225 queries, codes 1-4 relevant)
| | P@10 | MAP | nDCG@10 |
|---|---|---|---|
| BM25, stemming (baseline) | 0.2387 | 0.3146 | 0.3724 |
| BM25 + Rocchio | 0.2573 | 0.3386 | 0.3888 |
| Change | +0.0187 | +0.0240 | +0.0164 |

127 queries got better, 94 got worse and 4 were unchanged. Feedback helps when
the first ranking is good, because the added terms are related vocabulary
from relevant documents. It hurts when the top 10 contains mostly non-relevant
documents: the added terms then pull the query further off topic (query drift).
