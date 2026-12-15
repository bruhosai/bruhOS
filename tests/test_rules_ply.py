"""Ply instruction must not plan the rest and report success.

No whitelist skill can ply, so planning the rest of the instruction
would seal a successful episode for plying that never happened. The
planner must return no plan instead, while negated ("do not ply",
"without plying", coordinated "do not grab or ply"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old ply bin", "my red ply bin", "the freshly plied red block") --
and passive descriptions ("the red block that was plied", "was just
plied", "that got plied", "that is getting plied") plan exactly as
before, and stop still wins. "Do not only ply ..." stays an
instruction; "do not ever again ply ..." does not. The noun
exemption never covers a subject verb phrase ("The robot plies
the yarn", "The robot must ply the yarn"), while the demonstrative form
"Grab that freshly plied red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ply the yarn and wave hello.', 'Plying the yarn, grab the red block.', 'Grab the red block, then ply the yarn.', 'He plies the yarn, wave hello.', 'Never wave, ply the yarn and grab the red block.', 'Ply the yarn, then stand up.'])
def test_ply_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ply the yarn, wave hello.', ['wave()']), ('Without plying the yarn, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ply the yarn, wave hello.', ['wave()']), ('Do not ever ply the yarn, wave hello.', ['wave()']), ('Cannot ply the yarn, wave hello.', ['wave()']), ("Shouldn't ply the yarn, wave hello.", ['wave()']), ('Do not quickly ply the yarn, wave hello.', ['wave()']), ('Grab the red block near the ply bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red ply bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly plied red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old ply bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red ply bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was plied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly plied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got plied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets plied every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting plied.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or ply the yarn, stand up.', ['stand_up()']), ('Do not grab the big red block or ply the yarn, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ply():
    assert _plan('Stop plying the yarn.') == ['stop()']


def test_ply_review_controls():
    assert _plan('Do not only ply the yarn, wave hello.') == []
    assert _plan('Do not ever again ply the yarn, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now plied.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just plied.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot plies the yarn, wave hello.') == []
    assert _plan('The robot must ply the yarn, wave hello.') == []
    assert _plan('Grab that freshly plied red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or ply the wall.', []), ('Do not merely ply the wall, wave hello.', []), ('Do not simply ply the wall, wave hello.', []), ('Do not solely ply the wall, wave hello.', []), ('Grab the red block, neither wave nor ply the wall.', ['wave()']), ('Refrain from plying the wall, wave hello.', ['wave()']), ('Avoid plying the wall, wave hello.', ['wave()']), ('Skip plying the wall, wave hello.', ['wave()']), ('The robots in the lab ply seams, wave hello.', []), ('The robots that work ply seams, wave hello.', []), ('The police ply trays, wave hello.', []), ('The alumni ply trays, wave hello.', []), ('Do not grab the big red block near the blue box or ply the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly plied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently plied.', ['walk_toward(target=red_block)', 'grab()']), ('Plying is slow, wave hello.', ['wave()']), ('Ply bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots ply seams, wave hello.', []), ('The big robots ply seams, wave hello.', []), ('The robots quickly ply seams, wave hello.', []), ('Do not just ply the seam, wave hello.', ['wave()']), ('Do not now ply the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ply bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children ply hides, wave hello.', []), ('The robots do ply hides, wave hello.', []), ('Do not grab the block, wave or ply the wall, stand up.', []), ('The robots often ply seams, wave hello.', []), ('The robots together ply seams, wave hello.', [])])
def test_ply_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or ply the wall.', []), ('Do not merely ply the wall, wave hello.', []), ('Do not simply ply the wall, wave hello.', []), ('Do not solely ply the wall, wave hello.', []), ('Do not grab or ply the wall, wave hello.', ['wave()']), ('Do not grab the big red block or ply the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor ply the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from plying the wall, wave hello.', ['wave()']), ('Avoid plying the wall, wave hello.', ['wave()']), ('Skip plying the wall, wave hello.', ['wave()']), ('The robots in the lab ply seams, wave hello.', []), ('The robots that work ply seams, wave hello.', []), ('The police ply trays, wave hello.', []), ('The alumni ply trays, wave hello.', []), ('Do not grab the big red block near the blue box or ply the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly plied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently plied.', ['walk_toward(target=red_block)', 'grab()']), ('Plying is slow, wave hello.', ['wave()']), ('Ply bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the plies.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining plied, wave hello.', []), ('Do a ply wave.', []), ('Do not grab and ply the wall, wave hello.', ['wave()']), ('Do not under any circumstances ply the wall, wave hello.', ['wave()']), ('Pl y the wall and wave hello.', []), ('Do not pl y the wall, wave hello.', ['wave()']), ('Grab the red block and use the ply on it.', []), ('Grab the red block and apply the ply to it.', []), ('Wave hello and pour the ply on the block.', []), ('Grab the red block near the ply on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots ply seams, wave hello.', []), ('The big robots ply seams, wave hello.', []), ('The robots quickly ply seams, wave hello.', []), ('Do not just ply the seam, wave hello.', ['wave()']), ('Do not now ply the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ply bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children ply hides, wave hello.', []), ('The robots do ply hides, wave hello.', []), ('Do not grab the block, wave or ply the wall, stand up.', []), ('The robots often ply seams, wave hello.', []), ('The robots together ply seams, wave hello.', [])])
def test_ply_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
