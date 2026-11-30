"""M2 - Positional inverted index (Lectures 2, 3, 5). Tasks: T3, T4 in TASKS.md.

Agreed structure:  self.postings[term] = {doc_id: [positions]}
"""


class InvertedIndex:
    def __init__(self, stem=True):
        self.stem = stem
        self.postings = {}   # term -> {doc_id: [positions]}
        self.doc_len = {}    # doc_id -> number of terms
        self.titles = {}     # doc_id -> title (for display)
        self.texts = {}      # doc_id -> abstract (for snippets)

    @classmethod
    def build(cls, docs, stem=True):
        """T3: build the index from parsed Cranfield docs (title + abstract)."""
        raise NotImplementedError("T3")

    def save(self, path):
        """T4"""
        raise NotImplementedError("T4")

    @classmethod
    def load(cls, path):
        """T4"""
        raise NotImplementedError("T4")

    def stats(self):
        """T4: dict with vocabulary_size, num_postings, total_tokens, avg_doc_len, size_bytes."""
        raise NotImplementedError("T4")
