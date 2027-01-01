import pytest

from bruhos.schemas import SkillCall
from bruhos.sim import SimBody, World
from bruhos.skills import SkillContext, run_skill


@pytest.mark.parametrize("line_m, steps", [(0.6, 12), (0.601, 13)])
def test_tape_ends_after_the_last_forward_step(line_m, steps):
    body = SimBody(World(line_m=line_m))
    outcome = run_skill(SkillContext(body), SkillCall("follow_line"))

    assert outcome.ok
    assert outcome.data["steps"] == steps
    assert body.world.line_m == 0.0
    assert not body.observe().line.visible
