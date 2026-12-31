"""Data-flow checks for ``keystone scan``: follow user input to the call that misuses it.

The line rules in ``scan_rules`` see one line at a time. These checks follow a value from the
place it enters (a request parameter, a form field, a command-line argument) through assignments,
string building and calls to functions in the same file, to a dangerous call such as a SQL query,
a shell command or an outbound request. Python files are read with the standard ``ast`` parser;
other languages with a line-based tracker in ``scan_flow_text``. A flow that the line rules
already report on the same line is not reported twice.
"""

from __future__ import annotations

from dataclasses import dataclass

from keystone.scan_model import Finding, snippet
from keystone.scan_rules import ACCESS, INJECTION, INTEGRITY
from keystone.scan_secrets import mask_secrets

SSRF = "A10:2021 Server-Side Request Forgery"
CWE_URL = "https://cwe.mitre.org/data/definitions/{number}.html"
MAX_SOURCE_TEXT = 60


@dataclass(frozen=True)
class Flow:
    """User input found to reach a sink: the sink's kind and line, and where the input entered."""

    kind: str
    line: int
    source_line: int
    source: str


@dataclass(frozen=True)
class FlowKind:
    """How one kind of sink is reported."""

    rule_id: str
    title: str
    severity: str
    cwe: str
    owasp: str
    why: str
    fix: str
    fix_example: str


FLOW_KINDS = {
    "sql": FlowKind(
        "KS-FLOW-001",
        "User input reaches a SQL query",
        "critical",
        "CWE-89",
        INJECTION,
        "Text that came from the request is built into the SQL statement, so a caller can change "
        "what the database runs and read, change or delete data.",
        "Keep the SQL text constant and pass the value as a bound parameter.",
        'cursor.execute("SELECT * FROM orders WHERE id = %s", (order_id,))',
    ),
    "command": FlowKind(
        "KS-FLOW-002",
        "User input reaches a shell command",
        "critical",
        "CWE-78",
        INJECTION,
        "Text that came from the request becomes part of a command line, so a caller can run "
        "their own commands on the server.",
        "Run the program with an argument list and no shell, and accept only known values.",
        'subprocess.run(["convert", checked_name, "out.png"], check=True)',
    ),
    "code": FlowKind(
        "KS-FLOW-003",
        "User input is run as code",
        "critical",
        "CWE-95",
        INJECTION,
        "Text that came from the request is evaluated as code, which lets a caller run anything "
        "the application can.",
        "Parse the value as data and dispatch on a fixed table of allowed operations.",
        "operation = ALLOWED_OPERATIONS[name]",
    ),
    "deserialize": FlowKind(
        "KS-FLOW-007",
        "User input is deserialized into objects",
        "critical",
        "CWE-502",
        INTEGRITY,
        "Bytes from the request are turned back into objects by a format that can build "
        "arbitrary types, so a crafted payload can run code while it is read.",
        "Accept JSON or another plain format and map it onto known types.",
        "data = json.loads(body)",
    ),
    "path": FlowKind(
        "KS-FLOW-004",
        "User input chooses a file path",
        "high",
        "CWE-22",
        ACCESS,
        "A path built from the request can contain ../ or an absolute path, so a caller can read "
        "or overwrite files outside the folder the code meant to use.",
        "Look the file up by an ID, or take its base name only and check that the resolved path "
        "stays inside the allowed folder.",
        "target = (BASE / Path(name).name).resolve()\nif BASE not in target.parents: raise ...",
    ),
    "ssrf": FlowKind(
        "KS-FLOW-005",
        "User input chooses where the server sends a request",
        "high",
        "CWE-918",
        SSRF,
        "A URL taken from the request lets a caller make the server call internal services, "
        "cloud metadata addresses or other hosts on its behalf.",
        "Pick the host from a fixed allow-list and put only checked values into the path.",
        'url = f"{PARTNER_URLS[partner]}/orders/{int(order_id)}"',
    ),
    "template": FlowKind(
        "KS-FLOW-006",
        "User input is compiled as a template",
        "high",
        "CWE-1336",
        INJECTION,
        "Text from the request is compiled as a template, and template expressions can reach "
        "application objects and run code.",
        "Keep templates in files and pass user values only as template variables.",
        'render_template("greeting.html", name=name)',
    ),
    "xss": FlowKind(
        "KS-FLOW-009",
        "User input is written into the page as HTML",
        "high",
        "CWE-79",
        INJECTION,
        "Text from the request is inserted as HTML, so a caller can add script that runs in "
        "other users' browsers with their session.",
        "Insert it as text (textContent, template escaping) or sanitise it with an HTML "
        "sanitiser first.",
        "element.textContent = name",
    ),
    "redirect": FlowKind(
        "KS-FLOW-008",
        "User input chooses a redirect target",
        "medium",
        "CWE-601",
        ACCESS,
        "A redirect to an address from the request lets a phishing link start on this site and "
        "end on the attacker's.",
        "Redirect only to relative paths or to hosts on an allow-list.",
        'return redirect(url if url.startswith("/") and not url.startswith("//") else "/")',
    ),
}


def _finding(path: str, flow: Flow, masked: list[str]) -> Finding:
    kind = FLOW_KINDS[flow.kind]
    source = flow.source if len(flow.source) <= MAX_SOURCE_TEXT else flow.source[:57] + "..."
    where = "on the same line" if flow.source_line == flow.line else f"on line {flow.source_line}"
    return Finding(
        kind="code",
        rule_id=kind.rule_id,
        title=kind.title,
        severity=kind.severity,
        path=path,
        line=flow.line,
        why=f"{kind.why} The value comes from {source} {where}.",
        fix=kind.fix,
        snippet=snippet(masked, flow.line),
        fix_example=kind.fix_example,
        cwe=kind.cwe,
        owasp=kind.owasp,
        references=(CWE_URL.format(number=kind.cwe.removeprefix("CWE-")),),
    )


def _flows(path: str, text: str, language: str) -> list[Flow]:
    from keystone.scan_flow_python import python_flows
    from keystone.scan_flow_text import text_flows

    if language == "python":
        return python_flows(text)
    return text_flows(text, language)


def scan_flows(path: str, text: str, language: str, known: list[Finding]) -> list[Finding]:
    """Return one finding per flow of user input into a sink, skipping lines already reported.

    ``known`` holds the line-rule findings for the file; a flow on a line where a line rule
    already reported the same weakness adds nothing and is left out.
    """
    reported = {(finding.line, finding.cwe) for finding in known}
    flows = {
        (flow.line, flow.kind): flow
        for flow in _flows(path, text, language)
        if (flow.line, FLOW_KINDS[flow.kind].cwe) not in reported
    }
    if not flows:
        return []
    masked = mask_secrets(text.splitlines())
    return [_finding(path, flows[key], masked) for key in sorted(flows)]
