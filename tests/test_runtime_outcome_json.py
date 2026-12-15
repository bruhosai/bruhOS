"""A skill outcome carrying non-JSON data must not lose the whole episode.

Failing-test-first: on base, a skill returning ``Outcome(OK, data={"seen": {"red_block"}})``
(a set) made ``Runtime.run`` raise ``TypeError: Object of type set is not JSON
serializable`` from ``seal()`` in its ``finally`` block — after the action had
already run — so the episode was never returned and never reached the sinks.
The trace is JSON, so the recorded step must hold a JSON-safe copy (repr for
values JSON cannot encode) instead of crashing the run.
"""

from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import Outcome, SkillCall, Status
from bruhos.sim.kinematic import SimBody, World
from bruhos.skills import registry
from bruhos.skills.registry import SkillSpec, skill
from bruhos.trace import TraceWriter, load_episode, verify_episode


class _Brain(Planner):
    name = "probe-brain"
    version = "1"

    def plan(self, instruction, obs, catalog):
        return [SkillCall("probe_outcome_json")]


def test_non_json_outcome_data_is_recorded_not_fatal(tmp_path):
    @skill(SkillSpec("probe_outcome_json", "return non-JSON outcome data"))
    def probe(ctx, args):
        return Outcome(Status.OK, "done", {"seen": {"red_block"}, "n": 1})

    try:
        ep = Runtime(SimBody(World.tabletop()), _Brain()).run("probe")
    finally:
        registry.SKILLS.pop("probe_outcome_json", None)
        registry._IMPL.pop("probe_outcome_json", None)

    assert ep.success and ep.trace_root
    assert ep.steps[0].outcome["data"] == {"seen": "{'red_block'}", "n": 1}
    assert verify_episode(ep)
    loaded = load_episode(TraceWriter(tmp_path).write(ep))
    assert loaded.steps[0].outcome["data"] == {"seen": "{'red_block'}", "n": 1}
    assert verify_episode(loaded)
