import random

from .metrics import average_precision, ndcg_at_k, precision_at_k, recall_at_k


def split_queries(query_ids, seed=0, fractions=(0.5, 0.2, 0.3)):
    ids = sorted(query_ids)
    random.Random(seed).shuffle(ids)
    n_train = int(fractions[0] * len(ids))
    n_dev = int(fractions[1] * len(ids))
    return ids[:n_train], ids[n_train:n_train + n_dev], ids[n_train + n_dev:]


def evaluate(search, queries, grades, query_ids, depth=1000):
    # search(text, k) -> [(doc_id, score), ...]
    # any judged doc counts as relevant for P, recall and MAP; nDCG uses the grades
    totals = {"MAP": 0.0, "P@10": 0.0, "Recall@100": 0.0, "nDCG@10": 0.0}
    for q in query_ids:
        ranked = [d for d, _ in search(queries[q], depth)]
        relevant = set(grades[q])
        totals["MAP"] += average_precision(ranked, relevant)
        totals["P@10"] += precision_at_k(ranked, relevant, 10)
        totals["Recall@100"] += recall_at_k(ranked, relevant, 100)
        totals["nDCG@10"] += ndcg_at_k(ranked, grades[q], 10)
    return {name: value / len(query_ids) for name, value in totals.items()}
