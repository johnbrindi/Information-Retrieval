# Task 3 — Boolean and Phrase Search

## What Was Implemented
Implemented Boolean and phrase query evaluation in `ubasearch/boolean.py` with unit tests in `tests/test_boolean.py`:

- **Sorted Posting Merges (`intersect`, `union`, `and_not`):** Implemented using linear two-pointer scans over sorted document ID lists without Python `set` operations, matching Lectures 2 (§2.4, §2.8).
- **Phrase Search (`phrase_search`):**
  1. Strips optional surrounding quotes and normalizes the phrase with `remove_stop=False` so stop words inside phrases (e.g. `"past a flat plate"`) are preserved at their indexed positions.
  2. Intersects candidate document ID lists in increasing order of document frequency (shortest posting list first).
  3. Verifies consecutive positions `p, p + 1, ...` for each candidate document by shifting matched positions by `+1` and intersecting with the next term's position list.
- **Boolean Query Evaluation (`boolean_search`):**
  - Tokenizes the query keeping quoted phrases (`"..."`), parentheses (`(`, `)`), and uppercase operators (`NOT`, `AND`, `OR`) intact.
  - Parses and evaluates expressions using recursive descent with operator precedence **`NOT > AND > OR`**, supporting unary `NOT`, binary `AND NOT` (via `and_not`), parentheses, and embedded quoted phrases.

## Design Choices
- **Stop words kept in queries:** Both `phrase_search` and `boolean_search` normalize terms with `remove_stop=False` to match the positional index built in Task 2.
- **Graceful fallback before Task 1 is merged:** `_normalize_query` calls `ubasearch.textproc.normalize` when available and falls back to `re.findall(r"[a-z0-9]+", text.lower())` if `textproc.normalize` still raises `NotImplementedError`.
- **No Python sets:** All list merges (`intersect`, `union`, `and_not`) operate strictly on sorted lists in $O(|p_1| + |p_2|)$ time.

## Sample Results (3-Document Cranfield Sample)
| Query | Result |
|---|---|
| `plate AND NOT viscosity` | `[3]` |
| `"flat plate"` | `[2, 3]` |
| `"plate flat"` | `[]` |
| `wing OR plate AND NOT viscosity` | `[1, 3]` |
| `(wing OR viscosity) AND NOT slipstream` | `[2]` |
