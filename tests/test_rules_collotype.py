"""Collotype instruction must not plan the rest and report success.

No whitelist skill can collotype, so planning the rest of the instruction
would seal a successful episode for collotyping that never happened. The
planner must return no plan instead, while negated ("do not collotype",
"without collotyping", coordinated "do not grab or collotype"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old collotype bin", "my red collotype bin", "the freshly collotyped red block") --
and passive descriptions ("the red block that was collotyped", "was just
collotyped", "that got collotyped", "that is getting collotyped") plan exactly as
before, and stop still wins. "Do not only collotype ..." stays an
instruction; "do not ever again collotype ..." does not. The noun
exemption never covers a subject verb phrase ("The robot collotypes
the plate", "The robot must collotype the plate"), while the demonstrative form
"Grab that freshly collotyped red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Collotype the plate and wave hello.', 'Collotyping the plate, grab the red block.', 'Grab the red block, then collotype the plate.', 'He collotypes the plate, wave hello.', 'Never wave, collotype the plate and grab the red block.', 'Collotype the plate, then stand up.'])
def test_collotype_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not collotype the plate, wave hello.', ['wave()']), ('Without collotyping the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never collotype the plate, wave hello.', ['wave()']), ('Do not ever collotype the plate, wave hello.', ['wave()']), ('Cannot collotype the plate, wave hello.', ['wave()']), ("Shouldn't collotype the plate, wave hello.", ['wave()']), ('Do not quickly collotype the plate, wave hello.', ['wave()']), ('Grab the red block near the collotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red collotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly collotyped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old collotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red collotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was collotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly collotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got collotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets collotyped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting collotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or collotype the plate, stand up.', ['stand_up()']), ('Do not grab the big red block or collotype the plate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_collotype():
    assert _plan('Stop collotyping the plate.') == ['stop()']


def test_collotype_review_controls():
    assert _plan('Do not only collotype the plate, wave hello.') == []
    assert _plan('Do not ever again collotype the plate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now collotyped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just collotyped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot collotypes the plate, wave hello.') == []
    assert _plan('The robot must collotype the plate, wave hello.') == []
    assert _plan('Grab that freshly collotyped red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or collotype the wall.', []), ('Do not merely collotype the wall, wave hello.', []), ('Do not simply collotype the wall, wave hello.', []), ('Do not solely collotype the wall, wave hello.', []), ('Grab the red block, neither wave nor collotype the wall.', ['wave()']), ('Refrain from collotyping the wall, wave hello.', ['wave()']), ('Avoid collotyping the wall, wave hello.', ['wave()']), ('Skip collotyping the wall, wave hello.', ['wave()']), ('The robots in the lab collotype seams, wave hello.', []), ('The robots that work collotype seams, wave hello.', []), ('The police collotype trays, wave hello.', []), ('The alumni collotype trays, wave hello.', []), ('Do not grab the big red block near the blue box or collotype the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly collotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently collotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Collotyping is slow, wave hello.', ['wave()']), ('Collotype bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots collotype seams, wave hello.', []), ('The big robots collotype seams, wave hello.', []), ('The robots quickly collotype seams, wave hello.', []), ('Do not just collotype the seam, wave hello.', ['wave()']), ('Do not now collotype the seam, wave hello.', ['wave()']), ('Grab the red block near the glass collotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children collotype hides, wave hello.', []), ('The robots do collotype hides, wave hello.', []), ('Do not grab the block, wave or collotype the wall, stand up.', []), ('The robots often collotype seams, wave hello.', []), ('The robots together collotype seams, wave hello.', []), ('Grab the red block near the collotypes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining collotyped, wave hello.', []), ('Do a collotype wave.', []), ('Do not grab and collotype the wall, wave hello.', ['wave()']), ('Do not under any circumstances collotype the wall, wave hello.', ['wave()']), ('Co llotype the wall and wave hello.', []), ('Do not co llotype the wall, wave hello.', ['wave()']), ('Grab the red block and use the collotype on it.', []), ('Grab the red block and apply the collotype to it.', []), ('Wave hello and pour the collotype on the block.', []), ('Grab the red block near the collotype on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Collotype is slow, wave hello.', ['wave()']), ('Collotype coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab collotype seams, wave hello.', []), ('The robots that work in the big lab collotype seams, wave hello.', []), ('Grab the red block collotyped yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block collotyped, wave hello.', []), ('Grab the red block that remains collotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems collotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or collotype the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or collotype the wall, stand up.', ['stand_up()']), ('No more collotyping, wave hello.', ['wave()']), ('Instead of collotyping, wave hello.', ['wave()']), ('Rather than collotype the wall, wave hello.', ['wave()']), ('Instead of waving, collotype the wall.', []), ('Collotype-free boards are red, wave hello.', ['wave()']), ('Collotyping the board is slow, wave hello.', ['wave()']), ('Collotyping seams takes time, wave hello.', ['wave()']), ('Collotyping the board, grab the red block.', []), ('Col-lotype the wall and wave hello.', []), ('Do a collotype.', []), ('Make a collotype.', []), ('Perform a collotype.', []), ('Give it a collotype.', []), ('Do a collotype on the seam, wave hello.', []), ('Do a quick collotype, wave hello.', []), ('Do not do a collotype, wave hello.', ['wave()']), ('Never give it a collotype, wave hello.', ['wave()']), ('Grab the collotype bin.', ['walk_toward(target=box)', 'grab()']), ('Make a collotype bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot collotype pots, wave hello.', []), ('The robot collotype cloth, wave hello.', []), ('The big robot collotype pots, wave hello.', []), ('It collotype pots, wave hello.', []), ('The red collotype pots are red, wave hello.', ['wave()']), ('The collotype pots are red, wave hello.', ['wave()']), ('The robot collotype bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or collotype the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or collotype the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or collotype the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or collotype the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, collotype the wall.', [])])
def test_collotype_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
