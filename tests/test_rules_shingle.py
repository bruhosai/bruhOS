"""Shingle instruction must not plan the rest and report success.

No whitelist skill can shingle, so planning the rest of the instruction
would seal a successful episode for shingling that never happened. The
planner must return no plan instead, while negated ("do not shingle",
"without shingling", coordinated "do not grab or shingle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
shingle bin", "my red shingle bin", "the freshly shingled red block") --
and passive descriptions ("the red block that was shingled", "was freshly
shingled") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shingle the roof and wave hello.', 'Shingling the roof, grab the red block.', 'Grab the red block, then shingle the roof.', 'He shingles the roof, wave hello.', 'Never wave, shingle the roof and grab the red block.', 'Shingle the roof, then stand up.'])
def test_shingle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shingle the roof, wave hello.', ['wave()']), ('Without shingling the roof, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shingle the roof, wave hello.', ['wave()']), ('Do not ever shingle the roof, wave hello.', ['wave()']), ('Cannot shingle the roof, wave hello.', ['wave()']), ("Shouldn't shingle the roof, wave hello.", ['wave()']), ('Do not quickly shingle the roof, wave hello.', ['wave()']), ('Grab the red block near the shingle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shingle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly shingled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new shingle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red shingle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was shingled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly shingled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or shingle the roof, stand up.', ['stand_up()']), ('Do not grab the big red block or shingle the roof, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shingle():
    assert _plan('Stop shingling the roof.') == ['stop()']


def test_shingle_not_only_is_an_instruction():
    assert _plan('Not only Shingle the cabinet, also wave hello.') == []


def test_shingle_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new shingle bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now shingled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets shingled.') == ['walk_toward(target=red_block)', 'grab()']
