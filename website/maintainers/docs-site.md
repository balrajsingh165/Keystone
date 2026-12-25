# Deploying these docs

<p class="lead">This site is MkDocs with the Material theme. Its pages are hand-maintained in <code>website/</code>; the rules catalogue, skills and examples tables are generated from the central repository at build time by a small MkDocs hook.</p>

## Files

| Path | What it is |
|---|---|
| `mkdocs.yml` | Site settings, theme, Markdown extensions, navigation |
| `website/` | Pages (`docs_dir`), `assets/` (logo, favicon, `extra.css`), `includes/abbreviations.md`, `CNAME` |
| `hooks/rules_pages.py` | Generates `reference/rules/*.md` from `rules/*.yaml` and fills the data markers |
| `.github/workflows/docs.yml` | Manual workflow that publishes to GitHub Pages |

## Preview locally

```bash
pip install mkdocs-material
mkdocs serve -a 127.0.0.1:4005
```

Open <http://127.0.0.1:4005>. The server reloads on changes to pages, `mkdocs.yml`, the hook, and the watched sources: `rules/`, `skills/`, `examples/`, `docs/`, `gate/semgrep/`, `catalogue.yaml` and `CHANGELOG.md`.

## Build

```bash
mkdocs build --strict
```

Writes the static site to `site/` (ignored by git). `--strict` turns every warning, such as a broken link or a missing snippet, into a failure.

## Deploy to GitHub Pages

`.github/workflows/docs.yml` runs only on demand (`workflow_dispatch`): *Actions → docs → Run workflow*. It installs `mkdocs-material`, runs `mkdocs build --strict`, uploads `site/` as a Pages artifact and deploys it, with `pages: write` and `id-token: write`.

One-time setup:

1. *Settings → Pages → Build and deployment → Source: GitHub Actions*.
2. Run the workflow once.

## Custom domain: docs-keystone.fortiqo.xyz

1. At your DNS provider, add a **CNAME** record for `docs-keystone` in the `fortiqo.xyz` zone pointing at **`balrajsingh165.github.io`**.
2. In *Settings → Pages → Custom domain*, enter `docs-keystone.fortiqo.xyz` and save. Turn on *Enforce HTTPS* once the certificate is issued.
3. `website/CNAME` contains `docs-keystone.fortiqo.xyz`, so every build carries the domain and it is not lost on redeploy.

`site_url` in `mkdocs.yml` is already `https://docs-keystone.fortiqo.xyz/`.

!!! note "Private repositories"
    GitHub Pages for a private repository needs a plan that supports it, and the published site is public unless your plan offers access control. If the repository becomes private (recommended), decide whether these docs stay public; they contain no secrets, but they do describe internal rules.

## Any other static host

The output in `site/` is plain static files. Build with `mkdocs build --strict` and upload `site/` to any static host (an internal web server, object storage behind a CDN), then point `docs-keystone.fortiqo.xyz` at it.

## Writing pages

- Use synthetic example data only: `keystone lint` scans `website/` and `hooks/` too, and the release fails on anything that looks like an email address, a phone number, a card number or a secret.
- Do not put a generated header on these pages: they are hand-maintained.
- Include generated documents with the pymdownx snippets syntax, as the policy pages do with `docs/*.md`: a line made of `--8<--` and a quoted path relative to the repository root, such as `--8<-- "docs/governance.md"`. Paths are checked: a missing file fails the build.
- Live tables come from markers written as HTML comments on a line of their own:

| Marker | Renders |
|---|---|
| `<!-- ks:rules pack=java -->` | One pack's live rules with severity and enforcement |
| `<!-- ks:locked -->` | Every rule with `overridable: false` |
| `<!-- ks:counts -->` | Live rule counts per pack |
| `<!-- ks:examples -->` or `<!-- ks:examples stack=go -->` | Golden examples and the rules they demonstrate |
| `<!-- ks:skills -->` | The skills with stacks, owner and description |
| `<!-- ks:skilltext name=write-spec -->` | One skill's text |
| `<!-- ks:semgrep -->` | Every Semgrep file with rule IDs and languages |
| `<!-- ks:thresholds -->` | Thresholds and limits from `catalogue.yaml` |

A marker inside a content tab or admonition keeps its indentation. An unknown marker or pack fails the build.
