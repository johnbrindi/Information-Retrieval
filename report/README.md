# Report (6–8 pages)

Each member writes a short note in `sections/task<N>.md`. Task 1 puts the notes together into the final report.

1. Introduction (Task 1)
2. System design + architecture diagram (Task 1)
3. Text processing and indexing, index statistics with and without stemming (Tasks 1, 2)
4. Boolean and phrase queries, interface (Tasks 3, 8)
5. Ranking models: tf-idf variant, BM25 k1/b (Tasks 4, 5)
6. Evaluation: P@10 / MAP / nDCG@10 table for every configuration, relevance threshold = codes 1–4 (Task 6)
7. Improvement: Rocchio PRF, its parameters, results against the baseline (Task 7)
8. Discussion: what worked and why (everyone)
9. Each member's contribution (Task 1 collects)

**Four sentences the lecturer requires in the report** (marks depend on them):
1. Our BM25 k1 and b, and how we treated negative weights (Task 5)
2. Which relevance codes count as relevant for P@10 and MAP: 1 to 4 (Task 6)
3. What we did with code -1: left out of the relevant set, gain 0 (Task 6)
4. What we did with documents 471 and 995: kept, with empty text (Task 2)

Also say that we index title + abstract together, so title words are usually counted twice.
