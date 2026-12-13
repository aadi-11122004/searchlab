import re

from .text import tokenize

_TOKEN = re.compile(r"\(|\)|[A-Za-z0-9]+")


def intersect(a, b):
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            out.append(a[i])
            i += 1
            j += 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    return out


def union(a, b):
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            out.append(a[i])
            i += 1
            j += 1
        elif a[i] < b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    out.extend(a[i:])
    out.extend(b[j:])
    return out


def difference(a, b):
    # items of a that are not in b
    out, j = [], 0
    for x in a:
        while j < len(b) and b[j] < x:
            j += 1
        if j == len(b) or b[j] != x:
            out.append(x)
    return out


class BooleanSearcher:
    def __init__(self, index):
        self.index = index
        self.everything = sorted(index.doc_len)

    def search(self, query):
        self.tokens = _TOKEN.findall(query)
        self.pos = 0
        result = self._or()
        if self.pos != len(self.tokens):
            raise ValueError("unexpected token: " + self.tokens[self.pos])
        return result

    def _peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _or(self):
        left = self._and()
        while self._peek() == "OR":
            self.pos += 1
            left = union(left, self._and())
        return left

    def _and(self):
        left = self._not()
        while self._peek() == "AND":
            self.pos += 1
            left = intersect(left, self._not())
        return left

    def _not(self):
        if self._peek() == "NOT":
            self.pos += 1
            return difference(self.everything, self._not())
        return self._atom()

    def _atom(self):
        tok = self._peek()
        if tok is None:
            raise ValueError("query ended too early")
        self.pos += 1
        if tok == "(":
            inner = self._or()
            if self._peek() != ")":
                raise ValueError("missing closing parenthesis")
            self.pos += 1
            return inner
        terms = tokenize(tok)
        if not terms:
            return []
        return [doc_id for doc_id, _ in self.index.get(terms[0])]
