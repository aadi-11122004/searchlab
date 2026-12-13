# searchlab

A small search engine in Python that I'm building from scratch to learn how information retrieval works.
The plan is to build an inverted index and BM25 ranking by hand, then add dense retrieval and a learned
reranker, and measure on the Cranfield test collection which parts actually improve the results.

## Status

Work in progress. Done so far:

- Tokenizer (lowercasing, splitting on punctuation, stopword removal)
- Inverted index with term frequencies and document lengths
- BM25 ranking and boolean search (AND, OR, NOT, parentheses)
- Loader for the Cranfield collection, retrieval metrics (precision, recall, MAP, nDCG) and a fixed
  train/dev/test split of the queries

Still to do: stemming, dense retrieval, hybrid ranking, a reranker, and a small demo page.

## Results

Cranfield (1,399 documents, 225 queries), BM25 with k1 = 1.2 and b = 0.75. The queries are split 50/20/30
into train, dev and test with a fixed seed, and these numbers are on the 68 test queries.

| Method | MAP | P@10 | Recall@100 | nDCG@10 |
|---|---|---|---|---|
| BM25, default parameters | 0.439 | 0.319 | 0.748 | 0.545 |

The copy of Cranfield I used (from Virginia Tech) has no relevance grades, so every judged document counts
as relevant and nDCG is computed with binary gains. It is not comparable to nDCG from graded judgements.

To reproduce, download `CRAN.ALL`, `CRAN.QRY` and `CRAN.REL` from
https://fox.cs.vt.edu/VAD1/DOWN/IRCOLLS/ into a `data/` folder (it is not committed), then run:

    python scripts/baseline.py data/CRAN.ALL data/CRAN.QRY data/CRAN.REL

## Setup

    pip install pytest
    python -m pytest -q

Python 3.9 or newer.

## How it works so far

The tokenizer lowercases text, splits it on anything that is not a letter or digit, and drops common words
such as "the" and "of". The inverted index maps each term to a list of (document id, term frequency) pairs.
Documents are added in id order, so every list stays sorted, which will matter for merging lists in boolean
search. The index also stores each document's length, because BM25 needs it.

## Project layout

    searchlab/text.py     tokenizer and stopwords
    searchlab/index.py    inverted index
    searchlab/bm25.py     BM25 ranking
    searchlab/boolean.py  boolean queries
    searchlab/data.py     Cranfield loader
    searchlab/metrics.py  precision, recall, average precision, nDCG
    searchlab/evaluate.py query split and evaluation loop
    scripts/baseline.py   BM25 baseline run
    tests/                unit tests