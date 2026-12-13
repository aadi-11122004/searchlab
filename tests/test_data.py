import pytest

from searchlab.data import align_query_ids, code_counts, load_docs, load_qrels, load_queries, parse_smart, to_grades

DOCS = """.I 1
.T
Heat transfer in a plate
.A
Smith, J.
.B
J. Aero. Sci. 1950
.W
Measurements of heat transfer
in a thin plate.
.I 2
.T
Supersonic flow
.W
Flow past a cone.
"""
QUERIES = """.I 001
.W
heat transfer in plates
.I 002
.W
flow past cones
"""
QRELS = "1 1 1\n1 2 4\n2 2 2\n2 1 -1\nnot a line\n"


def write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text)
    return str(p)


def test_parse_smart_splits_records_and_tags(tmp_path):
    recs = dict(parse_smart(write(tmp_path, "d.txt", DOCS)))
    assert set(recs) == {1, 2}
    assert recs[1]["T"].strip() == "Heat transfer in a plate"
    assert "thin plate" in recs[1]["W"]
    assert "A" in recs[1] and "B" in recs[1]


def test_docs_use_title_and_body_but_not_author(tmp_path):
    docs = load_docs(write(tmp_path, "d.txt", DOCS))
    assert docs[1].startswith("Heat transfer in a plate Measurements of heat transfer")
    assert "Smith" not in docs[1] and "Aero" not in docs[1]


def test_queries_keep_leading_zeros_out_of_the_id(tmp_path):
    queries = load_queries(write(tmp_path, "q.txt", QUERIES))
    assert queries == {1: "heat transfer in plates", 2: "flow past cones"}


def test_qrels_parse_and_skip_junk(tmp_path):
    qrels = load_qrels(write(tmp_path, "r.txt", QRELS))
    assert qrels == {1: {1: 1, 2: 4}, 2: {2: 2, 1: -1}}
    assert code_counts(qrels) == {1: 1, 4: 1, 2: 1, -1: 1}


def test_codes_become_grades_and_unwanted_codes_are_dropped(tmp_path):
    grades = to_grades(load_qrels(write(tmp_path, "r.txt", QRELS)))
    assert grades == {1: {1: 4, 2: 1}, 2: {2: 3}}


def test_files_without_codes_count_every_judged_document_as_relevant(tmp_path):
    # the VT copy of CRAN.REL looks like "1 184 0 0"
    qrels = load_qrels(write(tmp_path, "r.txt", "1 184 0 0\n1 29 0 0\n2 5 0 0\n"))
    assert to_grades(qrels) == {1: {184: 1, 29: 1}, 2: {5: 1}}


def test_query_ids_are_renumbered_when_the_files_disagree():
    queries = {1: "a", 2: "b", 4: "c", 9: "d"}
    qrels = {1: {10: 0}, 2: {11: 0}, 3: {12: 0}, 4: {13: 0}}
    assert align_query_ids(queries, qrels) == {1: "a", 2: "b", 3: "c", 4: "d"}


def test_matching_query_ids_are_left_alone():
    queries = {1: "a", 2: "b"}
    assert align_query_ids(queries, {1: {5: 1}, 2: {6: 1}}) == queries


def test_mismatched_ids_with_different_counts_raise():
    with pytest.raises(ValueError):
        align_query_ids({1: "a", 5: "b"}, {1: {1: 1}, 2: {1: 1}, 3: {1: 1}})
