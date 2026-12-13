import threading
import time

from bruhos.body.base import Body
from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import Imu, Observation, SkillCall
from bruhos.sim.kinematic import SimBody, World
from bruhos.trace import Sink, SinkDispatcher


class FixedPlanner(Planner):
    name = "fixed"

    def __init__(self, plan):
        self._plan = plan

    def plan(self, instruction, obs, catalog):
        return list(self._plan)


def test_put_red_in_box():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Put the red one in the box.")
    assert ep.success, ep.end_reason
    assert "in_box:red_block" in body.world.events
    assert [c["skill"] for c in ep.plan] == ["detect", "walk_toward", "grab", "walk_toward", "release"]


def test_fall_mid_skill_recovers_and_resumes():
    body = SimBody(falls_at={4})
    ep = Runtime(body, RulesPlanner()).run("Put the red one in the box.")
    assert ep.falls == 1 and ep.recoveries == 1
    kinds = [s.kind for s in ep.steps]
    assert "recovery" in kinds
    resumed = ep.steps[kinds.index("recovery") + 1]
    assert resumed.call == ep.steps[kinds.index("recovery") - 1].call
    assert ep.success and "in_box:red_block" in body.world.events


def test_unregistered_skill_from_brain_never_reaches_body():
    body = SimBody()
    ep = Runtime(body, FixedPlanner([SkillCall("wave"), SkillCall("moonwalk")])).run("Dance.")
    assert not ep.success
    assert ep.steps[0].kind == "rejected"
    assert "wave" not in body.world.events


def test_stop_preempts_running_skill():
    class SlowBody(SimBody):
        def act(self, primitive):
            time.sleep(0.01)
            return super().act(primitive)

    body = SlowBody(World(objects=[]))          # nothing to find: detect scans until stopped
    rt = Runtime(body, FixedPlanner([SkillCall("detect", {"target": "red_block"})]))
    threading.Timer(0.05, rt.stop).start()
    t0 = time.monotonic()
    ep = rt.run("Find the red block.")
    assert time.monotonic() - t0 < 1.0
    assert ep.end_reason == "stopped" or ep.steps[-1].outcome["status"] in {"stopped", "failed"}
    assert body._halted.is_set()


def test_slow_sink_does_not_block_control_loop():
    class SlowSink(Sink):
        name = "slow"

        def emit(self, ep):
            time.sleep(2.0)
            return {}

    d = SinkDispatcher([SlowSink()])
    t0 = time.monotonic()
    ep = Runtime(SimBody(), RulesPlanner(), d).run("Wave hello.")
    assert ep.success
    assert time.monotonic() - t0 < 0.5


def test_failed_sink_does_not_crash():
    class BadSink(Sink):
        name = "bad"

        def emit(self, ep):
            raise RuntimeError("chain down")

    d = SinkDispatcher([BadSink()])
    ep = Runtime(SimBody(), RulesPlanner(), d).run("Wave hello.")
    assert d.flush(2)
    assert ep.success and d.receipts[0][2].startswith("error")


def test_out_of_scope_instruction_has_no_plan():
    ep = Runtime(SimBody(), RulesPlanner()).run("Do a backflip.")
    assert not ep.success and ep.end_reason == "no plan for instruction"


class TransientFallBody(Body):
    \"\"\"Fallen only on the observe right after each wave act, upright again by
    the runtime's after-observation: a body rocking around the fall
    threshold, or telemetry flipping between the skill's observe and the
    runtime's. Observe calls per cycle: initial, before, skill (fallen),
    after (upright) -- so every third call is the fallen one.\"\"\"

    name = "transient"

    def __init__(self, fall_cycles):
        self.fall_cycles = fall_cycles
        self.calls = 0

    def observe(self):
        self.calls += 1
        cycle = (self.calls - 3) // 3          # 0-based wave cycle of a skill observe
        fallen = self.calls % 3 == 0 and cycle < self.fall_cycles
        return Observation(t=float(self.calls), frame=self.calls,
                           imu=Imu(roll_deg=70.0 if fallen else 0.0, fallen=fallen,
                                   fell_forward=True if fallen else None))

    def act(self, primitive):
        return True

    def halt(self):
        pass


def test_transient_falls_stop_at_the_recovery_budget():
    # _recover spends no budget while the after-observation is upright, so
    # ten transient falls used to resume the skill ten times (falls=10,
    # recoveries=0) and would loop forever if the body kept rocking. The
    # episode must end where a persistent fall ends: past max_recoveries.
    ep = Runtime(TransientFallBody(fall_cycles=10), FixedPlanner([SkillCall("wave")])).run("Wave.")
    assert not ep.success
    assert ep.end_reason == "fallen, recovery budget exhausted"
    assert ep.falls == 4 and ep.recoveries == 0
    assert len(ep.steps) == 4


def test_few_transient_falls_still_resume_and_succeed():
    ep = Runtime(TransientFallBody(fall_cycles=2), FixedPlanner([SkillCall("wave")])).run("Wave.")
    assert ep.success and ep.end_reason == "completed"
    assert ep.falls == 2 and ep.recoveries == 0
