import pytest

from bruhos.eval.runner import check
from bruhos.schemas import Episode
from bruhos.sim.kinematic import World


def _ep():
    return Episode(episode_id="e1", instruction="wave", brain="rules", body="sim",
                   started_at=0.0, success=True)


def test_malformed_expectation_arguments_raise():
    world = World.tabletop()
    with pytest.raises(ValueError):
        check("success:foo", _ep(), world)
    with pytest.raises(ValueError):
        check("event:", _ep(), world)
    with pytest.raises(ValueError):
        check("near:", _ep(), world)
    assert check("success", _ep(), world) is True
