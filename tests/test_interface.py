"""Tests for Task 8: snippets and the search engine behind the interface."""
from conftest import SAMPLE_DOCS
from ubasearch.cranfield import parse_cranfield
from ubasearch.engine import SearchEngine, check_boolean_syntax
from ubasearch.index import InvertedIndex
from ubasearch.snippets import make_snippet

TEXT = ("the boundary-layer equations are presented for steady incompressible flow "
        "with no pressure gradient and the layers are studied in detail")


def test_snippet_marks_query_words_including_other_forms():
    s = make_snippet(TEXT, ["layer", "pressure"])
    assert "[pressure]" in s
    assert "[boundary-layer]" in s


def test_snippet_window_and_ellipses():
    long_text = " ".join(f"w{i}" for i in range(100)) + " target " + " ".join(f"v{i}" for i in range(100))
    s = make_snippet(long_text, ["target"], width=11)
    assert s.startswith("... ") and s.endswith(" ...")
    assert "[target]" in s and len(s.split()) == 13


def test_snippet_without_match_or_text():
    assert make_snippet("short abstract here", ["xyz"]) == "short abstract here"
    assert make_snippet("", ["wing"]) == ""


def test_boolean_syntax_messages():
    assert check_boolean_syntax("wing AND lift") == ""
    assert check_boolean_syntax('"boundary layer" AND NOT (laminar OR heat)') == ""
    assert "ends with 'AND'" in check_boolean_syntax("wing AND")
    assert "quote" in check_boolean_syntax('"boundary layer')
    assert "not closed" in check_boolean_syntax("(wing OR lift")
    assert "left" in check_boolean_syntax("OR wing")


def engine():
    docs = parse_cranfield(SAMPLE_DOCS)
    return SearchEngine(InvertedIndex.build(docs, stem=True, remove_stop=True),
                        InvertedIndex.build(docs, stem=True, remove_stop=False))


def test_ranked_and_boolean_search():
    e = engine()
    ranked = e.search("wing slipstream")
    assert ranked.mode == "ranked" and ranked.hits[0].doc_id == 1
    boolean = e.search('"flat plate" AND NOT viscosity')
    assert boolean.mode == "boolean" and [h.doc_id for h in boolean.hits] == [3]


def test_problems_give_messages_not_errors():
    e = engine()
    assert e.search("   ").message == "Please type a query."
    assert e.search("xyzzy").message.startswith("None of the query words")
    assert "xyzzy" in e.search("wing xyzzy").unknown_terms
    assert e.search("wing AND").message.startswith("The query ends with")
    assert e.search("the of").message.startswith("The query has only very common words")
