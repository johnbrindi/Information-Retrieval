"""M4 - Ranked retrieval (Lectures 6, 7). Task 4 in TASKS.md.

rank() returns ALL documents as [(doc_id, score), ...], best first.
"""
import math
from collections import Counter



def _full_ranking(scores, doc_ids):
    """Every document as (doc_id, score), best first.

    Documents that match no query term get 0 and go to the end. Ties are
    ordered by document number, so the ranking is the same on every run.
    MAP needs the full list of 1,400 documents.
    """
    return sorted(((d, scores.get(d, 0.0)) for d in doc_ids), key=lambda x: (-x[1], x[0]))


class TfIdfRanker:
    """tf-idf weighting with cosine similarity (Lecture 6).

    A term in a document and in the query is weighted by
        w = (1 + log10 tf) * log10(N / df)
    and the score is the cosine of the angle between the two vectors: the
    dot product divided by both vector lengths.

    Document vector lengths are computed once here, not at every query, and
    scoring is term-at-a-time over the postings only (Lecture 6, p. 76): a
    document that contains no query term is never touched.
    """

    def __init__(self, idx):
        self.idx = idx
        self.doc_ids = idx.doc_ids()
        self.idf = {t: math.log10(idx.N / len(p)) for t, p in idx.postings.items()}
        squares = dict.fromkeys(self.doc_ids, 0.0)
        for term, postings in idx.postings.items():
            idf = self.idf[term]
            for doc_id, positions in postings.items():
                squares[doc_id] += ((1 + math.log10(len(positions))) * idf) ** 2
        # The empty documents 471 and 995 have length 0; they never score.
        self.doc_norm = {d: math.sqrt(v) for d, v in squares.items()}

    def query_vector(self, query_text):
        """{term: weight} for the query, using only terms that are in the index."""
        counts = Counter(t for t in self.idx.normalize_query(query_text) if t in self.idf)
        return {t: (1 + math.log10(tf)) * self.idf[t] for t, tf in counts.items()}

    def rank(self, query_text):
        """Task 4: all documents as [(doc_id, score)], best first."""
        query = self.query_vector(query_text)
        query_norm = math.sqrt(sum(w * w for w in query.values()))
        scores = {}
        if query_norm:
            for term, q_weight in query.items():
                idf = self.idf[term]
                for doc_id, positions in self.idx.postings[term].items():
                    d_weight = (1 + math.log10(len(positions))) * idf
                    scores[doc_id] = scores.get(doc_id, 0.0) + q_weight * d_weight
            for doc_id in scores:
                scores[doc_id] /= self.doc_norm[doc_id] * query_norm
        return _full_ranking(scores, self.doc_ids)


class BM25Ranker:
    def __init__(self, idx, k1=1.2, b=0.75):
        self.idx, self.k1, self.b = idx, k1, b

    def rank(self, query_text):
        """Task 5: normalize the query, then call rank_weighted with weight 1 per term occurrence."""
        raise NotImplementedError("Task 5")

    def rank_weighted(self, weights):
        """Task 5: like rank(), but takes {term: weight}. Task 7 calls this."""
        raise NotImplementedError("Task 5")
