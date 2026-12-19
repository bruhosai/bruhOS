"""The package version has one source of truth: bruhos.__version__.

pyproject.toml used to repeat the version string next to
``bruhos/__init__.py``. Bumping one and not the other would ship a wheel
whose metadata disagrees with ``bruhos --version`` and with the version the
dashboard reports in /status, with nothing failing. The build now reads the
version from ``bruhos.__version__`` (setuptools dynamic attr), so the two
cannot drift.
"""

import tomllib
from pathlib import Path

import bruhos


def test_version_comes_from_package_attribute():
    pyproject = Path(__file__).resolve().parents[1] / "pyproject.toml"
    with pyproject.open("rb") as f:
        config = tomllib.load(f)
    assert "version" not in config["project"]
    assert config["project"]["dynamic"] == ["version"]
    assert config["tool"]["setuptools"]["dynamic"]["version"] == {
        "attr": "bruhos.__version__"}
    assert bruhos.__version__
