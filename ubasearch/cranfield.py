"""M1 — Parsing the Cranfield files.

Adapted from the lecturer's starter code (IR lecture notes, p. 175-176).
"""
import re
from collections import defaultdict
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def parse_cranfield(text):
    """Parse cran.all.1400 or cran.qry text into a list of dicts.

    Each record has "id" plus any of the fields "T" (title), "A" (authors),
    "B" (bibliographic source), "W" (abstract / query text).
    """
    records = []
    for block in re.split(r"^\.I ", text, flags=re.M)[1:]:
        lines = block.split("\n")
        record, field = {"id": int(lines[0])}, None
        for line in lines[1:]:
            if re.match(r"^\.[TABW]$", line.strip()):
                field = line.strip()[1]
                record[field] = ""
            elif field:
                record[field] += line.strip() + " "
        for f in "TABW":
            if f in record:
                record[f] = record[f].strip()
        records.append(record)
    return records


def parse_queries(text):
    """Parse cran.qry and add "qid" = position in file (1..225).

    cranqrel numbers queries by file position, NOT by the .I number.
    """
    queries = parse_cranfield(text)
    for i, q in enumerate(queries, start=1):
        q["qid"] = i
    return queries


def parse_qrels(text, max_code=4):
    """Binary judgments: {qid: set(doc_ids)} with codes 1..max_code relevant.

    Group decision: codes 1-4 are relevant and -1 is left out, as in the
    lecturer's guide, so our numbers can be compared with its Table G.4.
    """
    qrels = defaultdict(set)
    for line in text.strip().split("\n"):
        qid, doc_id, code = map(int, line.split())
        if 1 <= code <= max_code:
            qrels[qid].add(doc_id)
    return qrels


def parse_graded_qrels(text):
    """Graded judgments for nDCG: {qid: {doc_id: gain}}.

    Code 1 (complete answer) -> gain 4, code 2 -> 3, code 3 -> 2, code 4 -> 1.
    Code -1 is ignored. State this mapping in the report.
    """
    qrels = defaultdict(dict)
    for line in text.strip().split("\n"):
        qid, doc_id, code = map(int, line.split())
        if 1 <= code <= 4:
            qrels[qid][doc_id] = 5 - code
    return qrels


def load_collection(data_dir=DATA_DIR):
    """Return (docs, queries, qrels, graded_qrels) from the real files in data/."""
    data_dir = Path(data_dir)
    read = lambda name: (data_dir / name).read_text(encoding="utf-8", errors="replace")
    docs = parse_cranfield(read("cran.all.1400"))
    queries = parse_queries(read("cran.qry"))
    qrel_text = read("cranqrel")
    return docs, queries, parse_qrels(qrel_text), parse_graded_qrels(qrel_text)
