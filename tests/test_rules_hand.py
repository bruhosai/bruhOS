from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_open_hand_releases_and_close_hand_grabs():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("open hand", obs, [])] == ["release"]
    assert [c.skill for c in RulesPlanner().plan("open your grip", obs, [])] == ["release"]
    assert [c.skill for c in RulesPlanner().plan("close your hand", obs, [])] == ["grab"]
