"""Luster instruction must not plan the rest and report success.

No whitelist skill can luster, so planning the rest of the instruction
would seal a successful episode for lustering that never happened. The
planner must return no plan instead, while negated ("do not luster",
"without lustering", coordinated "do not grab or luster"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old luster bin", "my red luster bin", "the freshly lustered red block") --
and passive descriptions ("the red block that was lustered", "was just
lustered", "that got lustered", "that is getting lustered") plan exactly as
before, and stop still wins. "Do not only luster ..." stays an
instruction; "do not ever again luster ..." does not. The noun
exemption never covers a subject verb phrase ("The robot lusters
the vase", "The robot must luster the vase"), while the demonstrative form
"Grab that freshly lustered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Luster the vase and wave hello.', 'Lustering the vase, grab the red block.', 'Grab the red block, then luster the vase.', 'He lusters the vase, wave hello.', 'Never wave, luster the vase and grab the red block.', 'Luster the vase, then stand up.'])
def test_luster_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not luster the vase, wave hello.', ['wave()']), ('Without lustering the vase, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never luster the vase, wave hello.', ['wave()']), ('Do not ever luster the vase, wave hello.', ['wave()']), ('Cannot luster the vase, wave hello.', ['wave()']), ("Shouldn't luster the vase, wave hello.", ['wave()']), ('Do not quickly luster the vase, wave hello.', ['wave()']), ('Grab the red block near the luster bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red luster bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly lustered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old luster bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red luster bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was lustered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly lustered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got lustered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets lustered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting lustered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or luster the vase, stand up.', ['stand_up()']), ('Do not grab the big red block or luster the vase, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_luster():
    assert _plan('Stop lustering the vase.') == ['stop()']


def test_luster_review_controls():
    assert _plan('Do not only luster the vase, wave hello.') == []
    assert _plan('Do not ever again luster the vase, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now lustered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just lustered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot lusters the vase, wave hello.') == []
    assert _plan('The robot must luster the vase, wave hello.') == []
    assert _plan('Grab that freshly lustered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or luster the wall.', []), ('Do not merely luster the wall, wave hello.', []), ('Do not simply luster the wall, wave hello.', []), ('Do not solely luster the wall, wave hello.', []), ('Do not grab or luster the wall, wave hello.', ['wave()']), ('Do not grab the big red block or luster the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor luster the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from lustering the wall, wave hello.', ['wave()']), ('Avoid lustering the wall, wave hello.', ['wave()']), ('Skip lustering the wall, wave hello.', ['wave()']), ('The robots in the lab luster seams, wave hello.', []), ('The robots that work luster seams, wave hello.', []), ('The police luster trays, wave hello.', []), ('The alumni luster trays, wave hello.', []), ('Do not grab the big red block near the blue box or luster the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly lustered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently lustered.', ['walk_toward(target=red_block)', 'grab()']), ('Lustering is slow, wave hello.', ['wave()']), ('Luster bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the lusters.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining lustered, wave hello.', []), ('Do a luster wave.', []), ('Do not grab and luster the wall, wave hello.', ['wave()']), ('Do not under any circumstances luster the wall, wave hello.', ['wave()']), ('Lu ster the wall and wave hello.', []), ('Do not lu ster the wall, wave hello.', ['wave()']), ('The robots luster seams, wave hello.', []), ('The big robots luster seams, wave hello.', []), ('The robots quickly luster seams, wave hello.', []), ('Do not just luster the seam, wave hello.', ['wave()']), ('Do not now luster the seam, wave hello.', ['wave()']), ('Grab the red block near the glass luster bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children luster hides, wave hello.', []), ('The robots do luster hides, wave hello.', []), ('Do not grab the block, wave or luster the wall, stand up.', []), ('The robots often luster seams, wave hello.', []), ('The robots together luster seams, wave hello.', [])])
def test_luster_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
