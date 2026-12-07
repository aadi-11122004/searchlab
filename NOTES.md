# Notes

## Day 1

**Built**
- Tokenizer: lowercases, splits on non-alphanumerics, drops stopwords. 5 tests.
- Inverted index: maps each term to a sorted list of (doc id, term frequency), and stores each
  document's length. 6 tests, checked against a hand-made 5-document corpus and a naive count.
- Repo set up and pushed to GitHub.

**Decisions and reasons**
- Documents must be added in increasing id order, so every postings list stays sorted. Boolean AND
  will merge two sorted lists, so this matters tomorrow.
- Each document's length is stored at indexing time, because BM25 normalises term frequency by it.
- Duplicate tokens are kept, since term frequency is counted from them.

**Checking that the tests catch real faults**

I broke the code on purpose in five ways, saw which tests failed, then reverted each change.

| Change | What failed | Why |
| Removed `.lower()` in `tokenize` | 4 tests failed, in `test_text.py` and `test_index.py` |The regex only matches lowercase letters, so `Heat` became `eat` and `Mach` became `ach`. The capital letter was silently dropped, not kept. |

| Counted each term once (`set(tokens)`) instead of with `Counter` | `test_term_frequency_counts_repeats` | Every term frequency became 1, which would have made BM25 ignore repeated words. |

| Made `get` use `self.postings[term]` | `test_df_and_unknown_term` with `KeyError: 'zebra'` | An unknown query word would crash the search instead of matching nothing. |

| Added documents in reverse id order | 3 tests, including `test_postings_are_sorted_by_doc_id` | The postings lists came out unsorted, which would break boolean AND merging. |

| Removed `"a"` from the stopwords | `test_drops_stopwords` and `test_document_lengths_and_average` | `a` stayed in the tokens, which changed the document lengths BM25 depends on. |

After each change I ran `git checkout -- .` and confirmed 11 tests passed again.

**Next (Day 2)**
- BM25 scoring and ranking, then boolean queries (AND, OR, NOT) by merging postings lists.