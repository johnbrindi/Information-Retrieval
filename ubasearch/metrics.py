"""M5 - Evaluation metrics (Lecture 8). Task 6 in TASKS.md."""


def average_precision(ranking, relevant):
    """Given: from the lecturer's starter code (lecture notes p. 177)."""
    hits, total = 0, 0.0
    for k, d in enumerate(ranking, start=1):
        if d in relevant:
            hits += 1
            total += hits / k
    return total / len(relevant) if relevant else 0.0


def precision_at_k(ranking, relevant, k=10):
    """Task 6"""
    raise NotImplementedError("Task 6")


def ndcg_at_k(ranking, gains, k=10):
    """Task 6: gains = {doc_id: graded gain}."""
    raise NotImplementedError("Task 6")
