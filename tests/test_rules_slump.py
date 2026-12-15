"""Slump instruction must not plan the rest and report success.

No whitelist skill can slump, so planning the rest of the instruction
would seal a successful episode for slumping that never happened. The
planner must return no plan instead, while negated ("do not slump",
"without slumping", coordinated "do not grab or slump"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old slump bin", "my red slump bin", "the freshly slumped red block") --
and passive descriptions ("the red block that was slumped", "was just
slumped", "that got slumped", "that is getting slumped") plan exactly as
before, and stop still wins. "Do not only slump ..." stays an
instruction; "do not ever again slump ..." does not. The noun
exemption never covers a subject verb phrase ("The robot slumps
the vase", "The robot must slump the vase"), while the demonstrative form
"Grab that freshly slumped red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Slump the vase and wave hello.', 'Slumping the vase, grab the red block.', 'Grab the red block, then slump the vase.', 'He slumps the vase, wave hello.', 'Never wave, slump the vase and grab the red block.', 'Slump the vase, then stand up.'])
def test_slump_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not slump the vase, wave hello.', ['wave()']), ('Without slumping the vase, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never slump the vase, wave hello.', ['wave()']), ('Do not ever slump the vase, wave hello.', ['wave()']), ('Cannot slump the vase, wave hello.', ['wave()']), ("Shouldn't slump the vase, wave hello.", ['wave()']), ('Do not quickly slump the vase, wave hello.', ['wave()']), ('Grab the red block near the slump bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red slump bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly slumped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old slump bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red slump bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was slumped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly slumped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got slumped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets slumped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting slumped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or slump the vase, stand up.', ['stand_up()']), ('Do not grab the big red block or slump the vase, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_slump():
    assert _plan('Stop slumping the vase.') == ['stop()']


def test_slump_review_controls():
    assert _plan('Do not only slump the vase, wave hello.') == []
    assert _plan('Do not ever again slump the vase, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now slumped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just slumped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot slumps the vase, wave hello.') == []
    assert _plan('The robot must slump the vase, wave hello.') == []
    assert _plan('Grab that freshly slumped red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or slump the wall.', []), ('Do not merely slump the wall, wave hello.', []), ('Do not simply slump the wall, wave hello.', []), ('Do not solely slump the wall, wave hello.', []), ('Do not grab or slump the wall, wave hello.', ['wave()']), ('Do not grab the big red block or slump the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor slump the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from slumping the wall, wave hello.', ['wave()']), ('Avoid slumping the wall, wave hello.', ['wave()']), ('Skip slumping the wall, wave hello.', ['wave()']), ('The robots in the lab slump seams, wave hello.', []), ('The robots that work slump seams, wave hello.', []), ('The police slump trays, wave hello.', []), ('The alumni slump trays, wave hello.', []), ('Do not grab the big red block near the blue box or slump the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly slumped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently slumped.', ['walk_toward(target=red_block)', 'grab()']), ('Slumping is slow, wave hello.', ['wave()']), ('Slump bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots slump seams, wave hello.', []), ('The big robots slump seams, wave hello.', []), ('The robots quickly slump seams, wave hello.', []), ('Do not just slump the seam, wave hello.', ['wave()']), ('Do not now slump the seam, wave hello.', ['wave()']), ('Grab the red block near the glass slump bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children slump hides, wave hello.', []), ('The robots do slump hides, wave hello.', []), ('Do not grab the block, wave or slump the wall, stand up.', []), ('The robots often slump seams, wave hello.', []), ('The robots together slump seams, wave hello.', [])])
def test_slump_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
