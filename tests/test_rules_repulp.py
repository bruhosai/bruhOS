"""Repulp instruction must not plan the rest and report success.

No whitelist skill can repulp, so planning the rest of the instruction
would seal a successful episode for repulping that never happened. The
planner must return no plan instead, while negated ("do not repulp",
"without repulping", coordinated "do not grab or repulp"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old repulp bin", "my red repulp bin", "the freshly repulped red block") --
and passive descriptions ("the red block that was repulped", "was just
repulped", "that got repulped", "that is getting repulped") plan exactly as
before, and stop still wins. "Do not only repulp ..." stays an
instruction; "do not ever again repulp ..." does not. The noun
exemption never covers a subject verb phrase ("The robot repulps
the paper", "The robot must repulp the paper"), while the demonstrative form
"Grab that freshly repulped red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Repulp the paper and wave hello.', 'Repulping the paper, grab the red block.', 'Grab the red block, then repulp the paper.', 'He repulps the paper, wave hello.', 'Never wave, repulp the paper and grab the red block.', 'Repulp the paper, then stand up.'])
def test_repulp_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not repulp the paper, wave hello.', ['wave()']), ('Without repulping the paper, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never repulp the paper, wave hello.', ['wave()']), ('Do not ever repulp the paper, wave hello.', ['wave()']), ('Cannot repulp the paper, wave hello.', ['wave()']), ("Shouldn't repulp the paper, wave hello.", ['wave()']), ('Do not quickly repulp the paper, wave hello.', ['wave()']), ('Grab the red block near the repulp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red repulp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly repulped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old repulp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red repulp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was repulped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly repulped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got repulped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets repulped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting repulped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or repulp the paper, stand up.', ['stand_up()']), ('Do not grab the big red block or repulp the paper, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_repulp():
    assert _plan('Stop repulping the paper.') == ['stop()']


def test_repulp_review_controls():
    assert _plan('Do not only repulp the paper, wave hello.') == []
    assert _plan('Do not ever again repulp the paper, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now repulped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just repulped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot repulps the paper, wave hello.') == []
    assert _plan('The robot must repulp the paper, wave hello.') == []
    assert _plan('Grab that freshly repulped red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or repulp the wall.', []), ('Do not merely repulp the wall, wave hello.', []), ('Do not simply repulp the wall, wave hello.', []), ('Do not solely repulp the wall, wave hello.', []), ('Do not grab or repulp the wall, wave hello.', ['wave()']), ('Do not grab the big red block or repulp the wall, wave hello.', ['wave()']), ('The robots repulp seams, wave hello.', []), ('The big robots repulp seams, wave hello.', []), ('The robots quickly repulp seams, wave hello.', []), ('Do not just repulp the seam, wave hello.', ['wave()']), ('Do not now repulp the seam, wave hello.', ['wave()']), ('Grab the red block near the glass repulp bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children repulp hides, wave hello.', []), ('The robots do repulp hides, wave hello.', []), ('Do not grab the block, wave or repulp the wall, stand up.', [])])
def test_repulp_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or repulp the wall.', []), ('Do not merely repulp the wall, wave hello.', []), ('Do not simply repulp the wall, wave hello.', []), ('Do not solely repulp the wall, wave hello.', []), ('Do not grab or repulp the wall, wave hello.', ['wave()']), ('Do not grab the big red block or repulp the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor repulp the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from repulping the wall, wave hello.', ['wave()']), ('Avoid repulping the wall, wave hello.', ['wave()']), ('Skip repulping the wall, wave hello.', ['wave()']), ('The robots repulp seams, wave hello.', []), ('The big robots repulp seams, wave hello.', []), ('The robots quickly repulp seams, wave hello.', []), ('Do not just repulp the seam, wave hello.', ['wave()']), ('Do not now repulp the seam, wave hello.', ['wave()']), ('Grab the red block near the glass repulp bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children repulp hides, wave hello.', []), ('The robots do repulp hides, wave hello.', []), ('Do not grab the block, wave or repulp the wall, stand up.', []), ('The robots often repulp seams, wave hello.', []), ('The robots together repulp seams, wave hello.', [])])
def test_repulp_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or repulp the wall.', []), ('Do not merely repulp the wall, wave hello.', []), ('Do not simply repulp the wall, wave hello.', []), ('Do not solely repulp the wall, wave hello.', []), ('Do not grab or repulp the wall, wave hello.', ['wave()']), ('Do not grab the big red block or repulp the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor repulp the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from repulping the wall, wave hello.', ['wave()']), ('Avoid repulping the wall, wave hello.', ['wave()']), ('Skip repulping the wall, wave hello.', ['wave()']), ('The robots in the lab repulp seams, wave hello.', []), ('The robots that work repulp seams, wave hello.', []), ('The police repulp trays, wave hello.', []), ('The alumni repulp trays, wave hello.', []), ('Do not grab the big red block near the blue box or repulp the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly repulped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently repulped.', ['walk_toward(target=red_block)', 'grab()']), ('Repulping is slow, wave hello.', ['wave()']), ('Repulp bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the repulps.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining repulped, wave hello.', []), ('Do a repulp wave.', []), ('Do not grab and repulp the wall, wave hello.', ['wave()']), ('Do not under any circumstances repulp the wall, wave hello.', ['wave()']), ('Re pulp the wall and wave hello.', []), ('Do not re pulp the wall, wave hello.', ['wave()']), ('Grab the red block and use the repulp on it.', []), ('Grab the red block and apply the repulp to it.', []), ('Wave hello and pour the repulp on the block.', []), ('Grab the red block near the repulp on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Repulp is slow, wave hello.', ['wave()']), ('Repulp coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab repulp seams, wave hello.', []), ('The robots that work in the big lab repulp seams, wave hello.', []), ('Grab the red block repulped yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block repulped, wave hello.', []), ('Grab the red block that remains repulped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems repulped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or repulp the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or repulp the wall, stand up.', ['stand_up()']), ('No more repulping, wave hello.', ['wave()']), ('Instead of repulping, wave hello.', ['wave()']), ('Rather than repulp the wall, wave hello.', ['wave()']), ('Instead of waving, repulp the wall.', []), ('Repulp-free boards are red, wave hello.', ['wave()']), ('Repulping the board is slow, wave hello.', ['wave()']), ('Repulping seams takes time, wave hello.', ['wave()']), ('Repulping the board, grab the red block.', []), ('Rep-ulp the wall and wave hello.', []), ('Grab the red block repulped yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block repulped, wave hello.', []), ('The robots repulp seams, wave hello.', []), ('The big robots repulp seams, wave hello.', []), ('The robots quickly repulp seams, wave hello.', []), ('Do not just repulp the seam, wave hello.', ['wave()']), ('Do not now repulp the seam, wave hello.', ['wave()']), ('Grab the red block near the glass repulp bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children repulp hides, wave hello.', []), ('The robots do repulp hides, wave hello.', []), ('Do not grab the block, wave or repulp the wall, stand up.', []), ('The robots often repulp seams, wave hello.', []), ('The robots together repulp seams, wave hello.', [])])
def test_repulp_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
