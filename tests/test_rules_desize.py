"""Desize instruction must not plan the rest and report success.

No whitelist skill can desize, so planning the rest of the instruction
would seal a successful episode for desizing that never happened. The
planner must return no plan instead, while negated ("do not desize",
"without desizing", coordinated "do not grab or desize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old desize bin", "my red desize bin", "the freshly desized red block") --
and passive descriptions ("the red block that was desized", "was just
desized", "that got desized", "that is getting desized") plan exactly as
before, and stop still wins. "Do not only desize ..." stays an
instruction; "do not ever again desize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot desizes
the cloth", "The robot must desize the cloth"), while the demonstrative form
"Grab that freshly desized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Desize the cloth and wave hello.', 'Desizing the cloth, grab the red block.', 'Grab the red block, then desize the cloth.', 'He desizes the cloth, wave hello.', 'Never wave, desize the cloth and grab the red block.', 'Desize the cloth, then stand up.'])
def test_desize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not desize the cloth, wave hello.', ['wave()']), ('Without desizing the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never desize the cloth, wave hello.', ['wave()']), ('Do not ever desize the cloth, wave hello.', ['wave()']), ('Cannot desize the cloth, wave hello.', ['wave()']), ("Shouldn't desize the cloth, wave hello.", ['wave()']), ('Do not quickly desize the cloth, wave hello.', ['wave()']), ('Grab the red block near the desize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red desize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly desized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old desize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red desize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was desized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly desized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got desized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets desized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting desized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or desize the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or desize the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_desize():
    assert _plan('Stop desizing the cloth.') == ['stop()']


def test_desize_review_controls():
    assert _plan('Do not only desize the cloth, wave hello.') == []
    assert _plan('Do not ever again desize the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now desized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just desized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot desizes the cloth, wave hello.') == []
    assert _plan('The robot must desize the cloth, wave hello.') == []
    assert _plan('Grab that freshly desized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or desize the wall.', []), ('Do not merely desize the wall, wave hello.', []), ('Do not simply desize the wall, wave hello.', []), ('Do not solely desize the wall, wave hello.', []), ('Do not grab or desize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or desize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor desize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from desizing the wall, wave hello.', ['wave()']), ('Avoid desizing the wall, wave hello.', ['wave()']), ('Skip desizing the wall, wave hello.', ['wave()']), ('The robots desize seams, wave hello.', []), ('The big robots desize seams, wave hello.', []), ('The robots quickly desize seams, wave hello.', []), ('Do not just desize the seam, wave hello.', ['wave()']), ('Do not now desize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass desize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children desize hides, wave hello.', []), ('The robots do desize hides, wave hello.', []), ('Do not grab the block, wave or desize the wall, stand up.', [])])
def test_desize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or desize the wall.', []), ('Do not merely desize the wall, wave hello.', []), ('Do not simply desize the wall, wave hello.', []), ('Do not solely desize the wall, wave hello.', []), ('Do not grab or desize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or desize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor desize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from desizing the wall, wave hello.', ['wave()']), ('Avoid desizing the wall, wave hello.', ['wave()']), ('Skip desizing the wall, wave hello.', ['wave()']), ('The robots in the lab desize seams, wave hello.', []), ('The robots that work desize seams, wave hello.', []), ('The police desize trays, wave hello.', []), ('The alumni desize trays, wave hello.', []), ('Do not grab the big red block near the blue box or desize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly desized.', ['walk_toward(target=red_block)', 'grab()']), ('The robots desize seams, wave hello.', []), ('The big robots desize seams, wave hello.', []), ('The robots quickly desize seams, wave hello.', []), ('Do not just desize the seam, wave hello.', ['wave()']), ('Do not now desize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass desize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children desize hides, wave hello.', []), ('The robots do desize hides, wave hello.', []), ('Do not grab the block, wave or desize the wall, stand up.', []), ('The robots often desize seams, wave hello.', []), ('The robots together desize seams, wave hello.', [])])
def test_desize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
