# Task 4 - tf-idf with cosine similarity

## What was implemented
`TfIdfRanker` in `ubasearch/ranking.py` (Lecture 6).

- **Weighting:** a term in a document and in the query is weighted by
  `(1 + log10 tf) * log10(N / df)` (log tf, idf, on both sides).
- **Cosine:** the score is the dot product of the query and document vectors,
  divided by both vector lengths, so long documents are not favoured.
- **Efficiency:** document vector lengths are computed once when the ranker is
  created. Scoring is term-at-a-time over the postings of the query terms only,
  so all 225 queries run in well under a second.
- **Output:** all 1,400 documents, best first. Documents with no query term
  score 0 and are ordered by document number. The empty documents 471 and 995
  have vector length 0 and never score.

## Results (all 225 queries, codes 1-4 relevant)
| Index | P@10 | MAP | nDCG@10 |
|---|---|---|---|
| Stop words removed, no stemming | 0.204 | 0.254 | 0.310 |
| Stop words removed, Porter stemming | 0.221 | 0.276 | 0.337 |

Both rows equal the lecturer's reference values (guide, Table G.4).
Stemming helps because different forms of a word (for example *layers* and
*layer*) now match.
