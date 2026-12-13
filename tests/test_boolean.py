import random

import pytest

from searchlab.boolean import BooleanSearcher, difference, intersect, union
from searchlab.index import InvertedIndex
from tests.test_index import DOCS


def searcher():
    return BooleanSearcher(InvertedIndex.build(DOCS))


def test_and_or_not():
    s = searcher()
    assert s.search("heat AND supersonic") == [1]
    assert s.search("heat AND NOT supersonic") == [2, 3]
    assert s.search("plate OR cone") == [0, 2, 4]
    assert s.search("NOT heat") == [0, 4]


def test_parentheses_change_the_meaning():
    s = searcher()
    assert s.search("(heat OR plate) AND NOT transfer") == [2, 4]
    assert s.search("heat OR plate AND cone") == [1, 2, 3]   # AND binds tighter than OR


def test_unknown_term_matches_nothing():
    s = searcher()
    assert s.search("zebra") == []
    assert s.search("zebra OR plate") == [2, 4]


def test_bad_queries_raise():
    s = searcher()
    with pytest.raises(ValueError):
        s.search("heat AND (plate")
    with pytest.raises(ValueError):
        s.search("heat plate")
    with pytest.raises(ValueError):
        s.search("heat AND")


def test_set_operations_agree_with_python_sets():
    rng = random.Random(3)
    for _ in range(200):
        a = sorted(rng.sample(range(100), rng.randrange(0, 30)))
        b = sorted(rng.sample(range(100), rng.randrange(0, 30)))
        assert intersect(a, b) == sorted(set(a) & set(b))
        assert union(a, b) == sorted(set(a) | set(b))
        assert difference(a, b) == sorted(set(a) - set(b))
