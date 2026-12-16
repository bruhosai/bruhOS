"""Whitewash instruction must not plan the rest and report success.

No whitelist skill can whitewash, so planning the rest of the instruction
would seal a successful episode for whitewashing that never happened. The
planner must return no plan instead, while negated ("do not whitewash",
"without whitewashing", coordinated "do not grab or whitewash"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old whitewash bin", "my red whitewash bin", "the freshly whitewashed red block") --
and passive descriptions ("the red block that was whitewashed", "was just
whitewashed", "that got whitewashed", "that is getting whitewashed") plan exactly as
before, and stop still wins. "Do not only whitewash ..." stays an
instruction; "do not ever again whitewash ..." does not. The noun
exemption never covers a subject verb phrase ("The robot whitewashes
the fence", "The robot must whitewash the fence"), while the demonstrative form
"Grab that freshly whitewashed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Whitewash the fence and wave hello.', 'Whitewashing the fence, grab the red block.', 'Grab the red block, then whitewash the fence.', 'He whitewashes the fence, wave hello.', 'Never wave, whitewash the fence and grab the red block.', 'Whitewash the fence, then stand up.'])
def test_whitewash_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not whitewash the fence, wave hello.', ['wave()']), ('Without whitewashing the fence, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never whitewash the fence, wave hello.', ['wave()']), ('Do not ever whitewash the fence, wave hello.', ['wave()']), ('Cannot whitewash the fence, wave hello.', ['wave()']), ("Shouldn't whitewash the fence, wave hello.", ['wave()']), ('Do not quickly whitewash the fence, wave hello.', ['wave()']), ('Grab the red block near the whitewash bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red whitewash bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly whitewashed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old whitewash bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red whitewash bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was whitewashed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly whitewashed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got whitewashed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets whitewashed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting whitewashed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or whitewash the fence, stand up.', ['stand_up()']), ('Do not grab the big red block or whitewash the fence, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_whitewash():
    assert _plan('Stop whitewashing the fence.') == ['stop()']


def test_whitewash_review_controls():
    assert _plan('Do not only whitewash the fence, wave hello.') == []
    assert _plan('Do not ever again whitewash the fence, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now whitewashed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just whitewashed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot whitewashes the fence, wave hello.') == []
    assert _plan('The robot must whitewash the fence, wave hello.') == []
    assert _plan('Grab that freshly whitewashed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or whitewash the wall.', []), ('Do not merely whitewash the wall, wave hello.', []), ('Do not simply whitewash the wall, wave hello.', []), ('Do not grab or whitewash the wall, wave hello.', ['wave()']), ('Do not grab the big red block or whitewash the wall, wave hello.', ['wave()']), ('The robots whitewash seams, wave hello.', []), ('The big robots whitewash seams, wave hello.', []), ('The robots quickly whitewash seams, wave hello.', []), ('Do not just whitewash the seam, wave hello.', ['wave()']), ('Do not now whitewash the seam, wave hello.', ['wave()']), ('Grab the red block near the glass whitewash bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_whitewash_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
