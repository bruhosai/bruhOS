"""TonyPi act() must run an action group exactly once, whatever the SDK raises."""

import threading

import pytest

from bruhos.body.tonypi import TonyPiBody


def _body(agc, action_path="/home/pi/TonyPi/ActionGroups"):
    body = TonyPiBody.__new__(TonyPiBody)
    body.actions = {"grab": "move_up", "wave": "wave"}
    body.agc = agc
    body.action_path = action_path
    body._lock = threading.Lock()
    body._halted = threading.Event()
    body.holding = None
    return body


def test_internal_type_error_does_not_re_run_the_action_group():
    calls = []

    class Agc:
        def runActionGroup(self, group, path=None):
            calls.append((group, path))
            raise TypeError("servo value out of range")  # raised after motion started

    body = _body(Agc())
    with pytest.raises(TypeError, match="servo value"):
        body.act("grab")
    assert calls == [("move_up", "/home/pi/TonyPi/ActionGroups")]
    assert body.holding is None


def test_legacy_sdk_without_path_parameter_is_called_without_it():
    calls = []

    class Agc:
        def runActionGroup(self, group):
            calls.append(group)

    body = _body(Agc())
    assert body.act("wave") is True
    assert calls == ["wave"]


def test_sdk_with_path_parameter_receives_the_configured_path():
    calls = []

    class Agc:
        def runActionGroup(self, group, path=None):
            calls.append((group, path))

    body = _body(Agc())
    assert body.act("grab") is True
    assert calls == [("move_up", "/home/pi/TonyPi/ActionGroups")]
    assert body.holding == "object"
