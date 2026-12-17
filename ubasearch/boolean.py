"""M3 - Boolean and phrase queries (Lectures 2, 3). Task 3 in TASKS.md.

For phrase queries use an index built with remove_stop=False ("phrase" or
"raw"), so the positions of stop words inside a phrase are kept.
"""
import re


def _normalize_query(text, idx):
    """Process query text exactly as the index's documents were processed.

    Using the index's own switches (stem, remove_stop) means the same query
    works on every index: a phrase index keeps stop words, a ranking index
    drops them.
    """
    return idx.normalize_query(text)


def _all_doc_ids(idx):
    """Return sorted list of all document IDs in the index."""
    if getattr(idx, "doc_len", None):
        return sorted(idx.doc_len.keys())
    if getattr(idx, "titles", None):
        return sorted(idx.titles.keys())
    docs = []
    for doc_map in idx.postings.values():
        docs = union(docs, sorted(doc_map.keys()))
    return docs


def _term_postings(idx, term_text):
    """Return sorted doc IDs matching a single query term."""
    tokens = _normalize_query(term_text, idx)
    if not tokens:
        return []
    result = sorted(idx.postings.get(tokens[0], {}).keys())
    for tok in tokens[1:]:
        result = intersect(result, sorted(idx.postings.get(tok, {}).keys()))
    return result


def intersect(p1, p2):
    """Task 3: two-pointer intersection of two sorted posting lists (no sets)."""
    result = []
    i, j = 0, 0
    while i < len(p1) and j < len(p2):
        if p1[i] == p2[j]:
            if not result or result[-1] != p1[i]:
                result.append(p1[i])
            i += 1
            j += 1
        elif p1[i] < p2[j]:
            i += 1
        else:
            j += 1
    return result


def union(p1, p2):
    """Task 3: two-pointer union of two sorted posting lists (no sets)."""
    result = []
    i, j = 0, 0
    while i < len(p1) and j < len(p2):
        if p1[i] == p2[j]:
            val = p1[i]
            i += 1
            j += 1
        elif p1[i] < p2[j]:
            val = p1[i]
            i += 1
        else:
            val = p2[j]
            j += 1
        if not result or result[-1] != val:
            result.append(val)
    while i < len(p1):
        if not result or result[-1] != p1[i]:
            result.append(p1[i])
        i += 1
    while j < len(p2):
        if not result or result[-1] != p2[j]:
            result.append(p2[j])
        j += 1
    return result


def and_not(p1, p2):
    """Task 3: two-pointer difference p1 \\ p2 on sorted posting lists (no sets)."""
    result = []
    i, j = 0, 0
    while i < len(p1) and j < len(p2):
        if p1[i] == p2[j]:
            i += 1
            j += 1
        elif p1[i] < p2[j]:
            if not result or result[-1] != p1[i]:
                result.append(p1[i])
            i += 1
        else:
            j += 1
    while i < len(p1):
        if not result or result[-1] != p1[i]:
            result.append(p1[i])
        i += 1
    return result


def phrase_search(idx, phrase):
    """Task 3: sorted doc ids containing the phrase at consecutive positions."""
    cleaned = phrase.strip()
    if len(cleaned) >= 2 and cleaned[0] == '"' and cleaned[-1] == '"':
        cleaned = cleaned[1:-1]
    terms = _normalize_query(cleaned, idx)
    if not terms:
        return []

    term_postings = [idx.postings.get(t, {}) for t in terms]
    if any(not p for p in term_postings):
        return []

    # Intersect doc IDs starting from the shortest posting list.
    ordered_docs = sorted((sorted(p.keys()) for p in term_postings), key=len)
    candidates = ordered_docs[0]
    for doc_list in ordered_docs[1:]:
        candidates = intersect(candidates, doc_list)
        if not candidates:
            return []

    if len(terms) == 1:
        return candidates

    matches = []
    for doc_id in candidates:
        # Advance valid positions by +1 at each step and intersect with next term's positions.
        valid_positions = term_postings[0][doc_id]
        for k in range(1, len(terms)):
            shifted = [pos + 1 for pos in valid_positions]
            valid_positions = intersect(shifted, term_postings[k][doc_id])
            if not valid_positions:
                break
        if valid_positions:
            matches.append(doc_id)
    return matches


def _tokenize_boolean_query(query):
    """Split a Boolean query into phrases, parentheses, operators, and terms."""
    pattern = r'"[^"]*"|\(|\)|[^\s()]+'
    tokens = []
    for raw in re.findall(pattern, query):
        if raw.startswith('"') and raw.endswith('"'):
            tokens.append(("PHRASE", raw))
        elif raw in ("(", ")"):
            tokens.append((raw, raw))
        elif raw in ("AND", "OR", "NOT"):
            tokens.append((raw, raw))
        else:
            tokens.append(("TERM", raw))
    return tokens


def boolean_search(idx, query):
    """Task 3: evaluate e.g. 'wing AND lift AND NOT supersonic' -> sorted doc ids."""
    tokens = _tokenize_boolean_query(query)
    if not tokens:
        return []

    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def consume():
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        return tok

    def parse_or():
        left = parse_and()
        while peek() and peek()[0] == "OR":
            consume()
            right = parse_and()
            left = union(left, right)
        return left

    def parse_and():
        # Collect the operands of a chain like a AND b AND NOT c first, then merge them
        # shortest postings list first (Lecture 2, query optimisation): intermediate
        # results stay small, and the answer is the same because AND is commutative.
        included = [parse_not_or_atom()]
        excluded = []
        while peek() and peek()[0] not in ("OR", ")"):
            if peek()[0] == "AND":
                consume()
            if peek() and peek()[0] == "NOT":
                consume()
                excluded.append(parse_not_or_atom())
            else:
                included.append(parse_not_or_atom())
        included.sort(key=len)
        result = included[0]
        for postings in included[1:]:
            if not result:
                break
            result = intersect(result, postings)
        for postings in excluded:
            result = and_not(result, postings)
        return result

    def parse_not_or_atom():
        if peek() and peek()[0] == "NOT":
            consume()
            inner = parse_not_or_atom()
            return and_not(_all_doc_ids(idx), inner)
        return parse_primary()

    def parse_primary():
        tok = peek()
        if tok is None:
            return []
        kind, val = tok
        if kind == "(":
            consume()
            res = parse_or()
            if peek() and peek()[0] == ")":
                consume()
            return res
        if kind == "PHRASE":
            consume()
            return phrase_search(idx, val)
        if kind == "TERM":
            consume()
            return _term_postings(idx, val)
        # Unexpected operator token: skip safely.
        consume()
        return []

    return parse_or()
