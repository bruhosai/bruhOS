from bruhos.schemas import SkillCall, Status
from bruhos.sim.kinematic import SimBody
from bruhos.skills import SkillContext, run_skill


def test_follow_line_zero_steps_needs_no_line():
    out = run_skill(SkillContext(SimBody()), SkillCall("follow_line", {"steps": 0}))
    assert out.status is Status.OK
