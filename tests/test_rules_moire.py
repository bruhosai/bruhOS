"""Moire instruction must not plan the rest and report success.

No whitelist skill can moire, so planning the rest of the instruction
would seal a successful episode for moiring that never happened. The
planner must return no plan instead, while negated ("do not moire",
"without moiring", coordinated "do not grab or moire"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old moire bin", "my red moire bin", "the freshly moired red block") --
and passive descriptions ("the red block that was moired", "was just
moired", "that got moired", "that is getting moired") plan exactly as
before, and stop still wins. "Do not only moire ..." stays an
instruction; "do not ever again moire ..." does not. The noun
exemption never covers a subject verb phrase ("The robot moires
the cloth", "The robot must moire the cloth"), while the demonstrative form
"Grab that freshly moired red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Moire the cloth and wave hello.', 'Moiring the cloth, grab the red block.', 'Grab the red block, then moire the cloth.', 'He moires the cloth, wave hello.', 'Never wave, moire the cloth and grab the red block.', 'Moire the cloth, then stand up.'])
def test_moire_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not moire the cloth, wave hello.', ['wave()']), ('Without moiring the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never moire the cloth, wave hello.', ['wave()']), ('Do not ever moire the cloth, wave hello.', ['wave()']), ('Cannot moire the cloth, wave hello.', ['wave()']), ("Shouldn't moire the cloth, wave hello.", ['wave()']), ('Do not quickly moire the cloth, wave hello.', ['wave()']), ('Grab the red block near the moire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red moire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly moired red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old moire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red moire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was moired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly moired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got moired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets moired every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting moired.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or moire the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or moire the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_moire():
    assert _plan('Stop moiring the cloth.') == ['stop()']


def test_moire_review_controls():
    assert _plan('Do not only moire the cloth, wave hello.') == []
    assert _plan('Do not ever again moire the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now moired.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just moired.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot moires the cloth, wave hello.') == []
    assert _plan('The robot must moire the cloth, wave hello.') == []
    assert _plan('Grab that freshly moired red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or moire the wall.', []), ('Do not merely moire the wall, wave hello.', []), ('Do not simply moire the wall, wave hello.', []), ('Do not solely moire the wall, wave hello.', []), ('Do not grab or moire the wall, wave hello.', ['wave()']), ('Do not grab the big red block or moire the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor moire the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from moiring the wall, wave hello.', ['wave()']), ('Avoid moiring the wall, wave hello.', ['wave()']), ('Skip moiring the wall, wave hello.', ['wave()']), ('The robots in the lab moire seams, wave hello.', []), ('The robots that work moire seams, wave hello.', []), ('The police moire trays, wave hello.', []), ('The alumni moire trays, wave hello.', []), ('Do not grab the big red block near the blue box or moire the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly moired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently moired.', ['walk_toward(target=red_block)', 'grab()']), ('Moiring is slow, wave hello.', ['wave()']), ('Moire bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots moire seams, wave hello.', []), ('The big robots moire seams, wave hello.', []), ('The robots quickly moire seams, wave hello.', []), ('Do not just moire the seam, wave hello.', ['wave()']), ('Do not now moire the seam, wave hello.', ['wave()']), ('Grab the red block near the glass moire bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children moire hides, wave hello.', []), ('The robots do moire hides, wave hello.', []), ('Do not grab the block, wave or moire the wall, stand up.', []), ('The robots often moire seams, wave hello.', []), ('The robots together moire seams, wave hello.', [])])
def test_moire_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
