"""[actions] values in a TonyPi profile must be action-group name strings, checked at load."""

import sys
import types

import pytest

from bruhos.body.tonypi import TonyPiBody

BASE = {"camera": {"enabled": False}, "imu": {"enabled": False}}


@pytest.mark.parametrize("value", [123, True, ["wave"], "", "   ", " wave "])
def test_rejects_unusable_action_group_name(value):
    with pytest.raises(ValueError, match=r"\[actions\] wave"):
        TonyPiBody({**BASE, "actions": {"wave": value}})


def test_accepts_action_group_name(monkeypatch):
    fake = types.ModuleType("ActionGroupControl")
    fake.runActionGroup = lambda name, path=None: None
    monkeypatch.setitem(sys.modules, "ActionGroupControl", fake)
    body = TonyPiBody({**BASE, "actions": {"wave": "wave"}})
    assert body.act("wave") is True
    assert body.act("grab") is False  # omitted primitive stays unsupported
