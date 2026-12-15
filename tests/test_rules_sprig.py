"""Sprig instruction must not plan the rest and report success.

No whitelist skill can sprig, so planning the rest of the instruction
would seal a successful episode for sprigging that never happened. The
planner must return no plan instead, while negated ("do not sprig",
"without sprigging", coordinated "do not grab or sprig"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sprig bin", "my red sprig bin", "the freshly sprigged red block") --
and passive descriptions ("the red block that was sprigged", "was just
sprigged", "that got sprigged", "that is getting sprigged") plan exactly as
before, and stop still wins. "Do not only sprig ..." stays an
instruction; "do not ever again sprig ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sprigs
the vase", "The robot must sprig the vase"), while the demonstrative form
"Grab that freshly sprigged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sprig the vase and wave hello.', 'Sprigging the vase, grab the red block.', 'Grab the red block, then sprig the vase.', 'He sprigs the vase, wave hello.', 'Never wave, sprig the vase and grab the red block.', 'Sprig the vase, then stand up.'])
def test_sprig_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sprig the vase, wave hello.', ['wave()']), ('Without sprigging the vase, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sprig the vase, wave hello.', ['wave()']), ('Do not ever sprig the vase, wave hello.', ['wave()']), ('Cannot sprig the vase, wave hello.', ['wave()']), ("Shouldn't sprig the vase, wave hello.", ['wave()']), ('Do not quickly sprig the vase, wave hello.', ['wave()']), ('Grab the red block near the sprig bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sprig bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sprigged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sprig bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sprig bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sprigged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sprigged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sprigged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sprigged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sprigged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sprig the vase, stand up.', ['stand_up()']), ('Do not grab the big red block or sprig the vase, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sprig():
    assert _plan('Stop sprigging the vase.') == ['stop()']


def test_sprig_review_controls():
    assert _plan('Do not only sprig the vase, wave hello.') == []
    assert _plan('Do not ever again sprig the vase, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sprigged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sprigged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sprigs the vase, wave hello.') == []
    assert _plan('The robot must sprig the vase, wave hello.') == []
    assert _plan('Grab that freshly sprigged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sprig the wall.', []), ('Do not merely sprig the wall, wave hello.', []), ('Do not simply sprig the wall, wave hello.', []), ('Do not solely sprig the wall, wave hello.', []), ('Do not grab or sprig the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sprig the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor sprig the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from sprigging the wall, wave hello.', ['wave()']), ('Avoid sprigging the wall, wave hello.', ['wave()']), ('Skip sprigging the wall, wave hello.', ['wave()']), ('The robots in the lab sprig seams, wave hello.', []), ('The robots that work sprig seams, wave hello.', []), ('The police sprig trays, wave hello.', []), ('The alumni sprig trays, wave hello.', []), ('Do not grab the big red block near the blue box or sprig the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly sprigged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently sprigged.', ['walk_toward(target=red_block)', 'grab()']), ('Sprigging is slow, wave hello.', ['wave()']), ('Sprig bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the sprigs.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining sprigged, wave hello.', []), ('Do a sprig wave.', []), ('Do not grab and sprig the wall, wave hello.', ['wave()']), ('Do not under any circumstances sprig the wall, wave hello.', ['wave()']), ('Sp rig the wall and wave hello.', []), ('Do not sp rig the wall, wave hello.', ['wave()']), ('The robots sprig seams, wave hello.', []), ('The big robots sprig seams, wave hello.', []), ('The robots quickly sprig seams, wave hello.', []), ('Do not just sprig the seam, wave hello.', ['wave()']), ('Do not now sprig the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sprig bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sprig hides, wave hello.', []), ('The robots do sprig hides, wave hello.', []), ('Do not grab the block, wave or sprig the wall, stand up.', []), ('The robots often sprig seams, wave hello.', []), ('The robots together sprig seams, wave hello.', [])])
def test_sprig_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
