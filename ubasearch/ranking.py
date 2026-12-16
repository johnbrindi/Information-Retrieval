"""M4 - Ranked retrieval (Lectures 6, 7). Tasks 4 & 5 in TASKS.md.

rank() returns ALL documents as [(doc_id, score), ...], best first.
"""
import math
from collections import Counter, defaultdict

from ubasearch.textproc import normalize


class TfIdfRanker:
    def __init__(self, idx):
        self.idx = idx

    def rank(self, query_text):
        """Task 4"""
        raise NotImplementedError("Task 4")


class BM25Ranker:
    """Okapi BM25 ranker (Lecture 7, pp. 85-86).

    Uses k1=1.2, b=0.75 by default and floors IDF at 0.0 so very common
    terms (df > N/2, such as 'flow') do not penalize matching documents.
    """

    def __init__(self, idx, k1=1.2, b=0.75):
        self.idx = idx
        self.k1 = k1
        self.b = b

        self.doc_ids = sorted(idx.doc_len.keys())
        self.N = len(self.doc_ids)
        self.avgdl = (sum(idx.doc_len.values()) / self.N) if self.N else 0.0

        # Precompute floored Robertson-Sparck Jones IDF for every indexed term:
        # idf(t) = max(0, ln((N - df + 0.5) / (df + 0.5)))
        self.idf = {}
        for term, postings in idx.postings.items():
            df = len(postings)
            raw_idf = math.log((self.N - df + 0.5) / (df + 0.5)) if self.N else 0.0
            self.idf[term] = max(0.0, raw_idf)

    def rank(self, query_text):
        """Task 5: normalize the query, then call rank_weighted with weight 1 per term occurrence."""
        tokens = normalize(
            query_text,
            stem=self.idx.stem,
            remove_stop=self.idx.remove_stop,
        )
        return self.rank_weighted(Counter(tokens))

    def rank_weighted(self, weights):
        """Task 5: like rank(), but takes {term: weight}. Task 7 calls this."""
        scores = defaultdict(float)

        if self.avgdl > 0.0:
            for term, q_weight in weights.items():
                if not q_weight:
                    continue
                postings = self.idx.postings.get(term)
                if not postings:
                    continue
                idf = self.idf[term]
                if idf == 0.0:
                    continue

                for doc_id, positions in postings.items():
                    tf = len(positions)
                    dl = self.idx.doc_len[doc_id]
                    denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / self.avgdl))
                    scores[doc_id] += q_weight * idf * (tf * (self.k1 + 1.0)) / denom

        # Return all documents sorted by score descending, ties broken by doc_id ascending.
        return sorted(
            ((doc_id, scores.get(doc_id, 0.0)) for doc_id in self.doc_ids),
            key=lambda item: (-item[1], item[0]),
        )