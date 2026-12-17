"""Task 6: evaluate every ranker on all 225 queries and print the results table.

Run from the project folder:   python -m scripts.evaluate

For each configuration it computes P@10, MAP and nDCG@10, prints a table you
can paste into the README, saves each query's average precision to
results/ap_per_query.csv, and lists the queries where stemming helped most
and hurt most (the material for the report note).
"""
import csv
from pathlib import Path

from ubasearch.cranfield import load_collection
from ubasearch.metrics import average_precision, ndcg_at_k, precision_at_k

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def evaluate_ranker(rank, queries, qrels, graded, k=10):
    """Score one ranker on every query.

    rank(query_text) must return [(doc_id, score), ...], best first.
    Returns (averages, per_query):
      averages  = {"P@10": ..., "MAP": ..., "nDCG@10": ...}
      per_query = {qid: {"P@10": ..., "AP": ..., "nDCG@10": ...}}
    """
    per_query = {}
    for q in queries:
        qid = q["qid"]                          # never q["id"]: see TASKS.md
        ranking = [doc_id for doc_id, _ in rank(q["W"])]
        relevant = qrels.get(qid, set())
        per_query[qid] = {
            "P@10": precision_at_k(ranking, relevant, k),
            "AP": average_precision(ranking, relevant),
            "nDCG@10": ndcg_at_k(ranking, graded.get(qid, {}), k),
        }
    n = len(per_query)
    averages = {
        "P@10": sum(v["P@10"] for v in per_query.values()) / n,
        "MAP": sum(v["AP"] for v in per_query.values()) / n,
        "nDCG@10": sum(v["nDCG@10"] for v in per_query.values()) / n,
    }
    return averages, per_query


def configurations():
    """(row name, index name, function that builds the ranker from the index)."""
    from ubasearch.feedback import RocchioRanker
    from ubasearch.ranking import BM25Ranker, TfIdfRanker

    def rocchio(index):                     # Task 7: settings fixed before the run
        return RocchioRanker(BM25Ranker(index, k1=1.2, b=0.75), index, k=10, n_terms=10, weight=0.5)

    return [
        ("tf-idf (stemmed)", "default", TfIdfRanker),
        ("tf-idf (no stemming)", "nostem", TfIdfRanker),
        ("BM25 (stemmed)", "default", BM25Ranker),
        ("BM25 (no stemming)", "nostem", BM25Ranker),
        ("BM25 + Rocchio (stemmed)", "default", rocchio),
    ]


def build_rank_function(index_name, ranker_class):
    """Load the index, build the ranker and return its rank() function.

    Returns None if the ranker is not implemented yet (Task 5 not merged).
    """
    from ubasearch.index import load_index
    ranker = ranker_class(load_index(index_name))
    try:
        ranker.rank("flow")
    except NotImplementedError:
        return None
    return ranker.rank


def format_table(rows):
    lines = ["| Configuration | P@10 | MAP | nDCG@10 |", "|---|---|---|---|"]
    for name, avg in rows:
        lines.append(f"| {name} | {avg['P@10']:.3f} | {avg['MAP']:.3f} | {avg['nDCG@10']:.3f} |")
    return "\n".join(lines)


def save_per_query_ap(path, results):
    """results = {row name: per_query}. One line per query, one column per row."""
    names = list(results)
    qids = sorted(next(iter(results.values())))
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["qid"] + names)
        for qid in qids:
            writer.writerow([qid] + [f"{results[n][qid]['AP']:.4f}" for n in names])


def stemming_effect(results, queries, model, top=5):
    """Print the queries where stemming changed AP the most (for the report note)."""
    stem, plain = results.get(f"{model} (stemmed)"), results.get(f"{model} (no stemming)")
    if not stem or not plain:
        return
    text = {q["qid"]: q["W"] for q in queries}
    diffs = sorted(((stem[q]["AP"] - plain[q]["AP"], q) for q in stem), reverse=True)
    better = sum(1 for d, _ in diffs if d > 1e-9)
    worse = sum(1 for d, _ in diffs if d < -1e-9)
    print(f"\n{model}: stemming improved AP on {better} queries, hurt {worse}, "
          f"left {len(diffs) - better - worse} unchanged.")
    for title, chosen in (("helped most", diffs[:top]), ("hurt most", diffs[::-1][:top])):
        print(f"\nStemming {title} ({model}):")
        for d, qid in chosen:
            print(f"  query {qid:3d}  AP {plain[qid]['AP']:.3f} -> {stem[qid]['AP']:.3f}  "
                  f"({d:+.3f})  {text[qid][:70]}")


def main():
    docs, queries, qrels, graded = load_collection()
    print(f"{len(docs)} documents, {len(queries)} queries, {len(qrels)} judged queries\n")
    rows, results = [], {}
    for name, index_name, ranker_class in configurations():
        rank = build_rank_function(index_name, ranker_class)
        if rank is None:
            print(f"Skipped {name}: this ranker is not implemented yet.")
            continue
        averages, per_query = evaluate_ranker(rank, queries, qrels, graded)
        rows.append((name, averages))
        results[name] = per_query
        print(f"Done: {name}")
    if not rows:
        print("Nothing to evaluate.")
        return
    table = format_table(rows)
    print("\n" + table)
    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / "results_table.md").write_text(table + "\n", encoding="utf-8")
    save_per_query_ap(RESULTS_DIR / "ap_per_query.csv", results)
    print(f"\nSaved {RESULTS_DIR / 'ap_per_query.csv'}")
    for model in ("tf-idf", "BM25"):
        stemming_effect(results, queries, model)
    feedback_effect(results)


def feedback_effect(results):
    """Print how many queries Rocchio feedback made better or worse (Task 7)."""
    base, fb = results.get("BM25 (stemmed)"), results.get("BM25 + Rocchio (stemmed)")
    if not base or not fb:
        return
    diffs = [fb[q]["AP"] - base[q]["AP"] for q in base]
    better = sum(1 for d in diffs if d > 1e-9)
    worse = sum(1 for d in diffs if d < -1e-9)
    print(f"\nRocchio feedback: AP better on {better} queries, worse on {worse}, "
          f"unchanged on {len(diffs) - better - worse}.")


if __name__ == "__main__":
    main()
