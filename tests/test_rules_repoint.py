"""Repoint instruction must not plan the rest and report success.

No whitelist skill can repoint, so planning the rest of the instruction
would seal a successful episode for repointing that never happened. The
planner must return no plan instead, while negated ("do not repoint",
"without repointing", coordinated "do not grab or repoint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
repoint bin", "my red repoint bin", "the freshly repointed red block") --
and passive descriptions ("the red block that was repointed", "was freshly
repointed", "that got repointed", "that is getting repointed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Repoint the wall and wave hello.', 'Repointing the wall, grab the red block.', 'Grab the red block, then repoint the wall.', 'He repoints the wall, wave hello.', 'Never wave, repoint the wall and grab the red block.', 'Repoint the wall, then stand up.'])
def test_repoint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not repoint the wall, wave hello.', ['wave()']), ('Without repointing the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never repoint the wall, wave hello.', ['wave()']), ('Do not ever repoint the wall, wave hello.', ['wave()']), ('Cannot repoint the wall, wave hello.', ['wave()']), ("Shouldn't repoint the wall, wave hello.", ['wave()']), ('Do not quickly repoint the wall, wave hello.', ['wave()']), ('Grab the red block near the repoint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red repoint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly repointed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new repoint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red repoint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was repointed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly repointed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got repointed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets repointed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting repointed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or repoint the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or repoint the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_repoint():
    assert _plan('Stop repointing the wall.') == ['stop()']

def test_repoint_review_controls():
    assert _plan('Do not only repoint the wall, wave hello.') == []
    assert _plan('Do not ever again repoint the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright repoint bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now repointed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just repointed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got repointed.') == ['walk_toward(target=red_block)', 'grab()']
