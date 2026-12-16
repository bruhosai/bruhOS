"""Strap instruction must not plan the rest and report success.

No whitelist skill can strap, so planning the rest of the instruction
would seal a successful episode for strapping that never happened. The
planner must return no plan instead, while negated ("do not strap",
"without strapping", coordinated "do not grab or strap"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
strap bin", "my red strap bin", "the freshly strapped red block") --
and passive descriptions ("the red block that was strapped", "was freshly
strapped") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Strap the crate and wave hello.', 'Strapping the crate, grab the red block.', 'Grab the red block, then strap the crate.', 'He straps the crate, wave hello.', 'Never wave, strap the crate and grab the red block.', 'Strap the crate, then stand up.'])
def test_strap_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not strap the crate, wave hello.', ['wave()']), ('Without strapping the crate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never strap the crate, wave hello.', ['wave()']), ('Do not ever strap the crate, wave hello.', ['wave()']), ('Cannot strap the crate, wave hello.', ['wave()']), ("Shouldn't strap the crate, wave hello.", ['wave()']), ('Do not quickly strap the crate, wave hello.', ['wave()']), ('Grab the red block near the strap bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red strap bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly strapped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new strap bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red strap bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was strapped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly strapped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or strap the crate, stand up.', ['stand_up()']), ('Grab the red block that gets strapped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or strap the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_strap():
    assert _plan('Stop strapping the crate.') == ['stop()']
