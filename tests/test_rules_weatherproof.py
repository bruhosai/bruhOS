"""Weatherproof instruction must not plan the rest and report success.

No whitelist skill can weatherproof, so planning the rest of the instruction
would seal a successful episode for weatherproofing that never happened. The
planner must return no plan instead, while negated ("do not weatherproof",
"without weatherproofing", coordinated "do not grab or weatherproof"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
weatherproof bin", "my red weatherproof bin", "the freshly weatherproofed red block") --
and passive descriptions ("the red block that was weatherproofed", "was freshly
weatherproofed", "that got weatherproofed", "that is getting weatherproofed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Weatherproof the deck and wave hello.', 'Weatherproofing the deck, grab the red block.', 'Grab the red block, then weatherproof the deck.', 'He weatherproofs the deck, wave hello.', 'Never wave, weatherproof the deck and grab the red block.', 'Weatherproof the deck, then stand up.'])
def test_weatherproof_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not weatherproof the deck, wave hello.', ['wave()']), ('Without weatherproofing the deck, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never weatherproof the deck, wave hello.', ['wave()']), ('Do not ever weatherproof the deck, wave hello.', ['wave()']), ('Cannot weatherproof the deck, wave hello.', ['wave()']), ("Shouldn't weatherproof the deck, wave hello.", ['wave()']), ('Do not quickly weatherproof the deck, wave hello.', ['wave()']), ('Grab the red block near the weatherproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red weatherproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly weatherproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new weatherproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red weatherproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was weatherproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly weatherproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got weatherproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets weatherproofed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting weatherproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or weatherproof the deck, stand up.', ['stand_up()']), ('Do not grab the big red block or weatherproof the deck, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_weatherproof():
    assert _plan('Stop weatherproofing the deck.') == ['stop()']

def test_weatherproof_review_controls():
    assert _plan('Do not only weatherproof the wall, wave hello.') == []
    assert _plan('Do not ever again weatherproof the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright weatherproof bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now weatherproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just weatherproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got weatherproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Weather-proof the wall and wave hello.') == []
    assert _plan('Weather-proofing the wall, grab the red block.') == []
    assert _plan('Grab the red block that was weather-proofed.') == ['walk_toward(target=red_block)', 'grab()']
