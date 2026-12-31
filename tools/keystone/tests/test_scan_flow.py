"""Tests for the data-flow checks: user input followed across lines and functions to a sink."""

from __future__ import annotations

import pytest

from keystone.scan_flow_python import python_flows
from keystone.scan_flow_text import arguments, code_view, text_flows
from keystone.scan_sast import scan_code

PYTHON_APP = """
import os, subprocess, requests
from flask import request, redirect

def where(value):
    return "name = '" + value + "'"

def run(command):
    subprocess.run(command, shell=True)

@app.route("/orders")
def orders():
    name = request.args.get("name")
    query = "SELECT * FROM orders WHERE " + where(name)
    cursor.execute(query)
    cursor.execute("SELECT * FROM orders WHERE name = %s", (name,))
    count = int(request.args["count"])
    os.system("report %d" % count)
    run("archive " + name)
    requests.get(request.form["callback"], timeout=5)
    return redirect(name)

@app.get("/files/{file_name}")
def download(file_name: str, db):
    return open(file_name).read()
"""


def _kinds(flows: list) -> set[tuple[str, int]]:
    return {(flow.kind, flow.line) for flow in flows}


def test_python_input_is_followed_through_assignments_and_functions() -> None:
    found = _kinds(python_flows(PYTHON_APP))
    assert ("sql", 15) in found
    assert ("command", 9) in found
    assert ("ssrf", 20) in found
    assert ("redirect", 21) in found
    assert ("path", 25) in found


def test_python_bound_parameters_and_conversions_are_safe() -> None:
    lines = {line for _, line in _kinds(python_flows(PYTHON_APP))}
    assert 16 not in lines
    assert 18 not in lines
    assert python_flows("def broken(:\n") == []


def test_flow_is_reported_with_its_source_line() -> None:
    findings = [f for f in scan_code("app/views.py", PYTHON_APP) if f.rule_id == "KS-FLOW-001"]
    assert len(findings) == 1
    assert findings[0].severity == "critical"
    assert "on line 13" in findings[0].why
    assert findings[0].cwe == "CWE-89"


def test_flow_already_reported_by_a_line_rule_is_not_repeated() -> None:
    text = 'from flask import request\nq = request.args["q"]\ncursor.execute(f"SELECT {q}")\n'
    findings = scan_code("app/search.py", text)
    assert [f.line for f in findings if f.cwe == "CWE-89"] == [3]


def test_flows_in_test_files_are_rated_lower() -> None:
    findings = scan_code("tests/test_views.py", PYTHON_APP)
    sql = next(f for f in findings if f.rule_id == "KS-FLOW-001")
    assert sql.severity == "high"


@pytest.mark.parametrize(
    ("language", "code", "expected"),
    [
        (
            "javascript",
            "const { id } = req.query;\nconst sql = `SELECT * FROM t WHERE id = ${id}`;\n"
            "await db.query(sql);\nawait db.query('SELECT * FROM t WHERE id = $1', [id]);\n",
            {("sql", 3)},
        ),
        (
            "java",
            "List<Row> find(@RequestParam String name) {\n"
            '    String sql = "SELECT * FROM t WHERE n = \'" + name + "\'";\n'
            "    return jdbc.queryForList(sql);\n}\n",
            {("sql", 3)},
        ),
        (
            "go",
            'id := r.URL.Query().Get("id")\nq := fmt.Sprintf("SELECT %s", id)\n'
            'rows, err := db.Query(q)\ndb.QueryContext(ctx, "SELECT 1 WHERE id = $1", id)\n'
            "http.Redirect(w, r, id, 302)\n",
            {("sql", 3), ("redirect", 5)},
        ),
        (
            "kotlin",
            "fun get(@RequestParam name: String) {\n"
            "    val sql = \"SELECT * FROM t WHERE n = '$name'\"\n    jdbc.queryForList(sql)\n}\n",
            {("sql", 3)},
        ),
        (
            "csharp",
            "IActionResult Get([FromQuery] string name) {\n"
            "    var sql = $\"SELECT * FROM t WHERE n = '{name}'\";\n"
            "    using var cmd = new SqlCommand(sql, conn);\n    return Redirect(name);\n}\n",
            {("sql", 3), ("redirect", 4)},
        ),
    ],
)
def test_other_languages_follow_input_to_sinks(language: str, code: str, expected: set) -> None:
    assert _kinds(text_flows(code, language)) == expected


def test_words_inside_strings_are_not_variables() -> None:
    code = "const name = req.query.name;\nawait db.query('SELECT name FROM users');\n"
    assert text_flows(code, "javascript") == []
    assert code_view("'name' + `x ${id}`", "javascript").split() == ["+", "id"]
    assert arguments('"a, b", f(x, y), z) + 1') == ['"a, b"', " f(x, y)", " z"]


def test_sanitised_values_do_not_reach_sinks() -> None:
    code = "const n = parseInt(req.query.n);\nawait db.query('SELECT ' + n);\n"
    assert text_flows(code, "javascript") == []
    assert text_flows("x := 1\n", "ruby") == []
