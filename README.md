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