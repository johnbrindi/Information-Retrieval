import pytest

from conftest import SAMPLE_DOCS, SAMPLE_QUERIES, SAMPLE_QRELS

from ubasearch.cranfield import load_collection, parse_cranfield, parse_qrels, parse_queries
from ubasearch.index import InvertedIndex
from ubasearch.metrics import average_precision
from ubasearch.ranking import BM25Ranker
from ubasearch.textproc import normalize


def _make_index(docs, stem=True, remove_stop=True):
    """Build an InvertedIndex instance directly so tests work even before Task 2 merges."""
    idx = InvertedIndex(stem=stem, remove_stop=remove_stop)
    for d in docs:
        doc_id = d["id"]
        idx.titles[doc_id] = d.get("T", "")
        idx.texts[doc_id] = d.get("W", "")
        tokens = normalize(
            f"{idx.titles[doc_id]} {idx.texts[doc_id]}",
            stem=stem,
            remove_stop=remove_stop,
        )
        idx.doc_len[doc_id] = len(tokens)
        for pos, term in enumerate(tokens):
            idx.postings.setdefault(term, {}).setdefault(doc_id, []).append(pos)
    return idx


def test_bm25_sample_docs():
    docs = parse_cranfield(SAMPLE_DOCS)
    queries = parse_queries(SAMPLE_QUERIES)
    idx = _make_index(docs, stem=True, remove_stop=True)
    ranker = BM25Ranker(idx, k1=1.2, b=0.75)

    results = ranker.rank(queries[0]["W"])
    assert len(results) == 3
    # Sorted descending by score, ties by doc_id ascending
    assert results == sorted(results, key=lambda item: (-item[1], item[0]))
    # Query 1 shares "high speed" with doc 2 only, and SAMPLE_QRELS judges doc 2
    # relevant for query 1.
    assert results[0][0] == 2
    assert results[0][1] > 0.0
    assert results[1][1] == 0.0 and results[2][1] == 0.0


def test_bm25_negative_idf_floored_at_zero():
    # Term "flow" appears in 2 out of 3 docs (df > N/2), so raw ln((N-df+0.5)/(df+0.5)) < 0
    docs = parse_cranfield(SAMPLE_DOCS)
    idx = _make_index(docs, stem=True, remove_stop=True)
    ranker = BM25Ranker(idx)

    assert ranker.idf["flow"] == 0.0
    results = ranker.rank("flow")
    assert all(score == 0.0 for _, score in results)
    assert [doc_id for doc_id, _ in results] == [1, 2, 3]


def test_bm25_rank_weighted_scales_scores():
    docs = parse_cranfield(SAMPLE_DOCS)
    idx = _make_index(docs, stem=True, remove_stop=True)
    ranker = BM25Ranker(idx)

    base = dict(ranker.rank_weighted({"wing": 1.0}))
    weighted = dict(ranker.rank_weighted({"wing": 2.5}))
    assert abs(weighted[1] - 2.5 * base[1]) < 1e-12


def test_bm25_empty_and_oov_queries():
    docs = parse_cranfield(SAMPLE_DOCS)
    idx = _make_index(docs, stem=True, remove_stop=True)
    ranker = BM25Ranker(idx)

    for q in ["", "the of and", "nonexistentterm"]:
        results = ranker.rank(q)
        assert len(results) == 3
        assert all(score == 0.0 for _, score in results)
        assert [doc_id for doc_id, _ in results] == [1, 2, 3]


def test_bm25_matches_rank_bm25_on_cranfield():
    """Verify our BM25 MAP on Cranfield against rank_bm25.BM25Okapi (TASKS.md Task 5 check)."""
    BM25Okapi = pytest.importorskip("rank_bm25").BM25Okapi   # only for checking, skipped if not installed
    docs, queries, qrels, _ = load_collection()
    doc_ids = [d["id"] for d in docs]

    for stem, expected_our_map, expected_lib_map in [
        (False, 0.291, 0.289),
        (True, 0.314, 0.314),
    ]:
        idx = _make_index(docs, stem=stem, remove_stop=True)
        ranker = BM25Ranker(idx, k1=1.2, b=0.75)

        tokenized_corpus = [
            normalize(f"{d.get('T', '')} {d.get('W', '')}", stem=stem, remove_stop=True)
            for d in docs
        ]
        lib_bm25 = BM25Okapi(tokenized_corpus, k1=1.2, b=0.75)

        our_aps = []
        lib_aps = []
        for q in queries:
            rel = qrels[q["qid"]]
            our_ranking = [doc_id for doc_id, _ in ranker.rank(q["W"])]
            our_aps.append(average_precision(our_ranking, rel))

            q_tokens = normalize(q["W"], stem=stem, remove_stop=True)
            lib_scores = lib_bm25.get_scores(q_tokens)
            lib_ranking = [
                doc_ids[i]
                for i in sorted(range(len(docs)), key=lambda i: (-lib_scores[i], doc_ids[i]))
            ]
            lib_aps.append(average_precision(lib_ranking, rel))

        our_map = sum(our_aps) / len(our_aps)
        lib_map = sum(lib_aps) / len(lib_aps)

        assert abs(our_map - expected_our_map) < 0.005
        assert abs(lib_map - expected_lib_map) < 0.005
        assert abs(our_map - lib_map) < 0.005