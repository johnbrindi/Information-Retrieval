"""M4 - Ranked retrieval (Lectures 6, 7). Task 4 in TASKS.md.

rank() returns ALL documents as [(doc_id, score), ...], best first.
"""


class TfIdfRanker:
    def __init__(self, idx):
        self.idx = idx

    def rank(self, query_text):
        """Task 4"""
        raise NotImplementedError("Task 4")


class BM25Ranker:
    def __init__(self, idx, k1=1.2, b=0.75):
        self.idx, self.k1, self.b = idx, k1, b

    def rank(self, query_text):
        """Task 5: normalize the query, then call rank_weighted with weight 1 per term occurrence."""
        raise NotImplementedError("Task 5")

    def rank_weighted(self, weights):
        """Task 5: like rank(), but takes {term: weight}. Task 7 calls this."""
        raise NotImplementedError("Task 5")
