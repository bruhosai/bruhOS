"""SimBody falls_at must reject steps that can never trigger a fall.

n_locomotion is incremented before the falls_at check in act(), so the
first locomotion step is 1. On base, falls_at={0} (or {-1}, {1.5}, {"4"})
was accepted and the robot simply never fell -- a deterministic
fall-injection scenario silently ran as a no-fall episode. falls_at={True}
fell on step 1 because True == 1.
"""

import pytest

from bruhos.sim.kinematic import SimBody


@pytest.mark.parametrize("falls_at", [{0}, {-1}, {1.5}, {"4"}, {True}, {2, 0}])
def test_unreachable_falls_at_rejected(falls_at):
    with pytest.raises(ValueError, match="falls_at"):
        SimBody(falls_at=falls_at)


@pytest.mark.parametrize("falls_at", [4, "4"])
def test_non_set_falls_at_rejected(falls_at):
    with pytest.raises(TypeError, match="falls_at"):
        SimBody(falls_at=falls_at)


def test_valid_falls_at_still_falls_on_that_step():
    body = SimBody(falls_at={2})
    assert body.act("forward")
    assert not body.world.fallen
    assert body.act("forward")
    assert body.world.fallen


def test_empty_and_none_falls_at_still_ok():
    assert SimBody().falls_at == set()
    assert SimBody(falls_at=set()).falls_at == set()
    assert SimBody(falls_at=[3]).falls_at == {3}
