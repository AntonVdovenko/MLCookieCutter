"""Plan template releases for merged PRs on master's first-parent history."""

import json
import os
import re
import subprocess

BASELINE = "v1.0.0"
VERSION_TAG = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def plan_releases(history, pulls, tags, published):
    """Return missing releases in first-parent order, keeping published tags fixed."""
    versions = {sha: tag for tag, sha in tags.items()}
    version = (1, 0, 0)
    releases = []
    for sha in history:
        pull = pulls.get(sha)
        tag = versions.get(sha)
        if tag:
            # A release stays fixed even if someone edits the PR labels later.
            version = tuple(map(int, tag[1:].split(".")))
            if tag in published or pull is None:
                continue
        elif pull is None:
            continue
        else:
            major, minor, patch = version
            if "release:major" in pull["labels"]:
                version = (major + 1, 0, 0)
            elif "enhancement" in pull["labels"]:
                version = (major, minor + 1, 0)
            else:
                version = (major, minor, patch + 1)
            tag = "v" + ".".join(map(str, version))
            if tag in tags:
                raise ValueError(f"{tag} already points to {tags[tag]}, expected {sha}")
        releases.append(
            {"sha": sha, "tag": tag, "number": pull["number"], "title": pull["title"]}
        )
    return releases


def lines(*command):
    return subprocess.check_output(command, text=True).splitlines()


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    subprocess.run(["git", "merge-base", "--is-ancestor", BASELINE, "HEAD"], check=True)
    history = lines("git", "rev-list", "--first-parent", "--reverse", f"{BASELINE}..HEAD")
    tags = {}
    refs = lines(
        "git", "for-each-ref", "--format=%(refname:strip=2) %(objectname) %(*objectname)",
        "refs/tags",
    )
    for ref in refs:
        name, *objects = ref.split()
        if VERSION_TAG.fullmatch(name):
            tags[name] = objects[-1]  # Peel annotated tags to their commits.
    rows = lines(
        "gh", "api", "--paginate", f"repos/{repo}/pulls?base=master&state=closed&per_page=100",
        "--jq", ".[] | select(.merged_at != null) | "
                "{sha: .merge_commit_sha, number, title, labels: [.labels[].name]} | @json",
    )
    pulls = {p["sha"]: p for p in map(json.loads, rows)}
    published = set(lines(
        "gh", "api", "--paginate", f"repos/{repo}/releases?per_page=100",
        "--jq", ".[] | select(.draft == false and .prerelease == false) | .tag_name",
    ))
    print(json.dumps(plan_releases(history, pulls, tags, published), separators=(",", ":")))


if __name__ == "__main__":
    main()
