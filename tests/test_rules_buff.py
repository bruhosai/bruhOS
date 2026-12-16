"""Buff instruction must not plan the rest and report success.

No whitelist skill can buff, so planning the rest of the instruction
would seal a successful episode for buffing that never happened. The
planner must return no plan instead, while negated ("do not buff",
"without buffing", coordinated "do not grab or buff"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
buff bin", "my red buff bin", "the freshly buffed red block") --
and passive descriptions ("the red block that was buffed", "was freshly
buffed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Buff the shoes and wave hello.', 'Buffing the shoes, grab the red block.', 'Grab the red block, then buff the shoes.', 'He buffs the shoes, wave hello.', 'Never wave, buff the shoes and grab the red block.', 'Buff the shoes, then stand up.'])
def test_buff_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not buff the shoes, wave hello.', ['wave()']), ('Without buffing the shoes, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never buff the shoes, wave hello.', ['wave()']), ('Do not ever buff the shoes, wave hello.', ['wave()']), ('Cannot buff the shoes, wave hello.', ['wave()']), ("Shouldn't buff the shoes, wave hello.", ['wave()']), ('Do not quickly buff the shoes, wave hello.', ['wave()']), ('Grab the red block near the buff bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red buff bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly buffed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new buff bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red buff bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was buffed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly buffed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or buff the shoes, stand up.', ['stand_up()']), ('Grab the red block that gets buffed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or buff the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_buff():
    assert _plan('Stop buffing the shoes.') == ['stop()']
