# Task 8 - Interface

## What was implemented
- `ubasearch/engine.py`: `SearchEngine`, shared by both interfaces. It loads the
  saved indexes once at start-up and answers a query in one of three modes:
  - **ranked**: BM25 on the `default` index (stop words removed, Porter
    stemming), with optional Rocchio feedback. Until BM25 (Task 5) is merged,
    tf-idf (Task 4) is used automatically.
  - **boolean**: AND, OR, NOT, brackets and quoted phrases on the `phrase`
    index (stemming, stop words kept, so phrase positions are exact).
  - **auto**: Boolean if the query contains an operator or a quote, else ranked.
- `ubasearch/snippets.py`: about 25 words of the abstract around the first query
  word, with matching words highlighted. Words are compared by their stem, so
  *layers* is highlighted for the query *layer*.
- `scripts/search.py`: command-line interface (interactive or one query).
- `scripts/app.py`: Flask web page with a search box and a mode choice.

## Robustness
Every problem comes back as a message, never a crash: an empty query, a query
of stop words only, words that are not in the collection, and malformed Boolean
queries (unclosed quote or bracket, an operator with nothing after it).
Lower-case operators trigger a note that operators must be in capitals.
Documents 471 and 995 have no title or text and are shown as *(no title)*.

## Performance
Query 1 returns its top 10 in a few milliseconds; the indexes load in about a
second at start-up.
