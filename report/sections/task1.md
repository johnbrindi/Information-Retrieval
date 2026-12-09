# Task 1 - Text processing

## What I did

`ubasearch/textproc.py` has the two functions the rest of the project uses:

- `tokenize(text)` lower-cases the text and returns the matches of `[a-z0-9]+`.
- `normalize(text, stem=True, remove_stop=True)` tokenizes, then drops stop
  words, then Porter stems, with each of the last two steps optional.

Documents and queries both go through `normalize`. The switches exist so that a
query can be processed in the same way as the index it is searching. If the
index is stemmed and the query is not, the terms never meet and MAP falls to
about 0.165, which is listed in TASKS.md as a known mistake.

## Choices

**Token pattern.** `[a-z0-9]+` after lower-casing. Punctuation separates
tokens, so `boundary-layer` becomes two tokens and `aren't` becomes `aren` and
`t`. Both of those are in the stop word list, so contraction fragments
disappear once stop words are removed. Numbers are kept as tokens because the
abstracts quote Mach and Reynolds numbers, and a query like `mach number 3`
should still match. The group fixed this pattern early because every count in
the report depends on it.

**Stop words.** 198 words, read from `data/english_stopwords.txt`, which is the
lecturer's copy of NLTK's English list. Reading from the file means nobody has
to run `nltk.download()` to build the index. The path is built from `__file__`
the way `cranfield.py` does it, so the module works whatever directory it is
run from.

**Stop words before stemming.** The list contains ordinary spellings (`are`,
`was`, `being`), not stems, so it has to be matched against the words as
written. Removing them after stemming would miss some and wrongly drop others.

**Stemming.** `nltk.stem.PorterStemmer`, with results kept in a dictionary.
The collection has 143,833 tokens but only 4,706 distinct stems, so nearly all
calls are repeats and the cache removes most of the work.

**What `normalize` does not keep.** Positions. Dropping stop words closes the
gaps, so `flow of air` and `flow air` end up looking the same. Phrase search
needs the gaps, so Task 2 also builds an index with both switches off.

## Results

Over all 1,400 documents, indexing title and abstract together:

| | Tokens | Vocabulary | Average length |
|---|---|---|---|
| Tokenized only | 242,776 | 7,467 | 173.4 |
| Stop words removed | 143,833 | 7,348 | 102.7 |
| Stop words removed, stemmed | 143,833 | 4,706 | 102.7 |

Removing stop words takes out 98,943 tokens, about 41% of the text, while the
vocabulary only drops by 119 words. That is what stop words are: very few
distinct words, each one very frequent.

Stemming does the opposite. It changes no token counts, because it rewrites
words rather than removing them, but it cuts the vocabulary by 36%, from 7,348
to 4,706. The biggest merges are families like `general, generality,
generalization, generalized` (15 forms to `gener`) and `integral, integrate,
integrating` (9 forms to `integr`). This is what should help retrieval: a query
asking about `heated` aircraft can now match a document that says `heating`.

The three checks in TASKS.md all pass:

- Query 1 becomes `similar law must obey construct aeroelast model heat high speed aircraft`
- Document 1 begins `experiment investig aerodynam wing slipstream`
- 242,776 tokens with stop words, 143,833 without

Documents 471 and 995 have no title and no abstract, so they normalize to empty
lists. They are kept so that N stays 1,400, as the group agreed.

## Limitations

The token pattern splits decimal numbers. `15.4` becomes `15` and `4`, because
the full stop is a separator like any other punctuation. The collection has 813
decimals spread over 298 of the 1,400 documents, and one query contains one
(`15.4` in query 182), so a query asking for a particular Mach or Reynolds
value cannot match it exactly.

We kept the pattern anyway. It is the one the group agreed on and every count
in this report depends on it, so changing it now would invalidate the index
statistics in Task 2 and the evaluation numbers in Task 6. The honest fix would
be a pattern that keeps digits and full stops together, such as
`[a-z]+|[0-9]+(?:\.[0-9]+)?`, and rebuilding every number from scratch.

The other limitation is the stemmer itself. Porter is a set of suffix rules,
not a dictionary, so it produces stems that are not words (`similarity` gives
`similar`, `aeroelastic` gives `aeroelast`) and it sometimes merges words that
should stay apart. That is the trade we accept for matching `heated` against
`heating`, and Task 6 measures whether the trade pays off.

Tests are in `tests/test_textproc.py`: the three checks above, the behaviour of
each switch, and the two empty documents.
