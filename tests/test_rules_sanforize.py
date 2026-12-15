"""Sanforize instruction must not plan the rest and report success.

No whitelist skill can sanforize, so planning the rest of the instruction
would seal a successful episode for sanforizing that never happened. The
planner must return no plan instead, while negated ("do not sanforize",
"without sanforizing", coordinated "do not grab or sanforize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sanforize bin", "my red sanforize bin", "the freshly sanforized red block") --
and passive descriptions ("the red block that was sanforized", "was just
sanforized", "that got sanforized", "that is getting sanforized") plan exactly as
before, and stop still wins. "Do not only sanforize ..." stays an
instruction; "do not ever again sanforize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sanforizes
the cloth", "The robot must sanforize the cloth"), while the demonstrative form
"Grab that freshly sanforized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sanforize the cloth and wave hello.', 'Sanforizing the cloth, grab the red block.', 'Grab the red block, then sanforize the cloth.', 'He sanforizes the cloth, wave hello.', 'Never wave, sanforize the cloth and grab the red block.', 'Sanforize the cloth, then stand up.'])
def test_sanforize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sanforize the cloth, wave hello.', ['wave()']), ('Without sanforizing the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sanforize the cloth, wave hello.', ['wave()']), ('Do not ever sanforize the cloth, wave hello.', ['wave()']), ('Cannot sanforize the cloth, wave hello.', ['wave()']), ("Shouldn't sanforize the cloth, wave hello.", ['wave()']), ('Do not quickly sanforize the cloth, wave hello.', ['wave()']), ('Grab the red block near the sanforize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sanforize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sanforized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sanforize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sanforize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sanforized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sanforized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sanforized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sanforized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sanforized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sanforize the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or sanforize the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sanforize():
    assert _plan('Stop sanforizing the cloth.') == ['stop()']


def test_sanforize_review_controls():
    assert _plan('Do not only sanforize the cloth, wave hello.') == []
    assert _plan('Do not ever again sanforize the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sanforized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sanforized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sanforizes the cloth, wave hello.') == []
    assert _plan('The robot must sanforize the cloth, wave hello.') == []
    assert _plan('Grab that freshly sanforized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sanforize the wall.', []), ('Do not merely sanforize the wall, wave hello.', []), ('Do not simply sanforize the wall, wave hello.', []), ('Do not grab or sanforize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sanforize the wall, wave hello.', ['wave()']), ('The robots sanforize seams, wave hello.', []), ('The big robots sanforize seams, wave hello.', []), ('The robots quickly sanforize seams, wave hello.', []), ('Do not just sanforize the seam, wave hello.', ['wave()']), ('Do not now sanforize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sanforize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sanforize hides, wave hello.', []), ('The robots do sanforize hides, wave hello.', []), ('Do not grab the block, wave or sanforize the wall, stand up.', [])])
def test_sanforize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
