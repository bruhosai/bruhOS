"""Scheduled falls and seeds the sim can never use are refused at construction."""

import pytest

from bruhos.sim.kinematic import SimBody


@pytest.mark.parametrize("falls_at", [{0}, {-1}, {True}, {1.5}, {"2"}])
def test_unusable_scheduled_fall_refused(falls_at):
    with pytest.raises(ValueError, match="falls_at"):
        SimBody(falls_at=falls_at)


@pytest.mark.parametrize("seed", [True, "0", 1.5, None])
def test_non_int_seed_refused(seed):
    with pytest.raises(ValueError, match="seed must be an int"):
        SimBody(seed=seed)


def test_valid_schedule_and_seed_still_construct():
    body = SimBody(falls_at={1}, seed=0)
    assert body.falls_at == {1}
