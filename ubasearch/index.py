"""M2 - Positional inverted index (Lectures 2, 3, 5). Task 2 in TASKS.md.

Agreed structure:  self.postings[term] = {doc_id: [positions]}

Postings are sorted by docID (Lecture 2): documents are added in increasing id
order, so each term's {doc_id: positions} dict iterates in docID order and each
position list ascends. Merge-based AND / OR / NOT (M3) can rely on this.

Term frequency of a term in a document is the length of its position list;
document frequency is the number of documents in its postings. Document
lengths are stored so M4 (tf-idf, BM25) never has to re-scan the collection.

Positions start at 0 and count tokens AFTER text processing. Title and
abstract form ONE token stream (title first), so positions run on from the
title into the abstract.

Phrase search (M3): build the index with remove_stop=False. Dropping stop
words closes the gaps between positions, so "past a flat plate" would look
like "past flat plate" in the default index.

Run `python -m scripts.build_index` (or `python -m ubasearch.index`) from the
repository root to build, save, reload and verify the four indexes the project
needs (default, phrase, nostem, raw) and print their statistics.
"""
import json
import sys
from pathlib import Path

from .textproc import normalize

INDEX_DIR = Path(__file__).resolve().parent.parent / "index"

# name -> build options
CONFIGS = {
    "default": {"stem": True, "remove_stop": True},    # ranking (M4), Boolean (M3)
    "phrase": {"stem": True, "remove_stop": False},    # phrase queries (M3)
    "nostem": {"stem": False, "remove_stop": True},    # with/without stemming (M5)
    "raw": {"stem": False, "remove_stop": False},      # first row of the report's index table
}


class InvertedIndex:
    def __init__(self, stem=True, remove_stop=True):
        self.stem = stem                 # queries must be normalized with
        self.remove_stop = remove_stop   # these same two switches
        self.postings = {}   # term -> {doc_id: [positions]}
        self.doc_len = {}    # doc_id -> number of terms (0 for the empty docs 471 and 995)
        self.titles = {}     # doc_id -> title (for display)
        self.texts = {}      # doc_id -> abstract (for snippets)

    # ---- building ----------------------------------------------------
    @classmethod
    def build(cls, docs, stem=True, remove_stop=True):
        """Task 2: build the index from parsed Cranfield docs (title + abstract)."""
        index = cls(stem=stem, remove_stop=remove_stop)
        for doc in sorted(docs, key=lambda d: d["id"]):   # keeps postings sorted by docID
            index._add_document(doc)
        return index

    def _add_document(self, doc):
        doc_id = doc["id"]
        if doc_id in self.doc_len:
            raise ValueError(f"document {doc_id} appears twice in the collection")
        title, abstract = doc.get("T", ""), doc.get("W", "")
        self.titles[doc_id] = title
        self.texts[doc_id] = abstract
        tokens = self.normalize_query(title + " " + abstract)
        self.doc_len[doc_id] = len(tokens)   # also set for empty documents
        for position, term in enumerate(tokens):
            self.postings.setdefault(term, {}).setdefault(doc_id, []).append(position)

    # ---- access for the other tasks ---------------------------------
    def normalize_query(self, text):
        """Process text exactly as this index's documents were processed."""
        return normalize(text, stem=self.stem, remove_stop=self.remove_stop)

    def get_postings(self, term):
        """{doc_id: [positions]} for `term`, or {} if it is not in the index."""
        return self.postings.get(term, {})

    def tf(self, term, doc_id):
        """Raw term frequency of `term` in document `doc_id` (0 if absent)."""
        return len(self.postings.get(term, {}).get(doc_id, ()))

    def df(self, term):
        """Number of documents containing `term`."""
        return len(self.postings.get(term, ()))

    @property
    def N(self):
        """Number of documents, including the empty records 471 and 995."""
        return len(self.doc_len)

    @property
    def avgdl(self):
        """Average processed document length (Lave in BM25)."""
        return sum(self.doc_len.values()) / self.N if self.N else 0.0

    def doc_ids(self):
        """All document ids in increasing order."""
        return sorted(self.doc_len)

    # ---- saving and loading -----------------------------------------
    def _postings_json(self):
        return json.dumps(dict(sorted(self.postings.items())), separators=(",", ":"))

    def _to_json(self):
        # Built by hand so the (large) postings string is produced only once.
        parts = {
            "config": {"stem": self.stem, "remove_stop": self.remove_stop},
            "doc_len": self.doc_len,
            "titles": self.titles,
            "texts": self.texts,
        }
        body = json.dumps(parts, separators=(",", ":"), ensure_ascii=False)
        return body[:-1] + ',"postings":' + self._postings_json() + "}"

    def save(self, path):
        """Task 2: write the whole index (postings, lengths, titles, texts) as JSON."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self._to_json(), encoding="utf-8")

    @classmethod
    def load(cls, path):
        """Task 2. JSON turns integer keys into strings, so doc ids are
        converted back to int here."""
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        index = cls(**data["config"])
        index.doc_len = {int(d): n for d, n in data["doc_len"].items()}
        index.titles = {int(d): t for d, t in data["titles"].items()}
        index.texts = {int(d): t for d, t in data["texts"].items()}
        index.postings = {
            term: {int(d): positions for d, positions in docs.items()}
            for term, docs in data["postings"].items()
        }
        return index

    # ---- statistics for the report ----------------------------------
    def stats(self):
        """Task 2: dict with vocabulary_size, num_postings, total_tokens, avg_doc_len, size_bytes.

        Also num_docs and the term with the highest document frequency
        (highest_df_term, highest_df).

        size_bytes is the size of the saved file (postings, lengths, titles and
        abstracts); postings_size_bytes is the postings alone, i.e. the index
        proper. Both are computed from the JSON text, so they match what
        save() writes and no file needs to exist yet.
        """
        num_docs = len(self.doc_len)
        total_tokens = sum(self.doc_len.values())
        top_term, top_df = max(
            ((term, len(docs)) for term, docs in self.postings.items()),
            key=lambda pair: pair[1],
            default=("", 0),
        )
        return {
            "num_docs": num_docs,
            "vocabulary_size": len(self.postings),
            "num_postings": sum(len(docs) for docs in self.postings.values()),
            "total_tokens": total_tokens,
            "avg_doc_len": total_tokens / num_docs if num_docs else 0.0,
            "highest_df_term": top_term,
            "highest_df": top_df,
            "size_bytes": len(self._to_json().encode("utf-8")),
            "postings_size_bytes": len(self._postings_json().encode("utf-8")),
        }

    def __eq__(self, other):
        return (
            isinstance(other, InvertedIndex)
            and (self.stem, self.remove_stop) == (other.stem, other.remove_stop)
            and self.postings == other.postings
            and self.doc_len == other.doc_len
            and self.titles == other.titles
            and self.texts == other.texts
        )


def index_path(name, index_dir=INDEX_DIR):
    return Path(index_dir) / f"index_{name}.json"


def build_all(docs, index_dir=INDEX_DIR):
    """Build, save, reload and verify every variant. Returns {name: index}."""
    indexes = {}
    for name, options in CONFIGS.items():
        built = InvertedIndex.build(docs, **options)
        built.save(index_path(name, index_dir))
        reloaded = InvertedIndex.load(index_path(name, index_dir))
        if reloaded != built:
            raise RuntimeError(f"reloaded '{name}' index differs from the one built")
        indexes[name] = reloaded
    return indexes


def load_index(name, index_dir=INDEX_DIR):
    """Load a saved index by name ("default", "phrase", "nostem" or "raw").

    If the file does not exist yet, every index is built and saved first, so
    the ranking, evaluation and interface code never has to build one itself.
    """
    if name not in CONFIGS:
        raise ValueError(f"unknown index '{name}', expected one of {list(CONFIGS)}")
    path = index_path(name, index_dir)
    if not path.exists():
        from .cranfield import load_collection
        build_all(load_collection()[0], index_dir)
    return InvertedIndex.load(path)


def print_stats(indexes):
    """Print the statistics of every index, as reported in the report."""
    for name, index in indexes.items():
        print(f"[{name}]  stem={index.stem}  remove_stop={index.remove_stop}")
        for key, value in index.stats().items():
            if isinstance(value, float):
                shown = f"{value:.2f}"
            elif isinstance(value, int):
                shown = f"{value:,}"
            else:
                shown = str(value)
            print(f"    {key:<22}{shown}")
        print()


def main():
    from .cranfield import load_collection

    docs = load_collection()[0]
    print(f"Parsed {len(docs)} documents. Building indexes...\n")
    print_stats(build_all(docs))
    print(f"Indexes saved in {INDEX_DIR}")


if __name__ == "__main__":
    sys.exit(main())
