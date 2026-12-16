"""Tests for Task 2, the positional inverted index."""
import pytest

from conftest import SAMPLE_DOCS
from ubasearch.cranfield import load_collection, parse_cranfield
from ubasearch.index import InvertedIndex


def sample_index(**options):
    return InvertedIndex.build(parse_cranfield(SAMPLE_DOCS), **options)


def test_positions_and_frequencies():
    idx = sample_index(stem=True, remove_stop=True)
    assert list(idx.get_postings("slipstream")) == [1]
    assert idx.tf("slipstream", 1) == 3        # once in the title, twice in the abstract
    assert idx.df("plate") == 2
    assert idx.N == 3
    assert idx.avgdl == sum(idx.doc_len.values()) / 3


def test_phrase_index_keeps_stop_word_positions():
    idx = sample_index(stem=False, remove_stop=False)
    flat, plate = idx.get_postings("flat")[3], idx.get_postings("plate")[3]
    assert any(p + 1 in plate for p in flat)


def test_save_and_reload_gives_the_same_index(tmp_path):
    idx = sample_index()
    idx.save(tmp_path / "idx.json")
    assert InvertedIndex.load(tmp_path / "idx.json") == idx


@pytest.fixture(scope="module")
def docs():
    return load_collection()[0]


@pytest.mark.parametrize("stem, remove_stop, vocabulary, postings, tokens", [
    (False, False, 7467, 122680, 242776),   # lecturer's guide, Table G.2
    (False, True, 7348, 92608, 143833),
    (True, True, 4706, 86562, 143833),
])
def test_statistics_match_the_guide(docs, stem, remove_stop, vocabulary, postings, tokens):
    s = InvertedIndex.build(docs, stem=stem, remove_stop=remove_stop).stats()
    assert (s["vocabulary_size"], s["num_postings"], s["total_tokens"]) == (vocabulary, postings, tokens)
    assert s["num_docs"] == 1400
