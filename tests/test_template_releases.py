import pytest

from scripts.template_releases import plan_releases


def pr(number, *labels):
    return {"number": number, "title": f"Change {number}", "labels": list(labels)}


def test_plan_catches_up_in_merge_order_and_uses_selected_bump():
    pulls = {"c": pr(14, "release:major"), "b": pr(13), "a": pr(12, "enhancement")}
    releases = plan_releases(["direct", "a", "b", "c"], pulls, {}, set())
    assert [(r["number"], r["sha"], r["tag"]) for r in releases] == [
        (12, "a", "v1.1.0"), (13, "b", "v1.1.1"), (14, "c", "v2.0.0")
    ]


def test_retries_preserve_published_versions_and_repair_a_tag_without_release():
    pulls = {"a": pr(12), "b": pr(13), "c": pr(14)}
    tags = {"v1.1.0": "a", "v1.1.1": "b"}
    releases = plan_releases(["a", "b", "c"], pulls, tags, {"v1.1.0"})
    assert [(r["sha"], r["tag"]) for r in releases] == [
        ("b", "v1.1.1"), ("c", "v1.1.2")
    ]


def test_a_version_cannot_be_assigned_to_two_different_commits():
    with pytest.raises(ValueError, match="v1.1.0"):
        plan_releases(["a"], {"a": pr(12, "enhancement")}, {"v1.1.0": "another-commit"}, set())
