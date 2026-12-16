"""M5 - Evaluation metrics (Lecture 8). Task 6 in TASKS.md.

`ranking` is the list of document numbers, best first (all 1,400 of them).
`relevant` is the set of relevant documents for P@k and AP: codes 1-4.
`gains` is {doc_id: gain} for nDCG: code 1 -> 4, 2 -> 3, 3 -> 2, 4 -> 1;
code -1 and unjudged documents have gain 0 (see cranfield.parse_graded_qrels).
"""
import math


def average_precision(ranking, relevant):
    """Given: from the lecturer's starter code (lecture notes p. 177)."""
    hits, total = 0, 0.0
    for k, d in enumerate(ranking, start=1):
        if d in relevant:
            hits += 1
            total += hits / k
    return total / len(relevant) if relevant else 0.0


def precision_at_k(ranking, relevant, k=10):
    """Fraction of the top k documents that are relevant."""
    if k <= 0:
        return 0.0
    return sum(1 for d in ranking[:k] if d in relevant) / k


def dcg(gains):
    """Discounted cumulative gain of a list of gains in rank order: sum g_i / log2(i + 1)."""
    return sum(g / math.log2(rank + 1) for rank, g in enumerate(gains, start=1))


def ndcg_at_k(ranking, gains, k=10):
    """DCG of the top k divided by the DCG of the best possible top k (Lecture 8)."""
    actual = dcg([gains.get(d, 0) for d in ranking[:k]])
    ideal = dcg(sorted(gains.values(), reverse=True)[:k])
    return actual / ideal if ideal else 0.0


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0
