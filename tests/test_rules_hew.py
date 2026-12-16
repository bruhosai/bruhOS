"""Hew instruction must not plan the rest and report success.

No whitelist skill can hew, so planning the rest of the instruction
would seal a successful episode for hewing that never happened. The
planner must return no plan instead, while negated ("do not hew",
"without hewing", coordinated "do not grab or hew"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old hew bin", "my red hew bin", "the freshly hewn red block") --
and passive descriptions ("the red block that was hewn", "was just
hewn", "that got hewn", "that is getting hewn") plan exactly as
before, and stop still wins. "Do not only hew ..." stays an
instruction; "do not ever again hew ..." does not. The noun
exemption never covers a subject verb phrase ("The robot hews
the timber", "The robot must hew the timber"), while the demonstrative form
"Grab that freshly hewn red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hew the timber and wave hello.', 'Hewing the timber, grab the red block.', 'Grab the red block, then hew the timber.', 'He hews the timber, wave hello.', 'Never wave, hew the timber and grab the red block.', 'Hew the timber, then stand up.', 'After you hewed the timber, wave hello.'])
def test_hew_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hew the timber, wave hello.', ['wave()']), ('Without hewing the timber, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hew the timber, wave hello.', ['wave()']), ('Do not ever hew the timber, wave hello.', ['wave()']), ('Cannot hew the timber, wave hello.', ['wave()']), ("Shouldn't hew the timber, wave hello.", ['wave()']), ('Do not quickly hew the timber, wave hello.', ['wave()']), ('Grab the red block near the hew bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red hew bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly hewn red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old hew bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red hew bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was hewn.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly hewn.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got hewn.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets hewn every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting hewn.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or hew the timber, stand up.', ['stand_up()']), ('Do not grab the big red block or hew the timber, stand up.', ['stand_up()']), ('Grab the red block that was hewed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly hewed red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hew():
    assert _plan('Stop hewing the timber.') == ['stop()']


def test_hew_review_controls():
    assert _plan('Do not only hew the timber, wave hello.') == []
    assert _plan('Do not ever again hew the timber, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now hewn.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just hewn.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot hews the timber, wave hello.') == []
    assert _plan('The robot must hew the timber, wave hello.') == []
    assert _plan('Grab that freshly hewn red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or hew the wall.', []), ('Do not merely hew the wall, wave hello.', []), ('Do not simply hew the wall, wave hello.', []), ('Do not grab or hew the wall, wave hello.', ['wave()']), ('Do not grab the big red block or hew the wall, wave hello.', ['wave()']), ('The robots hew seams, wave hello.', []), ('The big robots hew seams, wave hello.', []), ('The robots quickly hew seams, wave hello.', []), ('Do not just hew the seam, wave hello.', ['wave()']), ('Do not now hew the seam, wave hello.', ['wave()']), ('Grab the red block near the glass hew bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_hew_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
