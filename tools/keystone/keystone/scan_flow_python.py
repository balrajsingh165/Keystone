"""Follow user input through a Python file with the standard ``ast`` parser.

A value is user input when it comes from a web request (``request.args``, ``request.form`` and
the like), ``input()`` or ``sys.argv``, or is a parameter of a route handler such as
``@app.get(...)``. It stays user input through assignments, f-strings, ``+`` and ``%``, string
methods and calls to functions in the same file that return what they are given. Conversions
such as ``int()`` or ``shlex.quote()`` end it. Each function is followed once with clean
parameters and, when a call passes it user input, once more with tainted parameters.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field

from keystone.scan_flow import Flow

REQUEST_NAMES = frozenset({"request", "req"})
REQUEST_FIELDS = frozenset(
    {
        "args", "form", "json", "values", "data", "files", "cookies", "headers", "GET", "POST",
        "body", "query_params", "path_params", "get_json", "get_data", "content", "stream",
    }
)  # fmt: skip
ROUTE_DECORATORS = frozenset({"route", "get", "post", "put", "patch", "delete", "api_route"})
NOT_INPUT_PARAMETERS = frozenset({"self", "cls", "request", "db", "session", "background_tasks"})
SANITISERS = frozenset(
    {
        "int", "float", "bool", "len", "abs", "round", "UUID", "uuid.UUID", "shlex.quote",
        "quote", "html.escape", "escape", "markupsafe.escape", "re.escape", "secure_filename",
        "os.path.basename", "Decimal", "date.fromisoformat", "datetime.fromisoformat",
    }
)  # fmt: skip
STRING_METHODS = frozenset(
    {
        "format", "strip", "lstrip", "rstrip", "lower", "upper", "replace", "join", "encode",
        "decode", "split", "removeprefix", "removesuffix", "title", "casefold", "get", "getlist",
        "pop", "copy", "values", "items", "keys", "read", "readline",
    }
)  # fmt: skip
SINK_BY_LAST = {
    "execute": "sql", "executemany": "sql", "executescript": "sql", "raw": "sql", "text": "sql",
    "render_template_string": "template", "from_string": "template", "Template": "template",
    "redirect": "redirect", "HttpResponseRedirect": "redirect", "RedirectResponse": "redirect",
    "send_file": "path", "urlopen": "ssrf",
}  # fmt: skip
SINK_BY_NAME = {
    "eval": "code", "exec": "code", "compile": "code", "open": "path", "io.open": "path",
    "os.system": "command", "os.popen": "command", "os.remove": "path", "os.unlink": "path",
    "shutil.rmtree": "path", "pickle.loads": "deserialize", "pickle.load": "deserialize",
    "marshal.loads": "deserialize", "yaml.unsafe_load": "deserialize",
    "jsonpickle.decode": "deserialize",
}  # fmt: skip
HTTP_CLIENTS = ("requests.", "httpx.", "session.", "client.", "aiohttp.")
HTTP_METHODS = frozenset({"get", "post", "put", "patch", "delete", "head", "request", "stream"})

Taint = tuple[int, str]


def dotted(node: ast.AST) -> str:
    """Return a call target such as ``os.path.join`` as text, or "" when it is not a plain name."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = dotted(node.value)
        return f"{base}.{node.attr}" if base else ""
    return ""


def _request_root(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Name)
        and node.id in REQUEST_NAMES
        or (isinstance(node, ast.Attribute) and node.attr == "request")
    )


def source_of(node: ast.AST) -> Taint | None:
    """Return (line, text) when ``node`` itself reads user input."""
    if (
        isinstance(node, ast.Attribute)
        and node.attr in REQUEST_FIELDS
        and _request_root(node.value)
    ):
        return node.lineno, ast.unparse(node)
    if isinstance(node, ast.Call) and dotted(node.func) == "input":
        return node.lineno, "input()"
    if isinstance(node, ast.Attribute) and dotted(node) == "sys.argv":
        return node.lineno, "sys.argv"
    return None


@dataclass
class FileFlows:
    """The state of one file's analysis: its functions, their summaries and the flows found."""

    functions: dict[str, ast.FunctionDef | ast.AsyncFunctionDef]
    passes_input: set[str] = field(default_factory=set)
    followed: set[str] = field(default_factory=set)
    flows: list[Flow] = field(default_factory=list)
    pending: list[tuple[str, Taint]] = field(default_factory=list)


class Scope:
    """The names that hold user input in one function body, and where each came from."""

    def __init__(self, state: FileFlows, tainted: dict[str, Taint] | None = None) -> None:
        """Start a scope with the given tainted names."""
        self.state = state
        self.tainted: dict[str, Taint] = dict(tainted or {})

    def taint(self, node: ast.AST | None) -> Taint | None:
        """Return where the user input in ``node`` came from, or None when it holds none."""
        if node is None:
            return None
        found = source_of(node)
        if found:
            return found
        if isinstance(node, ast.Name):
            return self.tainted.get(node.id)
        if isinstance(node, ast.Call):
            return self._call_taint(node)
        if isinstance(node, (ast.Lambda, ast.FunctionDef, ast.AsyncFunctionDef)):
            return None
        return next(filter(None, map(self.taint, ast.iter_child_nodes(node))), None)

    def _call_taint(self, node: ast.Call) -> Taint | None:
        name = dotted(node.func)
        if source_of(node.func):
            return source_of(node.func)
        if name in SANITISERS or name.rsplit(".", 1)[-1] in SANITISERS:
            return None
        arguments = [*node.args, *(keyword.value for keyword in node.keywords)]
        argument_taint = next(filter(None, map(self.taint, arguments)), None)
        if name in self.state.functions:
            if argument_taint:
                self.state.pending.append((name, argument_taint))
            return argument_taint if name in self.state.passes_input else None
        if isinstance(node.func, ast.Attribute) and node.func.attr in STRING_METHODS:
            return self.taint(node.func.value) or argument_taint
        if name in ("str", "repr", "bytes", "f", "format"):
            return argument_taint
        return None

    def assign(self, targets: list[ast.expr], value: Taint | None, keep: bool = False) -> None:
        """Mark each target name as holding ``value``, or clear it when the value is clean."""
        for target in targets:
            names = [n.id for n in ast.walk(target) if isinstance(n, ast.Name)]
            for name in names:
                if value:
                    self.tainted[name] = value
                elif not keep:
                    self.tainted.pop(name, None)

    def statement(self, node: ast.stmt) -> None:
        """Update the tainted names for one statement and record any flow into a sink."""
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return
        self._sinks(node)
        if isinstance(node, ast.Assign):
            self.assign(node.targets, self.taint(node.value))
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign)) and node.value is not None:
            keep = isinstance(node, ast.AugAssign)
            self.assign([node.target], self.taint(node.value), keep=keep)
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            self.assign([node.target], self.taint(node.iter), keep=True)
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            for item in node.items:
                targets = [item.optional_vars] if item.optional_vars else []
                self.assign(targets, self.taint(item.context_expr), keep=True)
        for block in ("body", "orelse", "finalbody", "handlers"):
            for child in getattr(node, block, []):
                self.statement(child)

    def _sinks(self, node: ast.stmt) -> None:
        """Record every call in the statement whose dangerous argument holds user input."""
        for call in _calls(node):
            if dotted(call.func) in self.state.functions:
                self._call_taint(call)
            kind, argument = sink_of(call)
            found = self.taint(argument) if kind else None
            if kind and found:
                self.state.flows.append(Flow(kind, call.lineno, found[0], found[1]))


def _calls(node: ast.stmt) -> list[ast.Call]:
    """Return the calls in a statement's own expressions, not in nested blocks or functions."""
    calls: list[ast.Call] = []
    pending: list[ast.AST] = [
        child
        for name, child in ast.iter_fields(node)
        if name not in ("body", "orelse", "finalbody", "handlers") and isinstance(child, ast.AST)
    ]
    pending += [
        item
        for name, value in ast.iter_fields(node)
        if name not in ("body", "orelse", "finalbody", "handlers") and isinstance(value, list)
        for item in value
        if isinstance(item, ast.AST)
    ]
    while pending:
        current = pending.pop()
        if isinstance(current, (ast.Lambda, ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if isinstance(current, ast.Call):
            calls.append(current)
        pending.extend(ast.iter_child_nodes(current))
    return calls


def _keyword(call: ast.Call, name: str) -> ast.expr | None:
    return next((k.value for k in call.keywords if k.arg == name), None)


def _http_sink(call: ast.Call, name: str) -> ast.expr | None:
    """Return the URL argument of an HTTP client call, or None when it is not one."""
    method = name.rsplit(".", 1)[-1]
    if method not in HTTP_METHODS or not name.startswith(HTTP_CLIENTS):
        return None
    position = 1 if method == "request" else 0
    positional = call.args[position] if len(call.args) > position else None
    return _keyword(call, "url") or positional


def sink_of(call: ast.Call) -> tuple[str, ast.expr | None]:
    """Return the kind of sink a call is and the argument that must not hold user input."""
    name = dotted(call.func)
    first = call.args[0] if call.args else None
    url = _http_sink(call, name)
    if url is not None:
        return "ssrf", url
    if name.startswith("subprocess.") and isinstance(_keyword(call, "shell"), ast.Constant):
        shell = _keyword(call, "shell")
        return ("command", first) if getattr(shell, "value", False) is True else ("", None)
    if name == "yaml.load" and _keyword(call, "Loader") is None:
        return "deserialize", first
    kind = SINK_BY_NAME.get(name) or SINK_BY_LAST.get(name.rsplit(".", 1)[-1], "")
    if kind == "sql" and isinstance(first, ast.Constant):
        return "", None
    return kind, first if kind else None


def _route_parameters(function: ast.FunctionDef | ast.AsyncFunctionDef) -> dict[str, Taint]:
    """Return the parameters of a web route handler, which carry user input."""
    routes = [
        decorator
        for decorator in function.decorator_list
        if isinstance(decorator, ast.Call)
        and isinstance(decorator.func, ast.Attribute)
        and decorator.func.attr in ROUTE_DECORATORS
    ]
    if not routes:
        return {}
    names = [a.arg for a in [*function.args.args, *function.args.kwonlyargs]]
    return {
        name: (function.lineno, f"route parameter {name}")
        for name in names
        if name not in NOT_INPUT_PARAMETERS
    }


def _parameters(function: ast.FunctionDef | ast.AsyncFunctionDef, origin: Taint) -> dict:
    names = [
        a.arg for a in [*function.args.posonlyargs, *function.args.args, *function.args.kwonlyargs]
    ]
    return {name: origin for name in names if name not in ("self", "cls")}


def _summaries(state: FileFlows) -> None:
    """Find which functions return a value built from their parameters, to a fixed point."""
    for _ in range(3):
        before = set(state.passes_input)
        for name, function in state.functions.items():
            scope = Scope(FileFlows(state.functions, set(state.passes_input)))
            scope.tainted = _parameters(function, (function.lineno, "parameter"))
            for statement in function.body:
                scope.statement(statement)
            returns = [n for n in ast.walk(function) if isinstance(n, ast.Return)]
            if any(scope.taint(r.value) for r in returns):
                state.passes_input.add(name)
        if state.passes_input == before:
            return


def _follow(state: FileFlows, body: list[ast.stmt], tainted: dict[str, Taint]) -> None:
    scope = Scope(state, tainted)
    for statement in body:
        scope.statement(statement)


def python_flows(text: str) -> list[Flow]:
    """Return every flow of user input into a sink found in one Python file."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return []
    functions = {
        node.name: node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    state = FileFlows(functions)
    _summaries(state)
    _follow(state, tree.body, {})
    for function in functions.values():
        _follow(state, function.body, _route_parameters(function))
    while state.pending:
        name, origin = state.pending.pop()
        if name not in state.followed:
            state.followed.add(name)
            _follow(state, functions[name].body, _parameters(functions[name], origin))
    return state.flows
