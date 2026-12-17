"""Tests for scripts/evaluate.py: the scoring loop, with a fake ranker."""
import pytest

from scripts.evaluate import evaluate_ranker, format_table

QUERIES = [{"qid": 1, "W": "wing"}, {"qid": 2, "W": "shock"}]
QRELS = {1: {10, 11}, 2: {20}}
GRADED = {1: {10: 4, 11: 1}, 2: {20: 3}}


def perfect_ranker(query_text):
    order = {"wing": [10, 11, 99], "shock": [20, 98, 99]}[query_text]
    return [(d, 1.0) for d in order]


def test_perfect_ranker_scores_one_everywhere_except_p10():
    averages, per_query = evaluate_ranker(perfect_ranker, QUERIES, QRELS, GRADED)
    assert averages["MAP"] == pytest.approx(1.0)
    assert averages["nDCG@10"] == pytest.approx(1.0)
    # P@10: query 1 has 2 hits, query 2 has 1 hit, both divided by 10
    assert averages["P@10"] == pytest.approx((0.2 + 0.1) / 2)
    assert set(per_query) == {1, 2}


def test_queries_are_joined_on_qid_not_on_id():
    queries = [{"id": 7, "qid": 1, "W": "wing"}, {"id": 9, "qid": 2, "W": "shock"}]
    averages, _ = evaluate_ranker(perfect_ranker, queries, QRELS, GRADED)
    assert averages["MAP"] == pytest.approx(1.0)


def test_format_table_has_a_row_per_configuration():
    table = format_table([("BM25 (stemmed)", {"P@10": 0.2381, "MAP": 0.3142, "nDCG@10": 0.3721})])
    assert "| BM25 (stemmed) | 0.238 | 0.314 | 0.372 |" in table
