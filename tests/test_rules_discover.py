"""Rules planner: "discover <object>" is a detect, like "find <object>".

On the base planner the find branch did not know the verb "discover", so
the instruction fell through every branch and returned no plan at all.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text,target", [
    ("Discover the red block.", "red_block"),
    ("Discover the blue cube.", "blue_block"),
    ("Discover the green ball.", "green_ball"),
])
def test_discover_a_target_detects_it(text, target):
    assert _plan(text) == [("detect", {"target": target})]
    assert _plan(text) == _plan(text.replace("Discover", "Find"))


def test_discover_without_a_target_is_unchanged():
    # No target named: still no plan, exactly as before this change.
    assert _plan("Discover.") == []
