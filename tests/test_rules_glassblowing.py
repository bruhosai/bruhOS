"""Glassblowing instruction must not plan the rest and report success.

No whitelist skill can glassblowing, so planning the rest of the instruction
would seal a successful episode for glassblowinging that never happened. The
planner must return no plan instead, while negated ("do not glassblowing",
"without glassblowinging", coordinated "do not grab or glassblowing"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old glassblowing bin", "my red glassblowing bin", "the freshly glassblowinged red block") --
and passive descriptions ("the red block that was glassblowinged", "was just
glassblowinged", "that got glassblowinged", "that is getting glassblowinged") plan exactly as
before, and stop still wins. "Do not only glassblowing ..." stays an
instruction; "do not ever again glassblowing ..." does not. The noun
exemption never covers a subject verb phrase ("The robot glassblowings
the vase", "The robot must glassblowing the vase"), while the demonstrative form
"Grab that freshly glassblowinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Glassblowing the vase and wave hello.', 'Glassblowinging the vase, grab the red block.', 'Grab the red block, then glassblowing the vase.', 'He glassblowings the vase, wave hello.', 'Never wave, glassblowing the vase and grab the red block.', 'Glassblowing the vase, then stand up.'])
def test_glassblowing_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not glassblowing the vase, wave hello.', ['wave()']), ('Without glassblowinging the vase, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never glassblowing the vase, wave hello.', ['wave()']), ('Do not ever glassblowing the vase, wave hello.', ['wave()']), ('Cannot glassblowing the vase, wave hello.', ['wave()']), ("Shouldn't glassblowing the vase, wave hello.", ['wave()']), ('Do not quickly glassblowing the vase, wave hello.', ['wave()']), ('Grab the red block near the glassblowing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red glassblowing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly glassblowinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old glassblowing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red glassblowing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was glassblowinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly glassblowinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got glassblowinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets glassblowinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting glassblowinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or glassblowing the vase, stand up.', ['stand_up()']), ('Do not grab the big red block or glassblowing the vase, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_glassblowing():
    assert _plan('Stop glassblowinging the vase.') == ['stop()']


def test_glassblowing_review_controls():
    assert _plan('Do not only glassblowing the vase, wave hello.') == []
    assert _plan('Do not ever again glassblowing the vase, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now glassblowinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just glassblowinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot glassblowings the vase, wave hello.') == []
    assert _plan('The robot must glassblowing the vase, wave hello.') == []
    assert _plan('Grab that freshly glassblowinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or glassblowing the wall.', []), ('Do not merely glassblowing the wall, wave hello.', []), ('Do not simply glassblowing the wall, wave hello.', []), ('Do not solely glassblowing the wall, wave hello.', []), ('Grab the red block, neither wave nor glassblowing the wall.', ['wave()']), ('Refrain from glassblowinging the wall, wave hello.', ['wave()']), ('Avoid glassblowinging the wall, wave hello.', ['wave()']), ('Skip glassblowinging the wall, wave hello.', ['wave()']), ('The robots in the lab glassblowing seams, wave hello.', []), ('The robots that work glassblowing seams, wave hello.', []), ('The police glassblowing trays, wave hello.', []), ('The alumni glassblowing trays, wave hello.', []), ('Do not grab the big red block near the blue box or glassblowing the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly glassblowinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently glassblowinged.', ['walk_toward(target=red_block)', 'grab()']), ('Glassblowinging is slow, wave hello.', ['wave()']), ('Glassblowing bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots glassblowing seams, wave hello.', []), ('The big robots glassblowing seams, wave hello.', []), ('The robots quickly glassblowing seams, wave hello.', []), ('Do not just glassblowing the seam, wave hello.', ['wave()']), ('Do not now glassblowing the seam, wave hello.', ['wave()']), ('Grab the red block near the glass glassblowing bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children glassblowing hides, wave hello.', []), ('The robots do glassblowing hides, wave hello.', []), ('Do not grab the block, wave or glassblowing the wall, stand up.', []), ('The robots often glassblowing seams, wave hello.', []), ('The robots together glassblowing seams, wave hello.', []), ('Grab the red block near the glassblowings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining glassblowinged, wave hello.', []), ('Do a glassblowing wave.', []), ('Do not grab and glassblowing the wall, wave hello.', ['wave()']), ('Do not under any circumstances glassblowing the wall, wave hello.', ['wave()']), ('Gl assblowing the wall and wave hello.', []), ('Do not gl assblowing the wall, wave hello.', ['wave()']), ('Grab the red block and use the glassblowing on it.', []), ('Grab the red block and apply the glassblowing to it.', []), ('Wave hello and pour the glassblowing on the block.', []), ('Grab the red block near the glassblowing on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Glassblowing is slow, wave hello.', ['wave()']), ('Glassblowing coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab glassblowing seams, wave hello.', []), ('The robots that work in the big lab glassblowing seams, wave hello.', []), ('Grab the red block glassblowinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block glassblowinged, wave hello.', []), ('Grab the red block that remains glassblowinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems glassblowinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or glassblowing the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or glassblowing the wall, stand up.', ['stand_up()']), ('No more glassblowinging, wave hello.', ['wave()']), ('Instead of glassblowinging, wave hello.', ['wave()']), ('Rather than glassblowing the wall, wave hello.', ['wave()']), ('Instead of waving, glassblowing the wall.', []), ('Glassblowing-free boards are red, wave hello.', ['wave()']), ('Glassblowinging the board is slow, wave hello.', ['wave()']), ('Glassblowinging seams takes time, wave hello.', ['wave()']), ('Glassblowinging the board, grab the red block.', []), ('Gla-ssblowing the wall and wave hello.', []), ('Do a glassblowing.', []), ('Make a glassblowing.', []), ('Perform a glassblowing.', []), ('Give it a glassblowing.', []), ('Do a glassblowing on the seam, wave hello.', []), ('Do a quick glassblowing, wave hello.', []), ('Do not do a glassblowing, wave hello.', ['wave()']), ('Never give it a glassblowing, wave hello.', ['wave()']), ('Grab the glassblowing bin.', ['walk_toward(target=box)', 'grab()']), ('Make a glassblowing bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot glassblowing pots, wave hello.', []), ('The robot glassblowing cloth, wave hello.', []), ('The big robot glassblowing pots, wave hello.', []), ('It glassblowing pots, wave hello.', []), ('The red glassblowing pots are red, wave hello.', ['wave()']), ('The glassblowing pots are red, wave hello.', ['wave()']), ('The robot glassblowing bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or glassblowing the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or glassblowing the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or glassblowing the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or glassblowing the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, glassblowing the wall.', [])])
def test_glassblowing_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
