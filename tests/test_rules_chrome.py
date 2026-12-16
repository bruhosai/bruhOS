"""Chrome instruction must not plan the rest and report success.

No whitelist skill can chrome, so planning the rest of the instruction
would seal a successful episode for chroming that never happened. The
planner must return no plan instead, while negated ("do not chrome",
"without chroming", coordinated "do not grab or chrome"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
chrome bin", "my red chrome bin", "the freshly chromed red block") --
and passive descriptions ("the red block that was chromed", "was just
chromed", "that got chromed", "that is getting chromed") plan exactly as
before, and stop still wins. "Do not only chrome ..." stays an
instruction; "do not ever again chrome ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chrome the bumper and wave hello.', 'Chroming the bumper, grab the red block.', 'Grab the red block, then chrome the bumper.', 'He chromes the bumper, wave hello.', 'Never wave, chrome the bumper and grab the red block.', 'Chrome the bumper, then stand up.'])
def test_chrome_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chrome the bumper, wave hello.', ['wave()']), ('Without chroming the bumper, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chrome the bumper, wave hello.', ['wave()']), ('Do not ever chrome the bumper, wave hello.', ['wave()']), ('Cannot chrome the bumper, wave hello.', ['wave()']), ("Shouldn't chrome the bumper, wave hello.", ['wave()']), ('Do not quickly chrome the bumper, wave hello.', ['wave()']), ('Grab the red block near the chrome bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red chrome bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly chromed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new chrome bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red chrome bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was chromed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly chromed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got chromed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets chromed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting chromed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or chrome the bumper, stand up.', ['stand_up()']), ('Do not grab the big red block or chrome the bumper, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chrome():
    assert _plan('Stop chroming the bumper.') == ['stop()']


def test_chrome_review_controls():
    assert _plan('Do not only chrome the bumper, wave hello.') == []
    assert _plan('Do not ever again chrome the bumper, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright chrome bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now chromed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just chromed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got chromed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again chrome the bumper, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot chromes the bumper, wave hello.', []), ('The robot must chrome the bumper, wave hello.', []), ('My robot chromes the bumper, wave hello.', []), ('Grab that freshly chromed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again chrome the bumper, wave hello.', ['wave()']), ('Do not only chrome the bumper, wave hello.', []), ('Grab the red block near the big shiny new red chrome bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just chromed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now chromed.', ['walk_toward(target=red_block)', 'grab()'])])
def test_chrome_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chrome the wall.', []), ('Do not merely chrome the wall, wave hello.', []), ('Do not simply chrome the wall, wave hello.', []), ('Do not grab or chrome the wall, wave hello.', ['wave()']), ('Do not grab the big red block or chrome the wall, wave hello.', ['wave()']), ('The robots chrome seams, wave hello.', []), ('The big robots chrome seams, wave hello.', []), ('The robots quickly chrome seams, wave hello.', []), ('Do not just chrome the seam, wave hello.', ['wave()']), ('Do not now chrome the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chrome bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_chrome_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
