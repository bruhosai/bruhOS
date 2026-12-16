"""Resaw instruction must not plan the rest and report success.

No whitelist skill can resaw, so planning the rest of the instruction
would seal a successful episode for resawing that never happened. The
planner must return no plan instead, while negated ("do not resaw",
"without resawing", coordinated "do not grab or resaw"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old resaw bin", "my red resaw bin", "the freshly resawed red block") --
and passive descriptions ("the red block that was resawed", "was just
resawed", "that got resawed", "that is getting resawed") plan exactly as
before, and stop still wins. "Do not only resaw ..." stays an
instruction; "do not ever again resaw ..." does not. The noun
exemption never covers a subject verb phrase ("The robot resaws
the plank", "The robot must resaw the plank"), while the demonstrative form
"Grab that freshly resawed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Resaw the plank and wave hello.', 'Resawing the plank, grab the red block.', 'Grab the red block, then resaw the plank.', 'He resaws the plank, wave hello.', 'Never wave, resaw the plank and grab the red block.', 'Resaw the plank, then stand up.'])
def test_resaw_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not resaw the plank, wave hello.', ['wave()']), ('Without resawing the plank, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never resaw the plank, wave hello.', ['wave()']), ('Do not ever resaw the plank, wave hello.', ['wave()']), ('Cannot resaw the plank, wave hello.', ['wave()']), ("Shouldn't resaw the plank, wave hello.", ['wave()']), ('Do not quickly resaw the plank, wave hello.', ['wave()']), ('Grab the red block near the resaw bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red resaw bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly resawed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old resaw bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red resaw bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was resawed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly resawed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got resawed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets resawed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting resawed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or resaw the plank, stand up.', ['stand_up()']), ('Do not grab the big red block or resaw the plank, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_resaw():
    assert _plan('Stop resawing the plank.') == ['stop()']


def test_resaw_review_controls():
    assert _plan('Do not only resaw the plank, wave hello.') == []
    assert _plan('Do not ever again resaw the plank, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now resawed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just resawed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot resaws the plank, wave hello.') == []
    assert _plan('The robot must resaw the plank, wave hello.') == []
    assert _plan('Grab that freshly resawed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or resaw the wall.', []), ('Do not merely resaw the wall, wave hello.', []), ('Do not simply resaw the wall, wave hello.', []), ('Do not grab or resaw the wall, wave hello.', ['wave()']), ('Do not grab the big red block or resaw the wall, wave hello.', ['wave()']), ('The robots resaw seams, wave hello.', []), ('The big robots resaw seams, wave hello.', []), ('The robots quickly resaw seams, wave hello.', []), ('Do not just resaw the seam, wave hello.', ['wave()']), ('Do not now resaw the seam, wave hello.', ['wave()']), ('Grab the red block near the glass resaw bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_resaw_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
