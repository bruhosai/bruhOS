"""Release metadata must not use setuptools-deprecated license forms.

``project.license`` as a TOML table (and the matching license classifier)
is deprecated by setuptools and stops being supported on 2027-02-18; the
SPDX string form needs setuptools>=77 at build time.
"""

import tomllib
from pathlib import Path

PYPROJECT = Path(__file__).resolve().parent.parent / "pyproject.toml"


def _config():
    with PYPROJECT.open("rb") as f:
        return tomllib.load(f)


def test_license_is_spdx_expression_not_deprecated_table():
    project = _config()["project"]
    assert project["license"] == "Apache-2.0"
    assert project["license-files"] == ["LICENSE"]
    assert not any(c.startswith("License ::") for c in project["classifiers"])


def test_build_backend_supports_spdx_license():
    requires = _config()["build-system"]["requires"]
    assert "setuptools>=77" in requires
