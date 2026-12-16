"""Chill instruction must not plan the rest and report success.

No whitelist skill can chill, so planning the rest of the instruction
would seal a successful episode for chilling that never happened. The
planner must return no plan instead, while negated ("do not chill",
"without chilling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chill the soup and wave hello.', 'Chilling the soup, grab the red block.', 'Grab the red block, then chill the soup.', 'He chills the soup, wave hello.', 'Never wave, chill the soup and grab the red block.', 'Chill the soup, then stand up.'])
def test_chill_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chill the soup, wave hello.', ['wave()']), ('Without chilling the soup, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chill the soup, wave hello.', ['wave()']), ('Do not ever chill the soup, wave hello.', ['wave()']), ('Cannot chill the soup, wave hello.', ['wave()']), ("Shouldn't chill the soup, wave hello.", ['wave()']), ('Do not quickly chill the soup, wave hello.', ['wave()']), ('Grab the red block, feel the chill.', ['walk_toward(target=red_block)', 'grab()']), ('Wave hello despite the wind chill.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chill():
    assert _plan('Stop chilling the soup.') == ["stop()"]
