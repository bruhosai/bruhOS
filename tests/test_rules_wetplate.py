"""Wetplate instruction must not plan the rest and report success.

No whitelist skill can wetplate, so planning the rest of the instruction
would seal a successful episode for wetplating that never happened. The
planner must return no plan instead, while negated ("do not wetplate",
"without wetplating", coordinated "do not grab or wetplate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old wetplate bin", "my red wetplate bin", "the freshly wetplated red block") --
and passive descriptions ("the red block that was wetplated", "was just
wetplated", "that got wetplated", "that is getting wetplated") plan exactly as
before, and stop still wins. "Do not only wetplate ..." stays an
instruction; "do not ever again wetplate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot wetplates
the plate", "The robot must wetplate the plate"), while the demonstrative form
"Grab that freshly wetplated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Wetplate the plate and wave hello.', 'Wetplating the plate, grab the red block.', 'Grab the red block, then wetplate the plate.', 'He wetplates the plate, wave hello.', 'Never wave, wetplate the plate and grab the red block.', 'Wetplate the plate, then stand up.'])
def test_wetplate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not wetplate the plate, wave hello.', ['wave()']), ('Without wetplating the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never wetplate the plate, wave hello.', ['wave()']), ('Do not ever wetplate the plate, wave hello.', ['wave()']), ('Cannot wetplate the plate, wave hello.', ['wave()']), ("Shouldn't wetplate the plate, wave hello.", ['wave()']), ('Do not quickly wetplate the plate, wave hello.', ['wave()']), ('Grab the red block near the wetplate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red wetplate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly wetplated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old wetplate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red wetplate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was wetplated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly wetplated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got wetplated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets wetplated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting wetplated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wetplate the plate, stand up.', ['stand_up()']), ('Do not grab the big red block or wetplate the plate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_wetplate():
    assert _plan('Stop wetplating the plate.') == ['stop()']


def test_wetplate_review_controls():
    assert _plan('Do not only wetplate the plate, wave hello.') == []
    assert _plan('Do not ever again wetplate the plate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now wetplated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just wetplated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot wetplates the plate, wave hello.') == []
    assert _plan('The robot must wetplate the plate, wave hello.') == []
    assert _plan('Grab that freshly wetplated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or wetplate the wall.', []), ('Do not merely wetplate the wall, wave hello.', []), ('Do not simply wetplate the wall, wave hello.', []), ('Do not solely wetplate the wall, wave hello.', []), ('Grab the red block, neither wave nor wetplate the wall.', ['wave()']), ('Refrain from wetplating the wall, wave hello.', ['wave()']), ('Avoid wetplating the wall, wave hello.', ['wave()']), ('Skip wetplating the wall, wave hello.', ['wave()']), ('The robots in the lab wetplate seams, wave hello.', []), ('The robots that work wetplate seams, wave hello.', []), ('The police wetplate trays, wave hello.', []), ('The alumni wetplate trays, wave hello.', []), ('Do not grab the big red block near the blue box or wetplate the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly wetplated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently wetplated.', ['walk_toward(target=red_block)', 'grab()']), ('Wetplating is slow, wave hello.', ['wave()']), ('Wetplate bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots wetplate seams, wave hello.', []), ('The big robots wetplate seams, wave hello.', []), ('The robots quickly wetplate seams, wave hello.', []), ('Do not just wetplate the seam, wave hello.', ['wave()']), ('Do not now wetplate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass wetplate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children wetplate hides, wave hello.', []), ('The robots do wetplate hides, wave hello.', []), ('Do not grab the block, wave or wetplate the wall, stand up.', []), ('The robots often wetplate seams, wave hello.', []), ('The robots together wetplate seams, wave hello.', []), ('Grab the red block near the wetplates.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining wetplated, wave hello.', []), ('Do a wetplate wave.', []), ('Do not grab and wetplate the wall, wave hello.', ['wave()']), ('Do not under any circumstances wetplate the wall, wave hello.', ['wave()']), ('We tplate the wall and wave hello.', []), ('Do not we tplate the wall, wave hello.', ['wave()']), ('Grab the red block and use the wetplate on it.', []), ('Grab the red block and apply the wetplate to it.', []), ('Wave hello and pour the wetplate on the block.', []), ('Grab the red block near the wetplate on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Wetplate is slow, wave hello.', ['wave()']), ('Wetplate coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab wetplate seams, wave hello.', []), ('The robots that work in the big lab wetplate seams, wave hello.', []), ('Grab the red block wetplated yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block wetplated, wave hello.', []), ('Grab the red block that remains wetplated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems wetplated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or wetplate the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or wetplate the wall, stand up.', ['stand_up()']), ('No more wetplating, wave hello.', ['wave()']), ('Instead of wetplating, wave hello.', ['wave()']), ('Rather than wetplate the wall, wave hello.', ['wave()']), ('Instead of waving, wetplate the wall.', []), ('Wetplate-free boards are red, wave hello.', ['wave()']), ('Wetplating the board is slow, wave hello.', ['wave()']), ('Wetplating seams takes time, wave hello.', ['wave()']), ('Wetplating the board, grab the red block.', []), ('Wet-plate the wall and wave hello.', []), ('Do a wetplate.', []), ('Make a wetplate.', []), ('Perform a wetplate.', []), ('Give it a wetplate.', []), ('Do a wetplate on the seam, wave hello.', []), ('Do a quick wetplate, wave hello.', []), ('Do not do a wetplate, wave hello.', ['wave()']), ('Never give it a wetplate, wave hello.', ['wave()']), ('Grab the wetplate bin.', ['walk_toward(target=box)', 'grab()']), ('Make a wetplate bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot wetplate pots, wave hello.', []), ('The robot wetplate cloth, wave hello.', []), ('The big robot wetplate pots, wave hello.', []), ('It wetplate pots, wave hello.', []), ('The red wetplate pots are red, wave hello.', ['wave()']), ('The wetplate pots are red, wave hello.', ['wave()']), ('The robot wetplate bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or wetplate the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or wetplate the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or wetplate the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or wetplate the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, wetplate the wall.', [])])
def test_wetplate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
