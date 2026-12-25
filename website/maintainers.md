# Maintainers and release

For people who change the central Keystone repository.

## Set up

```bash
git clone https://github.com/balrajsingh165/Keystone.git && cd Keystone
python -m venv .venv
.venv/bin/pip install -e "tools/keystone[dev]"    # Windows: .venv\Scripts\pip
keystone lint                   # validate rules, skills, examples, templates
pytest tools/keystone/tests     # CLI tests
keystone build                  # render every stack x tool into dist/ to inspect
```

## Change a rule

1. Edit `MASTER.md`. It is the only source: `rules/`, `skills/`, templates, `VERSION` and `CHANGELOG.md` are generated from it.
2. Regenerate, then run `keystone lint` and the tests.
3. Open a PR. Rule IDs are never reused; packs have caps (core 35, each stack 20), so retire one to add one.

## Release

1. Bump the version and add a changelog row in `MASTER.md`, regenerate. `VERSION` must equal the tag.
2. Merge to `main`, then tag:

    ```bash
    git tag v0.3.0 && git push origin v0.3.0
    ```

3. `.github/workflows/release.yml` checks the version, runs `keystone lint` and the tests, builds the wheel and sdist with `tools/keystone/release.py` (which bundles the rules and templates into the wheel), and attaches them to a GitHub Release.
4. Optional: set the repository variable `KEYSTONE_INDEX_URL` and the secrets `KEYSTONE_INDEX_USER` and `KEYSTONE_INDEX_TOKEN` to also upload to an internal package index.
5. Send the update to teams:

    ```bash
    keystone propose --since v0.2.0 --dry-run   # preview
    keystone propose --since v0.2.0             # one PR per registered repository
    ```

Do not build with plain `pip wheel`: without `release.py` the wheel has no bundled content and fails outside a checkout.

## How teams get it

Keystone is a Python command-line tool, so teams install it with `pip`. No Docker image or server is needed.

- **GitHub Release wheel**: `pip install <wheel URL from the release page>`. Works for anyone who can read the repository.
- **Internal package index**: `pip install keystone-guardrails==<version>` once the index is configured.
- **CI**: the GitHub Actions gate installs whatever the variable `KEYSTONE_PIP_SPEC` says. The Jenkins gate expects `keystone` already installed on the agent.

Teams always pin an exact version. Do not publish to public PyPI: the name `keystone` there is taken by another project, and a public package with internal rules invites dependency confusion.

Supported versions: the current minor and the one before it.

## Docs site

```bash
pip install mkdocs-material
mkdocs serve        # preview
mkdocs build --strict
```

Pages live in `website/`. `hooks/rules_pages.py` generates the [Rules](rules.md) page from `rules/*.yaml` at build time. Publish with the manual `docs` workflow (*Actions → docs → Run workflow*); `website/CNAME` keeps the custom domain.
