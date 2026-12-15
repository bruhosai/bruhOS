"""reset_stop must not clear the stop latch when the body fails to resume."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody


class FlakyResumeBody(SimBody):
    def __init__(self):
        super().__init__()
        self.resume_calls = 0
        self.act_calls = []

    def resume(self):
        self.resume_calls += 1
        if self.resume_calls == 1:
            raise RuntimeError("servo bus busy")
        super().resume()

    def act(self, primitive):
        self.act_calls.append(primitive)
        return super().act(primitive)


def test_failed_resume_keeps_runtime_stopped_and_can_be_retried():
    body = FlakyResumeBody()
    rt = Runtime(body, RulesPlanner())
    rt.stop()

    with pytest.raises(RuntimeError, match="servo bus busy"):
        rt.reset_stop()
    assert rt._stop.is_set()
    assert body._halted.is_set()

    ep = rt.run("Wave hello.")
    assert not ep.success and ep.end_reason == "stopped"
    assert body.act_calls == []

    rt.reset_stop()  # retry succeeds once the body can resume
    assert not rt._stop.is_set() and not body._halted.is_set()
    ep = rt.run("Wave hello.")
    assert ep.success and body.act_calls == ["wave"]
