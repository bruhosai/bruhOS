from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_commit_status_is_posted_once_for_the_whole_matrix():
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    # One aggregate status job, not one post per matrix leg: three posts to
    # the same context made the final state whichever curl landed last.
    assert ci.count("ci/pytest") == 1
    assert "needs: test" in ci
    assert "needs.test.result" in ci
    assert "job.status" not in ci
    # On pull_request, github.sha is the merge commit; the status belongs
    # on the PR head commit that checks are displayed for.
    assert "github.event.pull_request.head.sha" in ci
