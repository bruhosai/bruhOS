"""A skill registered after import is offered to the brain and hashed."""

from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import Outcome, Status
from bruhos.sim.kinematic import SimBody
from bruhos.skills import catalog_hash
from bruhos.skills.registry import SKILLS, SkillSpec, _IMPL, skill


class CapturingPlanner(Planner):
    name = "capturing"

    def __init__(self):
        self.catalog = None

    def plan(self, instruction, obs, catalog):
        self.catalog = catalog
        return []


def test_runtime_offers_live_catalog_and_hashes_the_same_snapshot():
    @skill(SkillSpec("moonwalk_test_only", "Registered after import."))
    def _moonwalk(ctx, args):
        return Outcome(Status.OK, "moonwalked")

    try:
        brain = CapturingPlanner()
        ep = Runtime(SimBody(), brain).run("Moonwalk.")
        offered = {spec["skill"] for spec in brain.catalog}
        assert "moonwalk_test_only" in offered
        # The trace commits to exactly the catalog the brain was offered.
        assert ep.skillpack_hash == catalog_hash(brain.catalog)
    finally:
        SKILLS.pop("moonwalk_test_only", None)
        _IMPL.pop("moonwalk_test_only", None)
