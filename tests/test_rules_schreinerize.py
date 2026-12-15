"""Schreinerize instruction must not plan the rest and report success.

No whitelist skill can schreinerize, so planning the rest of the instruction
would seal a successful episode for schreinerizing that never happened. The
planner must return no plan instead, while negated ("do not schreinerize",
"without schreinerizing", coordinated "do not grab or schreinerize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old schreinerize bin", "my red schreinerize bin", "the freshly schreinerized red block") --
and passive descriptions ("the red block that was schreinerized", "was just
schreinerized", "that got schreinerized", "that is getting schreinerized") plan exactly as
before, and stop still wins. "Do not only schreinerize ..." stays an
instruction; "do not ever again schreinerize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot schreinerizes
the cloth", "The robot must schreinerize the cloth"), while the demonstrative form
"Grab that freshly schreinerized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Schreinerize the cloth and wave hello.', 'Schreinerizing the cloth, grab the red block.', 'Grab the red block, then schreinerize the cloth.', 'He schreinerizes the cloth, wave hello.', 'Never wave, schreinerize the cloth and grab the red block.', 'Schreinerize the cloth, then stand up.'])
def test_schreinerize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not schreinerize the cloth, wave hello.', ['wave()']), ('Without schreinerizing the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never schreinerize the cloth, wave hello.', ['wave()']), ('Do not ever schreinerize the cloth, wave hello.', ['wave()']), ('Cannot schreinerize the cloth, wave hello.', ['wave()']), ("Shouldn't schreinerize the cloth, wave hello.", ['wave()']), ('Do not quickly schreinerize the cloth, wave hello.', ['wave()']), ('Grab the red block near the schreinerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red schreinerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly schreinerized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old schreinerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red schreinerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was schreinerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly schreinerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got schreinerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets schreinerized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting schreinerized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or schreinerize the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or schreinerize the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_schreinerize():
    assert _plan('Stop schreinerizing the cloth.') == ['stop()']


def test_schreinerize_review_controls():
    assert _plan('Do not only schreinerize the cloth, wave hello.') == []
    assert _plan('Do not ever again schreinerize the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now schreinerized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just schreinerized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot schreinerizes the cloth, wave hello.') == []
    assert _plan('The robot must schreinerize the cloth, wave hello.') == []
    assert _plan('Grab that freshly schreinerized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or schreinerize the wall.', []), ('Do not merely schreinerize the wall, wave hello.', []), ('Do not simply schreinerize the wall, wave hello.', []), ('Do not solely schreinerize the wall, wave hello.', []), ('Do not grab or schreinerize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or schreinerize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor schreinerize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from schreinerizing the wall, wave hello.', ['wave()']), ('Avoid schreinerizing the wall, wave hello.', ['wave()']), ('Skip schreinerizing the wall, wave hello.', ['wave()']), ('The robots schreinerize seams, wave hello.', []), ('The big robots schreinerize seams, wave hello.', []), ('The robots quickly schreinerize seams, wave hello.', []), ('Do not just schreinerize the seam, wave hello.', ['wave()']), ('Do not now schreinerize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass schreinerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children schreinerize hides, wave hello.', []), ('The robots do schreinerize hides, wave hello.', []), ('Do not grab the block, wave or schreinerize the wall, stand up.', [])])
def test_schreinerize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or schreinerize the wall.', []), ('Do not merely schreinerize the wall, wave hello.', []), ('Do not simply schreinerize the wall, wave hello.', []), ('Do not solely schreinerize the wall, wave hello.', []), ('Do not grab or schreinerize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or schreinerize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor schreinerize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from schreinerizing the wall, wave hello.', ['wave()']), ('Avoid schreinerizing the wall, wave hello.', ['wave()']), ('Skip schreinerizing the wall, wave hello.', ['wave()']), ('The robots in the lab schreinerize seams, wave hello.', []), ('The robots that work schreinerize seams, wave hello.', []), ('The police schreinerize trays, wave hello.', []), ('The alumni schreinerize trays, wave hello.', []), ('Do not grab the big red block near the blue box or schreinerize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly schreinerized.', ['walk_toward(target=red_block)', 'grab()']), ('The robots schreinerize seams, wave hello.', []), ('The big robots schreinerize seams, wave hello.', []), ('The robots quickly schreinerize seams, wave hello.', []), ('Do not just schreinerize the seam, wave hello.', ['wave()']), ('Do not now schreinerize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass schreinerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children schreinerize hides, wave hello.', []), ('The robots do schreinerize hides, wave hello.', []), ('Do not grab the block, wave or schreinerize the wall, stand up.', []), ('The robots often schreinerize seams, wave hello.', []), ('The robots together schreinerize seams, wave hello.', [])])
def test_schreinerize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
