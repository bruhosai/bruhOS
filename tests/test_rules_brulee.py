"""Brulee instruction must not plan the rest and report success.

No whitelist skill can brulee, so planning the rest of the instruction
would seal a successful episode for bruleing that never happened. The
planner must return no plan instead, while negated ("do not brulee",
"without bruleing", coordinated "do not grab or brulee"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old brulee bin", "my red brulee bin", "the freshly bruleed red block") --
and passive descriptions ("the red block that was bruleed", "was just
bruleed", "that got bruleed", "that is getting bruleed") plan exactly as
before, and stop still wins. "Do not only brulee ..." stays an
instruction; "do not ever again brulee ..." does not. The noun
exemption never covers a subject verb phrase ("The robot brulees
the custard", "The robot must brulee the custard"), while the demonstrative form
"Grab that freshly bruleed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Brulee the custard and wave hello.', 'Bruleing the custard, grab the red block.', 'Grab the red block, then brulee the custard.', 'He brulees the custard, wave hello.', 'Never wave, brulee the custard and grab the red block.', 'Brulee the custard, then stand up.'])
def test_brulee_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not brulee the custard, wave hello.', ['wave()']), ('Without bruleing the custard, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never brulee the custard, wave hello.', ['wave()']), ('Do not ever brulee the custard, wave hello.', ['wave()']), ('Cannot brulee the custard, wave hello.', ['wave()']), ("Shouldn't brulee the custard, wave hello.", ['wave()']), ('Do not quickly brulee the custard, wave hello.', ['wave()']), ('Grab the red block near the brulee bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red brulee bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bruleed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old brulee bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red brulee bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bruleed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bruleed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got bruleed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets bruleed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting bruleed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or brulee the custard, stand up.', ['stand_up()']), ('Do not grab the big red block or brulee the custard, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_brulee():
    assert _plan('Stop bruleing the custard.') == ['stop()']


def test_brulee_review_controls():
    assert _plan('Do not only brulee the custard, wave hello.') == []
    assert _plan('Do not ever again brulee the custard, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now bruleed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just bruleed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot brulees the custard, wave hello.') == []
    assert _plan('The robot must brulee the custard, wave hello.') == []
    assert _plan('Grab that freshly bruleed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or brulee the wall.', []), ('Do not merely brulee the wall, wave hello.', []), ('Do not simply brulee the wall, wave hello.', []), ('Do not solely brulee the wall, wave hello.', []), ('Do not grab or brulee the wall, wave hello.', ['wave()']), ('Do not grab the big red block or brulee the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor brulee the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from bruleing the wall, wave hello.', ['wave()']), ('Avoid bruleing the wall, wave hello.', ['wave()']), ('Skip bruleing the wall, wave hello.', ['wave()']), ('The robots in the lab brulee seams, wave hello.', []), ('The robots that work brulee seams, wave hello.', []), ('The police brulee trays, wave hello.', []), ('The alumni brulee trays, wave hello.', []), ('Do not grab the big red block near the blue box or brulee the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly bruleed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently bruleed.', ['walk_toward(target=red_block)', 'grab()']), ('Bruleing is slow, wave hello.', ['wave()']), ('Brulee bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the brulees.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining bruleed, wave hello.', []), ('Do a brulee wave.', []), ('Do not grab and brulee the wall, wave hello.', ['wave()']), ('Do not under any circumstances brulee the wall, wave hello.', ['wave()']), ('Br ulee the wall and wave hello.', []), ('Do not br ulee the wall, wave hello.', ['wave()']), ('The robots brulee seams, wave hello.', []), ('The big robots brulee seams, wave hello.', []), ('The robots quickly brulee seams, wave hello.', []), ('Do not just brulee the seam, wave hello.', ['wave()']), ('Do not now brulee the seam, wave hello.', ['wave()']), ('Grab the red block near the glass brulee bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children brulee hides, wave hello.', []), ('The robots do brulee hides, wave hello.', []), ('Do not grab the block, wave or brulee the wall, stand up.', []), ('The robots often brulee seams, wave hello.', []), ('The robots together brulee seams, wave hello.', [])])
def test_brulee_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
