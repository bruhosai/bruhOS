"""stop() must preempt grab/release refusals and prevent brain planning/replanning.

``Runtime.stop`` guarantees local preemption that never waits on the brain.
Previously:
- ``grab`` and ``release`` reported ``Status.FAILED`` when ``Body.act`` returned False
  because a concurrent stop halted the body (unlike the other actuator skills).
- ``Runtime._run`` still called ``brain.plan`` when stopped before ``run()`` and still
  called ``brain.replan`` when a skill returned ``Status.FAILED`` while stopped.
"""

from __future__ import annotations

from bruhos.body.base import Body
from bruhos.brain.base import Planner
from bruhos.runtime import Runtime, RuntimeConfig
from bruhos.schemas import Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class StopDuringActBody(Body):
    name = "stop-during-act"
    turn_step_deg = 15.0

    def __init__(self, holding: str | None = None, on_act=None):
        self.holding = holding
        self.on_act = on_act
        self.halted = False
        self.acts: list[str] = []

    def observe(self) -> Observation:
        return Observation(t=0.0, frame=0, objects=[], imu=Imu(),
                           line=LineReading(visible=False, offset=0.0), holding=self.holding)

    def act(self, primitive: str) -> bool:
        self.acts.append(primitive)
        if self.on_act is not None:
            self.on_act(primitive)
        return False

    def halt(self) -> None:
        self.halted = True


class SpyPlanner(Planner):
    name = "spy"

    def __init__(self, plan: list[SkillCall]):
        self._plan = plan
        self.plan_calls = 0
        self.replan_calls = 0

    def plan(self, instruction, obs, catalog):
        self.plan_calls += 1
        return list(self._plan)

    def replan(self, instruction, obs, catalog, history):
        self.replan_calls += 1
        return list(self._plan)


def test_grab_refusal_during_stop_reports_stopped():
    body = StopDuringActBody(on_act=lambda _: body.halt())
    out = run_skill(SkillContext(body, should_stop=lambda: body.halted), SkillCall("grab"))
    assert out.status is Status.STOPPED


def test_release_refusal_during_stop_reports_stopped():
    body = StopDuringActBody(holding="red_block", on_act=lambda _: body.halt())
    out = run_skill(SkillContext(body, should_stop=lambda: body.halted), SkillCall("release"))
    assert out.status is Status.STOPPED


def test_runtime_never_replans_when_stopped_during_failed_skill():
    planner = SpyPlanner([SkillCall("grab")])
    rt: Runtime

    def stop_on_grab(_primitive: str) -> None:
        rt.stop()

    body = StopDuringActBody(on_act=stop_on_grab)
    rt = Runtime(body, planner, config=RuntimeConfig(max_replans=1))
    ep = rt.run("Grab the red block.")
    assert not ep.success
    assert ep.end_reason == "stopped"
    assert planner.replan_calls == 0


def test_runtime_never_calls_brain_when_already_stopped():
    planner = SpyPlanner([SkillCall("wave")])
    body = StopDuringActBody()
    rt = Runtime(body, planner, config=RuntimeConfig(max_replans=1))
    rt.stop()
    ep = rt.run("Wave hello.")
    assert not ep.success
    assert ep.end_reason == "stopped"
    assert planner.plan_calls == 0
    assert body.acts == []


def test_runtime_never_replans_if_stop_fires_after_generic_failure():
    """Even if a custom skill returns Status.FAILED after stop(), _run must not call replan."""
    planner = SpyPlanner([SkillCall("detect", {"target": "red_block"})])
    rt: Runtime

    class FailThenStopBody(StopDuringActBody):
        def act(self, primitive: str) -> bool:
            self.acts.append(primitive)
            return True

        def observe(self) -> Observation:
            if len(self.acts) >= 24:
                rt.stop()
            return super().observe()

    body = FailThenStopBody()
    rt = Runtime(body, planner, config=RuntimeConfig(max_replans=1))
    ep = rt.run("Find red block.")
    assert not ep.success
    assert ep.end_reason == "stopped"
    assert planner.replan_calls == 0


def test_release_reports_fall_occurring_during_action():
    class FallOnReleaseBody(StopDuringActBody):
        def __init__(self):
            super().__init__(holding="red_block")
            self.fallen = False

        def observe(self) -> Observation:
            return Observation(t=0.0, frame=0, objects=[],
                               imu=Imu(pitch_deg=80.0 if self.fallen else 0.0,
                                       fallen=self.fallen, fell_forward=True if self.fallen else None),
                               line=LineReading(visible=False, offset=0.0), holding=self.holding)

        def act(self, primitive: str) -> bool:
            self.acts.append(primitive)
            self.holding = None
            self.fallen = True
            return True

    body = FallOnReleaseBody()
    out = run_skill(SkillContext(body), SkillCall("release"))
    assert out.status is Status.FALLEN


def test_runtime_stops_during_initial_fall_recovery_without_calling_brain():
    class StopDuringRecoveryBody(StopDuringActBody):
        def __init__(self):
            super().__init__()
            self.fallen = True

        def observe(self) -> Observation:
            return Observation(t=0.0, frame=0, objects=[],
                               imu=Imu(pitch_deg=80.0 if self.fallen else 0.0,
                                       fallen=self.fallen, fell_forward=True if self.fallen else None),
                               line=LineReading(visible=False, offset=0.0), holding=None)

        def act(self, primitive: str) -> bool:
            self.acts.append(primitive)
            self.fallen = False
            rt.stop()
            return True

    planner = SpyPlanner([SkillCall("wave")])
    body = StopDuringRecoveryBody()
    rt = Runtime(body, planner, config=RuntimeConfig(max_replans=1))
    ep = rt.run("Wave hello.")
    assert not ep.success
    assert ep.end_reason == "stopped"
    assert planner.plan_calls == 0
    assert body.acts == ["stand_up_front"]
