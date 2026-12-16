"""Regression tests for the CI workflow definition.

The test job runs a Python-version compatibility matrix. GitHub Actions
defaults ``strategy.fail-fast`` to true, so the first version to fail cancels
the remaining matrix legs and their results are never reported. The workflow
must opt out so every supported Python version reports pass/fail.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CI_WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"


def test_ci_matrix_does_not_cancel_other_python_versions():
    text = CI_WORKFLOW.read_text(encoding="utf-8")
    strategy = re.search(r"(?ms)^    strategy:\n(.*?)^    steps:", text)
    assert strategy, "ci test job must define a strategy block"
    assert re.search(r"(?m)^      fail-fast:\s*false\s*$", strategy.group(1)), (
        "ci matrix must set fail-fast: false so one Python version failing "
        "does not cancel the other versions before they report"
    )
