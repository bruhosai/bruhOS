"""Siliconize instruction must not plan the rest and report success.

No whitelist skill can siliconize, so planning the rest of the instruction
would seal a successful episode for siliconizing that never happened. The
planner must return no plan instead, while negated ("do not siliconize",
"without siliconizing", coordinated "do not grab or siliconize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old siliconize bin", "my red siliconize bin", "the freshly siliconized red block") --
and passive descriptions ("the red block that was siliconized", "was just
siliconized", "that got siliconized", "that is getting siliconized") plan exactly as
before, and stop still wins. "Do not only siliconize ..." stays an
instruction; "do not ever again siliconize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot siliconizes
the steel", "The robot must siliconize the steel"), while the demonstrative form
"Grab that freshly siliconized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Siliconize the steel and wave hello.', 'Siliconizing the steel, grab the red block.', 'Grab the red block, then siliconize the steel.', 'He siliconizes the steel, wave hello.', 'Never wave, siliconize the steel and grab the red block.', 'Siliconize the steel, then stand up.'])
def test_siliconize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not siliconize the steel, wave hello.', ['wave()']), ('Without siliconizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never siliconize the steel, wave hello.', ['wave()']), ('Do not ever siliconize the steel, wave hello.', ['wave()']), ('Cannot siliconize the steel, wave hello.', ['wave()']), ("Shouldn't siliconize the steel, wave hello.", ['wave()']), ('Do not quickly siliconize the steel, wave hello.', ['wave()']), ('Grab the red block near the siliconize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red siliconize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly siliconized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old siliconize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red siliconize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was siliconized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly siliconized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got siliconized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets siliconized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting siliconized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or siliconize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or siliconize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_siliconize():
    assert _plan('Stop siliconizing the steel.') == ['stop()']


def test_siliconize_review_controls():
    assert _plan('Do not only siliconize the steel, wave hello.') == []
    assert _plan('Do not ever again siliconize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now siliconized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just siliconized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot siliconizes the steel, wave hello.') == []
    assert _plan('The robot must siliconize the steel, wave hello.') == []
    assert _plan('Grab that freshly siliconized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or siliconize the wall.', []), ('Do not merely siliconize the wall, wave hello.', []), ('Do not simply siliconize the wall, wave hello.', []), ('Do not solely siliconize the wall, wave hello.', []), ('Do not grab or siliconize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or siliconize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor siliconize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from siliconizing the wall, wave hello.', ['wave()']), ('Avoid siliconizing the wall, wave hello.', ['wave()']), ('Skip siliconizing the wall, wave hello.', ['wave()']), ('The robots in the lab siliconize seams, wave hello.', []), ('The robots that work siliconize seams, wave hello.', []), ('The police siliconize trays, wave hello.', []), ('The alumni siliconize trays, wave hello.', []), ('Do not grab the big red block near the blue box or siliconize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly siliconized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently siliconized.', ['walk_toward(target=red_block)', 'grab()']), ('Siliconizing is slow, wave hello.', ['wave()']), ('Siliconize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the siliconizes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining siliconized, wave hello.', []), ('Do a siliconize wave.', []), ('Do not grab and siliconize the wall, wave hello.', ['wave()']), ('Do not under any circumstances siliconize the wall, wave hello.', ['wave()']), ('Si liconize the wall and wave hello.', []), ('Do not si liconize the wall, wave hello.', ['wave()']), ('Grab the red block and use the siliconize on it.', []), ('Grab the red block and apply the siliconize to it.', []), ('Wave hello and pour the siliconize on the block.', []), ('Grab the red block near the siliconize on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots siliconize seams, wave hello.', []), ('The big robots siliconize seams, wave hello.', []), ('The robots quickly siliconize seams, wave hello.', []), ('Do not just siliconize the seam, wave hello.', ['wave()']), ('Do not now siliconize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass siliconize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children siliconize hides, wave hello.', []), ('The robots do siliconize hides, wave hello.', []), ('Do not grab the block, wave or siliconize the wall, stand up.', []), ('The robots often siliconize seams, wave hello.', []), ('The robots together siliconize seams, wave hello.', [])])
def test_siliconize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
