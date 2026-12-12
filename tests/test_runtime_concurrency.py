"""One Runtime drives one body: a second run() while an episode is in flight
must be refused, not interleaved with the first episode's skills."""

import threading

import pytest

from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall
from bruhos.sim.kinematic import SimBody


class BlockingPlanner(Planner):
    """Blocks inside plan() until released, so the episode stays in flight."""

    name = "blocking"

    def __init__(self):
        self.entered = threading.Event()
        self.release = threading.Event()

    def plan(self, instruction, obs, catalog):
        self.entered.set()
        assert self.release.wait(timeout=5)
        return [SkillCall("wave")]


def test_second_run_is_refused_while_an_episode_is_running():
    brain = BlockingPlanner()
    body = SimBody()
    rt = Runtime(body, brain)
    episodes = []
    first = threading.Thread(target=lambda: episodes.append(rt.run("Wave hello.")), daemon=True)
    first.start()
    try:
        assert brain.entered.wait(timeout=5)
        with pytest.raises(RuntimeError, match="already running"):
            rt.run("Wave again.")
    finally:
        brain.release.set()
    first.join(timeout=5)
    assert not first.is_alive()
    assert episodes[0].success
    assert body.world.events == ["wave"]          # the refused run never reached the body

    brain.entered.clear()
    brain.release.set()
    assert rt.run("Wave hello.").success          # sequential reuse still works
    assert body.world.events == ["wave", "wave"]
