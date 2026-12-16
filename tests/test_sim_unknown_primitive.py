"""SimBody must refuse unknown primitives like the hardware bodies do.

Body.act contract: "Returns False if the body could not run it." TonyPiBody
returns False for an unmapped primitive. On base, SimBody.act("backflip")
raised AttributeError from the getattr dispatch and had already advanced
sim time by STEP_S, so a refused primitive both crashed the caller and
moved the clock. (When fallen it returned False instead — inconsistent.)
"""

from bruhos.body.base import PRIMITIVES
from bruhos.sim.kinematic import SimBody


def test_unknown_primitive_returns_false_without_advancing_time():
    body = SimBody()
    assert body.act("backflip") is False
    assert body.t == 0.0
    assert body.n_locomotion == 0


def test_unknown_primitive_refused_consistently_when_fallen():
    body = SimBody()
    body.world.fallen = True
    assert body.act("backflip") is False
    assert body.t == 0.0


def test_known_primitives_still_run():
    body = SimBody()
    assert body.act("wave") is True
    assert body.t > 0.0
    assert set(PRIMITIVES) >= {"forward", "turn_left", "grab", "release"}
