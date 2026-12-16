"""Bard instruction must not plan the rest and report success.

No whitelist skill can bard, so planning the rest of the instruction
would seal a successful episode for barding that never happened. The
planner must return no plan instead, while negated ("do not bard",
"without barding", coordinated "do not grab or bard"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old bard bin", "my red bard bin", "the freshly barded red block") --
and passive descriptions ("the red block that was barded", "was just
barded", "that got barded", "that is getting barded") plan exactly as
before, and stop still wins. "Do not only bard ..." stays an
instruction; "do not ever again bard ..." does not. The noun
exemption never covers a subject verb phrase ("The robot bards
the chicken", "The robot must bard the chicken"), while the demonstrative form
"Grab that freshly barded red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bard the chicken and wave hello.', 'Barding the chicken, grab the red block.', 'Grab the red block, then bard the chicken.', 'He bards the chicken, wave hello.', 'Never wave, bard the chicken and grab the red block.', 'Bard the chicken, then stand up.'])
def test_bard_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bard the chicken, wave hello.', ['wave()']), ('Without barding the chicken, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bard the chicken, wave hello.', ['wave()']), ('Do not ever bard the chicken, wave hello.', ['wave()']), ('Cannot bard the chicken, wave hello.', ['wave()']), ("Shouldn't bard the chicken, wave hello.", ['wave()']), ('Do not quickly bard the chicken, wave hello.', ['wave()']), ('Grab the red block near the bard bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bard bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly barded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old bard bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bard bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was barded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly barded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got barded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets barded every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting barded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bard the chicken, stand up.', ['stand_up()']), ('Do not grab the big red block or bard the chicken, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bard():
    assert _plan('Stop barding the chicken.') == ['stop()']


def test_bard_review_controls():
    assert _plan('Do not only bard the chicken, wave hello.') == []
    assert _plan('Do not ever again bard the chicken, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now barded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just barded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot bards the chicken, wave hello.') == []
    assert _plan('The robot must bard the chicken, wave hello.') == []
    assert _plan('Grab that freshly barded red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bard the wall.', []), ('Do not merely bard the wall, wave hello.', []), ('Do not simply bard the wall, wave hello.', []), ('Do not solely bard the wall, wave hello.', []), ('Do not grab or bard the wall, wave hello.', ['wave()']), ('Do not grab the big red block or bard the wall, wave hello.', ['wave()']), ('The robots bard seams, wave hello.', []), ('The big robots bard seams, wave hello.', []), ('The robots quickly bard seams, wave hello.', []), ('Do not just bard the seam, wave hello.', ['wave()']), ('Do not now bard the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bard bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bard hides, wave hello.', []), ('The robots do bard hides, wave hello.', []), ('Do not grab the block, wave or bard the wall, stand up.', [])])
def test_bard_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
