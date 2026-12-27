"""An action group whose file is not on the robot must fail, not report motion that never happened.

Hiwonder's ``runAction`` opens ``path + name + ".d6a"``. When that file does not exist it prints a
message and returns normally, so the caller cannot tell from the call itself.
"""

import os

import pytest

from bruhos.body import tonypi
from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall


class FakeSdk:
    """The file handling of ``hiwonder.ActionGroupControl``: a missing group is only printed."""

    def __init__(self):
        self.played: list[str] = []

    def runActionGroup(self, name, times=1, with_stand=False, lock_servos="", path="/nonexistent/"):
        if os.path.exists(path + name + ".d6a"):
            self.played.append(name)


@pytest.fixture
def make_body(tmp_path, monkeypatch):
    sdk = FakeSdk()
    monkeypatch.setattr(tonypi, "_load_agc", lambda sdk_path: sdk)
    (tmp_path / "wave.d6a").write_bytes(b"")

    def make(action_path=f"{tmp_path}{os.sep}"):
        return sdk, tonypi.TonyPiBody({
            "body": {"action_path": action_path}, "camera": {"enabled": False}, "imu": {"enabled": False},
            "actions": {"wave": "wave", "grab": "not_on_this_image"}})

    return make


class OneSkill(Planner):
    name = "one"

    def __init__(self, skill):
        self.skill = skill

    def plan(self, instruction, obs, catalog):
        return [SkillCall(self.skill)]


def test_present_action_group_still_runs(make_body):
    sdk, body = make_body()
    assert body.act("wave")
    assert sdk.played == ["wave"]


def test_missing_action_group_fails_and_holds_nothing(make_body):
    sdk, body = make_body()
    assert not body.act("grab")
    assert sdk.played == [] and body.holding is None


def test_path_the_sdk_cannot_resolve_fails(make_body, tmp_path):
    sdk, body = make_body(str(tmp_path))            # no separator: the SDK looks for "<dir>wave.d6a"
    assert not body.act("wave")
    assert sdk.played == []


def test_episode_with_a_missing_action_group_is_not_successful(make_body):
    _, body = make_body()
    assert not Runtime(body, OneSkill("grab")).run("Grab it.").success


def test_sdk_default_path_is_left_to_the_sdk(make_body):
    _, body = make_body(None)
    assert body.act("wave")
