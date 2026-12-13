import math


def precision_at_k(ranked, relevant, k):
    return sum(1 for d in ranked[:k] if d in relevant) / k


def recall_at_k(ranked, relevant, k):
    return sum(1 for d in ranked[:k] if d in relevant) / len(relevant)


def average_precision(ranked, relevant):
    hits, total = 0, 0.0
    for rank, d in enumerate(ranked, 1):
        if d in relevant:
            hits += 1
            total += hits / rank
    # divide by everything that was relevant, not just what we found
    return total / len(relevant)


def ndcg_at_k(ranked, grades, k):
    dcg = sum((2 ** grades.get(d, 0) - 1) / math.log2(i + 1)
              for i, d in enumerate(ranked[:k], 1))
    best = sorted(grades.values(), reverse=True)[:k]
    ideal = sum((2 ** g - 1) / math.log2(i + 1) for i, g in enumerate(best, 1))
    return dcg / ideal if ideal else 0.0
