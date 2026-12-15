"""Curdle instruction must not plan the rest and report success.

No whitelist skill can curdle, so planning the rest of the instruction
would seal a successful episode for curdling that never happened. The
planner must return no plan instead, while negated ("do not curdle",
"without curdling", coordinated "do not grab or curdle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old curdle bin", "my red curdle bin", "the freshly curdled red block") --
and passive descriptions ("the red block that was curdled", "was just
curdled", "that got curdled", "that is getting curdled") plan exactly as
before, and stop still wins. "Do not only curdle ..." stays an
instruction; "do not ever again curdle ..." does not. The noun
exemption never covers a subject verb phrase ("The robot curdles
the milk", "The robot must curdle the milk"), while the demonstrative form
"Grab that freshly curdled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Curdle the milk and wave hello.', 'Curdling the milk, grab the red block.', 'Grab the red block, then curdle the milk.', 'He curdles the milk, wave hello.', 'Never wave, curdle the milk and grab the red block.', 'Curdle the milk, then stand up.'])
def test_curdle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not curdle the milk, wave hello.', ['wave()']), ('Without curdling the milk, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never curdle the milk, wave hello.', ['wave()']), ('Do not ever curdle the milk, wave hello.', ['wave()']), ('Cannot curdle the milk, wave hello.', ['wave()']), ("Shouldn't curdle the milk, wave hello.", ['wave()']), ('Do not quickly curdle the milk, wave hello.', ['wave()']), ('Grab the red block near the curdle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red curdle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly curdled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old curdle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red curdle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was curdled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly curdled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got curdled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets curdled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting curdled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or curdle the milk, stand up.', ['stand_up()']), ('Do not grab the big red block or curdle the milk, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_curdle():
    assert _plan('Stop curdling the milk.') == ['stop()']


def test_curdle_review_controls():
    assert _plan('Do not only curdle the milk, wave hello.') == []
    assert _plan('Do not ever again curdle the milk, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now curdled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just curdled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot curdles the milk, wave hello.') == []
    assert _plan('The robot must curdle the milk, wave hello.') == []
    assert _plan('Grab that freshly curdled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or curdle the wall.', []), ('Do not merely curdle the wall, wave hello.', []), ('Do not simply curdle the wall, wave hello.', []), ('Do not grab or curdle the wall, wave hello.', ['wave()']), ('Do not grab the big red block or curdle the wall, wave hello.', ['wave()']), ('The robots curdle seams, wave hello.', []), ('The big robots curdle seams, wave hello.', []), ('The robots quickly curdle seams, wave hello.', []), ('Do not just curdle the seam, wave hello.', ['wave()']), ('Do not now curdle the seam, wave hello.', ['wave()']), ('Grab the red block near the glass curdle bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_curdle_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
