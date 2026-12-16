"""Tests for Task 4 (tf-idf with cosine)."""
import math

from conftest import SAMPLE_DOCS
from ubasearch.cranfield import parse_cranfield
from ubasearch.index import InvertedIndex
from ubasearch.ranking import TfIdfRanker


def sample_index():
    return InvertedIndex.build(parse_cranfield(SAMPLE_DOCS), stem=True, remove_stop=True)


def test_tfidf_returns_every_document_best_first():
    ranking = TfIdfRanker(sample_index()).rank("boundary layer flat plate")
    assert [d for d, _ in ranking][0] == 3
    assert len(ranking) == 3
    scores = [s for _, s in ranking]
    assert scores == sorted(scores, reverse=True)


def test_tfidf_finds_the_wing_document():
    assert TfIdfRanker(sample_index()).rank("wing slipstream")[0][0] == 1


def test_tfidf_scores_are_cosines():
    for _, score in TfIdfRanker(sample_index()).rank("flat plate shear flow"):
        assert 0.0 <= score <= 1.0 + 1e-9


def test_unknown_words_give_zero_scores_not_errors():
    ranking = TfIdfRanker(sample_index()).rank("xyzzy")
    assert [s for _, s in ranking] == [0.0, 0.0, 0.0]
    assert [d for d, _ in ranking] == [1, 2, 3]       # ties ordered by doc number


def test_weight_formula_by_hand():
    idx = sample_index()
    ranker = TfIdfRanker(idx)
    # "slipstream" occurs 3 times in doc 1 and in no other document: df = 1, N = 3
    assert math.isclose(ranker.query_vector("slipstream")["slipstream"], math.log10(3))
