"""Result display: a short extract of the abstract around the query words. Task 8 in TASKS.md."""
from .textproc import normalize

NO_TITLE = "(no title)"


def _stems(text):
    """Stemmed content words, so 'layers' in the text matches 'layer' in a query."""
    return set(normalize(text, stem=True, remove_stop=True))


def snippet_parts(text, query_terms, width=25):
    """Pick about `width` words of `text` around the first query word.

    Returns (words, starts_inside, ends_inside), where words is a list of
    (word, is_match) pairs. The window starts a few words before the first
    match; if no query word occurs, it is the opening of the text.
    """
    words = text.split()
    if not words:
        return [], False, False
    wanted = _stems(" ".join(query_terms))
    matches = [bool(wanted & _stems(w)) for w in words]
    first = matches.index(True) if True in matches else 0
    start = max(0, min(first - 5, len(words) - width))
    end = min(len(words), start + width)
    return list(zip(words[start:end], matches[start:end])), start > 0, end < len(words)


def make_snippet(text, query_terms, width=25, mark=lambda w: f"[{w}]"):
    """About `width` words of `text` around the first query word, as one string.

    Matching words are passed through `mark` (default: [word]). "..." shows
    that the text continues before or after the extract.
    """
    words, before, after = snippet_parts(text, query_terms, width)
    if not words:
        return ""
    body = " ".join(mark(w) if hit else w for w, hit in words)
    return ("... " if before else "") + body + (" ..." if after else "")
