"""M5 - Evaluation metrics (Lecture 8). Task 6 in TASKS.md."""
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
    """Task 6: the fraction of the top k documents that are relevant.

    Always divides by k, even if the ranking is shorter than k.
    """
    if k <= 0:
        return 0.0
    hits = sum(1 for d in ranking[:k] if d in relevant)
    return hits / k


def _dcg(gain_list):
    """Discounted cumulative gain: the gain at rank r is divided by log2(r + 1)."""
    return sum(g / math.log2(r + 1) for r, g in enumerate(gain_list, start=1))


def ndcg_at_k(ranking, gains, k=10):
    """Task 6: gains = {doc_id: graded gain}.

    nDCG@k = DCG of our top k / DCG of the best possible top k.
    A document that has no entry in `gains` is not relevant (gain 0).
    """
    got = [gains.get(d, 0) for d in ranking[:k]]
    ideal = sorted(gains.values(), reverse=True)[:k]
    best = _dcg(ideal)
    return _dcg(got) / best if best else 0.0
