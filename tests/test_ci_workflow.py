from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_ci_pytest_status_is_posted_once_for_the_whole_matrix():
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    # The status must aggregate every matrix leg (needs: test), not be posted by
    # each leg to the same context where the last finisher overwrites failures.
    assert workflow.count('"context": "ci/pytest"') == 1
    assert "needs: test" in workflow
    assert "needs.test.result" in workflow
    assert workflow.index("needs: test") < workflow.index('"context": "ci/pytest"')
