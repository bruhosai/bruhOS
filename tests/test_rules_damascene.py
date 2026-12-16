"""Damascene instruction must not plan the rest and report success.

No whitelist skill can damascene, so planning the rest of the instruction
would seal a successful episode for damascening that never happened. The
planner must return no plan instead, while negated ("do not damascene",
"without damascening", coordinated "do not grab or damascene"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old damascene bin", "my red damascene bin", "the freshly damascened red block") --
and passive descriptions ("the red block that was damascened", "was just
damascened", "that got damascened", "that is getting damascened") plan exactly as
before, and stop still wins. "Do not only damascene ..." stays an
instruction; "do not ever again damascene ..." does not. The noun
exemption never covers a subject verb phrase ("The robot damascenes
the blade", "The robot must damascene the blade"), while the demonstrative form
"Grab that freshly damascened red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Damascene the blade and wave hello.', 'Damascening the blade, grab the red block.', 'Grab the red block, then damascene the blade.', 'He damascenes the blade, wave hello.', 'Never wave, damascene the blade and grab the red block.', 'Damascene the blade, then stand up.'])
def test_damascene_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not damascene the blade, wave hello.', ['wave()']), ('Without damascening the blade, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never damascene the blade, wave hello.', ['wave()']), ('Do not ever damascene the blade, wave hello.', ['wave()']), ('Cannot damascene the blade, wave hello.', ['wave()']), ("Shouldn't damascene the blade, wave hello.", ['wave()']), ('Do not quickly damascene the blade, wave hello.', ['wave()']), ('Grab the red block near the damascene bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red damascene bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly damascened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old damascene bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red damascene bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was damascened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly damascened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got damascened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets damascened every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting damascened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or damascene the blade, stand up.', ['stand_up()']), ('Do not grab the big red block or damascene the blade, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_damascene():
    assert _plan('Stop damascening the blade.') == ['stop()']


def test_damascene_review_controls():
    assert _plan('Do not only damascene the blade, wave hello.') == []
    assert _plan('Do not ever again damascene the blade, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now damascened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just damascened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot damascenes the blade, wave hello.') == []
    assert _plan('The robot must damascene the blade, wave hello.') == []
    assert _plan('Grab that freshly damascened red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or damascene the wall.', []), ('Do not merely damascene the wall, wave hello.', []), ('Do not simply damascene the wall, wave hello.', []), ('Do not solely damascene the wall, wave hello.', []), ('Do not grab or damascene the wall, wave hello.', ['wave()']), ('Do not grab the big red block or damascene the wall, wave hello.', ['wave()']), ('The robots damascene seams, wave hello.', []), ('The big robots damascene seams, wave hello.', []), ('The robots quickly damascene seams, wave hello.', []), ('Do not just damascene the seam, wave hello.', ['wave()']), ('Do not now damascene the seam, wave hello.', ['wave()']), ('Grab the red block near the glass damascene bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children damascene hides, wave hello.', []), ('The robots do damascene hides, wave hello.', []), ('Do not grab the block, wave or damascene the wall, stand up.', [])])
def test_damascene_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
