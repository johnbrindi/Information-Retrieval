"""M1 - Text processing (Lecture 3). Tasks: T1, T2 in TASKS.md."""


def tokenize(text):
    """T1: lower-case `text` and return its list of tokens."""
    raise NotImplementedError("T1")


def normalize(text, stem=True, remove_stop=True):
    """T2: tokens -> (stop words removed) -> (Porter stemmed). Used for docs AND queries."""
    raise NotImplementedError("T2")
