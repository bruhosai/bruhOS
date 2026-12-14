"""Puree instruction must not plan the rest and report success.

No whitelist skill can puree, so planning the rest of the instruction
would seal a successful episode for pureeing that never happened. The
planner must return no plan instead, while negated ("do not puree",
"without pureeing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Puree the soup and wave hello.', 'Pureeing the soup, grab the red block.', 'Grab the red block, then puree the soup.', 'He purees the soup, wave hello.', 'Never wave, puree the soup and grab the red block.', 'Puree the soup, then stand up.', 'After you pureed the soup, wave hello.'])
def test_puree_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not puree the soup, wave hello.', ['wave()']), ('Without pureeing the soup, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never puree the soup, wave hello.', ['wave()']), ('Do not ever puree the soup, wave hello.', ['wave()']), ('Cannot puree the soup, wave hello.', ['wave()']), ("Shouldn't puree the soup, wave hello.", ['wave()']), ('Do not quickly puree the soup, wave hello.', ['wave()']), ('Grab the puree red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the pureed red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_puree():
    assert _plan("Stop pureeing the soup.") == ["stop()"]
