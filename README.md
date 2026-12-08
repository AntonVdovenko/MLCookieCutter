# MLCookieCutter

A [cookiecutter](https://cookiecutter.readthedocs.io/) template for bootstrapping Python ML/Data Science projects with modern tooling.

## What You Get

A ready-to-use project with:

- **[uv](https://docs.astral.sh/uv/)** — fast dependency management with lockfile
- **[ruff](https://docs.astral.sh/ruff/)** — linting and formatting
- **[hatch-vcs](https://github.com/ofek/hatch-vcs)** — automatic versioning from git tags
- **[pytest](https://docs.pytest.org/)** — testing
- **[pre-commit](https://pre-commit.com/)** — git hooks for code quality and conventional commits
- **[python-semantic-release](https://python-semantic-release.readthedocs.io/)** — automated changelog and GitHub releases; the release tag is created once and never moved
- **[DVC](https://dvc.org/)** *(optional)* — data version control with S3 support
- **GitHub Actions** — CI (lint + test matrix) and automated release workflows
- **Docker** — base Dockerfile with uv
- **Agentic development docs** — generated docs, engineering logs,
  architecture decision records (ADRs), feature specs, `CLAUDE.md`, and
  `AGENTS.md` so Claude Code, Codex, and terminal agents follow the same
  implementation-context workflow
- **Documentation freshness guards** — a test module that checks the API
  doc's signatures against the code, the C4 doc against the modules, every
  documented path against the tree and the README's documentation map; a
  Claude Code pre-PR hook that refuses a pull request for a code change
  without a docs pass; and a release commit that rewrites a pinned install
  tag

## Quick Start

```bash
pip install cookiecutter
cookiecutter gh:AntonVdovenko/MLCookieCutter
```

You will be prompted for:

| Variable | Description | Default |
|---|---|---|
| `directory_name` | Project directory name | `DS_project` |
| `project_name` | Distribution/project name for `pyproject.toml` | `default_project` |
| `package_name` | Python import package name under `src/` | derived from `project_name` |
| `project_description` | Short description | `default_description` |
| `author_name` | Author name (for LICENSE and pyproject.toml) | `Your Name` |
| `author_email` | Author email | `your@email.com` |
| `python_version` | Minimum Python version | `3.10` |
| `default_branch` | Git default branch | `main` |
| `license` | License type | `MIT` (also: Apache-2.0, GPL-3.0, BSD-3-Clause, Proprietary) |
| `keywords` | Comma-separated PyPI keywords | *(empty)* |
| `include_dvc` | Include DVC dependencies | `false` |
| `include_ci` | Include the PR CI workflow (`ci.yml`: ruff lint + pytest matrix); `release.yml` semantic versioning is always included | `true` |
| `docs_set` | Docs profile: `minimal` (README, engineering-logs, ADR, feature-specs, C4, API docs) or `full` (adds the setup/testing guide and the experiment docs) | `minimal` |
| `python_test_versions` | Comma-separated Python versions for CI test matrix; spaces are optional | `3.10, 3.11, 3.12, 3.13, 3.14` |

Then initialize your project:

```bash
cd your_project
make init_project
```

This runs `git init`, `uv sync`, and installs pre-commit hooks.

## Template versions and rollback

To generate a new project from a specific template release, pass its Git tag.
For example, `v1.0.0` is the baseline before PR #12.

```bash
cookiecutter --checkout v1.0.0 gh:AntonVdovenko/MLCookieCutter
```

The template has its own [release history](https://github.com/AntonVdovenko/MLCookieCutter/releases).
Each merged PR on `master` gets a tag on its exact merge revision after the
template tests pass. Choose the bump on the PR before merging it.

| PR label | Template version bump |
| --- | --- |
| `enhancement` | Minor |
| `release:major` | Major, explicitly selected by a maintainer |
| Neither label | Patch |

The major label takes precedence. Releases list the PR number and title.
The **Template releases** workflow also checks for missed merges when run
manually on `master`. A rerun can finish publishing a release from its existing tag.
A failing revision keeps its version unpublished. A later PR that fixes the
tests can still get its own release.

To undo a change on `master`, revert its PR and merge the revert. The revert
gets a new version, and existing tags keep pointing to their original commits.
Projects already generated from the template have their own release histories.

## Generated Project Structure

```
your_project/
├── src/
│   └── package_name/ # Importable Python package
├── tests/            # Tests (pytest)
├── config/           # Configuration files
├── data/             # Datasets (gitignored)
├── models/           # Model artifacts
├── notebooks/        # Jupyter notebooks
├── docs/             # Engineering logs, ADRs, specs, API/setup/architecture, experiment records
├── CLAUDE.md         # Imports AGENTS.md and explains the Claude Code PR hook
├── AGENTS.md         # Shared project instructions for coding agents
├── .claude/          # Claude Code project settings and the pre-PR docs gate hook
├── .github/workflows # CI and release workflows
├── pyproject.toml    # Project metadata and tool config
├── Makefile          # Dev commands
├── Dockerfile.base   # Docker image
├── LICENSE           # Auto-generated from chosen license
├── CHANGELOG.md      # Auto-updated by semantic-release
└── README.md         # Project docs with tooling overview
```

## Validation

The template validates your inputs at generation time:
- All `python_test_versions` must be >= `python_version`. If you set `python_version` to `3.11` but include `3.10` in the test matrix, the template will error before generating.
- Keep the default CI matrix on stable Python minors that are available in GitHub Actions / `uv python install`. Add future versions such as `3.15` once the runner/tooling ecosystem supports them, rather than deriving versions automatically from the minimum Python version.

## Agentic Development Flow

In a generated project, edit `AGENTS.md` to change the rules shared by
Codex and Claude Code. `CLAUDE.md` imports that file and adds the Claude Code
PR hook instructions. The generated README maps the docs for the selected
profile so contributors can go straight to the material their change affects.

- `docs/ENGINEERING_LOGS.md` records the implementation history that helps
  the next contributor reproduce a result or debug a runtime issue.
- `docs/ADR.md` holds numbered, immutable architecture decision records.
  Agents read it before changing structure, contracts, or default behavior,
  and add an entry in the same PR when their work makes or reverses such a
  decision. A generated project starts with ADR-0001 recording the template's
  tooling baseline.
- `docs/feature-specs/` stores human-written specs for feature, fix, task, and
  experiment work. Agent additions use italics, and reversals of human context
  use strikethrough.
- `docs/C4_ARCHITECTURE.md` and `docs/API_DOCUMENTATION.md` cover production
  architecture and external contracts. The full profile also includes
  `docs/SETUP_AND_TESTING_GUIDE.md` for setup, deployment, and validation.
- In the full profile, `docs/DATASET.md`, `docs/EXPERIMENTS.md`, `docs/STATUS.md`, and
  `docs/EVALUATION_AND_FINDINGS.md` cover experiment and evaluation repos.
- python-semantic-release mints versions from conventional commits
  (`feat` → minor, `fix` → patch). The owner decides MAJOR releases.
- Documentation is part of done, and three guards enforce it without anyone
  asking: `tests/test_docs_freshness.py` fails the test run when the API doc
  prints a signature the code does not have, a module has no place in the C4
  doc, a living doc names a path that does not exist, the README's
  documentation map misses an entry, or an install snippet pins a tag the
  release commit will not rewrite; `.claude/hooks/docs_gate.py` (a Claude Code
  `PreToolUse` hook in `.claude/settings.json`) blocks `gh pr create` on a
  branch that changes code without touching the README, the API doc or the C4
  doc, or without an engineering-log entry — `DOCS_REVIEWED=1` in front of the
  command is the deliberate override; and `version_variables` in
  `pyproject.toml` lets the release commit rewrite a pinned install tag
  (`"README.md:tag:tf"`), so a README never shows a version behind the latest
  release.
- Agent planning artifacts (`docs/superpowers/`, `.superpowers/`) are gitignored;
  only the human-reviewed spec in `docs/feature-specs/` ships.

PR descriptions should point reviewers to the relevant docs, with priority on
human-authored specs and context.
