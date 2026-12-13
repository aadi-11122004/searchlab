import math

import pytest

from searchlab.evaluate import split_queries
from searchlab.metrics import average_precision, ndcg_at_k, precision_at_k, recall_at_k

RANKED = ["x", "a", "y", "b", "z"]
RELEVANT = {"a", "b", "c"}


def test_precision_and_recall():
    assert precision_at_k(RANKED, RELEVANT, 5) == pytest.approx(2 / 5)
    assert precision_at_k(RANKED, RELEVANT, 2) == pytest.approx(1 / 2)
    assert recall_at_k(RANKED, RELEVANT, 5) == pytest.approx(2 / 3)


def test_average_precision():
    # hits at rank 2 and 4: (1/2 + 2/4) divided by 3 relevant documents (c is never found)
    assert average_precision(RANKED, RELEVANT) == pytest.approx((1 / 2 + 2 / 4) / 3)


def test_perfect_ranking_scores_one():
    assert average_precision(["a", "b", "c"], RELEVANT) == pytest.approx(1.0)
    assert ndcg_at_k(["a", "b"], {"a": 3, "b": 1}, 2) == pytest.approx(1.0)


def test_ndcg_prefers_the_better_document_first():
    grades = {"a": 3, "b": 1}
    swapped = ndcg_at_k(["b", "a"], grades, 2)
    expected = (1 / 1 + 7 / math.log2(3)) / (7 / 1 + 1 / math.log2(3))
    assert swapped == pytest.approx(expected)
    assert swapped < 1.0


def test_nothing_relevant_found_scores_zero():
    assert average_precision(["x", "y"], RELEVANT) == 0.0
    assert ndcg_at_k(["x", "y"], {"a": 2}, 2) == 0.0


def test_split_is_disjoint_complete_and_repeatable():
    ids = list(range(1, 101))
    train, dev, test = split_queries(ids, seed=1)
    assert (len(train), len(dev), len(test)) == (50, 20, 30)
    assert not (set(train) & set(dev)) and not (set(train) & set(test)) and not (set(dev) & set(test))
    assert sorted(train + dev + test) == ids
    assert split_queries(ids, seed=1) == (train, dev, test)
    assert split_queries(ids, seed=2) != (train, dev, test)
