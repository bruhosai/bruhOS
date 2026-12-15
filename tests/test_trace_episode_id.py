import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.trace.writer import TraceWriter


@pytest.mark.parametrize("bad", ["", ".", "..", "a/b"])
def test_empty_or_dot_episode_id_is_refused(tmp_path, bad):
    ep = Runtime(SimBody(), RulesPlanner()).run("Wave hello.")
    ep.episode_id = bad
    with pytest.raises(ValueError, match="episode_id"):
        TraceWriter(tmp_path / "traces").write(ep)
    assert not (tmp_path / "episode.json").exists()
