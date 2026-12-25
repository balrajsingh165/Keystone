# Release and distribution

<p class="lead">A release is a git tag. A workflow lints, tests, bundles the central content into a wheel, publishes a GitHub Release and, optionally, uploads to your internal package index.</p>

!!! danger "Names"
    - Distribution: **`keystone-guardrails`**. Command: **`keystone`**.
    - The plain name `keystone` on public PyPI is **OpenStack Identity**. Never `pip install keystone`.
    - Keystone is **not** published to public PyPI: the rules are organisation-internal, and a public package invites dependency confusion.

## The release flow

```mermaid
flowchart LR
    A["Edit MASTER.md:<br/>version, changelog"] --> B["Regenerate:<br/>VERSION, CHANGELOG.md,<br/>pyproject version"]
    B --> C["Merge to main"]
    C --> D["git tag vX.Y.Z<br/>git push origin vX.Y.Z"]
    D --> E["release.yml"]
    E --> F["VERSION == tag?"]
    F --> G["keystone lint"]
    G --> H["pytest"]
    H --> I["release.py:<br/>bundle + build"]
    I --> J["GitHub Release<br/>wheel + sdist"]
    I --> K["twine upload<br/>(if KEYSTONE_INDEX_URL)"]
```

### 1. Bump the version through MASTER.md

Change the version at the top of MASTER.md and add the changelog row in section 21.3, then regenerate. `VERSION`, `CHANGELOG.md`, the package version in `tools/keystone/pyproject.toml` and `keystone/__init__.py` follow. **`VERSION` must equal the tag without the `v`**.

| Type | Contains | Cadence |
|---|---|---|
| Patch `0.2.x` | Wording fixes, check tuning; no new rule | Any time; update PRs may auto-merge |
| Minor `0.x.0` | New trial rules, skills, examples | Every two weeks at most; release notes |
| Major `x.0.0` | A rule becomes Must, a check starts blocking, a layout change | Quarterly at most; one sprint's notice |

### 2. Tag and push

```bash
git tag v0.3.0
git push origin v0.3.0
```

### 3. What `.github/workflows/release.yml` does

Triggered by any tag matching `v*.*.*`, on `ubuntu-latest` with Python 3.12, 30-minute timeout, `contents: write`:

| Step | Command |
|---|---|
| Install | `pip install -e "tools/keystone[dev]"` |
| Version matches tag | `test "v$(cat VERSION)" = "${GITHUB_REF_NAME}"` |
| Lint central content | `keystone lint` |
| Tests | `pytest tools/keystone/tests -q` |
| Build wheel and sdist with bundled content | `python tools/keystone/release.py` |
| GitHub release | `gh release create "$TAG" tools/keystone/dist/* --title "Keystone $TAG" --notes-file CHANGELOG.md` |
| Internal package index | only if the variable `KEYSTONE_INDEX_URL` is set: `pip install twine && twine upload tools/keystone/dist/*` |

### 4. Configure the internal index upload

| Kind | Name | Value |
|---|---|---|
| Repository variable | `KEYSTONE_INDEX_URL` | The index's upload URL (Artifactory or Nexus PyPI repository) |
| Repository secret | `KEYSTONE_INDEX_USER` | Upload user |
| Repository secret | `KEYSTONE_INDEX_TOKEN` | Upload token or password |

They are passed to twine as `TWINE_REPOSITORY_URL`, `TWINE_USERNAME` and `TWINE_PASSWORD`. Leave `KEYSTONE_INDEX_URL` unset to publish only to GitHub Releases.

## What `release.py` does

```bash
pip install -e "tools/keystone[dev]"
python tools/keystone/release.py          # from the repository root
```

1. Copies the central content into `tools/keystone/keystone/central/`: `MASTER.md`, `VERSION`, `rules/`, `schema/`, `templates/`, `skills/`, `examples/`, `gate/`, and `catalogue.yaml` and `targets.yaml` under `tools/keystone/`. Caches and `.pyc` files are left out.
2. Runs `python -m build --outdir tools/keystone/dist tools/keystone` (10-minute timeout), producing the wheel and sdist. Package data `central/**/*` (dotfiles included, so `gate/golangci/.golangci.yml` ships) goes into the wheel.
3. Always removes the bundled copy afterwards, even on failure. Exits with the build's exit code.

The bundle makes an installed CLI self-contained: with no `--source`, no `KEYSTONE_SOURCE` and no checkout, it reads `keystone/central` from the installed package. A wheel built this way was verified in a clean virtual environment with no checkout: `init`, `sync` and `check` all pass.

!!! warning "Do not build with plain `pip wheel`"
    A wheel built without `release.py` has no bundled content and fails outside a checkout with `Config error: Keystone source not found.`

## Recommended distribution

| Option | Install command for teams | Notes |
|---|---|---|
| **Internal package index** (preferred) | `pip install "keystone-guardrails==0.2.0"` with the index configured | Artifactory or Nexus; pin an exact version |
| GitHub Release wheel URL | `pip install "https://github.com/balrajsingh165/Keystone/releases/download/v0.2.0/keystone_guardrails-0.2.0-py3-none-any.whl"` | Pinned by the tag in the URL; needs read access to the repository if it is private |

Teams always pin an exact version, locally and in CI (`KEYSTONE_PIP_SPEC` for the GitHub Actions gate).

!!! warning "Repository visibility"
    The GitHub repository is currently **public**. Make it private, or mirror it internally, before teams adopt it: the rules, gate configuration and allow-list are organisation-internal. With a private repository, GitHub Release URLs need authentication, so prefer the internal index.

## After the release: update PRs

```bash
keystone propose --since v0.2.0 --dry-run     # preview
keystone propose --since v0.2.0               # open one PR per registered repository
```

Each PR is titled `keystone: update to v<version>` on branch `keystone/update-v<version>`, bumps `keystone_version`, runs `sync`, and lists every rule added, changed and retired with its reason, plus whether the gate may newly fail open PRs. Patch updates may auto-merge once checks pass; minor and major updates need a product-team approval. See [CLI reference](../reference/cli.md#keystone-propose).

## Supported versions

The current minor version and the one before it. `keystone check` in a team repository fails with `Keystone <v> is no longer supported. Merge the update PR.` for anything older.
