"""Regression: a mutating brain cannot rewrite the rejected-plan record."""

from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import Detection
from bruhos.sim.kinematic import SimBody


class _MutatingBrain(Planner):
    name = "mutating"

    def plan(self, instruction, obs, catalog):
        obs.objects.append(Detection("block", "red", 0.0, 0.1))
        obs.imu.fallen = True
        obs.holding = "red_block"
        raise ValueError("no plan")


def test_rejected_plan_records_the_observation_the_brain_was_shown():
    ep = Runtime(SimBody(), _MutatingBrain()).run("Wave hello.")
    assert ep.end_reason.startswith("plan rejected")
    rejected = [s for s in ep.steps if s.kind == "rejected"]
    assert len(rejected) == 1
    before = rejected[0].obs_before
    # SimBody.tabletop starts upright, empty-handed, red block at bearing
    # atan2(0.25, 0.6) -- the brain's injected detection/fall/holding must
    # not appear in the sealed record.
    assert before["imu"]["fallen"] is False
    assert before["holding"] is None
    assert all(o["distance_m"] != 0.1 for o in before["objects"])
