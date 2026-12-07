import re

STOPWORDS = frozenset(
    "a an and are as at be by for from in is it of on or the to under with".split()
)

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text):
    tokens = _TOKEN.findall(text.lower())
    return [t for t in tokens if t not in STOPWORDS]