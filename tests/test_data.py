from searchlab.data import code_counts, load_docs, load_qrels, load_queries, parse_smart, to_grades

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
