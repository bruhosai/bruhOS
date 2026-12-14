import pytest

from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall
from bruhos.sim.kinematic import SimBody
from bruhos.skills import SkillError, validate


@pytest.mark.parametrize("skill", [["wave"], {"skill": "wave"}, {"wave"}, 123, None, True])
def test_non_string_skill_name_is_a_skill_error(skill):
    with pytest.raises(SkillError, match="skill name must be a string"):
        validate(SkillCall(skill))


class ListSkillPlanner(Planner):
    name = "list-skill"

    def plan(self, instruction, obs, catalog):
        return [SkillCall(["wave"])]


def test_runtime_records_rejected_step_for_non_string_skill_name():
    ep = Runtime(SimBody(), ListSkillPlanner()).run("Wave.")
    assert not ep.success
    assert len(ep.steps) == 1
    assert ep.steps[0].kind == "rejected"
    assert ep.steps[0].outcome["status"] == "rejected"
    assert ep.end_reason.startswith("plan rejected:")
