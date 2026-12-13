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

## Day 2

**Built**
- BM25 (k1 = 1.2, b = 0.75). The idf is log(1 + (N - df + 0.5) / (df + 0.5)), so it never goes negative.
  A query is tokenized the same way as the documents, and each distinct query term adds its score
  to every document that contains it.
- Boolean search: AND, OR, NOT and parentheses. It is a small recursive descent parser, and AND, OR
  and NOT work by merging sorted postings lists.
- 12 tests: 7 for BM25 (one checks a score against a hand calculation) and 5 for boolean search.

**Decisions and reasons**
- Precedence is NOT, then AND, then OR, as in most search syntaxes. `heat OR plate AND cone` means
  `heat OR (plate AND cone)`. There is a test for it.
- NOT is taken against every indexed document, so `NOT heat` returns all the documents without heat.
- A repeated query word counts once. Query term frequency is not part of the BM25 score I am using.
- An unknown word matches nothing instead of raising an error, so one typo does not crash a search.
- Ties in score are broken by doc id, so results come out in the same order every run.

## Day 3

**Built**
- `data.py`: reads the Cranfield files (SMART format) for documents, queries and relevance judgements.
- `metrics.py`: precision@k, recall@k, average precision and nDCG@k, each tested against values worked
  out by hand.
- `evaluate.py`: a seeded 50/20/30 split of the queries into train, dev and test, and a function that
  runs any search function over a set of queries and averages the four metrics.
- `scripts/baseline.py`: runs BM25 on the test queries and prints the numbers.

**Decisions and reasons**
- A document is its title plus its abstract. The author and journal fields are left out, because they
  would add words that have nothing to do with the topic.
- Cranfield codes 1 to 4 count as relevant, and I flip them into grades 4 to 1 so a bigger number means
  more relevant. Any other code (for example -1) is dropped.
- Average precision divides by the number of relevant documents, not the number found. Otherwise a
  system that finds one relevant document and stops would score a perfect 1.0.
- The query split uses a fixed seed. From now on I tune only on dev and report only on test, so the
  results are not tuned to the same queries they are measured on.
- Data files stay out of git (`data/` is in `.gitignore`), so the README says where to get them.

**What I found in the real files**
- The VT copy of `CRAN.REL` has four columns (`1 184 0 0`), and the third is 0 for every line I looked at.
  `CRANQREL.TXT` on the same site only describes Cleverdon's 1 to 4 scale. It does not hold the codes.
  My first loader read the third column as the grade, so it threw away every judgement and the baseline
  had no queries to run on.
- Fix: if a file has no codes from 1 to 4, every judged document counts as relevant. nDCG is then
  computed with binary gains, so it is not directly comparable to nDCG from graded judgements.
- The first baseline run gave MAP 0.016, which is far too low. Only 152 of the 225 queries had judgements.
  The cause: `CRAN.QRY` keeps the original query numbers (1 to 365 with gaps) and `CRAN.REL` numbers the
  same 225 queries 1 to 225. The 152 that did match were matched to the wrong queries. `align_query_ids`
  renumbers the queries by their order in the file. After that, plain BM25 gets a MAP of about 0.4.
- `CRAN.ALL` has 1399 documents, not 1400. Document 1217 is not in the file.

**Next (Day 4)**
- Stemming, then tuning k1 and b on the dev queries.
