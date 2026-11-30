"""M4 - Ranked retrieval (Lectures 6, 7). Tasks: T8, T9 in TASKS.md.

rank() returns ALL documents as [(doc_id, score), ...], best first.
"""


class TfIdfRanker:
    def __init__(self, idx):
        self.idx = idx

    def rank(self, query_text):
        """T8"""
        raise NotImplementedError("T8")


class BM25Ranker:
    def __init__(self, idx, k1=1.2, b=0.75):
        self.idx, self.k1, self.b = idx, k1, b

    def rank(self, query_text):
        """T9"""
        raise NotImplementedError("T9")
