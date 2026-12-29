"""Regression tests for Runtime.run() honoring Runtime.stop() before calling brain.plan()."""

from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody


class SpyBrain:
    name = "spy"
    version = "0"

    def __init__(self):
        self.calls = []

    def plan(self, instruction, obs, catalog):
        self.calls.append(instruction)
        return []

    def replan(self, instruction, obs, catalog, history):
        return []


def test_stop_before_run_preempts_brain_plan():
    brain = SpyBrain()
    rt = Runtime(SimBody(), brain)
    rt.stop()
    ep = rt.run("wave hello")
    assert brain.calls == [], f"expected 0 brain calls after stop(), got {brain.calls}"
    assert ep.end_reason == "stopped", f"expected end_reason='stopped', got {ep.end_reason!r}"
    assert ep.success is False


if __name__ == "__main__":
    test_stop_before_run_preempts_brain_plan()
    print("B4_TEST_PASS")
