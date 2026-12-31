"""Follow user input line by line in JavaScript, TypeScript, Java, Kotlin, Go and C# files.

There is no parser for these languages in the standard library, so the tracker reads one
statement per line: a name assigned from a request value, or from text built with a tainted name,
holds user input until it is assigned something clean. String literals are blanked before names
are matched, except their interpolated parts, so a word inside a SQL string is not mistaken for a
variable. A sink is a call whose checked argument holds user input; bound query parameters after
the SQL text are not checked, because binding is the safe way to pass them.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from keystone.scan_flow import Flow

ANY_ARGUMENT = -1
MAX_LINE = 2000
COMMENT = re.compile(r"^\s*(?://|\*|/\*)")
STRING = re.compile(r"(\$?@?)(\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`)")
INTERPOLATION = re.compile(r"\$\{([^}]*)\}|\$([A-Za-z_]\w*)")
CSHARP_HOLE = re.compile(r"\{([^{}:]+)(?::[^{}]*)?\}")
IDENTIFIER = re.compile(r"[A-Za-z_$][\w$]*")


@dataclass(frozen=True)
class Sink:
    """A dangerous call: its kind, the pattern up to the opening of its arguments, and which one."""

    kind: str
    pattern: re.Pattern[str]
    argument: int = 0


@dataclass(frozen=True)
class Language:
    """How user input enters, moves and is used in one language."""

    sources: re.Pattern[str]
    parameters: tuple[re.Pattern[str], ...]
    assignments: tuple[re.Pattern[str], ...]
    sanitisers: re.Pattern[str]
    sinks: tuple[Sink, ...]


def _sinks(kind: str, *patterns: str, argument: int = 0) -> tuple[Sink, ...]:
    return tuple(Sink(kind, re.compile(pattern), argument) for pattern in patterns)


JAVASCRIPT = Language(
    sources=re.compile(
        r"\b(?:req|request)\.(?:query|body|params|headers|cookies)\b|\bctx\.(?:query|params)\b"
        r"|\bctx\.request\.body\b|\blocation\.(?:search|hash|href)\b|\bprocess\.argv\b"
        r"|\bevent\.(?:body|queryStringParameters|pathParameters)\b|\bdocument\.cookie\b"
    ),
    parameters=(),
    assignments=(
        re.compile(
            r"^\s*(?:export\s+)?(?:const|let|var)\s*\{(?P<names>[^}]*)\}\s*=\s*(?P<value>.+)$"
        ),
        re.compile(
            r"^\s*(?:export\s+)?(?:const|let|var)\s+(?P<names>[A-Za-z_$][\w$]*)\s*"
            r"(?::\s*[^=]+)?=\s*(?P<value>.+)$"
        ),
        re.compile(r"^\s*(?P<names>[A-Za-z_$][\w$]*)\s*\+?=\s*(?P<value>[^=].*)$"),
    ),
    sanitisers=re.compile(
        r"^\s*(?:await\s+)?(?:parseInt|parseFloat|Number|Boolean|encodeURIComponent|encodeURI"
        r"|validator\.\w+|Math\.\w+|path\.basename|DOMPurify\.sanitize)\s*\("
    ),
    sinks=(
        *_sinks("sql", r"\.(?:query|execute|raw|\$queryRawUnsafe|\$executeRawUnsafe)\s*\("),
        *_sinks("command", r"\b(?:exec|execSync)\s*\("),
        *_sinks("code", r"(?<![\w.])eval\s*\(", r"\bnew\s+Function\s*\("),
        *_sinks(
            "path",
            r"\bfs\.(?:readFile|readFileSync|writeFile|writeFileSync|createReadStream|unlink"
            r"|unlinkSync|rm|rmSync)\s*\(",
            r"\bres\.sendFile\s*\(",
        ),
        *_sinks(
            "ssrf", r"(?<![\w.])fetch\s*\(", r"\baxios(?:\.(?:get|post|put|delete|patch))?\s*\("
        ),
        *_sinks("ssrf", r"\bhttps?\.(?:get|request)\s*\("),
        *_sinks("redirect", r"\bres\.redirect\s*\("),
        *_sinks("xss", r"\.(?:innerHTML|outerHTML)\s*\+?=", r"\bdocument\.write\s*\("),
        *_sinks("xss", r"dangerouslySetInnerHTML\s*=\s*\{\{\s*__html\s*:"),
    ),
)

JAVA_SOURCES = re.compile(
    r"\brequest\.get(?:Parameter|ParameterValues|Header|QueryString|Cookies|InputStream|Reader)"
    r"\s*\(|\bgetParameter\s*\("
)
SPRING_ANNOTATION = (
    r"@(?:RequestParam|PathVariable|RequestBody|RequestHeader|CookieValue)\b(?:\([^)]*\))?"
)
JAVA_SINKS = (
    *_sinks(
        "sql",
        r"\.(?:executeQuery|executeUpdate|execute|addBatch|prepareStatement|prepareCall"
        r"|createQuery|createNativeQuery|queryForList|queryForObject|queryForMap)\s*\(",
    ),
    *_sinks("command", r"\bRuntime\.getRuntime\(\)\.exec\s*\(", r"\bnew\s+ProcessBuilder\s*\("),
    *_sinks(
        "path",
        r"\bnew\s+(?:File|FileInputStream|FileOutputStream|FileReader|FileWriter)\s*\(",
        r"\b(?:Paths\.get|Path\.of)\s*\(",
    ),
    *_sinks(
        "ssrf",
        r"\bnew\s+URL\s*\(",
        r"\bURI\.create\s*\(",
        r"\.(?:getForObject|getForEntity|postForObject|postForEntity)\s*\(",
    ),
    *_sinks("redirect", r"\.sendRedirect\s*\("),
    *_sinks("deserialize", r"\bnew\s+ObjectInputStream\s*\("),
    *_sinks("code", r"\bScriptEngine\b.*\.eval\s*\(", r"\bengine\.eval\s*\("),
)
JAVA_SANITISERS = re.compile(
    r"^\s*(?:Integer\.parseInt|Long\.parseLong|Integer\.valueOf|Long\.valueOf|UUID\.fromString"
    r"|Encode\.\w+|StringEscapeUtils\.\w+|HtmlUtils\.htmlEscape|FilenameUtils\.getName)\s*\("
    r"|\.to(?:Int|Long|Double|BigDecimal)(?:OrNull)?\(\)\s*;?\s*$"
)

JAVA = Language(
    sources=JAVA_SOURCES,
    parameters=(
        re.compile(
            SPRING_ANNOTATION + r"\s+(?:final\s+)?[\w<>\[\],.?]+(?:\s*<[^>]*>)?\s+(?P<name>\w+)"
        ),
    ),
    assignments=(
        re.compile(
            r"^\s*(?:final\s+)?(?:[\w.]+(?:<[^=;]*>)?(?:\[\])?\s+)(?P<names>\w+)\s*="
            r"\s*(?P<value>[^=].*)$"
        ),
        re.compile(r"^\s*(?P<names>\w+)\s*\+?=\s*(?P<value>[^=].*)$"),
    ),
    sanitisers=JAVA_SANITISERS,
    sinks=JAVA_SINKS,
)

KOTLIN = Language(
    sources=JAVA_SOURCES,
    parameters=(re.compile(SPRING_ANNOTATION + r"\s+(?P<name>\w+)\s*:"),),
    assignments=(
        re.compile(r"^\s*(?:val|var)\s+(?P<names>\w+)\s*(?::\s*[\w<>?, .]+)?=\s*(?P<value>.+)$"),
        re.compile(r"^\s*(?P<names>\w+)\s*\+?=\s*(?P<value>[^=].*)$"),
    ),
    sanitisers=JAVA_SANITISERS,
    sinks=JAVA_SINKS,
)

GO = Language(
    sources=re.compile(
        r"\br\.(?:URL\.Query\(\)\.Get|FormValue|PostFormValue|Header\.Get|URL\.Path|URL\.RawQuery)"
        r"\b|\bmux\.Vars\s*\(|\bc\.(?:Query|Param|PostForm|DefaultQuery|GetHeader)\s*\("
        r"|\bos\.Args\b"
    ),
    parameters=(),
    assignments=(
        re.compile(
            r"^\s*(?:var\s+)?(?P<names>[A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*)*)\s*:?=\s*(?P<value>[^=].*)$"
        ),
    ),
    sanitisers=re.compile(
        r"^\s*(?:strconv\.(?:Atoi|ParseInt|ParseFloat|ParseBool)|uuid\.Parse|url\.QueryEscape"
        r"|html\.EscapeString|filepath\.Base)\s*\("
    ),
    sinks=(
        *_sinks("sql", r"\.(?:Query|QueryRow|Exec|Raw|Prepare)\s*\("),
        *_sinks("sql", r"\.(?:QueryContext|QueryRowContext|ExecContext)\s*\(", argument=1),
        *_sinks("command", r"\bexec\.Command(?:Context)?\s*\(", argument=ANY_ARGUMENT),
        *_sinks("path", r"\bos\.(?:Open|OpenFile|ReadFile|WriteFile|Remove|RemoveAll|Create)\s*\("),
        *_sinks("path", r"\bhttp\.ServeFile\s*\(", argument=2),
        *_sinks("ssrf", r"\bhttp\.(?:Get|Post|Head)\s*\("),
        *_sinks("ssrf", r"\bhttp\.NewRequest\s*\(", argument=1),
        *_sinks("ssrf", r"\bhttp\.NewRequestWithContext\s*\(", argument=2),
        *_sinks("redirect", r"\bhttp\.Redirect\s*\(", argument=2),
        *_sinks("xss", r"\btemplate\.HTML\s*\("),
    ),
)

CSHARP = Language(
    sources=re.compile(
        r"\bRequest\.(?:Query|Form|Headers|Cookies|QueryString|Params|Body)\b"
        r"|\bHttpContext\.Request\.(?:Query|Form)\b"
    ),
    parameters=(
        re.compile(
            r"\[From(?:Query|Body|Route|Form|Header)[^\]]*\]\s*[\w<>?\[\],.]+\s+(?P<name>\w+)"
        ),
    ),
    assignments=(
        re.compile(
            r"^\s*(?:var|[\w.]+(?:<[^=;]*>)?\??(?:\[\])?)\s+(?P<names>\w+)\s*=\s*(?P<value>[^=].*)$"
        ),
        re.compile(r"^\s*(?P<names>\w+)\s*\+?=\s*(?P<value>[^=].*)$"),
    ),
    sanitisers=re.compile(
        r"^\s*(?:int\.Parse|long\.Parse|Guid\.Parse|decimal\.Parse|HtmlEncoder\.\w+\.Encode"
        r"|WebUtility\.HtmlEncode|Path\.GetFileName|Uri\.EscapeDataString)\s*\("
    ),
    sinks=(
        *_sinks(
            "sql", r"\bnew\s+SqlCommand\s*\(", r"\.(?:ExecuteSqlRaw|FromSqlRaw)(?:Async)?\s*\("
        ),
        *_sinks("sql", r"\.(?:Query|Execute|QueryAsync|ExecuteAsync|QueryFirst)\w*\s*\("),
        *_sinks("command", r"\bProcess\.Start\s*\("),
        *_sinks(
            "path", r"\bFile\.(?:ReadAllText|ReadAllBytes|WriteAllText|Delete|Open|OpenRead)\s*\("
        ),
        *_sinks("ssrf", r"\.(?:GetAsync|PostAsync|GetStringAsync|GetFromJsonAsync)\s*\("),
        *_sinks("redirect", r"(?<![\w.])Redirect\s*\("),
    ),
)

LANGUAGES = {
    "javascript": JAVASCRIPT,
    "java": JAVA,
    "kotlin": KOTLIN,
    "go": GO,
    "csharp": CSHARP,
}


def _holes(prefix: str, literal: str, language: str) -> list[str]:
    """Return the interpolated expressions inside one string literal."""
    if language == "csharp" and "$" in prefix:
        return CSHARP_HOLE.findall(literal[1:-1])
    if (language == "javascript" and literal.startswith("`")) or language == "kotlin":
        return [a or b for a, b in INTERPOLATION.findall(literal)]
    return []


def code_view(text: str, language: str) -> str:
    """Return ``text`` with string literals blanked, keeping their interpolated expressions."""
    return STRING.sub(
        lambda m: " " + " ".join(_holes(m.group(1), m.group(2), language)) + " ", text
    )


def arguments(text: str) -> list[str]:
    """Split the text after an opening parenthesis into its top-level arguments."""
    parts, depth, current, quote = [], 0, "", ""
    for character in text:
        if quote:
            quote = "" if character == quote and not current.endswith("\\") else quote
        elif character in "\"'`":
            quote = character
        elif character in "([{":
            depth += 1
        elif character in ")]}":
            depth -= 1
            if depth < 0:
                break
        elif character == "," and depth == 0:
            parts.append(current)
            current = ""
            continue
        current += character
    return [*parts, current]


@dataclass
class Tracker:
    """The names holding user input in one file, and the flows found so far."""

    language: Language
    name: str
    tainted: dict[str, tuple[int, str]]
    flows: list[Flow]

    def taint(self, expression: str, line: int) -> tuple[int, str] | None:
        """Return where the user input in ``expression`` came from, or None."""
        if self.language.sanitisers.search(expression):
            return None
        view = code_view(expression, self.name)
        source = self.language.sources.search(view)
        if source:
            return line, source.group(0).rstrip("( ")
        return next((self.tainted[n] for n in IDENTIFIER.findall(view) if n in self.tainted), None)

    def sinks(self, text: str, number: int) -> None:
        """Record each sink on the line whose checked argument holds user input."""
        for sink in self.language.sinks:
            for match in sink.pattern.finditer(text):
                rest = text[match.end() :]
                parts = arguments(rest) if match.group(0).rstrip().endswith("(") else [rest]
                chosen = (
                    parts
                    if sink.argument == ANY_ARGUMENT
                    else parts[sink.argument : sink.argument + 1]
                )
                found = next(filter(None, (self.taint(p, number) for p in chosen)), None)
                if found:
                    self.flows.append(Flow(sink.kind, number, found[0], found[1]))

    def assignment(self, text: str, number: int) -> None:
        """Update the tainted names from an assignment on this line, if it is one."""
        for pattern in self.language.assignments:
            match = pattern.match(text)
            if not match:
                continue
            names = _names(match.group("names"))
            found = self.taint(match.group("value"), number)
            for name in names:
                if found:
                    self.tainted[name] = found
                else:
                    self.tainted.pop(name, None)
            return

    def parameters(self, text: str, number: int) -> None:
        """Mark parameters annotated as request input."""
        for pattern in self.language.parameters:
            for match in pattern.finditer(text):
                name = match.group("name")
                self.tainted[name] = (number, f"request parameter {name}")


def _names(text: str) -> list[str]:
    """Return the names bound by an assignment target, including simple destructuring."""
    names = []
    for part in text.split(","):
        part = part.split("=")[0].strip().removeprefix("...")
        part = part.split(":")[-1].strip()
        if IDENTIFIER.fullmatch(part):
            names.append(part)
    return names


def text_flows(text: str, language: str) -> list[Flow]:
    """Return every flow of user input into a sink in one file of a supported language."""
    rules = LANGUAGES.get(language)
    if rules is None:
        return []
    tracker = Tracker(rules, language, {}, [])
    for number, line in enumerate(text.splitlines(), start=1):
        if len(line) > MAX_LINE or COMMENT.match(line):
            continue
        tracker.parameters(line, number)
        tracker.sinks(line, number)
        tracker.assignment(line.rstrip().rstrip(";"), number)
    return tracker.flows
