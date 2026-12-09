"""M2 - Positional inverted index (Lectures 2, 3, 5). Task 2 in TASKS.md.

Agreed structure:  self.postings[term] = {doc_id: [positions]}
"""


class InvertedIndex:
    def __init__(self, stem=True, remove_stop=True):
        self.stem = stem                 # queries must be normalized with
        self.remove_stop = remove_stop   # these same two switches
        self.postings = {}   # term -> {doc_id: [positions]}
        self.doc_len = {}    # doc_id -> number of terms (0 for the empty docs 471 and 995)
        self.titles = {}     # doc_id -> title (for display)
        self.texts = {}      # doc_id -> abstract (for snippets)

    @classmethod
    def build(cls, docs, stem=True, remove_stop=True):
        """Task 2: build the index from parsed Cranfield docs (title + abstract)."""
        raise NotImplementedError("Task 2")

    def save(self, path):
        """Task 2"""
        raise NotImplementedError("Task 2")

    @classmethod
    def load(cls, path):
        """Task 2"""
        raise NotImplementedError("Task 2")

    def stats(self):
        """Task 2: dict with vocabulary_size, num_postings, total_tokens, avg_doc_len, size_bytes."""
        raise NotImplementedError("Task 2")
