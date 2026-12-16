"""Slurp instruction must not plan the rest and report success.

No whitelist skill can slurp, so planning the rest of the instruction
would seal a successful episode for slurping that never happened. The
planner must return no plan instead, while negated ("do not slurp",
"without slurping", coordinated "do not grab or slurp"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
slurp bin", "my red slurp bin", "the freshly slurped red block") --
and passive descriptions ("the red block that was slurped", "was freshly
slurped") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Slurp the soup and wave hello.', 'Slurping the soup, grab the red block.', 'Grab the red block, then slurp the soup.', 'He slurps the soup, wave hello.', 'Never wave, slurp the soup and grab the red block.', 'Slurp the soup, then stand up.'])
def test_slurp_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not slurp the soup, wave hello.', ['wave()']), ('Without slurping the soup, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never slurp the soup, wave hello.', ['wave()']), ('Do not ever slurp the soup, wave hello.', ['wave()']), ('Cannot slurp the soup, wave hello.', ['wave()']), ("Shouldn't slurp the soup, wave hello.", ['wave()']), ('Do not quickly slurp the soup, wave hello.', ['wave()']), ('Grab the red block near the slurp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red slurp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly slurped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new slurp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red slurp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was slurped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly slurped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or slurp the soup, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_slurp():
    assert _plan('Stop slurping the soup.') == ['stop()']
