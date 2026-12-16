"""Stake instruction must not plan the rest and report success.

No whitelist skill can stake, so planning the rest of the instruction
would seal a successful episode for staking that never happened. The
planner must return no plan instead, while negated ("do not stake",
"without staking", coordinated "do not grab or stake"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
stake bin", "my red stake bin", "the freshly staked red block") --
and passive descriptions ("the red block that was staked", "was just
staked", "that got staked", "that is getting staked") plan exactly as
before, and stop still wins. "Do not only stake ..." stays an
instruction; "do not ever again stake ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Stake the plant and wave hello.', 'Staking the plant, grab the red block.', 'Grab the red block, then stake the plant.', 'He stakes the plant, wave hello.', 'Never wave, stake the plant and grab the red block.', 'Stake the plant, then stand up.'])
def test_stake_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not stake the plant, wave hello.', ['wave()']), ('Without staking the plant, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never stake the plant, wave hello.', ['wave()']), ('Do not ever stake the plant, wave hello.', ['wave()']), ('Cannot stake the plant, wave hello.', ['wave()']), ("Shouldn't stake the plant, wave hello.", ['wave()']), ('Do not quickly stake the plant, wave hello.', ['wave()']), ('Grab the red block near the stake bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red stake bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly staked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new stake bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red stake bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was staked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly staked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got staked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets staked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting staked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or stake the plant, stand up.', ['stand_up()']), ('Do not grab the big red block or stake the plant, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stake():
    assert _plan('Stop staking the plant.') == ['stop()']


def test_stake_review_controls():
    assert _plan('Do not only stake the plant, wave hello.') == []
    assert _plan('Do not ever again stake the plant, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright stake bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now staked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just staked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got staked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again stake the plant, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot stakes the plant, wave hello.', []), ('The robot must stake the plant, wave hello.', []), ('My robot stakes the plant, wave hello.', []), ('Grab that freshly staked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again stake the plant, wave hello.', ['wave()']), ('Do not only stake the plant, wave hello.', []), ('Grab the red block near the big shiny new red stake bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just staked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now staked.', ['walk_toward(target=red_block)', 'grab()'])])
def test_stake_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or stake the wall.', []), ('Do not merely stake the wall, wave hello.', []), ('Do not simply stake the wall, wave hello.', []), ('Do not grab or stake the wall, wave hello.', ['wave()']), ('Do not grab the big red block or stake the wall, wave hello.', ['wave()']), ('The robots stake seams, wave hello.', []), ('The big robots stake seams, wave hello.', []), ('The robots quickly stake seams, wave hello.', []), ('Do not just stake the seam, wave hello.', ['wave()']), ('Do not now stake the seam, wave hello.', ['wave()']), ('Grab the red block near the glass stake bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_stake_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
