"""Tests for Task 7, Rocchio pseudo-relevance feedback."""
from conftest import SAMPLE_DOCS
from ubasearch.cranfield import parse_cranfield
from ubasearch.feedback import RocchioRanker, rocchio_expand
from ubasearch.index import InvertedIndex


def sample_index():
    return InvertedIndex.build(parse_cranfield(SAMPLE_DOCS), stem=True, remove_stop=True)


def test_query_terms_keep_weight_one_and_new_terms_get_the_feedback_weight():
    idx = sample_index()
    expanded = rocchio_expand(idx, ["wing"], [1], n_terms=3, weight=0.5)
    assert expanded["wing"] == 1.0
    assert len(expanded) == 4
    assert all(w == 0.5 for t, w in expanded.items() if t != "wing")
    assert "slipstream" in expanded          # the strongest term of document 1


def test_no_feedback_documents_leaves_the_query_unchanged():
    assert rocchio_expand(sample_index(), ["wing", "wing"], []) == {"wing": 2.0}


class OverlapRanker:
    """A tiny stand-in for BM25Ranker: score = sum of weights of matching terms."""

    def __init__(self, idx):
        self.idx = idx

    def rank_weighted(self, weights):
        scores = {d: 0.0 for d in self.idx.doc_ids()}
        for term, w in weights.items():
            for d in self.idx.postings.get(term, {}):
                scores[d] += w
        return sorted(scores.items(), key=lambda x: (-x[1], x[0]))


def test_rocchio_ranker_runs_two_passes_and_returns_every_document():
    idx = sample_index()
    ranking = RocchioRanker(OverlapRanker(idx), idx, k=1, n_terms=5).rank("wing")
    assert ranking[0][0] == 1
    assert len(ranking) == 3
