"""Rules planner: a target-less "search" is a scan, like "scan the room".

On the base planner "search" only worked with a known target ("search for
the red block"), so "search the room" fell through every branch and
returned no plan at all, even though the scan branch already plans a
target-less detect for the synonymous "scan".
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Search.",
    "Search the room.",
    "Search around.",
    "Search the area.",
])
def test_search_without_target_plans_the_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan(text.replace("Search", "Scan"))


def test_episode_searches_the_room():
    ep = Runtime(SimBody(), RulesPlanner()).run("Search the room.")
    assert ep.success, ep.end_reason
    assert [c["skill"] for c in ep.plan] == ["detect"]


def test_search_with_target_is_unchanged():
    assert _plan("Search for the red block.") == [("detect", {"target": "red_block"})]
    assert _plan("Search the box.") == [("detect", {"target": "box"})]


def test_searched_past_tense_is_unchanged():
    # Whole-word matching only: the past tense stays no plan, as before.
    assert _plan("Searched the room.") == []
