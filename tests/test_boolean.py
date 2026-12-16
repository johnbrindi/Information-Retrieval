import re

import pytest
from collections import defaultdict

from conftest import SAMPLE_DOCS
from ubasearch.boolean import (
    and_not,
    boolean_search,
    intersect,
    phrase_search,
    union,
)
from ubasearch.cranfield import parse_cranfield
from ubasearch.cranfield import load_collection
from ubasearch.index import InvertedIndex


def _build_sample_index():
    """Build a minimal positional InvertedIndex over SAMPLE_DOCS without requiring Tasks 1/2."""
    docs = parse_cranfield(SAMPLE_DOCS)
    idx = InvertedIndex(stem=False)
    for doc in docs:
        doc_id = doc["id"]
        text = f"{doc.get('T', '')} {doc.get('W', '')}"
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        idx.doc_len[doc_id] = len(tokens)
        idx.remove_stop = False
        idx.titles[doc_id] = doc.get("T", "")
        idx.texts[doc_id] = doc.get("W", "")
        positions_by_term = defaultdict(list)
        for pos, term in enumerate(tokens):
            positions_by_term[term].append(pos)
        for term, positions in positions_by_term.items():
            idx.postings.setdefault(term, {})[doc_id] = positions
    return idx


def test_intersect():
    assert intersect([1, 2, 4, 5], [2, 3, 5, 6]) == [2, 5]
    assert intersect([], [1, 2]) == []
    assert intersect([1, 3], [2, 4]) == []


def test_union():
    assert union([1, 3, 5], [2, 3, 4]) == [1, 2, 3, 4, 5]
    assert union([], [1, 2]) == [1, 2]
    assert union([1, 2], []) == [1, 2]


def test_and_not():
    assert and_not([1, 2, 3, 4], [2, 4, 5]) == [1, 3]
    assert and_not([1, 2], []) == [1, 2]
    assert and_not([], [1, 2]) == []


def test_phrase_search_on_sample():
    idx = _build_sample_index()
    assert phrase_search(idx, '"flat plate"') == [2, 3]
    assert phrase_search(idx, '"plate flat"') == []
    assert phrase_search(idx, '"simple shear flow past a flat plate"') == [2, 3]
    assert phrase_search(idx, '"slipstream"') == [1]
    assert phrase_search(idx, '"nonexistent phrase"') == []


def test_boolean_search_on_sample():
    idx = _build_sample_index()
    assert boolean_search(idx, "plate AND NOT viscosity") == [3]
    assert boolean_search(idx, "wing OR viscosity") == [1, 2]
    assert boolean_search(idx, "wing OR plate AND NOT viscosity") == [1, 3]
    assert boolean_search(idx, "NOT plate") == [1]
    assert boolean_search(idx, "(wing OR viscosity) AND NOT slipstream") == [2]
    assert boolean_search(idx, '"flat plate" AND NOT viscosity') == [3]
    assert boolean_search(idx, '"flat plate" OR slipstream') == [1, 2, 3]
    assert boolean_search(idx, "") == []


# Lecturer's guide, Table G.3: counts on the plain pipeline (no stop-word
# removal, no stemming).
GUIDE_COUNTS = [
    ("boundary", 458), ("layer", 397), ("boundary AND layer", 358),
    ("boundary OR layer", 497), ("boundary AND NOT layer", 100),
    ('"heat transfer"', 180), ("heat AND transfer", 183),
    ("supersonic OR hypersonic", 408), ("NOT flow", 698),
    ('"boundary layer"', 352), ('"mach number"', 300),
    ('"boundary layer" AND NOT laminar', 173),
]


@pytest.fixture(scope="module")
def raw_index():
    return InvertedIndex.build(load_collection()[0], stem=False, remove_stop=False)


@pytest.mark.parametrize("query, expected", GUIDE_COUNTS)
def test_counts_match_the_guide(raw_index, query, expected):
    assert len(boolean_search(raw_index, query)) == expected


def test_first_heat_transfer_documents(raw_index):
    assert phrase_search(raw_index, '"heat transfer"')[:5] == [12, 21, 22, 23, 24]
