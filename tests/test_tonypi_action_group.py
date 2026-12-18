"""TonyPi act(): one primitive must run its action group exactly once.

The Hiwonder SDK signature differs between firmware images (some accept a
``path`` kwarg, some do not), so act() used to try ``runActionGroup(group,
path=...)`` and retry without the path on TypeError. But a TypeError raised
*inside* the SDK -- after the servos already moved -- took the same retry
path, so one ``forward`` primitive physically ran twice.
"""

import threading

import pytest

from bruhos.body.tonypi import TonyPiBody


def _body(agc, action_path="/home/pi/TonyPi/ActionGroups"):
    body = TonyPiBody.__new__(TonyPiBody)  # no hardware: wire the fields act() uses
    body.actions = {"forward": "forward_group"}
    body.action_path = action_path
    body.agc = agc
    body._lock = threading.Lock()
    body._halted = threading.Event()
    body.holding = None
    return body


def test_type_error_inside_sdk_does_not_rerun_the_action_group():
    calls = []

    class AGC:
        @staticmethod
        def runActionGroup(group, path=None):
            calls.append((group, path))
            raise TypeError("servo bus glitch inside the SDK")

    with pytest.raises(TypeError, match="servo bus glitch"):
        _body(AGC).act("forward")
    assert calls == [("forward_group", "/home/pi/TonyPi/ActionGroups")]


def test_sdk_without_path_kwarg_is_called_without_it_once():
    calls = []

    class AGC:
        @staticmethod
        def runActionGroup(group):
            calls.append(group)

    assert _body(AGC).act("forward") is True
    assert calls == ["forward_group"]


def test_sdk_with_path_kwarg_receives_the_configured_path():
    calls = []

    class AGC:
        @staticmethod
        def runActionGroup(group, path=None):
            calls.append((group, path))

    assert _body(AGC).act("forward") is True
    assert calls == [("forward_group", "/home/pi/TonyPi/ActionGroups")]
