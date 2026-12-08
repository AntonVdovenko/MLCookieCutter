# Working in {{ cookiecutter.project_name }}

The Python package lives in `src/{{ cookiecutter.package_name }}/`. Use
`uv run pytest` for tests and `uv run ruff check .` for lint. The test suite
includes the documentation checks in `tests/test_docs_freshness.py`.

## Decisions and handoffs

- Use the relevant human spec in `docs/feature-specs/` when one exists.
  Mark agent additions in *italics* and show removed or reversed human text
  with ~~strikethrough~~.
- The only planning documents to commit are human-reviewed specs in
  `docs/feature-specs/`. Keep agent plans, ledgers, review packages, and scratch
  files local under `docs/superpowers/` or `.superpowers/`. Never commit or
  force-add them.
- Read `docs/ADR.md` before changing architecture, public contracts, runtime
  defaults, or long-term tooling. Ask the developer to resolve any conflict
  with an applicable spec, accepted decision, production contract, or
  constraint recorded in the engineering log before changing that behavior.
- Record a new or superseding decision in the same PR. Use `Proposed` until
  the developer approves it. Preserve the text of an `Accepted` ADR and
  change only its status when a new decision supersedes it. Cite the ADR
  number in the engineering log.
- Before changing existing behavior, search `docs/ENGINEERING_LOGS.md` for the
  affected component and read the matching entries. Use the log when debugging
  runtime issues. For meaningful implementation, environment, or experiment
  changes, add a dated entry at the top with the reason, validation results,
  and any follow-up the next contributor needs.

## Documentation and review

- Update `docs/API_DOCUMENTATION.md` when a public signature, field, flag,
  or route changes. Update `docs/C4_ARCHITECTURE.md` when adding, renaming,
  or removing a module, script, or service, or changing topology or data flow.
  Update `README.md` for changes to user-visible behavior, layout, or workflows.
{% if cookiecutter.docs_set == "full" -%}
- Update `docs/SETUP_AND_TESTING_GUIDE.md` for setup or deployment changes.
  For experiment work, use the README's documentation map to find the affected
  dataset, plan, status, or evaluation record. In experiment and evaluation
  READMEs, use the same edit conventions as for human specs.
{% endif -%}
- In the PR, link the relevant human spec first, then the affected docs and
  engineering-log entry. Declare changes consumers depend on in both the PR
  and the log so they can decide when to upgrade.

## Versioning

python-semantic-release derives versions from conventional commits on
`{{ cookiecutter.default_branch }}` (`feat` → minor, `fix` → patch). Never bump by hand.
The owner decides MAJOR releases with an explicit `BREAKING CHANGE` commit.
Agents never mark a commit breaking, gate a release on bump level, or propose
a retroactive MAJOR.
