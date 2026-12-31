"""A labelled set of lines for measuring the secret check: real-looking secrets and look-alikes.

Every credential here is made up at run time from a fixed seed, so no working or
working-looking key is stored in this repository and the set is the same on every run. The
look-alikes are lines that mention passwords, keys or tokens without holding one. The test
that reads this set fails when detection drops below the recorded level, and
``python -m tests.secret_corpus`` prints every case with what the check made of it.
"""
# ruff: noqa: E501 - one case per line reads better than wrapped cases

from __future__ import annotations

import random
import string
import sys
from dataclasses import dataclass

ALNUM = string.ascii_letters + string.digits
UPPER = string.ascii_uppercase + string.digits
LOWER = string.ascii_lowercase + string.digits
HEX = "0123456789abcdef"
B64 = ALNUM + "+/"
SAFE = ALNUM + "-_"
AT = "@"
DASHES = "-" * 5
MASKED = "x" * 24
DOC_KEY_ID = "AKIA" + "IOSFODNN7EXAMPLE"
WORD_PASSWORD = "Contest2026!Winner" + "#9"
CHANGE_ME = "change" + "me"
FIXTURE_PASSWORD = "test-" + "password-123"
_SOURCE = random.Random(20270101)  # noqa: S311 - fixed test data, not a secret


def r(length: int, alphabet: str = ALNUM) -> str:
    """Return the next made-up value of ``length`` characters from ``alphabet``."""
    return "".join(_SOURCE.choice(alphabet) for _ in range(length))


@dataclass(frozen=True)
class Case:
    """One file: its path, its text, and whether it holds a secret that must be reported."""

    name: str
    path: str
    text: str
    secret: bool


def _block(kind: str) -> str:
    body = "\n".join(r(64, B64) for _ in range(4))
    return f"{DASHES}BEGIN {kind}{DASHES}\n{body}\n{DASHES}END {kind}{DASHES}\n"


def _secrets() -> list[tuple[str, str, str]]:
    """Return (name, path, text) for files that each hold one credential."""
    jwt = f"eyJ{r(24, SAFE)}.eyJ{r(60, SAFE)}.{r(43, SAFE)}"
    return [
        ("cloud key id in python", "app/s3.py", f'KEY_ID = "AKIA{r(16, UPPER)}"\n'),
        ("cloud key id in env file", ".env", f"AWS_ACCESS_KEY_ID=ASIA{r(16, UPPER)}\n"),
        (
            "cloud secret in credentials",
            "deploy/credentials",
            f"aws_secret_access_key = {r(40, B64)}\n",
        ),
        (
            "cloud secret camel case",
            "src/aws.js",
            f'const cfg = {{ secretAccessKey: "{r(40, B64)}" }};\n',
        ),
        ("code hosting token", "ci/release.sh", f"GH_TOKEN=ghp_{r(36)}\n"),
        (
            "code hosting fine-grained token",
            "tools/sync.py",
            f'TOKEN = "github_pat_{r(22)}_{r(59)}"\n',
        ),
        (
            "second code hosting token",
            ".gitlab-ci.yml",
            f"  variables:\n    DEPLOY: glpat-{r(20, SAFE)}\n",
        ),
        (
            "chat bot token",
            "bot/config.py",
            f'BOT = "xoxb-{r(12, string.digits)}-{r(12, string.digits)}-{r(24)}"\n',
        ),
        (
            "chat webhook url",
            "notify.py",
            f'HOOK = "https://hooks.slack.com/services/T{r(9, UPPER)}/B{r(9, UPPER)}/{r(24)}"\n',
        ),
        (
            "second chat webhook url",
            "alerts.js",
            f'const hook = "https://discord.com/api/webhooks/{r(18, string.digits)}/{r(68, SAFE)}";\n',
        ),
        ("payment live key", "billing/pay.rb", f'Pay.api_key = "sk_live_{r(24)}"\n'),
        ("payment restricted key", "billing/pay.go", f'const key = "rk_live_{r(24)}"\n'),
        (
            "payment webhook secret",
            "billing/hooks.ts",
            f'const endpointSecret = "whsec_{r(32)}";\n',
        ),
        ("cloud api key", "web/maps.js", f'const mapsKey = "AIza{r(35, SAFE)}";\n'),
        (
            "oauth client secret format",
            "auth/google.json",
            f'{{"client_secret": "GOCSPX-{r(28, SAFE)}"}}\n',
        ),
        ("private key file", "certs/server.pem", _block("RSA PRIVATE KEY")),
        ("private key in python string", "app/keys.py", f'KEY = """{_block("PRIVATE KEY")}"""\n'),
        (
            "private key on one line",
            "prod.env",
            f'SIGNING_KEY="{DASHES}BEGIN EC PRIVATE KEY{DASHES}\\n{r(120, B64)}\\n{DASHES}END EC PRIVATE KEY{DASHES}"\n',
        ),
        ("openssh private key", "deploy/id_ed25519", _block("OPENSSH PRIVATE KEY")),
        ("signed token in javascript", "src/api.js", f'const session = "{jwt}";\n'),
        (
            "signed token in curl",
            "docs/calls.sh",
            f'curl -H "Authorization: Bearer {jwt}" https://api.internal/v1\n',
        ),
        (
            "database url",
            "app/settings.py",
            f'DATABASE_URL = "postgres://app:{r(18)}{AT}db.internal:5432/app"\n',
        ),
        (
            "database url in compose",
            "docker-compose.yml",
            f"    environment:\n      DATABASE_URL: mongodb+srv://svc:{r(20)}{AT}cluster0.internal/app\n",
        ),
        (
            "cache url with no user",
            "config/cache.yml",
            f"url: redis://:{r(24)}{AT}cache.internal:6379/0\n",
        ),
        (
            "queue url",
            "worker/main.go",
            f'const broker = "amqp://worker:{r(16)}{AT}mq.internal:5672/"\n',
        ),
        (
            "jdbc url query password",
            "src/Db.java",
            f'String url = "jdbc:mysql://db.internal/app?user=app&password={r(16)}";\n',
        ),
        (
            "git credentials file",
            ".git-credentials",
            f"https://deploy:{r(40, HEX)}{AT}git.internal\n",
        ),
        (
            "driver dsn without scheme",
            "store/db.go",
            f'db, err := sql.Open("mysql", "app:{r(16)}{AT}tcp(db.internal:3306)/app")\n',
        ),
        ("python assignment", "app/config.py", f'DB_PASSWORD = "{r(16)}"\n'),
        ("javascript const", "src/client.js", f"const apiKey = '{r(32)}';\n"),
        (
            "typescript object",
            "src/mail.ts",
            f'export const smtp = {{ user: "mailer", password: "{r(14)}" }};\n',
        ),
        ("java constant", "src/Auth.java", f'private static final String SECRET = "{r(32)}";\n'),
        ("java setter", "src/Pool.java", f'dataSource.setPassword("{r(16)}");\n'),
        ("go short declaration", "cmd/main.go", f'password := "{r(16)}"\n'),
        ("csharp field", "Api/Startup.cs", f'private string apiKey = "{r(32)}";\n'),
        (
            "csharp network credential",
            "Api/Mail.cs",
            f'var cred = new NetworkCredential("mailer", "{r(16)}");\n',
        ),
        (
            "csharp connection string",
            "Api/Db.cs",
            f'var cs = "Server=db;Database=app;User Id=sa;Password={r(16)};";\n',
        ),
        (
            "ruby hash rocket",
            "config/initializers/api.rb",
            f'config = {{ :api_key => "{r(32)}" }}\n',
        ),
        ("php variable", "config.php", f"$db_password = '{r(16)}';\n"),
        ("php define", "wp-config.php", f"define( 'DB_PASSWORD', '{r(16)}' );\n"),
        (
            "php database call",
            "lib/db.php",
            f'$link = mysqli_connect("db.internal", "app", "{r(16)}", "app");\n',
        ),
        ("kotlin value", "src/Client.kt", f'val token = "{r(40)}"\n'),
        ("rust constant", "src/auth.rs", f'const API_KEY: &str = "{r(32)}";\n'),
        ("swift constant", "App/Keys.swift", f'let apiSecret = "{r(32)}"\n'),
        (
            "python keyword argument",
            "jobs/load.py",
            f'conn = connect(host="db", user="etl", password="{r(16)}")\n',
        ),
        (
            "python auth pair",
            "jobs/pull.py",
            f'resp = requests.get(url, auth=("etl", "{r(16)}"))\n',
        ),
        (
            "django secret key",
            "site/settings.py",
            f"SECRET_KEY = 'django-insecure-{r(50, SAFE)}'\n",
        ),
        ("flask secret key", "app/__init__.py", f'app.secret_key = "{r(32, HEX)}"\n'),
        (
            "json client secret",
            "config/oauth.json",
            f'{{\n  "client_id": "portal",\n  "client_secret": "{r(40)}"\n}}\n',
        ),
        ("yaml quoted", "config/app.yaml", f'smtp:\n  password: "{r(16)}"\n'),
        ("yaml unquoted", "config/prod.yml", f"database:\n  password: {r(16)}\n"),
        (
            "yaml secret key base",
            "config/secrets.yml",
            f"production:\n  secret_key_base: {r(128, HEX)}\n",
        ),
        (
            "properties file",
            "src/main/resources/application.properties",
            f"spring.datasource.password={r(16)}\n",
        ),
        ("env file", ".env.production", f"DB_PASSWORD={r(20)}\n"),
        ("env file quoted", ".env", f'API_TOKEN="{r(40)}"\n'),
        ("env file short key name", ".env", f"SMTP_PASS={r(16)}\n"),
        ("toml value", "config.toml", f'[db]\npassword = "{r(16)}"\n'),
        (
            "terraform value",
            "infra/main.tf",
            f'resource "db" "main" {{\n  password = "{r(16)}"\n}}\n',
        ),
        (
            "cluster secret manifest",
            "k8s/secret.yaml",
            f"kind: Secret\nstringData:\n  password: {r(20)}\n",
        ),
        (
            "compose list item",
            "compose.yaml",
            f"    environment:\n      - POSTGRES_PASSWORD={r(16)}\n",
        ),
        (
            "workflow env value",
            ".github/workflows/deploy.yml",
            f"    env:\n      API_TOKEN: {r(40)}\n",
        ),
        ("ini file", "setup.cfg", f"[upload]\npassword = {r(16)}\n"),
        ("dockerfile env", "Dockerfile", f"FROM alpine\nENV API_KEY={r(32)}\n"),
        ("dockerfile env with space", "Dockerfile.worker", f"ENV DB_PASSWORD {r(16)}\n"),
        ("dockerfile arg", "build/Dockerfile", f"ARG NPM_TOKEN={r(36)}\n"),
        ("shell export", "scripts/deploy.sh", f"export DB_PASSWORD={r(16)}\n"),
        ("shell quoted", "scripts/backup.sh", f'PASSWORD="{r(16)}"\n'),
        (
            "curl user flag",
            "scripts/smoke.sh",
            f"curl -u deploy:{r(16)} https://api.internal/health\n",
        ),
        (
            "curl api key header",
            "scripts/call.sh",
            f'curl -H "X-API-Key: {r(32)}" https://api.internal/v1\n',
        ),
        (
            "basic auth header",
            "src/http.js",
            f'const headers = {{ "Authorization": "Basic {r(32, B64)}==" }};\n',
        ),
        (
            "bearer header in python",
            "jobs/push.py",
            f'HEADERS = {{"Authorization": "Bearer {r(40)}"}}\n',
        ),
        ("api key header in python", "jobs/poll.py", f'HEADERS = {{"X-Api-Key": "{r(32)}"}}\n'),
        (
            "ssh password flag",
            "scripts/copy.sh",
            f"sshpass -p '{r(16)}' scp out.tar deploy{AT}host:/srv\n",
        ),
        (
            "xml password element",
            "settings.xml",
            f"<server>\n  <password>{r(16)}</password>\n</server>\n",
        ),
        ("xml app setting", "Web.config", f'<add key="ApiSecret" value="{r(32)}" />\n'),
        (
            "xml connection string",
            "App.config",
            f'<add name="db" connectionString="Server=db;User Id=app;Password={r(16)};" />\n',
        ),
        ("netrc file", ".netrc", f"machine git.internal login deploy password {r(20)}\n"),
        ("package registry token", ".npmrc", f"//registry.internal/:_authToken=npm_{r(36)}\n"),
        ("package registry auth", ".npmrc", f"_auth={r(40, B64)}\n"),
        (
            "python registry token",
            ".pypirc",
            f"[pypi]\nusername = __token__\npassword = pypi-AgEIcHlwaS5vcmc{r(70, SAFE)}\n",
        ),
        (
            "container registry auth",
            "docker/config.json",
            f'{{"auths": {{"registry.internal": {{"auth": "{r(40, B64)}"}}}}}}\n',
        ),
        (
            "model service key",
            "ml/client.py",
            f'client = Client(api_key="sk-ant-api03-{r(93, SAFE)}AA")\n',
        ),
        ("second model service key", "ml/embed.py", f'KEY = "sk-proj-{r(48, SAFE)}"\n'),
        ("model hub token", "ml/pull.py", f'login(token="hf_{r(34)}")\n'),
        ("mail service key", "mail/send.js", f'sg.setApiKey("SG.{r(22, SAFE)}.{r(43, SAFE)}");\n'),
        ("second mail service key", "mail/send.py", f'MAIL_KEY = "key-{r(32, HEX)}"\n'),
        ("messaging service key", "sms/send.py", f'client = Client("SK{r(32, HEX)}", secret)\n'),
        ("bot token", "bot/run.py", f'BOT_TOKEN = "{r(10, string.digits)}:AA{r(33, SAFE)}"\n'),
        (
            "storage account key",
            "store/blob.cs",
            f'var cs = "DefaultEndpointsProtocol=https;AccountName=app;AccountKey={r(86, B64)}==;";\n',
        ),
        ("cloud host token", "infra/do.tf", f'token = "dop_v1_{r(64, HEX)}"\n'),
        ("shop admin token", "shop/sync.rb", f'TOKEN = "shpat_{r(32, HEX)}"\n'),
        ("vault token", "ops/vault.sh", f"export VAULT_TOKEN=hvs.{r(90, SAFE)}\n"),
        ("monitoring key", "ops/agent.yml", f"license_key: NRAK-{r(27, UPPER)}\n"),
        ("dashboard token", "ops/dash.py", f'AUTH = "glsa_{r(32)}_{r(8, HEX)}"\n'),
        ("data platform token", "etl/job.py", f'TOKEN = "dapi{r(32, HEX)}"\n'),
        ("weak password", "app/admin.py", 'ADMIN_PASSWORD = "Passw0rd!"\n'),
        ("weak seasonal password", ".env", "DB_PASSWORD=Summer2026\n"),
        ("password with a word inside", "app/seed.py", f'password = "{WORD_PASSWORD}"\n'),
        (
            "password in a test resource",
            "src/test/resources/application.properties",
            f"spring.datasource.password={r(20)}\n",
        ),
        (
            "two line concatenation",
            "app/legacy.py",
            f'PASSWORD = ("{r(6)}"\n            "{r(10)}")\n',
        ),
    ]


def _lookalikes() -> list[tuple[str, str, str]]:
    """Return (name, path, text) for files that mention credentials without holding one."""
    digest = r(40, HEX)
    return [
        ("environment lookup python", "app/config.py", 'DB_PASSWORD = os.environ["DB_PASSWORD"]\n'),
        ("environment lookup node", "src/config.js", "const apiKey = process.env.API_KEY;\n"),
        ("environment default", "src/cfg.js", 'const token = process.env.TOKEN || "";\n'),
        ("yaml variable", "config/app.yaml", "password: ${DB_PASSWORD}\n"),
        (
            "workflow secret reference",
            ".github/workflows/ci.yml",
            "      API_TOKEN: ${{ secrets.API_TOKEN }}\n",
        ),
        ("template variable", "roles/db/vars.yml", 'password: "{{ vault_db_password }}"\n'),
        (
            "shell command substitution",
            "scripts/run.sh",
            "export DB_PASSWORD=$(cat /run/secrets/db)\n",
        ),
        ("shell variable", "scripts/run2.sh", 'PASSWORD="$1"\n'),
        ("maven variable", "settings.xml", "<password>${env.REPO_PASSWORD}</password>\n"),
        ("empty xml element", "pom.xml", "<password></password>\n"),
        ("prompt for password", "cli/login.py", "password = getpass.getpass()\n"),
        ("request header read", "app/auth.py", 'token = request.headers["Authorization"]\n'),
        (
            "password hash",
            "db/seed.sql",
            f"INSERT INTO users (password_hash) VALUES ('$2b$12${r(53, SAFE)}');\n",  # noqa: S608,
        ),
        ("change me placeholder", "config/sample.yml", f'password: "{CHANGE_ME}"\n'),
        ("angle placeholder", "README.md", 'password = "<your-password>"\n'),
        ("your key placeholder", ".env.example", "API_KEY=your_api_key_here\n"),
        ("row of x", "docs/setup.md", f'token: "{MASKED}"\n'),
        ("empty string", "app/defaults.py", 'password = ""\n'),
        ("length setting", "app/policy.py", "PASSWORD_MIN_LENGTH = 12\n"),
        ("form label", "web/i18n/en.json", '{"password": "Enter your password"}\n'),
        (
            "translated label",
            "src/main/resources/messages_es.properties",
            "label.password=Contraseña\n",
        ),
        ("translated label yaml", "config/locales/de.yml", "de:\n  password: Kennwort-Eingabe\n"),
        ("token type", "auth/const.py", 'token_type = "Bearer"\n'),
        ("secret name", "k8s/deploy.yaml", "          secretName: portal-credentials\n"),
        (
            "secret reference",
            "k8s/deploy2.yaml",
            "            secretKeyRef:\n              name: db\n              key: password\n",
        ),
        ("token url", "auth/oauth.yml", 'token_url: "https://auth.internal/oauth/token"\n'),
        ("key header name", "api/const.go", 'const apiKeyHeader = "X-API-Key"\n'),
        ("documentation key id", "docs/aws.md", f"aws_access_key_id = {DOC_KEY_ID}\n"),
        ("documentation chat token", "docs/chat.md", "CHAT_TOKEN=xoxb-your-token-here\n"),
        (
            "masked code hosting token",
            "docs/ci.md",
            "GH_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n",
        ),
        (
            "key header string in code",
            "scan/detect.py",
            f'if "{DASHES}BEGIN RSA PRIVATE KEY{DASHES}" in text:\n    flag()\n',
        ),
        (
            "key header constant",
            "scan/const.go",
            f'const header = "{DASHES}BEGIN PRIVATE KEY{DASHES}"\n',
        ),
        ("public key block", "certs/public.pem", _block("PUBLIC KEY")),
        ("certificate block", "certs/ca.crt", _block("CERTIFICATE")),
        (
            "ssh public key",
            "deploy/authorized_keys",
            f"ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAI{r(43, B64)} deploy{AT}host\n",
        ),
        ("commit hash", "build/version.py", f'commit = "{digest}"\n'),
        ("lockfile integrity", "package-lock.json", f'"integrity": "sha512-{r(86, B64)}=="\n'),
        ("random id call", "app/ids.py", "token = uuid.uuid4().hex\n"),
        ("generated secret", "app/keys.py", "secret = secrets.token_hex(32)\n"),
        ("hash call", "app/users.py", "password = hash_password(raw_password)\n"),
        (
            "url with user only",
            "docs/clone.md",
            f"git clone ssh://git{AT}git.internal/team/app.git\n",
        ),
        ("url with port only", "config/db.yml", "url: postgres://localhost:5432/app\n"),
        (
            "url with variable password",
            "config/mongo.yml",
            f"url: mongodb://app:${{MONGO_PASSWORD}}{AT}db.internal/app\n",
        ),
        (
            "url with default password",
            "docker-compose.dev.yml",
            f"      DATABASE_URL: postgres://postgres:password{AT}localhost/dev\n",
        ),
        (
            "error tracking address",
            "src/sentry.js",
            f'init({{ dsn: "https://{r(32, HEX)}{AT}o1234.ingest.internal/55" }});\n',
        ),
        (
            "email address",
            "CONTRIBUTING.md",
            f"Write to support{AT}team.internal with questions.\n",
        ),
        ("remote copy", "scripts/push.sh", f"scp out.tar deploy{AT}host.internal:/srv/releases/\n"),
        ("test fixture password", "tests/test_login.py", f'password = "{FIXTURE_PASSWORD}"\n'),
        (
            "typescript type",
            "src/types.ts",
            "interface Login { user: string; password: string; }\n",
        ),
        ("go struct field", "model/user.go", 'Password string `json:"password"`\n'),
        (
            "rust struct field",
            "src/model.rs",
            "pub struct Login { pub token: String, pub password: String }\n",
        ),
        ("orm column", "app/models.py", "password = Column(String(128), nullable=False)\n"),
        ("form field", "app/forms.py", "password = forms.CharField(widget=forms.PasswordInput)\n"),
        ("injected value", "src/Cfg.java", '@Value("${app.secret}") private String secret;\n'),
        (
            "validation message",
            "src/messages.js",
            'const errors = { password: "Password must be at least 12 characters" };\n',
        ),
        ("token pattern", "app/validate.py", 'TOKEN_PATTERN = r"[A-Za-z0-9]{32}"\n'),
        (
            "image data",
            "web/icon.css",
            f".i {{ background: url(data:image/png;base64,{r(120, B64)}); }}\n",
        ),
        (
            "bearer variable",
            "scripts/call.sh",
            'curl -H "Authorization: Bearer $TOKEN" https://api.internal\n',
        ),
        (
            "bearer concatenation",
            "src/http.js",
            'const headers = { Authorization: "Bearer " + token };\n',
        ),
        (
            "basic auth computed",
            "src/basic.js",
            'const auth = "Basic " + btoa(user + ":" + pass);\n',
        ),
        ("dockerfile plain env", "Dockerfile", "ENV NODE_ENV=production\n"),
        ("dockerfile arg without value", "Dockerfile.ci", "ARG NPM_TOKEN\nRUN npm ci\n"),
        (
            "dockerfile secret file path",
            "Dockerfile.db",
            "ENV POSTGRES_PASSWORD_FILE=/run/secrets/db_password\n",
        ),
        ("shell path export", "scripts/env.sh", "export PATH=$PATH:/opt/tools/bin\n"),
        (
            "shell token endpoint",
            "scripts/env2.sh",
            "export TOKEN_ENDPOINT=https://auth.internal/token\n",
        ),
        ("app setting url", "Web.config", '<add key="ApiUrl" value="https://api.internal/v1" />\n'),
        (
            "integrated security",
            "Api/Db.cs",
            'var cs = "Server=db;Database=app;Integrated Security=true;";\n',
        ),
        (
            "connection string variable",
            "Api/Db2.cs",
            'var cs = $"Server=db;User Id=app;Password={password};";\n',
        ),
        ("public site key", "web/captcha.js", f'const siteKey = "6L{r(38, SAFE)}";\n'),
        ("payment public key", "web/pay.js", f'const publishable = "pk_live_{r(24)}";\n'),
        ("public key setting", "config/jwt.yml", f'public_key: "{r(64, B64)}"\n'),
        ("password reset link", "app/urls.py", 'password_reset_url = "/account/password/reset/"\n'),
        ("masked value", "docs/sample.json", '{"password": "********"}\n'),
        ("null token", "src/state.js", "const state = { token: null, password: undefined };\n"),
        (
            "function parameter default",
            "app/api.py",
            "def login(user, password=None, token=None):\n    pass\n",
        ),
        (
            "secret store read",
            "app/vault.py",
            'password = vault.read("secret/data/db")["password"]\n',
        ),
        (
            "argument parser option",
            "cli/args.py",
            'parser.add_argument("--password", help="Database password")\n',
        ),
        (
            "curl user variable",
            "scripts/smoke2.sh",
            'curl -u "$USER:$PASSWORD" https://api.internal/health\n',
        ),
        ("checksum", "build/sums.txt", f"{r(64, HEX)}  release.tar.gz\n"),
    ]


def cases() -> list[Case]:
    """Return the whole labelled set: every secret, then every look-alike."""
    found = [Case(name, path, text, True) for name, path, text in _secrets()]
    return found + [Case(name, path, text, False) for name, path, text in _lookalikes()]


CASES = cases()


def measure() -> tuple[list[Case], list[Case]]:
    """Return (secrets the check missed, look-alikes it reported)."""
    from keystone.scan_secrets import scan_secrets

    missed = [c for c in CASES if c.secret and not scan_secrets(c.path, c.text)]
    flagged = [c for c in CASES if not c.secret and scan_secrets(c.path, c.text)]
    return missed, flagged


def main() -> None:
    """Print each missed secret and each reported look-alike, then the two rates."""
    missed, flagged = measure()
    secrets = sum(1 for c in CASES if c.secret)
    for case in missed:
        sys.stdout.write(f"MISSED   {case.name} ({case.path})\n")
    for case in flagged:
        sys.stdout.write(f"FLAGGED  {case.name} ({case.path})\n")
    sys.stdout.write(f"found {secrets - len(missed)} of {secrets} secrets\n")
    sys.stdout.write(f"reported {len(flagged)} of {len(CASES) - secrets} look-alikes\n")


if __name__ == "__main__":
    main()
