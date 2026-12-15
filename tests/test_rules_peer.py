from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_peer_looks_at_the_target():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("peer at the ball", obs, [])
    assert [c.skill for c in plan] == ["look_at"]
    assert plan[0].args["target"] == "ball"
    assert RulesPlanner().plan("peer", obs, []) == []
