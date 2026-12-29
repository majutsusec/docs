# Agent guide — majutsusec/docs

Public **Mintlify** customer documentation for Majutsu (first-scan path, self-hosted lab guides). There is no application runtime in this repository—only MDX pages, `docs.json`, and CI that runs `mint validate` plus link checks.

## Layout

| Path | Role |
| --- | --- |
| `docs.json` | Mintlify navigation and site config |
| `index.mdx`, `first-scan/`, `self-hosted/`, `architecture/`, `snippets/` | Customer-facing pages |
| `.github/workflows/ci.yml` | CI (workflow lint, change scope, Mintlify validate) |
| `scripts/ci-change-scope.py` | Classifies PR diffs for NMS-652 (`docs_only`); run from **base ref** in CI |

## Prerequisites

- Node.js **22** (matches CI `setup-node`)
- npm

## Local validation (CI-aligned)

From the repo root:

```bash
npm ci
npm run validate
npm run broken-links
python3 scripts/ci-change-scope.py --self-test
python3 scripts/ci-forbid-pull-request-target.py
./scripts/install-actionlint.sh   # ACTIONLINT_DEST=$HOME/.local/bin ACTIONLINT_VERSION=1.7.7
actionlint .github/workflows/
```

There is no `secret-scan` job in this repo yet; if one is added, run the same script locally that CI uses before pushing.

### Pre-push checks (NMS-652)

Before `git push`, run the commands above and fix failures in **one** push to avoid redundant GitHub Actions minutes. Local runs do not replace CI. Do not use `git commit --no-verify`. Changes to `AGENTS.md` or workflow/lockfile paths always run full CI scope (`docs_only=false`).

## Scope discipline

- Customer-facing copy uses **Majutsu** naming where the product already does; preserve intentional legacy identifiers documented in tickets (for example CKL `nemesis-` filename prefixes).
- Do not commit literal API tokens or secrets; build token-shaped fixtures at runtime in tests if this repo gains executable fixtures later.