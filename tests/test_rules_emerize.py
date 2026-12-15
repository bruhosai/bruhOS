"""Emerize instruction must not plan the rest and report success.

No whitelist skill can emerize, so planning the rest of the instruction
would seal a successful episode for emerizing that never happened. The
planner must return no plan instead, while negated ("do not emerize",
"without emerizing", coordinated "do not grab or emerize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old emerize bin", "my red emerize bin", "the freshly emerized red block") --
and passive descriptions ("the red block that was emerized", "was just
emerized", "that got emerized", "that is getting emerized") plan exactly as
before, and stop still wins. "Do not only emerize ..." stays an
instruction; "do not ever again emerize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot emerizes
the cloth", "The robot must emerize the cloth"), while the demonstrative form
"Grab that freshly emerized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Emerize the cloth and wave hello.', 'Emerizing the cloth, grab the red block.', 'Grab the red block, then emerize the cloth.', 'He emerizes the cloth, wave hello.', 'Never wave, emerize the cloth and grab the red block.', 'Emerize the cloth, then stand up.'])
def test_emerize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not emerize the cloth, wave hello.', ['wave()']), ('Without emerizing the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never emerize the cloth, wave hello.', ['wave()']), ('Do not ever emerize the cloth, wave hello.', ['wave()']), ('Cannot emerize the cloth, wave hello.', ['wave()']), ("Shouldn't emerize the cloth, wave hello.", ['wave()']), ('Do not quickly emerize the cloth, wave hello.', ['wave()']), ('Grab the red block near the emerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red emerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly emerized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old emerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red emerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was emerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly emerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got emerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets emerized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting emerized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or emerize the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or emerize the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_emerize():
    assert _plan('Stop emerizing the cloth.') == ['stop()']


def test_emerize_review_controls():
    assert _plan('Do not only emerize the cloth, wave hello.') == []
    assert _plan('Do not ever again emerize the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now emerized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just emerized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot emerizes the cloth, wave hello.') == []
    assert _plan('The robot must emerize the cloth, wave hello.') == []
    assert _plan('Grab that freshly emerized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or emerize the wall.', []), ('Do not merely emerize the wall, wave hello.', []), ('Do not simply emerize the wall, wave hello.', []), ('Do not solely emerize the wall, wave hello.', []), ('Do not grab or emerize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or emerize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor emerize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from emerizing the wall, wave hello.', ['wave()']), ('Avoid emerizing the wall, wave hello.', ['wave()']), ('Skip emerizing the wall, wave hello.', ['wave()']), ('The robots in the lab emerize seams, wave hello.', []), ('The robots that work emerize seams, wave hello.', []), ('The police emerize trays, wave hello.', []), ('The alumni emerize trays, wave hello.', []), ('Do not grab the big red block near the blue box or emerize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly emerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently emerized.', ['walk_toward(target=red_block)', 'grab()']), ('Emerizing is slow, wave hello.', ['wave()']), ('Emerize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the emerizes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining emerized, wave hello.', []), ('Do a emerize wave.', []), ('Do not grab and emerize the wall, wave hello.', ['wave()']), ('Do not under any circumstances emerize the wall, wave hello.', ['wave()']), ('Em erize the wall and wave hello.', []), ('Do not em erize the wall, wave hello.', ['wave()']), ('The robots emerize seams, wave hello.', []), ('The big robots emerize seams, wave hello.', []), ('The robots quickly emerize seams, wave hello.', []), ('Do not just emerize the seam, wave hello.', ['wave()']), ('Do not now emerize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass emerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children emerize hides, wave hello.', []), ('The robots do emerize hides, wave hello.', []), ('Do not grab the block, wave or emerize the wall, stand up.', []), ('The robots often emerize seams, wave hello.', []), ('The robots together emerize seams, wave hello.', [])])
def test_emerize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
