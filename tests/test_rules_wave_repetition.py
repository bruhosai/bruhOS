"""The rules baseline must honour an explicit wave count instead of waving
once and letting the episode report success."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [c.skill for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text,count", [
    ("Wave hello.", 1),
    ("Wave twice.", 2),
    ("Say hi twice.", 2),
    ("Wave three times.", 3),
    ("Wave 4 times.", 4),
])
def test_wave_count_is_planned(text, count):
    assert _plan(text) == ["wave"] * count


def test_unreasonable_wave_count_is_no_plan_not_a_short_plan():
    assert _plan("Wave 100 times.") == []
