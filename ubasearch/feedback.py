"""M6 - Improvement: Rocchio pseudo-relevance feedback (Lecture 9). Task 7 in TASKS.md.

1. Rank with the baseline (BM25) and assume the top k documents are relevant.
2. Take the centroid of their tf-idf vectors (Rocchio with gamma = 0: there
   are no known non-relevant documents in pseudo-relevance feedback).
3. Add the m strongest centroid terms that are not already in the query, each
   with weight w; the original query terms keep their count as weight.
4. Rank again with the weighted query.

Settings fixed in advance, as the lecturer's guide asks: k = 10, m = 10,
w = 0.5. scripts/rocchio_experiment.py can also choose them on the
odd-numbered queries and report the even-numbered ones.
"""
import math
from collections import Counter, defaultdict


class DocumentVectors:
    """Length-normalised tf-idf vectors of every document, built once.

    Weight of a term: (1 + log10 tf) * log10(N / df), the Lecture 6 weighting,
    divided by the vector length so long documents do not dominate the
    centroid.
    """

    def __init__(self, idx):
        idf = {t: math.log10(idx.N / len(p)) for t, p in idx.postings.items()}
        raw = defaultdict(dict)
        for term, postings in idx.postings.items():
            for doc_id, positions in postings.items():
                raw[doc_id][term] = (1 + math.log10(len(positions))) * idf[term]
        self.vectors = {}
        for doc_id, vec in raw.items():
            norm = math.sqrt(sum(x * x for x in vec.values()))
            self.vectors[doc_id] = {t: x / norm for t, x in vec.items()} if norm else {}

    def get(self, doc_id):
        return self.vectors.get(doc_id, {})


def rocchio_expand(idx, query_terms, top_doc_ids, n_terms=10, weight=0.5, vectors=None):
    """Task 7: return {term: weight} for the expanded query.

    Query terms keep their count in the query as weight (normally 1.0); the
    n_terms strongest new terms from the centroid of top_doc_ids get `weight`.
    Pass `vectors` (a DocumentVectors) to avoid rebuilding them for every query.
    """
    vectors = vectors or DocumentVectors(idx)
    expanded = {t: float(c) for t, c in Counter(query_terms).items()}
    if not top_doc_ids:
        return expanded
    centroid = defaultdict(float)
    for doc_id in top_doc_ids:
        for term, x in vectors.get(doc_id).items():
            centroid[term] += x / len(top_doc_ids)
    candidates = sorted(
        ((x, t) for t, x in centroid.items() if t not in expanded),
        key=lambda pair: (-pair[0], pair[1]),           # strongest first, ties by term
    )
    for _, term in candidates[:n_terms]:
        expanded[term] = weight
    return expanded


class RocchioRanker:
    """Wraps a ranker that has rank_weighted({term: weight}), such as BM25Ranker.

    rank(query_text) runs the two passes and returns every document as
    [(doc_id, score)], best first, like the other rankers.
    """

    def __init__(self, base, idx, k=10, n_terms=10, weight=0.5):
        self.base, self.idx = base, idx
        self.k, self.n_terms, self.weight = k, n_terms, weight
        self.vectors = DocumentVectors(idx)

    def expanded_query(self, query_text):
        terms = [t for t in self.idx.normalize_query(query_text) if t in self.idx.postings]
        first = self.base.rank_weighted({t: float(c) for t, c in Counter(terms).items()})
        top = [d for d, score in first[:self.k] if score > 0]
        return rocchio_expand(self.idx, terms, top, self.n_terms, self.weight, self.vectors)

    def rank(self, query_text):
        return self.base.rank_weighted(self.expanded_query(query_text))
