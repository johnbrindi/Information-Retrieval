"""Tests for Task 6, the evaluation measures, with values worked out by hand."""
import math
import runpy
from pathlib import Path

from ubasearch.metrics import average_precision, dcg, ndcg_at_k, precision_at_k

RANKING = [3, 7, 1, 9, 4]            # documents in rank order
RELEVANT = {3, 1, 8}                 # 8 is relevant but never retrieved


def test_precision_at_k():
    assert precision_at_k(RANKING, RELEVANT, k=1) == 1.0
    assert precision_at_k(RANKING, RELEVANT, k=4) == 0.5
    assert precision_at_k(RANKING, RELEVANT, k=10) == 0.2      # 2 hits in the top 10
    assert precision_at_k([], RELEVANT, k=10) == 0.0


def test_average_precision():
    # hits at ranks 1 and 3: (1/1 + 2/3) / 3 relevant documents
    assert math.isclose(average_precision(RANKING, RELEVANT), (1 + 2 / 3) / 3)
    assert average_precision(RANKING, set()) == 0.0


def test_ndcg_by_hand():
    gains = {3: 2, 1: 4, 8: 3}                    # codes 3, 1, 2
    actual = 2 / math.log2(2) + 4 / math.log2(4)  # doc 3 at rank 1, doc 1 at rank 3
    ideal = 4 / math.log2(2) + 3 / math.log2(3) + 2 / math.log2(4)
    assert math.isclose(dcg([2, 0, 4]), actual)
    assert math.isclose(ndcg_at_k(RANKING, gains, k=10), actual / ideal)
    assert ndcg_at_k([1, 8, 3], gains, k=3) == 1.0
    assert ndcg_at_k(RANKING, {}, k=10) == 0.0


def test_same_values_as_the_lecturers_starter():
    starter = runpy.run_path(str(Path(__file__).resolve().parent.parent / "data" / "starter.py"))
    judgments = {3: 3, 1: 1, 8: 2, 9: -1}         # codes, as in cranqrel
    gains = {d: 5 - c for d, c in judgments.items() if 1 <= c <= 4}
    assert math.isclose(ndcg_at_k(RANKING, gains), starter["ndcg_at_k"](RANKING, judgments))
    assert math.isclose(precision_at_k(RANKING, RELEVANT), starter["precision_at_k"](RANKING, RELEVANT))
