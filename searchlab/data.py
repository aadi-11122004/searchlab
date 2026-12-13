import re
from collections import Counter

_TAG = re.compile(r"^\.([A-Z])\b")


def parse_smart(path):
    # SMART format: ".I <id>" starts a record, then ".T", ".A", ".B", ".W" tags
    # each followed by lines of text until the next tag
    rec_id, tag, fields = None, None, {}
    with open(path, encoding="latin-1") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith(".I"):
                if rec_id is not None:
                    yield rec_id, fields
                rec_id, tag, fields = int(line.split()[1]), None, {}
                continue
            m = _TAG.match(line)
            if m:
                tag = m.group(1)
                fields.setdefault(tag, "")
            elif tag is not None:
                fields[tag] += line + " "
    if rec_id is not None:
        yield rec_id, fields


def load_docs(path):
    # title + abstract only, the author and journal fields would just add noise
    return {i: " ".join([f.get("T", "").strip(), f.get("W", "").strip()]).strip()
            for i, f in parse_smart(path)}


def load_queries(path):
    return {i: f.get("W", "").strip() for i, f in parse_smart(path)}


def load_qrels(path):
    # lines look like "1 184 2": query id, doc id, relevance code
    qrels = {}
    with open(path, encoding="latin-1") as f:
        for line in f:
            parts = line.split()
            if len(parts) < 2 or not (parts[0].isdigit() and parts[1].isdigit()):
                continue
            code = int(parts[2]) if len(parts) > 2 and parts[2].lstrip("-").isdigit() else 1
            qrels.setdefault(int(parts[0]), {})[int(parts[1])] = code
    return qrels


def to_grades(qrels):
    # Some copies of Cranfield carry Cleverdon's codes, 1 (best) to 4 (weakest). Flip them so a bigger
    # number is better and drop anything else (like -1).
    # The VT copy of CRAN.REL has no codes (the third column is 0), so there every judged document
    # is just "relevant" and gets grade 1.
    has_codes = any(1 <= c <= 4 for docs in qrels.values() for c in docs.values())
    out = {}
    for q, docs in qrels.items():
        if has_codes:
            graded = {d: 5 - c for d, c in docs.items() if 1 <= c <= 4}
        else:
            graded = {d: 1 for d in docs}
        if graded:
            out[q] = graded
    return out


def align_query_ids(queries, qrels):
    # In the VT copy of Cranfield, CRAN.QRY keeps the original query numbers (1 to 365 with gaps) while
    # CRAN.REL numbers the same 225 queries 1 to 225 in order. If the ids already agree, leave them alone.
    # If not, and the counts match, renumber the queries 1..N in their original order.
    if all(q in queries for q in qrels):
        return queries
    if len(queries) != len(qrels):
        raise ValueError("query ids do not match the judgements and the counts differ: "
                         "%d queries, %d judged" % (len(queries), len(qrels)))
    return {i: queries[k] for i, k in enumerate(sorted(queries), 1)}


def code_counts(qrels):
    return Counter(c for docs in qrels.values() for c in docs.values())
