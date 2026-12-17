"""Tests for Task 6 metrics, with values worked out by hand."""
import math

import pytest

from ubasearch.metrics import average_precision, ndcg_at_k, precision_at_k


def test_precision_at_k_counts_hits_in_top_k():
    ranking = [5, 9, 7, 1, 2, 3, 4, 6, 8, 10, 11]
    relevant = {5, 7, 11}            # 5 and 7 are in the top 10, 11 is not
    assert precision_at_k(ranking, relevant, k=10) == pytest.approx(0.2)
    assert precision_at_k(ranking, relevant, k=3) == pytest.approx(2 / 3)


def test_precision_divides_by_k_for_a_short_ranking():
    assert precision_at_k([1, 2], {1, 2}, k=10) == pytest.approx(0.2)


def test_precision_with_nothing_relevant_is_zero():
    assert precision_at_k([1, 2, 3], set(), k=3) == 0.0


def test_average_precision_hits_at_1_3_6():
    # (1/1 + 2/3 + 3/6) / 3
    ranking = [1, 0, 2, 0, 0, 3, 0]
    assert average_precision(ranking, {1, 2, 3}) == pytest.approx((1 + 2 / 3 + 0.5) / 3)


def test_ndcg_perfect_ranking_is_one():
    gains = {1: 4, 2: 3, 3: 1}
    assert ndcg_at_k([1, 2, 3, 9], gains, k=10) == pytest.approx(1.0)


def test_ndcg_by_hand():
    # gains: doc 1 -> 3, doc 2 -> 1. We rank [2, 9, 1].
    # DCG   = 1/log2(2) + 0/log2(3) + 3/log2(4) = 1 + 0 + 1.5 = 2.5
    # ideal = 3/log2(2) + 1/log2(3) = 3 + 0.6309 = 3.6309
    gains = {1: 3, 2: 1}
    expected = 2.5 / (3 + 1 / math.log2(3))
    assert ndcg_at_k([2, 9, 1], gains, k=10) == pytest.approx(expected)


def test_ndcg_with_no_judged_documents_is_zero():
    assert ndcg_at_k([1, 2, 3], {}, k=10) == 0.0


def test_ndcg_only_looks_at_the_top_k():
    gains = {1: 4}
    assert ndcg_at_k([9, 8, 1], gains, k=2) == 0.0
