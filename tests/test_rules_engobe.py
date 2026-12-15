"""Engobe instruction must not plan the rest and report success.

No whitelist skill can engobe, so planning the rest of the instruction
would seal a successful episode for engobing that never happened. The
planner must return no plan instead, while negated ("do not engobe",
"without engobing", coordinated "do not grab or engobe"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old engobe bin", "my red engobe bin", "the freshly engobed red block") --
and passive descriptions ("the red block that was engobed", "was just
engobed", "that got engobed", "that is getting engobed") plan exactly as
before, and stop still wins. "Do not only engobe ..." stays an
instruction; "do not ever again engobe ..." does not. The noun
exemption never covers a subject verb phrase ("The robot engobes
the vase", "The robot must engobe the vase"), while the demonstrative form
"Grab that freshly engobed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Engobe the vase and wave hello.', 'Engobing the vase, grab the red block.', 'Grab the red block, then engobe the vase.', 'He engobes the vase, wave hello.', 'Never wave, engobe the vase and grab the red block.', 'Engobe the vase, then stand up.'])
def test_engobe_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not engobe the vase, wave hello.', ['wave()']), ('Without engobing the vase, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never engobe the vase, wave hello.', ['wave()']), ('Do not ever engobe the vase, wave hello.', ['wave()']), ('Cannot engobe the vase, wave hello.', ['wave()']), ("Shouldn't engobe the vase, wave hello.", ['wave()']), ('Do not quickly engobe the vase, wave hello.', ['wave()']), ('Grab the red block near the engobe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red engobe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly engobed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old engobe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red engobe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was engobed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly engobed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got engobed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets engobed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting engobed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or engobe the vase, stand up.', ['stand_up()']), ('Do not grab the big red block or engobe the vase, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_engobe():
    assert _plan('Stop engobing the vase.') == ['stop()']


def test_engobe_review_controls():
    assert _plan('Do not only engobe the vase, wave hello.') == []
    assert _plan('Do not ever again engobe the vase, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now engobed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just engobed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot engobes the vase, wave hello.') == []
    assert _plan('The robot must engobe the vase, wave hello.') == []
    assert _plan('Grab that freshly engobed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or engobe the wall.', []), ('Do not merely engobe the wall, wave hello.', []), ('Do not simply engobe the wall, wave hello.', []), ('Do not solely engobe the wall, wave hello.', []), ('Do not grab or engobe the wall, wave hello.', ['wave()']), ('Do not grab the big red block or engobe the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor engobe the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from engobing the wall, wave hello.', ['wave()']), ('Avoid engobing the wall, wave hello.', ['wave()']), ('Skip engobing the wall, wave hello.', ['wave()']), ('The robots in the lab engobe seams, wave hello.', []), ('The robots that work engobe seams, wave hello.', []), ('The police engobe trays, wave hello.', []), ('The alumni engobe trays, wave hello.', []), ('Do not grab the big red block near the blue box or engobe the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly engobed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently engobed.', ['walk_toward(target=red_block)', 'grab()']), ('Engobing is slow, wave hello.', ['wave()']), ('Engobe bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the engobes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining engobed, wave hello.', []), ('Do a engobe wave.', []), ('Do not grab and engobe the wall, wave hello.', ['wave()']), ('Do not under any circumstances engobe the wall, wave hello.', ['wave()']), ('En gobe the wall and wave hello.', []), ('Do not en gobe the wall, wave hello.', ['wave()']), ('Grab the red block and use the engobe on it.', []), ('Grab the red block and apply the engobe to it.', []), ('Wave hello and pour the engobe on the block.', []), ('Grab the red block near the engobe on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots engobe seams, wave hello.', []), ('The big robots engobe seams, wave hello.', []), ('The robots quickly engobe seams, wave hello.', []), ('Do not just engobe the seam, wave hello.', ['wave()']), ('Do not now engobe the seam, wave hello.', ['wave()']), ('Grab the red block near the glass engobe bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children engobe hides, wave hello.', []), ('The robots do engobe hides, wave hello.', []), ('Do not grab the block, wave or engobe the wall, stand up.', []), ('The robots often engobe seams, wave hello.', []), ('The robots together engobe seams, wave hello.', [])])
def test_engobe_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
