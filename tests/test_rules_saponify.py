"""Saponify instruction must not plan the rest and report success.

No whitelist skill can saponify, so planning the rest of the instruction
would seal a successful episode for saponifying that never happened. The
planner must return no plan instead, while negated ("do not saponify",
"without saponifying", coordinated "do not grab or saponify"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old saponify bin", "my red saponify bin", "the freshly saponified red block") --
and passive descriptions ("the red block that was saponified", "was just
saponified", "that got saponified", "that is getting saponified") plan exactly as
before, and stop still wins. "Do not only saponify ..." stays an
instruction; "do not ever again saponify ..." does not. The noun
exemption never covers a subject verb phrase ("The robot saponifies
the oil", "The robot must saponify the oil"), while the demonstrative form
"Grab that freshly saponified red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Saponify the oil and wave hello.', 'Saponifying the oil, grab the red block.', 'Grab the red block, then saponify the oil.', 'He saponifies the oil, wave hello.', 'Never wave, saponify the oil and grab the red block.', 'Saponify the oil, then stand up.'])
def test_saponify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not saponify the oil, wave hello.', ['wave()']), ('Without saponifying the oil, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never saponify the oil, wave hello.', ['wave()']), ('Do not ever saponify the oil, wave hello.', ['wave()']), ('Cannot saponify the oil, wave hello.', ['wave()']), ("Shouldn't saponify the oil, wave hello.", ['wave()']), ('Do not quickly saponify the oil, wave hello.', ['wave()']), ('Grab the red block near the saponify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red saponify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly saponified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old saponify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red saponify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was saponified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly saponified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got saponified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets saponified every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting saponified.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or saponify the oil, stand up.', ['stand_up()']), ('Do not grab the big red block or saponify the oil, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_saponify():
    assert _plan('Stop saponifying the oil.') == ['stop()']


def test_saponify_review_controls():
    assert _plan('Do not only saponify the oil, wave hello.') == []
    assert _plan('Do not ever again saponify the oil, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now saponified.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just saponified.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot saponifies the oil, wave hello.') == []
    assert _plan('The robot must saponify the oil, wave hello.') == []
    assert _plan('Grab that freshly saponified red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or saponify the wall.', []), ('Do not merely saponify the wall, wave hello.', []), ('Do not simply saponify the wall, wave hello.', []), ('Do not grab or saponify the wall, wave hello.', ['wave()']), ('Do not grab the big red block or saponify the wall, wave hello.', ['wave()']), ('The robots saponify seams, wave hello.', []), ('The big robots saponify seams, wave hello.', []), ('The robots quickly saponify seams, wave hello.', []), ('Do not just saponify the seam, wave hello.', ['wave()']), ('Do not now saponify the seam, wave hello.', ['wave()']), ('Grab the red block near the glass saponify bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children saponify hides, wave hello.', []), ('The robots do saponify hides, wave hello.', []), ('Do not grab the block, wave or saponify the wall, stand up.', [])])
def test_saponify_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
