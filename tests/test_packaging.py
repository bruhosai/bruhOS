"""Package metadata must name every Python version CI actually tests."""

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_python_classifiers_match_ci_matrix():
    with (ROOT / "pyproject.toml").open("rb") as f:
        classifiers = tomllib.load(f)["project"]["classifiers"]
    prefix = "Programming Language :: Python :: "
    classified = [c.removeprefix(prefix) for c in classifiers if c.startswith(prefix)]

    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    matrix = re.search(r"python:\s*\[([^\]]+)\]", ci)
    assert matrix is not None
    tested = re.findall(r'"(\d+\.\d+)"', matrix.group(1))

    assert classified == tested
