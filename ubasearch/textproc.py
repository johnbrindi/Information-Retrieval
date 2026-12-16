"""M1 - Text processing (Lecture 3). Task 1 in TASKS.md.

Documents and queries go through the same pipeline: tokenize, drop stop words,
Porter stem. The last two steps are switches, so a query can be processed the
same way as the index it searches.
"""
import re
from pathlib import Path

from nltk.stem import PorterStemmer

# Path built from __file__, as in cranfield.py, so it works from any directory.
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
STOPWORDS_PATH = DATA_DIR / "english_stopwords.txt"

# The pattern the group agreed on. Changing it changes every count in the
# report. Apostrophes and hyphens split, so "boundary-layer" gives two tokens
# and "aren't" gives "aren" + "t".
TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


def load_stopwords(path=STOPWORDS_PATH):
    """Read the stop word list, one word per line."""
    with open(path, encoding="utf-8") as f:
        return frozenset(line.strip() for line in f if line.strip())


STOPWORDS = load_stopwords()

_stemmer = PorterStemmer()
_stem_cache = {}


def stem_word(word):
    """Porter stem of `word`, cached.

    143,833 tokens share a vocabulary of 4,706 stems, so most calls are
    repeats and the cache saves most of the work. Called stem_word, not stem,
    because normalize has an argument called stem that would shadow it.
    """
    stemmed = _stem_cache.get(word)
    if stemmed is None:
        stemmed = _stem_cache[word] = _stemmer.stem(word)
    return stemmed


def tokenize(text):
    """Lower-case `text` and return its list of tokens."""
    return TOKEN_PATTERN.findall(text.lower())


def normalize(text, stem=True, remove_stop=True):
    """tokens -> (stop words removed) -> (Porter stemmed). Used for docs AND queries.

    Stop words go before stemming, so the list is matched against the words as
    written. Dropping them closes the gaps between positions, which is why
    Task 2 keeps an unfiltered index for phrase search.
    """
    tokens = tokenize(text)
    if remove_stop:
        tokens = [t for t in tokens if t not in STOPWORDS]
    if stem:
        tokens = [stem_word(t) for t in tokens]
    return tokens
