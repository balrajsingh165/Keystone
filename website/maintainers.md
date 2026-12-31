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

1. Edit the source: `MASTER.md` is the short handbook and `spec/` holds the full specification, one file per section (the rule text is in `spec/06-rule-catalogue.md`). Together they are the only source: `rules/`, `skills/`, templates, `VERSION` and `CHANGELOG.md` are generated from them.
2. Regenerate, then run `keystone lint` and the tests.
3. Open a PR. Rule IDs are never reused; packs have caps (core 35, each stack 20), so retire one to add one.

## Release

1. Bump the version in `MASTER.md` and add a changelog row in `spec/21-glossary-and-changelog.md`, regenerate. `VERSION` must equal the tag.
2. Merge to `main`, then tag:

    ```bash
    git tag v0.4.2 && git push origin v0.4.2
    ```

3. `.github/workflows/release.yml` checks the version, runs `keystone lint` and the tests, builds an executable on each platform (Linux x64 and arm64, macOS arm64 and x64, Windows x64) with `tools/keystone/release.py --binary`, runs each one in an empty repository, and attaches them with `install.sh`, `install.ps1`, `SHA256SUMS` and the wheel to a GitHub Release. Before tagging, run the workflow by hand (*Actions → release → Run workflow*): that dry run builds and tests everything and publishes nothing.
4. Optional: set the repository variable `KEYSTONE_INDEX_URL` and the secrets `KEYSTONE_INDEX_USER` and `KEYSTONE_INDEX_TOKEN` to also upload the wheel to an internal package index.
5. Send the update to teams:

    ```bash
    keystone propose --since v0.2.0 --dry-run   # preview
    keystone propose --since v0.2.0             # one PR per registered repository
    ```

Do not build with plain `pip wheel` or PyInstaller: without `release.py` there is no bundled content and the CLI fails outside a checkout.

## How teams get it

Keystone ships as one executable per platform on the GitHub Release, so teams in any language
use it the same way. There is no package registry, Docker image or server.

- **People**: `curl -fsSL https://github.com/balrajsingh165/Keystone/releases/latest/download/install.sh | sh`, or `install.ps1` on Windows.
- **GitHub Actions**: `uses: balrajsingh165/Keystone@vX.Y.Z` with `version: vX.Y.Z`.
- **Other CI**: run `install.sh` in the job.
- **Python users** may install the wheel from the release; the package is
  `keystone-guardrails`, never `keystone`.

Teams always pin an exact version.

Supported versions: the current minor and the one before it.

## Docs site

```bash
pip install -r requirements-docs.txt
mkdocs serve        # preview
mkdocs build --strict
```

Pages live in `website/`. `hooks/rules_pages.py` generates the [Rules](rules.md) page from `rules/*.yaml` at build time. Vercel builds and serves the site from `main` using `vercel.json`: import the repository in Vercel, keep the root directory as the repository root, and add the domain `keystone.fortiqo.xyz` there. Every push to `main` redeploys; pull requests get preview links.
