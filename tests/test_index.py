from collections import Counter

from searchlab.index import InvertedIndex
from searchlab.text import tokenize

DOCS = [
    (0, "Supersonic flow past a cone"),
    (1, "Heat transfer in supersonic boundary layers"),
    (2, "Heat conduction in a thin plate"),
    (3, "Shock waves and heat transfer at hypersonic speeds"),
    (4, "Plate buckling under compression"),
]


def test_postings_for_known_terms():
    idx = InvertedIndex.build(DOCS)
    assert idx.get("heat") == [(1, 1), (2, 1), (3, 1)]
    assert idx.get("supersonic") == [(0, 1), (1, 1)]
    assert idx.get("plate") == [(2, 1), (4, 1)]


def test_document_lengths_and_average():
    idx = InvertedIndex.build(DOCS)
    # tokens after removing stopwords: 4, 5, 4, 6, 3
    assert [idx.doc_len[i] for i in range(5)] == [4, 5, 4, 6, 3]
    assert idx.n_docs == 5
    assert idx.avg_len == 22 / 5


def test_df_and_unknown_term():
    idx = InvertedIndex.build(DOCS)
    assert idx.df("heat") == 3
    assert idx.df("zebra") == 0
    assert idx.get("zebra") == []


def test_term_frequency_counts_repeats():
    idx = InvertedIndex.build([(0, "heat heat heat"), (1, "heat cold")])
    assert idx.get("heat") == [(0, 3), (1, 1)]


def test_postings_are_sorted_by_doc_id():
    idx = InvertedIndex.build(DOCS)
    for postings in idx.postings.values():
        ids = [d for d, _ in postings]
        assert ids == sorted(ids)


def test_matches_a_naive_count():
    idx = InvertedIndex.build(DOCS)
    naive = {}
    for doc_id, text in DOCS:
        for term, tf in Counter(tokenize(text)).items():
            naive.setdefault(term, []).append((doc_id, tf))
    assert idx.postings == naive