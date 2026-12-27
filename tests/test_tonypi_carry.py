"""Walking must not move the arms that are holding something.

Every TonyPi action group drives all the servos, arms included: ``go_forward`` and the turns put the
arms back down. Hiwonder's own carry demo (``Functions/Transport.py``) therefore passes
``lock_servos`` to every step it takes with a block in its hands.
"""

import tomllib
from pathlib import Path

import pytest

from bruhos.body import tonypi
from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall

CONFIG = tomllib.loads((Path(__file__).parents[1] / "configs/tonypi.toml").read_text())
DOWN, UP = {8: 725, 16: 275}, {8: 0, 16: 1000}      # shoulder servos, last frame of the .d6a files


class FakeSdk:
    """``runActionGroup`` as in Hiwonder's SDK: a locked servo goes to its lock value instead."""

    def __init__(self):
        self.arms = dict(DOWN)
        self.calls: list[tuple[str, object]] = []

    def runActionGroup(self, name, times=1, with_stand=False, lock_servos="", path=""):
        self.calls.append((name, lock_servos))
        for servo, pulse in (UP if name == "move_up" else DOWN).items():
            self.arms[servo] = lock_servos[str(servo)] if str(servo) in lock_servos else pulse


@pytest.fixture
def make_body(monkeypatch):
    sdk = FakeSdk()
    monkeypatch.setattr(tonypi, "_load_agc", lambda sdk_path: sdk)

    def make(**overrides):
        off = {"body": {}, "camera": {"enabled": False}, "imu": {"enabled": False}}
        return sdk, tonypi.TonyPiBody(CONFIG | off | overrides)

    return make


class Carry(Planner):
    name = "carry"

    def plan(self, instruction, obs, catalog):
        return [SkillCall("grab"), SkillCall("follow_line", {"steps": 2}), SkillCall("release")]


@pytest.mark.parametrize("primitive", ["forward", "turn_left", "turn_right", "stand"])
def test_arms_stay_up_while_walking_with_a_load(make_body, primitive):
    sdk, body = make_body()
    assert body.act("grab") and body.act(primitive)
    assert body.holding and sdk.arms == UP


def test_arms_stay_up_for_a_whole_carry(make_body, monkeypatch):
    sdk, body = make_body()
    seen = []
    observe = body.observe

    def with_line():
        obs = observe()
        obs.line.visible = True
        if obs.holding:
            seen.append(dict(sdk.arms))
        return obs

    monkeypatch.setattr(body, "observe", with_line)
    assert Runtime(body, Carry()).run("Carry it.").success
    assert seen and all(arms == UP for arms in seen)


def test_release_puts_the_arms_down_and_ends_the_lock(make_body):
    sdk, body = make_body()
    for primitive in ("grab", "release", "forward"):
        assert body.act(primitive)
    assert sdk.arms == DOWN
    assert sdk.calls[-1] == ("go_forward", "")


def test_getting_up_after_a_fall_can_use_the_arms(make_body):
    sdk, body = make_body()
    assert body.act("grab") and body.act("stand_up_front")
    assert sdk.calls[-1] == ("stand_up_front", "")


def test_without_a_carry_table_nothing_is_locked(make_body):
    sdk, body = make_body(carry={})
    assert body.act("grab") and body.act("forward")
    assert sdk.calls[-1] == ("go_forward", "")
