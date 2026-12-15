"""Heliogravure instruction must not plan the rest and report success.

No whitelist skill can heliogravure, so planning the rest of the instruction
would seal a successful episode for heliogravuring that never happened. The
planner must return no plan instead, while negated ("do not heliogravure",
"without heliogravuring", coordinated "do not grab or heliogravure"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old heliogravure bin", "my red heliogravure bin", "the freshly heliogravured red block") --
and passive descriptions ("the red block that was heliogravured", "was just
heliogravured", "that got heliogravured", "that is getting heliogravured") plan exactly as
before, and stop still wins. "Do not only heliogravure ..." stays an
instruction; "do not ever again heliogravure ..." does not. The noun
exemption never covers a subject verb phrase ("The robot heliogravures
the plate", "The robot must heliogravure the plate"), while the demonstrative form
"Grab that freshly heliogravured red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Heliogravure the plate and wave hello.', 'Heliogravuring the plate, grab the red block.', 'Grab the red block, then heliogravure the plate.', 'He heliogravures the plate, wave hello.', 'Never wave, heliogravure the plate and grab the red block.', 'Heliogravure the plate, then stand up.'])
def test_heliogravure_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not heliogravure the plate, wave hello.', ['wave()']), ('Without heliogravuring the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never heliogravure the plate, wave hello.', ['wave()']), ('Do not ever heliogravure the plate, wave hello.', ['wave()']), ('Cannot heliogravure the plate, wave hello.', ['wave()']), ("Shouldn't heliogravure the plate, wave hello.", ['wave()']), ('Do not quickly heliogravure the plate, wave hello.', ['wave()']), ('Grab the red block near the heliogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red heliogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly heliogravured red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old heliogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red heliogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was heliogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly heliogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got heliogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets heliogravured every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting heliogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or heliogravure the plate, stand up.', ['stand_up()']), ('Do not grab the big red block or heliogravure the plate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_heliogravure():
    assert _plan('Stop heliogravuring the plate.') == ['stop()']


def test_heliogravure_review_controls():
    assert _plan('Do not only heliogravure the plate, wave hello.') == []
    assert _plan('Do not ever again heliogravure the plate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now heliogravured.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just heliogravured.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot heliogravures the plate, wave hello.') == []
    assert _plan('The robot must heliogravure the plate, wave hello.') == []
    assert _plan('Grab that freshly heliogravured red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or heliogravure the wall.', []), ('Do not merely heliogravure the wall, wave hello.', []), ('Do not simply heliogravure the wall, wave hello.', []), ('Do not solely heliogravure the wall, wave hello.', []), ('Grab the red block, neither wave nor heliogravure the wall.', ['wave()']), ('Refrain from heliogravuring the wall, wave hello.', ['wave()']), ('Avoid heliogravuring the wall, wave hello.', ['wave()']), ('Skip heliogravuring the wall, wave hello.', ['wave()']), ('The robots in the lab heliogravure seams, wave hello.', []), ('The robots that work heliogravure seams, wave hello.', []), ('The police heliogravure trays, wave hello.', []), ('The alumni heliogravure trays, wave hello.', []), ('Do not grab the big red block near the blue box or heliogravure the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly heliogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently heliogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Heliogravuring is slow, wave hello.', ['wave()']), ('Heliogravure bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots heliogravure seams, wave hello.', []), ('The big robots heliogravure seams, wave hello.', []), ('The robots quickly heliogravure seams, wave hello.', []), ('Do not just heliogravure the seam, wave hello.', ['wave()']), ('Do not now heliogravure the seam, wave hello.', ['wave()']), ('Grab the red block near the glass heliogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children heliogravure hides, wave hello.', []), ('The robots do heliogravure hides, wave hello.', []), ('Do not grab the block, wave or heliogravure the wall, stand up.', []), ('The robots often heliogravure seams, wave hello.', []), ('The robots together heliogravure seams, wave hello.', []), ('Grab the red block near the heliogravures.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining heliogravured, wave hello.', []), ('Do a heliogravure wave.', []), ('Do not grab and heliogravure the wall, wave hello.', ['wave()']), ('Do not under any circumstances heliogravure the wall, wave hello.', ['wave()']), ('He liogravure the wall and wave hello.', []), ('Do not he liogravure the wall, wave hello.', ['wave()']), ('Grab the red block and use the heliogravure on it.', []), ('Grab the red block and apply the heliogravure to it.', []), ('Wave hello and pour the heliogravure on the block.', []), ('Grab the red block near the heliogravure on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Heliogravure is slow, wave hello.', ['wave()']), ('Heliogravure coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab heliogravure seams, wave hello.', []), ('The robots that work in the big lab heliogravure seams, wave hello.', []), ('Grab the red block heliogravured yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block heliogravured, wave hello.', []), ('Grab the red block that remains heliogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems heliogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or heliogravure the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or heliogravure the wall, stand up.', ['stand_up()']), ('No more heliogravuring, wave hello.', ['wave()']), ('Instead of heliogravuring, wave hello.', ['wave()']), ('Rather than heliogravure the wall, wave hello.', ['wave()']), ('Instead of waving, heliogravure the wall.', []), ('Heliogravure-free boards are red, wave hello.', ['wave()']), ('Heliogravuring the board is slow, wave hello.', ['wave()']), ('Heliogravuring seams takes time, wave hello.', ['wave()']), ('Heliogravuring the board, grab the red block.', []), ('Hel-iogravure the wall and wave hello.', []), ('Do a heliogravure.', []), ('Make a heliogravure.', []), ('Perform a heliogravure.', []), ('Give it a heliogravure.', []), ('Do a heliogravure on the seam, wave hello.', []), ('Do a quick heliogravure, wave hello.', []), ('Do not do a heliogravure, wave hello.', ['wave()']), ('Never give it a heliogravure, wave hello.', ['wave()']), ('Grab the heliogravure bin.', ['walk_toward(target=box)', 'grab()']), ('Make a heliogravure bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot heliogravure pots, wave hello.', []), ('The robot heliogravure cloth, wave hello.', []), ('The big robot heliogravure pots, wave hello.', []), ('It heliogravure pots, wave hello.', []), ('The red heliogravure pots are red, wave hello.', ['wave()']), ('The heliogravure pots are red, wave hello.', ['wave()']), ('The robot heliogravure bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or heliogravure the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or heliogravure the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or heliogravure the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or heliogravure the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, heliogravure the wall.', [])])
def test_heliogravure_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
