"""Repousse instruction must not plan the rest and report success.

No whitelist skill can repousse, so planning the rest of the instruction
would seal a successful episode for repoussing that never happened. The
planner must return no plan instead, while negated ("do not repousse",
"without repoussing", coordinated "do not grab or repousse"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old repousse bin", "my red repousse bin", "the freshly repoussed red block") --
and passive descriptions ("the red block that was repoussed", "was just
repoussed", "that got repoussed", "that is getting repoussed") plan exactly as
before, and stop still wins. "Do not only repousse ..." stays an
instruction; "do not ever again repousse ..." does not. The noun
exemption never covers a subject verb phrase ("The robot repousses
the sheet", "The robot must repousse the sheet"), while the demonstrative form
"Grab that freshly repoussed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Repousse the sheet and wave hello.', 'Repoussing the sheet, grab the red block.', 'Grab the red block, then repousse the sheet.', 'He repousses the sheet, wave hello.', 'Never wave, repousse the sheet and grab the red block.', 'Repousse the sheet, then stand up.'])
def test_repousse_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not repousse the sheet, wave hello.', ['wave()']), ('Without repoussing the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never repousse the sheet, wave hello.', ['wave()']), ('Do not ever repousse the sheet, wave hello.', ['wave()']), ('Cannot repousse the sheet, wave hello.', ['wave()']), ("Shouldn't repousse the sheet, wave hello.", ['wave()']), ('Do not quickly repousse the sheet, wave hello.', ['wave()']), ('Grab the red block near the repousse bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red repousse bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly repoussed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old repousse bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red repousse bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was repoussed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly repoussed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got repoussed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets repoussed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting repoussed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or repousse the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or repousse the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_repousse():
    assert _plan('Stop repoussing the sheet.') == ['stop()']


def test_repousse_review_controls():
    assert _plan('Do not only repousse the sheet, wave hello.') == []
    assert _plan('Do not ever again repousse the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now repoussed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just repoussed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot repousses the sheet, wave hello.') == []
    assert _plan('The robot must repousse the sheet, wave hello.') == []
    assert _plan('Grab that freshly repoussed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or repousse the wall.', []), ('Do not merely repousse the wall, wave hello.', []), ('Do not simply repousse the wall, wave hello.', []), ('Do not solely repousse the wall, wave hello.', []), ('Do not grab or repousse the wall, wave hello.', ['wave()']), ('Do not grab the big red block or repousse the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor repousse the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from repoussing the wall, wave hello.', ['wave()']), ('Avoid repoussing the wall, wave hello.', ['wave()']), ('Skip repoussing the wall, wave hello.', ['wave()']), ('The robots repousse seams, wave hello.', []), ('The big robots repousse seams, wave hello.', []), ('The robots quickly repousse seams, wave hello.', []), ('Do not just repousse the seam, wave hello.', ['wave()']), ('Do not now repousse the seam, wave hello.', ['wave()']), ('Grab the red block near the glass repousse bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children repousse hides, wave hello.', []), ('The robots do repousse hides, wave hello.', []), ('Do not grab the block, wave or repousse the wall, stand up.', [])])
def test_repousse_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or repousse the wall.', []), ('Do not merely repousse the wall, wave hello.', []), ('Do not simply repousse the wall, wave hello.', []), ('Do not solely repousse the wall, wave hello.', []), ('Do not grab or repousse the wall, wave hello.', ['wave()']), ('Do not grab the big red block or repousse the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor repousse the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from repoussing the wall, wave hello.', ['wave()']), ('Avoid repoussing the wall, wave hello.', ['wave()']), ('Skip repoussing the wall, wave hello.', ['wave()']), ('The robots in the lab repousse seams, wave hello.', []), ('The robots that work repousse seams, wave hello.', []), ('The police repousse trays, wave hello.', []), ('The alumni repousse trays, wave hello.', []), ('Do not grab the big red block near the blue box or repousse the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly repoussed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently repoussed.', ['walk_toward(target=red_block)', 'grab()']), ('Repoussing is slow, wave hello.', ['wave()']), ('Repousse bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots repousse seams, wave hello.', []), ('The big robots repousse seams, wave hello.', []), ('The robots quickly repousse seams, wave hello.', []), ('Do not just repousse the seam, wave hello.', ['wave()']), ('Do not now repousse the seam, wave hello.', ['wave()']), ('Grab the red block near the glass repousse bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children repousse hides, wave hello.', []), ('The robots do repousse hides, wave hello.', []), ('Do not grab the block, wave or repousse the wall, stand up.', []), ('The robots often repousse seams, wave hello.', []), ('The robots together repousse seams, wave hello.', [])])
def test_repousse_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
