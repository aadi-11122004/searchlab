import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


from searchlab.bm25 import BM25
from searchlab.data import align_query_ids, code_counts, load_docs, load_qrels, load_queries, to_grades
from searchlab.evaluate import evaluate, split_queries
from searchlab.index import InvertedIndex

docs_path, queries_path, qrels_path = sys.argv[1:4]

docs = load_docs(docs_path)
queries = load_queries(queries_path)
qrels = load_qrels(qrels_path)
print("documents:", len(docs), " queries:", len(queries), " queries with judgements:", len(qrels))
print("relevance codes:", dict(code_counts(qrels)))
print("query ids that have judgements:", sum(1 for q in queries if q in qrels))
queries = align_query_ids(queries, qrels)
print("after aligning ids:", sum(1 for q in queries if q in qrels))

grades = to_grades(qrels)
usable = [q for q in queries if q in grades]
train, dev, test = split_queries(usable, seed=0)
print("split:", len(train), "train /", len(dev), "dev /", len(test), "test")

index = InvertedIndex.build(sorted(docs.items()))
bm25 = BM25(index)
print("BM25 on test queries:")
for name, value in evaluate(bm25.search, queries, grades, test).items():
    print("  %-10s %.3f" % (name, value))
