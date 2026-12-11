# Contributing

Thanks for taking an interest. This document covers the conventions used
in this repo so contributions land cleanly.

## Commit messages

Commits on `main` follow the
[Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)
spec. Conventional Commits describe the nature of changes. The fork uses a
maintainer-approved manual release workflow; commit prefixes do not
independently authorize a release.

| Prefix          | Meaning                            | Version bump (pre-1.0) |
| --------------- | ---------------------------------- | ---------------------- |
| `feat:`         | New user-visible feature           | minor (0.1.0 → 0.2.0)  |
| `fix:`          | Bug fix                            | patch (0.1.0 → 0.1.1)  |
| `perf:`         | Performance improvement            | patch                  |
| `deps:`         | Dependency bump                    | patch                  |
| `docs:`         | Documentation only                 | no bump                |
| `refactor:`     | Code change without behavior diff  | no bump                |
| `test:`         | Test changes only                  | no bump                |
| `build:`        | Build / packaging                  | no bump                |
| `ci:`           | CI config changes                  | no bump                |
| `chore:`        | Other maintenance                  | no bump                |
| `feat!:` / `BREAKING CHANGE:` footer | Breaking change | minor (pre-1.0) / major (post-1.0) |

Examples:

```
feat: add reauthentication flow

fix: mark entities unavailable when coordinator poll fails

docs(readme): add troubleshooting section

refactor!: rename canonical matching to use last-name token

BREAKING CHANGE: stored member canonicals may change for members
with compound first names; re-select members in options flow.
```

The body and footer are free-form; only the prefix (and the optional `!`
or `BREAKING CHANGE:` marker) drive automation.

## Release workflow

1. Merge reviewed PRs only after CI passes.
2. Keep the integration manifest and release-please manifest aligned with the
   intended release version; update the changelog.
3. Run the pre-release checks in [release readiness](docs/RELEASE_READINESS_0.17.0.md).
4. The maintainer creates a GitHub Release and matching tag on the verified
   commit. The release-please workflow is manual-dispatch only and is not
   required for this fork's manual release process.
5. Confirm HACS offers the new version and verify the installed integration.

## Local development

**Requires Python 3.14.** The pinned test suite currently uses HA 2026.9.1; the supported HA
minimum and installed production version are verified separately.

```bash
git clone https://github.com/fischmal/ha-spond-tracker.git
cd ha-spond-tracker
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

Run the same checks CI runs:

```bash
ruff check .
ruff format --check .
pytest --cov=custom_components.spond_tracker --cov-report=term-missing --cov-fail-under=95
mypy
```

## Pre-commit hooks

The repo ships a [`.pre-commit-config.yaml`](./.pre-commit-config.yaml)
with two hooks:

- **ruff** (check + format) — same versions CI uses; runs on staged
  files at commit time.
- **conventional-pre-commit** — rejects commit messages that don't match
  the prefixes above; runs at `commit-msg` stage.

Install once after cloning (requires the venv to be active):

```bash
pip install -r requirements-dev.txt
pre-commit install --install-hooks
pre-commit install --hook-type commit-msg
```

PRs from contributors who skip this step are still safe: the hosted
[`pre-commit.ci`](https://pre-commit.ci/) service runs the ruff hooks
on every PR and pushes an auto-fix commit if needed.

## Adding a translation

1. Copy `custom_components/spond_tracker/translations/en.json` to a new
   file named after the BCP-47 language code (e.g. `da.json`, `de.json`,
   `sv.json`).
2. Translate every value. Keys must match `en.json` exactly — the
   `lint` workflow fails if any keys are missing or extra.
3. Open a PR with the prefix `feat(i18n): add <language> translation`.
