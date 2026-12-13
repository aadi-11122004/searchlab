import math

from .text import tokenize


class BM25:
    def __init__(self, index, k1=1.2, b=0.75):
        self.index = index
        self.k1 = k1
        self.b = b

    def idf(self, term):
        n = self.index.n_docs
        df = self.index.df(term)
        return math.log(1 + (n - df + 0.5) / (df + 0.5))

    def score_all(self, query):
        # {doc_id: score} for every document containing at least one query term
        scores = {}
        avg_len = self.index.avg_len
        for term in set(tokenize(query)):
            idf = self.idf(term)
            for doc_id, tf in self.index.get(term):
                length_norm = 1 - self.b + self.b * self.index.doc_len[doc_id] / avg_len
                part = idf * tf * (self.k1 + 1) / (tf + self.k1 * length_norm)
                scores[doc_id] = scores.get(doc_id, 0.0) + part
        return scores

    def search(self, query, k=10):
        scores = self.score_all(query)
        ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
        return ranked[:k]
