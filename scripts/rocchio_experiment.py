"""Task 7 - stand-alone Rocchio experiment (Betty Barbarah).

Builds its own index and BM25 so the improvement can be measured on its own,
with settings fixed in advance (default) or chosen on the odd-numbered queries
and reported on the even-numbered ones (--tune). The team's reusable version
of the same method is in ubasearch/feedback.py.

    python -m scripts.rocchio_experiment --stem
    python -m scripts.rocchio_experiment --stem --tune
"""
import argparse
import csv
import itertools
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

class RocchioFeedback:

    def __init__(self, index, n_docs, k=10, m=10, w=0.5, weighting='flat'):
        if weighting not in ('flat', 'scaled'):
            raise ValueError("weighting must be 'flat' or 'scaled'")
        self.k, self.m, self.w, self.weighting = (k, m, w, weighting)
        idf = {t: math.log10(n_docs / len(post)) for t, post in index.items()}
        raw = defaultdict(dict)
        for term, postings in index.items():
            for doc, positions in postings.items():
                raw[doc][term] = (1 + math.log10(len(positions))) * idf[term]
        self.doc_vec = {}
        for doc, vec in raw.items():
            norm = math.sqrt(sum((x * x for x in vec.values())))
            self.doc_vec[doc] = {t: x / norm for t, x in vec.items()} if norm else {}

    def expansion_terms(self, query_terms, ranking):
        top = ranking[:self.k]
        if not top:
            return []
        centroid = defaultdict(float)
        for doc in top:
            for term, x in self.doc_vec.get(doc, {}).items():
                centroid[term] += x / len(top)
        in_query = set(query_terms)
        candidates = [(x, t) for t, x in centroid.items() if t not in in_query]
        candidates.sort(key=lambda p: (-p[0], p[1]))
        return [(t, x) for x, t in candidates[:self.m]]

    def expand(self, query_terms, ranking):
        weighted = {t: float(c) for t, c in Counter(query_terms).items()}
        extra = self.expansion_terms(query_terms, ranking)
        if not extra:
            return weighted
        strongest = extra[0][1]
        for term, x in extra:
            if self.weighting == 'flat':
                weighted[term] = self.w
            else:
                weighted[term] = self.w * x / strongest
        return weighted

class PlainRanker:

    def __init__(self, base):
        self.base = base

    def rank(self, query_terms):
        return self.base.rank({t: float(c) for t, c in Counter(query_terms).items()})

class RocchioRanker:

    def __init__(self, base, feedback):
        self.base = base
        self.feedback = feedback

    def rank(self, query_terms, return_query=False):
        first = {t: float(c) for t, c in Counter(query_terms).items()}
        first_ranking = self.base.rank(first)
        expanded = self.feedback.expand(query_terms, first_ranking)
        final = self.base.rank(expanded)
        return (final, expanded) if return_query else final
RELEVANT_CODES = (1, 2, 3, 4)
GAIN = {1: 4, 2: 3, 3: 2, 4: 1}

def read_records(path):
    text = Path(path).read_text(encoding='utf-8', errors='replace')
    records = []
    for block in re.split('^\\.I ', text, flags=re.M)[1:]:
        lines = block.split('\n')
        rec, field = ({'id': int(lines[0])}, None)
        for line in lines[1:]:
            if re.match('^\\.[TABW]$', line.strip()):
                field = line.strip()[1]
                rec[field] = ''
            elif field:
                rec[field] += line.strip() + ' '
        records.append({k: v.strip() if isinstance(v, str) else v for k, v in rec.items()})
    return records

def load_qrels(path):
    qrels = defaultdict(dict)
    for line in Path(path).read_text().strip().split('\n'):
        parts = line.split()
        if len(parts) == 3:
            qrels[int(parts[0])][int(parts[1])] = int(parts[2])
    return qrels

class TextProcessor:

    def __init__(self, stopword_file, stem):
        self.stop = set(Path(stopword_file).read_text().split())
        self.stemmer, self.cache = (None, {})
        if stem:
            try:
                from nltk.stem import PorterStemmer
            except ImportError:
                sys.exit('Stemming needs NLTK:  pip install nltk')
            self.stemmer = PorterStemmer()

    def __call__(self, text):
        tokens = [t for t in re.findall('[a-z0-9]+', text.lower()) if t not in self.stop]
        if self.stemmer:
            out = []
            for t in tokens:
                if t not in self.cache:
                    self.cache[t] = self.stemmer.stem(t)
                out.append(self.cache[t])
            tokens = out
        return tokens

def build_index(docs, process):
    index, doc_len = (defaultdict(dict), {})
    for d in docs:
        tokens = process(d.get('T', '') + ' ' + d.get('W', ''))
        doc_len[d['id']] = len(tokens)
        for pos, t in enumerate(tokens):
            index[t].setdefault(d['id'], []).append(pos)
    return (dict(index), doc_len)

class SimpleBM25:

    def __init__(self, index, doc_len, k1=1.2, b=0.75):
        self.index, self.doc_len, self.k1, self.b = (index, doc_len, k1, b)
        self.doc_ids = sorted(doc_len)
        self.N = len(doc_len)
        self.avg = sum(doc_len.values()) / self.N
        self.idf = {t: max(0.0, math.log((self.N - len(p) + 0.5) / (len(p) + 0.5))) for t, p in index.items()}

    def rank(self, weighted_query):
        scores = defaultdict(float)
        for term, qw in weighted_query.items():
            postings = self.index.get(term)
            if not postings:
                continue
            idf = self.idf[term]
            for doc, positions in postings.items():
                tf = len(positions)
                norm = self.k1 * (1 - self.b + self.b * self.doc_len[doc] / self.avg)
                scores[doc] += qw * idf * tf * (self.k1 + 1) / (tf + norm)
        return sorted(self.doc_ids, key=lambda d: (-scores.get(d, 0.0), d))

def precision_at_k(ranking, relevant, k=10):
    return sum((1 for d in ranking[:k] if d in relevant)) / k

def average_precision(ranking, relevant):
    if not relevant:
        return 0.0
    hits, total = (0, 0.0)
    for rank, d in enumerate(ranking, start=1):
        if d in relevant:
            hits += 1
            total += hits / rank
    return total / len(relevant)

def ndcg_at_k(ranking, judgments, k=10):

    def dcg(gains):
        return sum((g / math.log2(r + 1) for r, g in enumerate(gains, start=1)))
    gains = [GAIN.get(judgments.get(d, 0), 0) for d in ranking[:k]]
    ideal = sorted((GAIN.get(c, 0) for c in judgments.values()), reverse=True)[:k]
    best = dcg(ideal)
    return dcg(gains) / best if best else 0.0

def evaluate(ranker, queries, process, qrels):
    out = {}
    for q in queries:
        ranking = ranker.rank(process(q['W']))
        judg = qrels[q['qid']]
        rel = {d for d, c in judg.items() if c in RELEVANT_CODES}
        out[q['qid']] = (precision_at_k(ranking, rel), average_precision(ranking, rel), ndcg_at_k(ranking, judg))
    return out

def mean(results, qids):
    qids = list(qids)
    return tuple((sum((results[q][i] for q in qids)) / len(qids) for i in range(3)))

def show(label, base, new, qids):
    qids = list(qids)
    b, n = (mean(base, qids), mean(new, qids))
    better = sum((1 for q in qids if new[q][1] > base[q][1] + 1e-09))
    worse = sum((1 for q in qids if new[q][1] < base[q][1] - 1e-09))
    print(f'\n{label}  ({len(qids)} queries)')
    print(f'  {'':22s}{'P@10':>8s}{'MAP':>8s}{'nDCG@10':>9s}')
    print(f'  {'BM25 (baseline)':22s}{b[0]:8.4f}{b[1]:8.4f}{b[2]:9.4f}')
    print(f'  {'BM25 + Rocchio':22s}{n[0]:8.4f}{n[1]:8.4f}{n[2]:9.4f}')
    print(f'  {'change':22s}{n[0] - b[0]:+8.4f}{n[1] - b[1]:+8.4f}{n[2] - b[2]:+9.4f}')
    print(f'  queries better: {better}   worse: {worse}   unchanged: {len(qids) - better - worse}')

def main():
    ap = argparse.ArgumentParser(description='Rocchio feedback experiment on Cranfield')
    ap.add_argument('--data', default=str(Path(__file__).resolve().parent.parent / 'data'), help='folder with the Cranfield files')
    ap.add_argument('--stem', action='store_true', help='Porter stemming (needs nltk)')
    ap.add_argument('-k', type=int, default=10, help='top documents assumed relevant')
    ap.add_argument('-m', type=int, default=10, help='expansion terms to add')
    ap.add_argument('-w', type=float, default=0.5, help='weight of an expansion term')
    ap.add_argument('--weighting', choices=['flat', 'scaled'], default='flat')
    ap.add_argument('--tune', action='store_true', help='choose k, m, w on odd-numbered queries, report on even ones')
    ap.add_argument('--csv', default='results/rocchio_per_query.csv', help='per-query results file')
    args = ap.parse_args()
    data = Path(args.data)
    docs = read_records(data / 'cran.all.1400')
    queries = read_records(data / 'cran.qry')
    for qid, q in enumerate(queries, start=1):
        q['qid'] = qid
    qrels = load_qrels(data / 'cranqrel')
    process = TextProcessor(data / 'english_stopwords.txt', args.stem)
    index, doc_len = build_index(docs, process)
    bm25 = SimpleBM25(index, doc_len)
    base = evaluate(PlainRanker(bm25), queries, process, qrels)
    odd = [q['qid'] for q in queries if q['qid'] % 2 == 1]
    even = [q['qid'] for q in queries if q['qid'] % 2 == 0]
    print(f'stemming: {args.stem}   documents: {len(docs)}   vocabulary: {len(index)}')
    k, m, w = (args.k, args.m, args.w)
    if args.tune:
        best = None
        grid = itertools.product((3, 5, 10, 15), (5, 10, 20), (0.25, 0.5, 1.0))
        print('\nTuning on odd-numbered queries (MAP):')
        for kk, mm, ww in grid:
            fb = RocchioFeedback(index, len(docs), kk, mm, ww, args.weighting)
            res = evaluate(RocchioRanker(bm25, fb), [q for q in queries if q['qid'] in set(odd)], process, qrels)
            score = mean(res, odd)[1]
            print(f'  k={kk:<3d} m={mm:<3d} w={ww:<5} MAP={score:.4f}')
            if best is None or score > best[0]:
                best = (score, kk, mm, ww)
        _, k, m, w = best
        print(f'\nChosen on odd queries: k={k}, m={m}, w={w}')
    fb = RocchioFeedback(index, len(docs), k, m, w, args.weighting)
    new = evaluate(RocchioRanker(bm25, fb), queries, process, qrels)
    print(f'\nSettings: k={k} m={m} w={w} weighting={args.weighting}')
    if args.tune:
        show('REPORT THIS: even-numbered queries (not used for tuning)', base, new, even)
        show('(for reference) odd-numbered queries, used for tuning', base, new, odd)
    else:
        show('All queries (settings fixed in advance)', base, new, [q['qid'] for q in queries])
    Path(args.csv).parent.mkdir(parents=True, exist_ok=True)
    with open(args.csv, 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['qid', 'ap_baseline', 'ap_rocchio', 'p10_baseline', 'p10_rocchio', 'ndcg_baseline', 'ndcg_rocchio'])
        for q in sorted(base):
            wr.writerow([q, f'{base[q][1]:.4f}', f'{new[q][1]:.4f}', f'{base[q][0]:.4f}', f'{new[q][0]:.4f}', f'{base[q][2]:.4f}', f'{new[q][2]:.4f}'])
    print(f'\nPer-query results saved to {args.csv}')
if __name__ == '__main__':
    main()
