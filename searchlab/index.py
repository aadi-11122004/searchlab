from collections import Counter

from .text import tokenize


class InvertedIndex:
    def __init__(self):
        self.postings = {}   # term -> list of (doc_id, tf)
        self.doc_len = {}    # doc_id -> number of tokens

    def add(self, doc_id, text):
        tokens = tokenize(text)
        self.doc_len[doc_id] = len(tokens)
        for term, tf in Counter(tokens).items():
            self.postings.setdefault(term, []).append((doc_id, tf))

    @classmethod
    def build(cls, docs):
        index = cls()
        for doc_id, text in docs:
            index.add(doc_id, text)
        return index

    @property
    def n_docs(self):
        return len(self.doc_len)

    @property
    def avg_len(self):
        return sum(self.doc_len.values()) / self.n_docs if self.n_docs else 0.0

    def df(self, term):
        return len(self.postings.get(term, []))

    def get(self, term):
        return self.postings.get(term, [])