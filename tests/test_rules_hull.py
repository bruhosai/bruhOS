"""Hull instruction must not plan the rest and report success.

No whitelist skill can hull, so planning the rest of the instruction
would seal a successful episode for hulling that never happened. The
planner must return no plan instead, while negated ("do not hull",
"without hulling", coordinated "do not grab or hull"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old hull bin", "my red hull bin", "the freshly hulled red block") --
and passive descriptions ("the red block that was hulled", "was just
hulled", "that got hulled", "that is getting hulled") plan exactly as
before, and stop still wins. "Do not only hull ..." stays an
instruction; "do not ever again hull ..." does not. The noun
exemption never covers a subject verb phrase ("The robot hulls
the strawberries", "The robot must hull the strawberries"), while the demonstrative form
"Grab that freshly hulled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hull the strawberries and wave hello.', 'Hulling the strawberries, grab the red block.', 'Grab the red block, then hull the strawberries.', 'He hulls the strawberries, wave hello.', 'Never wave, hull the strawberries and grab the red block.', 'Hull the strawberries, then stand up.'])
def test_hull_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hull the strawberries, wave hello.', ['wave()']), ('Without hulling the strawberries, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hull the strawberries, wave hello.', ['wave()']), ('Do not ever hull the strawberries, wave hello.', ['wave()']), ('Cannot hull the strawberries, wave hello.', ['wave()']), ("Shouldn't hull the strawberries, wave hello.", ['wave()']), ('Do not quickly hull the strawberries, wave hello.', ['wave()']), ('Grab the red block near the hull bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red hull bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly hulled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old hull bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red hull bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was hulled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly hulled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got hulled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets hulled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting hulled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or hull the strawberries, stand up.', ['stand_up()']), ('Do not grab the big red block or hull the strawberries, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hull():
    assert _plan('Stop hulling the strawberries.') == ['stop()']


def test_hull_review_controls():
    assert _plan('Do not only hull the strawberries, wave hello.') == []
    assert _plan('Do not ever again hull the strawberries, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now hulled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just hulled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot hulls the strawberries, wave hello.') == []
    assert _plan('The robot must hull the strawberries, wave hello.') == []
    assert _plan('Grab that freshly hulled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or hull the wall.', []), ('Do not merely hull the wall, wave hello.', []), ('Do not simply hull the wall, wave hello.', []), ('Do not grab or hull the wall, wave hello.', ['wave()']), ('Do not grab the big red block or hull the wall, wave hello.', ['wave()']), ('The robots hull seams, wave hello.', []), ('The big robots hull seams, wave hello.', []), ('The robots quickly hull seams, wave hello.', []), ('Do not just hull the seam, wave hello.', ['wave()']), ('Do not now hull the seam, wave hello.', ['wave()']), ('Grab the red block near the glass hull bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_hull_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
