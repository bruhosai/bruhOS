"""An absurd stop_distance_m must be rejected, not reported as "reached".

``Arg`` only had a lower bound, so ``walk_toward(stop_distance_m=1000)``
validated and the skill returned ``Status.OK / "reached red_block"`` from
across the table without moving — the reach test ``distance <= stop_at`` is
already true at any real distance. ``walk_toward`` is documented as "walk
until the target is within reach" (grab/kick reach is ~0.12-0.15 m in the
sim), so the whitelist now caps ``stop_distance_m`` at 0.5 m, with generous
headroom over the 0.1 m default and the 0.12 m kick approach.
"""

import pytest

from bruhos.brain.adapters.lfm3_omni import plan_schema
from bruhos.schemas import SkillCall
from bruhos.sim.kinematic import SimBody, World
from bruhos.skills import SkillContext, SkillError, run_skill, validate
from bruhos.skills.registry import catalog


@pytest.mark.parametrize("bad", [0.51, 2.5, 1000.0])
def test_validate_rejects_stop_distance_beyond_reach(bad):
    with pytest.raises(SkillError):
        validate(SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": bad}))


@pytest.mark.parametrize("good", [0.0, 0.1, 0.12, 0.5])
def test_validate_accepts_stop_distance_within_reach(good):
    call = validate(SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": good}))
    assert call.args["stop_distance_m"] == good


def test_run_skill_rejects_absurd_stop_distance_without_moving():
    body = SimBody(World.tabletop())
    with pytest.raises(SkillError):
        run_skill(SkillContext(body),
                  SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": 1000.0}))
    assert (body.world.x, body.world.y) == (0.0, 0.0)
    assert body.world.events == []


def test_catalog_and_lfm_schema_carry_the_bounds():
    spec = next(s for s in catalog() if s["skill"] == "walk_toward")
    assert spec["args"]["stop_distance_m"]["minimum"] == 0.0
    assert spec["args"]["stop_distance_m"]["maximum"] == 0.5
    calls = plan_schema(catalog())["properties"]["plan"]["items"]["anyOf"]
    walk = next(c for c in calls if c["properties"]["skill"]["const"] == "walk_toward")
    stop = walk["properties"]["args"]["properties"]["stop_distance_m"]
    assert stop["minimum"] == 0.0
    assert stop["maximum"] == 0.5
