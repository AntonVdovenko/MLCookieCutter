import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from test_template_package_layout import render_template


def test_generated_project_carries_the_docs_guards(tmp_path: Path) -> None:
    generated = render_template(tmp_path)

    settings = json.loads((generated / ".claude" / "settings.json").read_text())
    hook = settings["hooks"]["PreToolUse"][0]
    assert hook["matcher"] == "Bash"
    assert "docs_gate.py" in hook["hooks"][0]["command"]

    gate = (generated / ".claude" / "hooks" / "docs_gate.py").read_text()
    assert '"origin/main", "main"' in gate
    assert "gh pr create" in gate and "DOCS_REVIEWED=1" in gate

    freshness = (generated / "tests" / "test_docs_freshness.py").read_text()
    assert "import high_view_power_interview as package" in freshness
    assert (generated / "tests" / "test_docs_gate.py").is_file()

    gitignore = (generated / ".gitignore").read_text().splitlines()
    assert ".claude/settings.local.json" in gitignore


def test_gate_follows_the_configured_default_branch(tmp_path: Path) -> None:
    generated = render_template(tmp_path, default_branch="master")

    gate = (generated / ".claude" / "hooks" / "docs_gate.py").read_text()
    assert '"origin/master", "master"' in gate
    assert '"init", "-q", "-b", "master"' in (generated / "tests" / "test_docs_gate.py").read_text()


@pytest.mark.parametrize("docs_set", ["minimal", "full"])
def test_agent_instructions_make_documentation_part_of_done(tmp_path: Path, docs_set: str) -> None:
    generated = render_template(tmp_path, docs_set=docs_set)

    agents = (generated / "AGENTS.md").read_text()
    for name in (
        "README.md",
        "docs/API_DOCUMENTATION.md",
        "docs/C4_ARCHITECTURE.md",
        "docs/ENGINEERING_LOGS.md",
        "tests/test_docs_freshness.py",
    ):
        assert f"`{name}`" in agents

    claude = (generated / "CLAUDE.md").read_text()
    assert "`.claude/hooks/docs_gate.py`" in claude
    assert "`DOCS_REVIEWED=1`" in claude

    readme = (generated / "README.md").read_text()
    assert "`tests/test_docs_freshness.py`" in readme
    assert "├── .claude/" in readme


@pytest.mark.parametrize("docs_set", ["minimal", "full"])
def test_freshness_and_gate_tests_pass_on_a_fresh_project(tmp_path: Path, docs_set: str) -> None:
    generated = render_template(tmp_path, docs_set=docs_set)

    # A fresh project must start green: no signature, path, map or tag check may
    # fail before anyone has written a line of code.
    env = os.environ | {"PYTHONPATH": str(generated / "src")}
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_docs_freshness.py", "tests/test_docs_gate.py"],
        cwd=generated,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert run.returncode == 0, run.stdout + run.stderr


def _run_map_test(generated: Path) -> subprocess.CompletedProcess:
    env = os.environ | {"PYTHONPATH": str(generated / "src")}
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "tests/test_docs_freshness.py::test_readme_documentation_map_lists_every_docs_entry",
        ],
        cwd=generated,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def _git(cwd: Path, *args: str) -> None:
    env = os.environ | {
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@t",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@t",
    }
    subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True, check=True)


def test_documentation_map_test_ignores_untracked_drafts_but_not_tracked_docs(tmp_path: Path) -> None:
    generated = render_template(tmp_path)
    _git(generated, "init", "-q", "-b", "main")
    _git(generated, "add", ".")
    _git(generated, "commit", "-qm", "init")

    # A draft somebody dropped into docs/ without committing is nobody's documentation yet.
    (generated / "docs" / "local_draft.md").write_text("# draft\n")
    assert _run_map_test(generated).returncode == 0

    # Once it is tracked, the README's documentation map has to list it.
    _git(generated, "add", "docs/local_draft.md")
    _git(generated, "commit", "-qm", "docs: draft")
    failing = _run_map_test(generated)
    assert failing.returncode != 0
    assert "docs/local_draft.md" in failing.stdout
