@AGENTS.md

When opening a PR with `gh pr create`, Claude Code runs
`.claude/hooks/docs_gate.py`. If the hook flags missing documentation,
review the affected docs and engineering log. If that review finds nothing
to update, explain why in the PR and prefix the command with `DOCS_REVIEWED=1`.
