"""Reap instruction must not plan the rest and report success.

No whitelist skill can reap, so planning the rest of the instruction
would seal a successful episode for reaping that never happened. The
planner must return no plan instead, while negated ("do not reap",
"without reaping", coordinated "do not grab or reap"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
reap bin", "my red reap bin", "the freshly reaped red block") --
and passive descriptions ("the red block that was reaped", "was freshly
reaped", "that got reaped", "that is getting reaped") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Reap the wheat and wave hello.', 'Reaping the wheat, grab the red block.', 'Grab the red block, then reap the wheat.', 'He reaps the wheat, wave hello.', 'Never wave, reap the wheat and grab the red block.', 'Reap the wheat, then stand up.'])
def test_reap_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not reap the wheat, wave hello.', ['wave()']), ('Without reaping the wheat, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never reap the wheat, wave hello.', ['wave()']), ('Do not ever reap the wheat, wave hello.', ['wave()']), ('Cannot reap the wheat, wave hello.', ['wave()']), ("Shouldn't reap the wheat, wave hello.", ['wave()']), ('Do not quickly reap the wheat, wave hello.', ['wave()']), ('Grab the red block near the reap bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red reap bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly reaped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new reap bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red reap bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was reaped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly reaped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got reaped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets reaped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting reaped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or reap the wheat, stand up.', ['stand_up()']), ('Do not grab the big red block or reap the wheat, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_reap():
    assert _plan('Stop reaping the wheat.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot reaps the wheat, wave hello.', []), ('The robot must reap the wheat, wave hello.', []), ('My robot reaps the wheat, wave hello.', []), ('Grab that freshly reaped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again reap the wheat, wave hello.', ['wave()']), ('Do not only reap the wheat, wave hello.', []), ('Grab the red block near the big shiny new red reap bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just reaped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now reaped.', ['walk_toward(target=red_block)', 'grab()'])])
def test_reap_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
