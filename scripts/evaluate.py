"""Task 6 - run all 225 queries for every configuration and print the results table.

    python -m scripts.evaluate

Prints the index statistics and the results table (P@10, MAP, nDCG@10, averaged
over all 225 queries), then the queries that stemming and Rocchio feedback helped
and hurt most, for the discussion. Writes:
    results/results_table.md   the table, ready for the README and the report
    results/ap_per_query.csv   average precision of every query in every configuration

Group decisions (report, section 2): codes 1-4 relevant, code -1 left out,
nDCG gains 4, 3, 2, 1, judgments looked up with q["qid"] (not the .I number).
"""
import csv
import time
from pathlib import Path

from ubasearch.cranfield import load_collection
from ubasearch.feedback import RocchioRanker
from ubasearch.index import CONFIGS, load_index
from ubasearch.metrics import average_precision, mean, ndcg_at_k, precision_at_k
from ubasearch.ranking import BM25Ranker, TfIdfRanker

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def evaluate(ranker, queries, qrels, graded, k=10):
    """{qid: (P@10, AP, nDCG@10)} for every query."""
    scores = {}
    for q in queries:
        ranking = [doc_id for doc_id, _ in ranker.rank(q["W"])]
        relevant, gains = qrels[q["qid"]], graded[q["qid"]]
        scores[q["qid"]] = (precision_at_k(ranking, relevant, k),
                            average_precision(ranking, relevant),
                            ndcg_at_k(ranking, gains, k))
    return scores


def configurations():
    """(name, ranker) for every row of the results table."""
    nostem, stem = load_index("nostem"), load_index("default")
    bm25_stem = BM25Ranker(stem, k1=1.2, b=0.75)
    return [
        ("tf-idf with cosine, no stemming", TfIdfRanker(nostem)),
        ("tf-idf with cosine, Porter stemming", TfIdfRanker(stem)),
        ("BM25, no stemming", BM25Ranker(nostem, k1=1.2, b=0.75)),
        ("BM25, Porter stemming", bm25_stem),
        ("BM25 + Rocchio feedback, Porter stemming", RocchioRanker(bm25_stem, stem, k=10, n_terms=10, weight=0.5)),
    ]


def print_index_statistics():
    print("Index statistics (title + abstract)\n")
    print(f"| {'Index':<8} | stem  | stop words | Vocabulary | Postings | Tokens  | Avg length |")
    print("|----------|-------|------------|------------|----------|---------|------------|")
    for name, options in CONFIGS.items():
        s = load_index(name).stats()
        stop = "removed" if options["remove_stop"] else "kept"
        print(f"| {name:<8} | {str(options['stem']):<5} | {stop:<10} | {s['vocabulary_size']:>10,} | "
              f"{s['num_postings']:>8,} | {s['total_tokens']:>7,} | {s['avg_doc_len']:>10.1f} |")
    print()


def results_table(rows):
    lines = ["| Configuration | P@10 | MAP | nDCG@10 |", "|---|---|---|---|"]
    for name, scores in rows:
        p, ap, nd = (mean(v[i] for v in scores.values()) for i in range(3))
        lines.append(f"| {name} | {p:.4f} | {ap:.4f} | {nd:.4f} |")
    return "\n".join(lines)


def compare(before, after, queries, label, n=5):
    """Print how many queries got better or worse, and the n biggest changes each way."""
    text = {q["qid"]: q["W"] for q in queries}
    change = {qid: after[qid][1] - before[qid][1] for qid in before}
    better = sum(d > 1e-9 for d in change.values())
    worse = sum(d < -1e-9 for d in change.values())
    print(f"\n{label}: {better} queries better, {worse} worse, {len(change) - better - worse} unchanged (AP)")
    ordered = sorted(change, key=change.get)
    for qid in ordered[::-1][:n] + ordered[:n]:
        print(f"  q{qid:<3} {change[qid]:+.3f}  AP {before[qid][1]:.3f} -> {after[qid][1]:.3f}  {text[qid][:80]}")


def main():
    docs, queries, qrels, graded = load_collection()
    print(f"{len(docs)} documents, {len(queries)} queries, {sum(len(v) for v in qrels.values())} relevant judgments (codes 1-4)\n")
    print_index_statistics()

    rows = []
    for name, ranker in configurations():
        start = time.perf_counter()
        rows.append((name, evaluate(ranker, queries, qrels, graded)))
        print(f"  ran {name:<42} {time.perf_counter() - start:5.2f} s")
    table = results_table(rows)
    print("\nResults over all 225 queries\n")
    print(table)

    runs = dict(rows)
    compare(runs["BM25, no stemming"], runs["BM25, Porter stemming"], queries, "Stemming (BM25)")
    compare(runs["tf-idf with cosine, Porter stemming"], runs["BM25, Porter stemming"], queries, "BM25 vs tf-idf (stemming)")
    compare(runs["BM25, Porter stemming"], runs["BM25 + Rocchio feedback, Porter stemming"], queries, "Rocchio feedback")

    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / "results_table.md").write_text(table + "\n", encoding="utf-8")
    with open(RESULTS_DIR / "ap_per_query.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["qid"] + [name for name, _ in rows])
        for q in queries:
            writer.writerow([q["qid"]] + [f"{scores[q['qid']][1]:.4f}" for _, scores in rows])
    print(f"\nSaved {RESULTS_DIR / 'results_table.md'} and {RESULTS_DIR / 'ap_per_query.csv'}")


if __name__ == "__main__":
    main()
