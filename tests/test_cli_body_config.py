"""--body must not silently run a hardware driver with another robot's config."""

from pathlib import Path

import pytest

from bruhos.cli import _body, main

CONFIGS = Path(__file__).resolve().parent.parent / "configs"


class _FakeBody:
    def __init__(self, cfg):
        self.cfg = cfg


def _stub(monkeypatch):
    import bruhos.body.eliza_bridge as eliza_bridge
    import bruhos.body.tonypi as tonypi

    monkeypatch.setattr(tonypi, "TonyPiBody", _FakeBody)
    monkeypatch.setattr(eliza_bridge, "ElizaBridgeBody", _FakeBody)


def test_eliza_body_rejects_tonypi_config():
    with pytest.raises(SystemExit, match="does not match"):
        main(["run", "Wave hello.", "--body", "eliza", "--config", str(CONFIGS / "tonypi.toml")])


def test_tonypi_body_rejects_eliza_config():
    with pytest.raises(SystemExit, match="does not match"):
        main(["run", "Wave hello.", "--body", "tonypi", "--config", str(CONFIGS / "eliza_ainex.toml")])


def test_matching_hardware_configs_still_construct(monkeypatch):
    _stub(monkeypatch)
    assert isinstance(_body("tonypi", {"body": {"name": "tonypi_pro"}}, 0.0, 0), _FakeBody)
    assert isinstance(_body("eliza", {"body": {"name": "eliza-ainex"}}, 0.0, 0), _FakeBody)


def test_custom_or_absent_body_name_still_constructs(monkeypatch):
    _stub(monkeypatch)
    assert isinstance(_body("tonypi", {"body": {"name": "kitchen-bot"}}, 0.0, 0), _FakeBody)
    assert isinstance(_body("eliza", {}, 0.0, 0), _FakeBody)
