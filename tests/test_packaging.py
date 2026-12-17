import tomllib
from importlib.resources import files
from pathlib import Path


def test_inline_types_are_shipped_with_pep561_marker():
    # bruhos annotates its public API inline; without the PEP 561 marker,
    # downstream type checkers ignore those annotations entirely.
    assert files("bruhos").joinpath("py.typed").is_file()

    pyproject = tomllib.loads(
        (Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    )
    # The marker only reaches installed wheels if it is declared as package
    # data, and the classifier advertises the same fact on the index.
    assert "py.typed" in pyproject["tool"]["setuptools"]["package-data"]["bruhos"]
    assert "Typing :: Typed" in pyproject["project"]["classifiers"]
