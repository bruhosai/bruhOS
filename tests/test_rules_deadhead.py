"""Deadhead instruction must not plan the rest and report success.

No whitelist skill can deadhead, so planning the rest of the instruction
would seal a successful episode for deadheading that never happened. The
planner must return no plan instead, while negated ("do not deadhead",
"without deadheading", coordinated "do not grab or deadhead"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
deadhead bin", "my red deadhead bin", "the freshly deadheaded red block") --
and passive descriptions ("the red block that was deadheaded", "was freshly
deadheaded", "that got deadheaded", "that is getting deadheaded") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Deadhead the roses and wave hello.', 'Deadheading the roses, grab the red block.', 'Grab the red block, then deadhead the roses.', 'He deadheads the roses, wave hello.', 'Never wave, deadhead the roses and grab the red block.', 'Deadhead the roses, then stand up.'])
def test_deadhead_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not deadhead the roses, wave hello.', ['wave()']), ('Without deadheading the roses, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never deadhead the roses, wave hello.', ['wave()']), ('Do not ever deadhead the roses, wave hello.', ['wave()']), ('Cannot deadhead the roses, wave hello.', ['wave()']), ("Shouldn't deadhead the roses, wave hello.", ['wave()']), ('Do not quickly deadhead the roses, wave hello.', ['wave()']), ('Grab the red block near the deadhead bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red deadhead bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly deadheaded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new deadhead bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red deadhead bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was deadheaded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly deadheaded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got deadheaded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets deadheaded every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting deadheaded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or deadhead the roses, stand up.', ['stand_up()']), ('Do not grab the big red block or deadhead the roses, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_deadhead():
    assert _plan('Stop deadheading the roses.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot deadheads the roses, wave hello.', []), ('The robot must deadhead the roses, wave hello.', []), ('My robot deadheads the roses, wave hello.', []), ('Grab that freshly deadheaded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again deadhead the roses, wave hello.', ['wave()']), ('Do not only deadhead the roses, wave hello.', []), ('Grab the red block near the big shiny new red deadhead bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just deadheaded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now deadheaded.', ['walk_toward(target=red_block)', 'grab()'])])
def test_deadhead_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
