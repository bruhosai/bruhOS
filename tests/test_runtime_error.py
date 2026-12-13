"""An unexpected body/skill exception ends the episode as a failure; it never crashes the loop."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.trace import Sink, SinkDispatcher, verify_episode


class ExplodingBody(SimBody):
    def act(self, primitive):
        raise RuntimeError("servo exploded")


class BlindBody(SimBody):
    def observe(self):
        raise RuntimeError("camera gone")


class RecordingSink(Sink):
    name = "recording"

    def __init__(self):
        self.episodes = []

    def emit(self, ep):
        self.episodes.append(ep)
        return {}


def test_skill_exception_ends_episode_failed_and_halts():
    body = ExplodingBody()
    sink = RecordingSink()
    dispatcher = SinkDispatcher([sink])
    ep = Runtime(body, RulesPlanner(), dispatcher).run("Wave hello.")
    assert not ep.success
    assert ep.end_reason == "runtime error: servo exploded"
    assert body._halted.is_set()
    assert ep.trace_root and verify_episode(ep)
    assert dispatcher.flush(2)
    assert sink.episodes == [ep]


def test_observe_exception_ends_episode_failed_and_halts():
    body = BlindBody()
    ep = Runtime(body, RulesPlanner()).run("Wave hello.")
    assert not ep.success
    assert ep.end_reason == "runtime error: camera gone"
    assert body._halted.is_set()


def test_keyboard_interrupt_still_propagates():
    class InterruptingBody(SimBody):
        def act(self, primitive):
            raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        Runtime(InterruptingBody(), RulesPlanner()).run("Wave hello.")
