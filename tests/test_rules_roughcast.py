"""Roughcast instruction must not plan the rest and report success.

No whitelist skill can roughcast, so planning the rest of the instruction
would seal a successful episode for roughcasting that never happened. The
planner must return no plan instead, while negated ("do not roughcast",
"without roughcasting", coordinated "do not grab or roughcast"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old roughcast bin", "my red roughcast bin", "the freshly roughcast red block") --
and passive descriptions ("the red block that was roughcast", "was just
roughcast", "that got roughcast", "that is getting roughcast") plan exactly as
before, and stop still wins. "Do not only roughcast ..." stays an
instruction; "do not ever again roughcast ..." does not. The noun
exemption never covers a subject verb phrase ("The robot roughcasts
the wall", "The robot must roughcast the wall"), while the demonstrative form
"Grab that freshly roughcast red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Roughcast the wall and wave hello.', 'Roughcasting the wall, grab the red block.', 'Grab the red block, then roughcast the wall.', 'He roughcasts the wall, wave hello.', 'Never wave, roughcast the wall and grab the red block.', 'Roughcast the wall, then stand up.'])
def test_roughcast_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not roughcast the wall, wave hello.', ['wave()']), ('Without roughcasting the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never roughcast the wall, wave hello.', ['wave()']), ('Do not ever roughcast the wall, wave hello.', ['wave()']), ('Cannot roughcast the wall, wave hello.', ['wave()']), ("Shouldn't roughcast the wall, wave hello.", ['wave()']), ('Do not quickly roughcast the wall, wave hello.', ['wave()']), ('Grab the red block near the roughcast bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red roughcast bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly roughcast red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old roughcast bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red roughcast bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was roughcast.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly roughcast.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got roughcast.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets roughcast every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting roughcast.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or roughcast the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or roughcast the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_roughcast():
    assert _plan('Stop roughcasting the wall.') == ['stop()']


def test_roughcast_review_controls():
    assert _plan('Do not only roughcast the wall, wave hello.') == []
    assert _plan('Do not ever again roughcast the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now roughcast.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just roughcast.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot roughcasts the wall, wave hello.') == []
    assert _plan('The robot must roughcast the wall, wave hello.') == []
    assert _plan('Grab that freshly roughcast red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or roughcast the wall.', []), ('Do not merely roughcast the wall, wave hello.', []), ('Do not simply roughcast the wall, wave hello.', []), ('Do not solely roughcast the wall, wave hello.', []), ('Grab the red block, neither wave nor roughcast the wall.', ['wave()']), ('Refrain from roughcasting the wall, wave hello.', ['wave()']), ('Avoid roughcasting the wall, wave hello.', ['wave()']), ('Skip roughcasting the wall, wave hello.', ['wave()']), ('The robots in the lab roughcast seams, wave hello.', []), ('The robots that work roughcast seams, wave hello.', []), ('The police roughcast trays, wave hello.', []), ('The alumni roughcast trays, wave hello.', []), ('Do not grab the big red block near the blue box or roughcast the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly roughcast.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently roughcast.', ['walk_toward(target=red_block)', 'grab()']), ('Roughcasting is slow, wave hello.', ['wave()']), ('Roughcast bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots roughcast seams, wave hello.', []), ('The big robots roughcast seams, wave hello.', []), ('The robots quickly roughcast seams, wave hello.', []), ('Do not just roughcast the seam, wave hello.', ['wave()']), ('Do not now roughcast the seam, wave hello.', ['wave()']), ('Grab the red block near the glass roughcast bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children roughcast hides, wave hello.', []), ('The robots do roughcast hides, wave hello.', []), ('Do not grab the block, wave or roughcast the wall, stand up.', []), ('The robots often roughcast seams, wave hello.', []), ('The robots together roughcast seams, wave hello.', [])])
def test_roughcast_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
