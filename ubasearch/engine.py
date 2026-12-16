"""The search engine behind the command line and the web page. Task 8 in TASKS.md.

SearchEngine loads the saved indexes once and answers queries in three modes:

- ranked:  BM25 over the "default" index (stop words removed, Porter stemming),
           optionally with Rocchio feedback; tf-idf is used if BM25 is not
           available yet.
- boolean: AND, OR, NOT, brackets and "quoted phrases" over the "phrase" index
           (Porter stemming, stop words kept so phrase positions are exact).
- auto:    boolean if the query contains an operator or a quote, else ranked.

Every problem with a query (empty, unknown words, broken Boolean syntax)
comes back as a message in the result, never as an exception.
"""
import time
from dataclasses import dataclass, field

from .boolean import _tokenize_boolean_query, boolean_search
from .feedback import RocchioRanker
from .index import load_index
from .ranking import BM25Ranker, TfIdfRanker
from .snippets import NO_TITLE

OPERATORS = ("AND", "OR", "NOT")


@dataclass
class Hit:
    rank: int
    doc_id: int
    title: str
    text: str
    score: float | None      # None for Boolean results, which are not ranked


@dataclass
class SearchResult:
    query: str
    mode: str                # "ranked", "ranked + feedback" or "boolean"
    model: str               # e.g. "BM25" or "Boolean (phrase index)"
    hits: list = field(default_factory=list)
    total: int = 0           # number of matching documents
    seconds: float = 0.0
    message: str = ""        # an error or a note for the user
    unknown_terms: list = field(default_factory=list)


def check_boolean_syntax(query):
    """Return an error message for a malformed Boolean query, or "" if it is fine."""
    if query.count('"') % 2:
        return 'A quote is not closed: phrases need a quote at both ends, e.g. "boundary layer".'
    depth, previous = 0, None          # previous token kind: None, "operand", "AND", "OR", "NOT", "("
    for kind, value in _tokenize_boolean_query(query):
        if kind == "(":                # "wing (lift OR drag)" means wing AND (...)
            depth += 1
            previous = "("
        elif kind in ("TERM", "PHRASE"):
            previous = "operand"
        elif kind == ")":
            if depth == 0:
                return "A closing bracket ')' has no matching '('."
            if previous != "operand":
                return "Brackets cannot be empty or end with an operator."
            depth -= 1
            previous = "operand"
        elif kind in ("AND", "OR"):
            if previous != "operand":
                return f"'{kind}' needs a word or phrase on its left."
            previous = kind
        elif kind == "NOT":
            if previous == "NOT":
                return "'NOT NOT' is not allowed."
            previous = "NOT"
    if depth:
        return "A bracket '(' is not closed."
    if previous in OPERATORS:
        return f"The query ends with '{previous}': add a word or phrase after it."
    return ""


class SearchEngine:
    def __init__(self, ranking_index=None, boolean_index=None, feedback=False):
        self.ranking_index = ranking_index or load_index("default")
        self.boolean_index = boolean_index or load_index("phrase")
        self.ranker, self.model = self._choose_ranker()
        self.rocchio = None
        if self.model == "BM25":
            self.rocchio = RocchioRanker(self.ranker, self.ranking_index)
        self.feedback = feedback and self.rocchio is not None

    def _choose_ranker(self):
        """BM25 (Task 5) if it is implemented, otherwise tf-idf (Task 4)."""
        bm25 = BM25Ranker(self.ranking_index)
        try:
            bm25.rank("flow")
            return bm25, "BM25"
        except NotImplementedError:
            return TfIdfRanker(self.ranking_index), "tf-idf"

    @property
    def feedback_available(self):
        return self.rocchio is not None

    @staticmethod
    def detect_mode(query):
        return "boolean" if '"' in query or any(w in OPERATORS for w in query.replace("(", " ").replace(")", " ").split()) else "ranked"

    def search(self, query, mode="auto", k=10, feedback=None):
        """Answer `query`. feedback=None uses the engine's setting; True/False overrides it
        for this query only (the web page uses this, so visitors do not share a setting)."""
        use_feedback = self.feedback if feedback is None else (feedback and self.rocchio is not None)
        query = query.strip()
        if mode == "auto":
            mode = self.detect_mode(query)
        if not query:
            return SearchResult(query, mode, "", message="Please type a query.")
        start = time.perf_counter()
        result = self._boolean(query, k) if mode == "boolean" else self._ranked(query, k, use_feedback)
        result.seconds = time.perf_counter() - start
        return result

    def _unknown(self, idx, text):
        words = text.replace('"', " ").replace("(", " ").replace(")", " ").split()
        return [w for w in words if w not in OPERATORS
                and idx.normalize_query(w) and not all(t in idx.postings for t in idx.normalize_query(w))]

    def _hits(self, idx, ranked_ids, k):
        return [Hit(r, d, idx.titles.get(d) or NO_TITLE, idx.texts.get(d, ""), s)
                for r, (d, s) in enumerate(ranked_ids[:k], start=1)]

    def _ranked(self, query, k, feedback):
        idx = self.ranking_index
        mode = "ranked + feedback" if feedback else "ranked"
        result = SearchResult(query, mode, self.model + (" + Rocchio" if feedback else ""))
        result.unknown_terms = self._unknown(idx, query)
        if not [t for t in idx.normalize_query(query) if t in idx.postings]:
            result.message = "None of the query words are in the collection." if idx.normalize_query(query) \
                else "The query has only very common words (like 'the' or 'of'); add a content word."
            return result
        ranker = self.rocchio if feedback else self.ranker
        matching = [(d, s) for d, s in ranker.rank(query) if s > 0]
        result.total = len(matching)
        result.hits = self._hits(idx, matching, k)
        return result

    def _boolean(self, query, k):
        idx = self.boolean_index
        result = SearchResult(query, "boolean", "Boolean (phrase index)")
        error = check_boolean_syntax(query)
        if error:
            result.message = error
            return result
        if any(w in ("and", "or", "not") for w in query.split()):
            result.message = "Note: operators must be in capitals (AND, OR, NOT); lower-case ones are searched as words."
        result.unknown_terms = self._unknown(idx, query)
        doc_ids = boolean_search(idx, query)
        result.total = len(doc_ids)
        result.hits = self._hits(idx, [(d, None) for d in doc_ids], k)
        if not doc_ids and not result.message:
            result.message = "No documents match this Boolean query."
        return result
