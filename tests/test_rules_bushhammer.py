"""Bushhammer instruction must not plan the rest and report success.

No whitelist skill can bushhammer, so planning the rest of the instruction
would seal a successful episode for bushhammering that never happened. The
planner must return no plan instead, while negated ("do not bushhammer",
"without bushhammering", coordinated "do not grab or bushhammer"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old bushhammer bin", "my red bushhammer bin", "the freshly bushhammered red block") --
and passive descriptions ("the red block that was bushhammered", "was just
bushhammered", "that got bushhammered", "that is getting bushhammered") plan exactly as
before, and stop still wins. "Do not only bushhammer ..." stays an
instruction; "do not ever again bushhammer ..." does not. The noun
exemption never covers a subject verb phrase ("The robot bushhammers
the granite", "The robot must bushhammer the granite"), while the demonstrative form
"Grab that freshly bushhammered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bushhammer the granite and wave hello.', 'Bushhammering the granite, grab the red block.', 'Grab the red block, then bushhammer the granite.', 'He bushhammers the granite, wave hello.', 'Never wave, bushhammer the granite and grab the red block.', 'Bushhammer the granite, then stand up.'])
def test_bushhammer_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bushhammer the granite, wave hello.', ['wave()']), ('Without bushhammering the granite, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bushhammer the granite, wave hello.', ['wave()']), ('Do not ever bushhammer the granite, wave hello.', ['wave()']), ('Cannot bushhammer the granite, wave hello.', ['wave()']), ("Shouldn't bushhammer the granite, wave hello.", ['wave()']), ('Do not quickly bushhammer the granite, wave hello.', ['wave()']), ('Grab the red block near the bushhammer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bushhammer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bushhammered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old bushhammer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bushhammer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bushhammered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bushhammered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got bushhammered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets bushhammered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting bushhammered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bushhammer the granite, stand up.', ['stand_up()']), ('Do not grab the big red block or bushhammer the granite, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bushhammer():
    assert _plan('Stop bushhammering the granite.') == ['stop()']


def test_bushhammer_review_controls():
    assert _plan('Do not only bushhammer the granite, wave hello.') == []
    assert _plan('Do not ever again bushhammer the granite, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now bushhammered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just bushhammered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot bushhammers the granite, wave hello.') == []
    assert _plan('The robot must bushhammer the granite, wave hello.') == []
    assert _plan('Grab that freshly bushhammered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bushhammer the wall.', []), ('Do not merely bushhammer the wall, wave hello.', []), ('Do not simply bushhammer the wall, wave hello.', []), ('Do not solely bushhammer the wall, wave hello.', []), ('Grab the red block, neither wave nor bushhammer the wall.', ['wave()']), ('Refrain from bushhammering the wall, wave hello.', ['wave()']), ('Avoid bushhammering the wall, wave hello.', ['wave()']), ('Skip bushhammering the wall, wave hello.', ['wave()']), ('The robots in the lab bushhammer seams, wave hello.', []), ('The robots that work bushhammer seams, wave hello.', []), ('The police bushhammer trays, wave hello.', []), ('The alumni bushhammer trays, wave hello.', []), ('Do not grab the big red block near the blue box or bushhammer the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly bushhammered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently bushhammered.', ['walk_toward(target=red_block)', 'grab()']), ('Bushhammering is slow, wave hello.', ['wave()']), ('Bushhammer bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots bushhammer seams, wave hello.', []), ('The big robots bushhammer seams, wave hello.', []), ('The robots quickly bushhammer seams, wave hello.', []), ('Do not just bushhammer the seam, wave hello.', ['wave()']), ('Do not now bushhammer the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bushhammer bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bushhammer hides, wave hello.', []), ('The robots do bushhammer hides, wave hello.', []), ('Do not grab the block, wave or bushhammer the wall, stand up.', []), ('The robots often bushhammer seams, wave hello.', []), ('The robots together bushhammer seams, wave hello.', [])])
def test_bushhammer_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bushhammer the wall.', []), ('Do not merely bushhammer the wall, wave hello.', []), ('Do not simply bushhammer the wall, wave hello.', []), ('Do not solely bushhammer the wall, wave hello.', []), ('Do not grab or bushhammer the wall, wave hello.', ['wave()']), ('Do not grab the big red block or bushhammer the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor bushhammer the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from bushhammering the wall, wave hello.', ['wave()']), ('Avoid bushhammering the wall, wave hello.', ['wave()']), ('Skip bushhammering the wall, wave hello.', ['wave()']), ('The robots in the lab bushhammer seams, wave hello.', []), ('The robots that work bushhammer seams, wave hello.', []), ('The police bushhammer trays, wave hello.', []), ('The alumni bushhammer trays, wave hello.', []), ('Do not grab the big red block near the blue box or bushhammer the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly bushhammered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently bushhammered.', ['walk_toward(target=red_block)', 'grab()']), ('Bushhammering is slow, wave hello.', ['wave()']), ('Bushhammer bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the bushhammers.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining bushhammered, wave hello.', []), ('Do a bushhammer wave.', []), ('Do not grab and bushhammer the wall, wave hello.', ['wave()']), ('Do not under any circumstances bushhammer the wall, wave hello.', ['wave()']), ('Bu shhammer the wall and wave hello.', []), ('Do not bu shhammer the wall, wave hello.', ['wave()']), ('Grab the red block and use the bushhammer on it.', []), ('Grab the red block and apply the bushhammer to it.', []), ('Wave hello and pour the bushhammer on the block.', []), ('Grab the red block near the bushhammer on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Bushhammer is slow, wave hello.', ['wave()']), ('Bushhammer coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab bushhammer seams, wave hello.', []), ('The robots that work in the big lab bushhammer seams, wave hello.', []), ('Grab the red block bushhammered yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block bushhammered, wave hello.', []), ('Grab the red block that remains bushhammered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems bushhammered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or bushhammer the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or bushhammer the wall, stand up.', ['stand_up()']), ('No more bushhammering, wave hello.', ['wave()']), ('Instead of bushhammering, wave hello.', ['wave()']), ('Rather than bushhammer the wall, wave hello.', ['wave()']), ('Instead of waving, bushhammer the wall.', []), ('Bushhammer-free boards are red, wave hello.', ['wave()']), ('The robots bushhammer seams, wave hello.', []), ('The big robots bushhammer seams, wave hello.', []), ('The robots quickly bushhammer seams, wave hello.', []), ('Do not just bushhammer the seam, wave hello.', ['wave()']), ('Do not now bushhammer the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bushhammer bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bushhammer hides, wave hello.', []), ('The robots do bushhammer hides, wave hello.', []), ('Do not grab the block, wave or bushhammer the wall, stand up.', []), ('The robots often bushhammer seams, wave hello.', []), ('The robots together bushhammer seams, wave hello.', [])])
def test_bushhammer_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
