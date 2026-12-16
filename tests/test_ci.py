from pathlib import Path


def test_ci_test_job_is_time_bounded():
    workflow = (Path(__file__).parents[1] / ".github" / "workflows" / "ci.yml").read_text()
    assert "timeout-minutes:" in workflow
