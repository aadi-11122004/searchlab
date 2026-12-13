import math

import pytest

from searchlab.bm25 import BM25
from searchlab.index import InvertedIndex
from tests.test_index import DOCS


def make():
    return BM25(InvertedIndex.build(DOCS))


def test_idf_is_rarer_term_higher():
    bm = make()
    assert bm.idf("transfer") > bm.idf("heat")     # df 2 vs df 3
    assert bm.idf("heat") == pytest.approx(math.log(1 + (5 - 3 + 0.5) / (3 + 0.5)))


def test_score_matches_hand_calculation():
    # document 2 ("heat conduction thin plate") for the query "heat"
    # N = 5, df = 3, tf = 1, doc length = 4, average length = 22 / 5
    idf = math.log(1 + (5 - 3 + 0.5) / (3 + 0.5))
    norm = 1 - 0.75 + 0.75 * 4 / (22 / 5)
    expected = idf * 1 * (1.2 + 1) / (1 + 1.2 * norm)
    assert make().score_all("heat")[2] == pytest.approx(expected)


def test_scores_add_over_query_terms():
    bm = make()
    both = bm.score_all("heat transfer")
    heat, transfer = bm.score_all("heat"), bm.score_all("transfer")
    assert both[1] == pytest.approx(heat[1] + transfer[1])
    assert both[2] == pytest.approx(heat[2])        # document 2 has no "transfer"


def test_documents_with_more_matching_terms_rank_first():
    top = [doc for doc, _ in make().search("heat transfer")]
    assert top[:2] == [1, 3]


def test_unknown_terms_match_nothing():
    assert make().search("zebra") == []
    assert make().search("the of and") == []        # only stopwords


def test_k_limits_results_and_order_is_descending():
    results = make().search("heat supersonic", k=2)
    assert len(results) == 2
    assert results[0][1] >= results[1][1]


def test_repeated_query_words_do_not_change_the_score():
    bm = make()
    assert bm.score_all("heat") == bm.score_all("heat heat heat")
