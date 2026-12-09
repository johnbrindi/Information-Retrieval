from conftest import SAMPLE_DOCS, SAMPLE_QUERIES, SAMPLE_QRELS
from ubasearch.cranfield import load_collection, parse_cranfield, parse_queries, parse_qrels, parse_graded_qrels


def test_parse_docs():
    docs = parse_cranfield(SAMPLE_DOCS)
    assert len(docs) == 3
    assert docs[2]["T"] == "the boundary layer in simple shear flow past a flat plate"


def test_query_numbering_uses_file_position():
    qs = parse_queries(SAMPLE_QUERIES)
    assert [(q["id"], q["qid"]) for q in qs] == [(1, 1), (2, 2), (4, 3)]


def test_qrels():
    assert dict(parse_qrels(SAMPLE_QRELS)) == {1: {2}, 2: {1}, 3: {2, 3}}
    assert parse_graded_qrels(SAMPLE_QRELS)[3] == {3: 4, 2: 3}


def test_real_collection():
    docs, queries, qrels, graded = load_collection()
    assert len(docs) == 1400
    assert len(queries) == 225
    assert len(qrels) == 225
    assert [d["id"] for d in docs if not d["W"]] == [471, 995]
