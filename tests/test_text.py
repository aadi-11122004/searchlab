from searchlab.text import tokenize

def test_lowercases_and_splits_on_punctuation():
    assert tokenize("Heat-Transfer, in PLATES!") == ["heat", "transfer", "plates"]


def test_drops_stopwords():
    assert tokenize("the flow of a fluid") == ["flow", "fluid"]


def test_keeps_duplicates_and_order():
    assert tokenize("heat heat HEAT cold") == ["heat", "heat", "heat", "cold"]


def test_keeps_numbers():
    assert tokenize("Mach 2 flow") == ["mach", "2", "flow"]


def test_empty_and_punctuation_only():
    assert tokenize("") == []
    assert tokenize("...!!!") == []