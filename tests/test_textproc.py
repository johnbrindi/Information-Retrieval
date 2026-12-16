from conftest import SAMPLE_DOCS, SAMPLE_QUERIES
from ubasearch.cranfield import load_collection, parse_cranfield, parse_queries
from ubasearch.textproc import STOPWORDS, normalize, stem_word, tokenize

# Group decision: index the title and the abstract together.
text_of = lambda d: d.get("T", "") + " " + d.get("W", "")


def test_tokenize_lowercases_and_splits_on_punctuation():
    assert tokenize("Heat Transfer, 1958.") == ["heat", "transfer", "1958"]
    assert tokenize("boundary-layer") == ["boundary", "layer"]
    assert tokenize("aren't") == ["aren", "t"]
    assert tokenize("") == []


def test_stopwords_loaded():
    assert len(STOPWORDS) == 198
    assert "the" in STOPWORDS and "of" in STOPWORDS
    # "must" is not a stop word, which is why it survives in query 1.
    assert "must" not in STOPWORDS


def test_normalize_switches():
    text = "the boundary layer in simple shear flow"
    assert normalize(text, stem=False, remove_stop=False) == ["the", "boundary", "layer", "in", "simple", "shear", "flow"]
    assert normalize(text, stem=False, remove_stop=True) == ["boundary", "layer", "simple", "shear", "flow"]
    assert normalize(text, stem=True, remove_stop=True) == ["boundari", "layer", "simpl", "shear", "flow"]
    # Defaults are stem=True, remove_stop=True.
    assert normalize(text) == ["boundari", "layer", "simpl", "shear", "flow"]


def test_stem_word_is_cached_and_consistent():
    assert stem_word("investigation") == "investig"
    assert stem_word("investigation") == "investig"
    assert stem_word("aeroelastic") == "aeroelast"


def test_sample_documents_and_queries():
    docs = parse_cranfield(SAMPLE_DOCS)
    assert normalize(text_of(docs[0]))[:5] == ["experiment", "investig", "aerodynam", "wing", "slipstream"]
    queries = parse_queries(SAMPLE_QUERIES)
    assert normalize(queries[0]["W"]) == "similar law must obey construct aeroelast model heat high speed aircraft".split()


# The three checks in TASKS.md, Task 1.
def test_real_query_1():
    _, queries, _, _ = load_collection()
    assert " ".join(normalize(queries[0]["W"])) == "similar law must obey construct aeroelast model heat high speed aircraft"


def test_real_document_1():
    docs, _, _, _ = load_collection()
    assert normalize(text_of(docs[0]))[:5] == ["experiment", "investig", "aerodynam", "wing", "slipstream"]


def test_total_token_counts():
    docs, _, _, _ = load_collection()
    assert sum(len(tokenize(text_of(d))) for d in docs) == 242776
    assert sum(len(normalize(text_of(d), stem=False)) for d in docs) == 143833


def test_empty_documents_produce_no_tokens():
    docs, _, _, _ = load_collection()
    empty = [d for d in docs if d["id"] in (471, 995)]
    assert [normalize(text_of(d)) for d in empty] == [[], []]
