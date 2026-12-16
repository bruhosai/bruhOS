"""A non-finite bearing must fail aiming skills, not actuate on it.

``abs(nan) > WALK_AIM_DEG`` is False, so walk_toward chose ``forward`` and
drove blind for the whole step budget; +/-inf spun look_at/walk_toward in
place until timeout. A corrupt bearing is not a direction to move in.
"""

import math

import pytest

from bruhos.body.base import Body
from bruhos.schemas import Detection, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class FixedBody(Body):
    name = "fixed"
    turn_step_deg = 15.0

    def __init__(self, bearing_deg, distance_m=1.0):
        self.detection = Detection("block", "red", bearing_deg, distance_m)
        self.acts: list[str] = []

    def observe(self):
        return Observation(t=0, frame=0, objects=[self.detection])

    def act(self, primitive):
        self.acts.append(primitive)
        return True

    def halt(self):
        pass


@pytest.mark.parametrize("skill", ["walk_toward", "look_at"])
@pytest.mark.parametrize("bearing", [math.nan, math.inf, -math.inf, True])
def test_non_finite_bearing_fails_without_actuating(skill, bearing):
    body = FixedBody(bearing)
    out = run_skill(SkillContext(body, max_steps=5),
                    SkillCall(skill, {"target": "red_block"}))
    assert out.status is Status.FAILED
    assert "no usable bearing" in out.detail
    assert body.acts == []


def test_walk_toward_already_within_stop_distance_still_reaches():
    # No motion is needed, so a corrupt bearing must not undo the reach.
    body = FixedBody(math.nan, distance_m=0.05)
    out = run_skill(SkillContext(body, max_steps=5),
                    SkillCall("walk_toward", {"target": "red_block"}))
    assert out.status is Status.OK
    assert body.acts == []


def test_finite_bearing_still_walks_forward():
    body = FixedBody(0.0, distance_m=0.05)
    out = run_skill(SkillContext(body, max_steps=5),
                    SkillCall("walk_toward", {"target": "red_block"}))
    assert out.status is Status.OK
