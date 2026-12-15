from pathlib import Path


def test_ci_status_post_fails_loudly():
    # curl without --fail exits 0 on an HTTP error (e.g. a fork PR token
    # that cannot write statuses), so the status step went green while no
    # ci/pytest status was ever posted.
    workflow = (Path(__file__).parents[1] / ".github" / "workflows" / "ci.yml").read_text()
    assert "curl --fail" in workflow
