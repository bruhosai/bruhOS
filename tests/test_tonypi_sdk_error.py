"""An action group that died inside the SDK must not be reported as done.

Hiwonder's ``runActionGroup`` catches every exception and only prints it, so one failed serial write
looks like a normal return. It also leaves ``runningAction`` set, and while that is set the SDK skips
every later action group, again without an error.
"""

import pytest

from bruhos.body import tonypi
from bruhos.brain import make_planner
from bruhos.runtime import Runtime


class FakeSdk:
    """The control flow of ``hiwonder.ActionGroupControl`` around a servo bus that can fail once."""

    def __init__(self):
        self.runningAction = False
        self.fail_next = False
        self.played: list[str] = []

    def runActionGroup(self, name, times=1, with_stand=False, lock_servos="", path=""):
        try:
            if self.runningAction is False:
                self.runningAction = True
                if self.fail_next:
                    self.fail_next = False
                    raise OSError("write failed")
                self.played.append(name)
                self.runningAction = False
        except BaseException as e:
            print(e)


@pytest.fixture
def sdk(monkeypatch):
    sdk = FakeSdk()
    monkeypatch.setattr(tonypi, "_load_agc", lambda sdk_path: sdk)
    return sdk


@pytest.fixture
def body(sdk):
    return tonypi.TonyPiBody({"camera": {"enabled": False}, "imu": {"enabled": False},
                              "actions": {"wave": "wave", "grab": "move_up"}})


def test_failed_action_group_is_not_reported_as_done(sdk, body):
    sdk.fail_next = True
    assert not body.act("grab")
    assert body.holding is None


def test_next_action_moves_the_robot_again(sdk, body):
    sdk.fail_next = True
    body.act("wave")
    assert body.act("wave")
    assert sdk.played == ["wave"]


def test_episode_reports_what_the_robot_did(sdk, body):
    sdk.fail_next = True
    rt = Runtime(body, make_planner("rules"))
    for _ in range(2):
        before = len(sdk.played)
        ep = rt.run("Wave hello.")
        assert ep.success == (len(sdk.played) > before)


def test_action_skipped_by_a_busy_sdk_fails_and_leaves_it_running(sdk, body):
    sdk.runningAction = True                    # e.g. the stand group a halt() started
    assert not body.act("grab")
    assert sdk.runningAction is True and body.holding is None


def test_sdk_without_the_flag_still_works(sdk, body):
    del sdk.runningAction
    sdk.runActionGroup = lambda name, **kw: sdk.played.append(name)
    assert body.act("wave") and sdk.played == ["wave"]
