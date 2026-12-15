from bruhos.schemas import SkillCall, Status
from bruhos.sim.kinematic import SimBody
from bruhos.skills import SkillContext, run_skill


def test_stop_with_unknown_args_still_halts():
    out = run_skill(SkillContext(SimBody()), SkillCall("stop", {"now": True}))
    assert out.status is Status.STOPPED
