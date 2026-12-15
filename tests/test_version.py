"""The package version has one source of truth: ``bruhos.__version__``.

pyproject.toml used to repeat the version as a static string, so a release
that bumped only pyproject shipped metadata (and pip) saying the new version
while ``bruhos --version`` and the dashboard still reported the old hardcoded
one. setuptools now reads the version from ``bruhos.__version__`` instead.
"""
import tomllib
from pathlib import Path


def test_pyproject_version_is_dynamic_from_package():
    pyproject = tomllib.loads((Path(__file__).parent.parent / "pyproject.toml").read_text())
    assert "version" not in pyproject["project"]
    assert pyproject["project"]["dynamic"] == ["version"]
    assert pyproject["tool"]["setuptools"]["dynamic"]["version"] == {"attr": "bruhos.__version__"}

