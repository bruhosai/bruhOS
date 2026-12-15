"""Repot instruction must not plan the rest and report success.

No whitelist skill can repot, so planning the rest of the instruction
would seal a successful episode for repotting that never happened. The
planner must return no plan instead, while negated ("do not repot",
"without repotting", coordinated "do not grab or repot"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old repot bin", "my red repot bin", "the freshly repotted red block") --
and passive descriptions ("the red block that was repotted", "was just
repotted", "that got repotted", "that is getting repotted") plan exactly as
before, and stop still wins. "Do not only repot ..." stays an
instruction; "do not ever again repot ..." does not. The noun
exemption never covers a subject verb phrase ("The robot repots
the plant", "The robot must repot the plant"), while the demonstrative form
"Grab that freshly repotted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Repot the plant and wave hello.', 'Repotting the plant, grab the red block.', 'Grab the red block, then repot the plant.', 'He repots the plant, wave hello.', 'Never wave, repot the plant and grab the red block.', 'Repot the plant, then stand up.'])
def test_repot_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not repot the plant, wave hello.', ['wave()']), ('Without repotting the plant, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never repot the plant, wave hello.', ['wave()']), ('Do not ever repot the plant, wave hello.', ['wave()']), ('Cannot repot the plant, wave hello.', ['wave()']), ("Shouldn't repot the plant, wave hello.", ['wave()']), ('Do not quickly repot the plant, wave hello.', ['wave()']), ('Grab the red block near the repot bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red repot bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly repotted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old repot bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red repot bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was repotted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly repotted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got repotted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets repotted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting repotted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or repot the plant, stand up.', ['stand_up()']), ('Do not grab the big red block or repot the plant, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_repot():
    assert _plan('Stop repotting the plant.') == ['stop()']


def test_repot_review_controls():
    assert _plan('Do not only repot the plant, wave hello.') == []
    assert _plan('Do not ever again repot the plant, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now repotted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just repotted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot repots the plant, wave hello.') == []
    assert _plan('The robot must repot the plant, wave hello.') == []
    assert _plan('Grab that freshly repotted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or repot the wall.', []), ('Do not merely repot the wall, wave hello.', []), ('Do not simply repot the wall, wave hello.', []), ('Do not grab or repot the wall, wave hello.', ['wave()']), ('Do not grab the big red block or repot the wall, wave hello.', ['wave()']), ('The robots repot seams, wave hello.', []), ('The big robots repot seams, wave hello.', []), ('The robots quickly repot seams, wave hello.', []), ('Do not just repot the seam, wave hello.', ['wave()']), ('Do not now repot the seam, wave hello.', ['wave()']), ('Grab the red block near the glass repot bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_repot_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
