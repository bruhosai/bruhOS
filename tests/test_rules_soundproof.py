"""Soundproof instruction must not plan the rest and report success.

No whitelist skill can soundproof, so planning the rest of the instruction
would seal a successful episode for soundproofing that never happened. The
planner must return no plan instead, while negated ("do not soundproof",
"without soundproofing", coordinated "do not grab or soundproof"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
soundproof bin", "my red soundproof bin", "the freshly soundproofed red block") --
and passive descriptions ("the red block that was soundproofed", "was freshly
soundproofed", "that got soundproofed", "that is getting soundproofed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Soundproof the room and wave hello.', 'Soundproofing the room, grab the red block.', 'Grab the red block, then soundproof the room.', 'He soundproofs the room, wave hello.', 'Never wave, soundproof the room and grab the red block.', 'Soundproof the room, then stand up.'])
def test_soundproof_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not soundproof the room, wave hello.', ['wave()']), ('Without soundproofing the room, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never soundproof the room, wave hello.', ['wave()']), ('Do not ever soundproof the room, wave hello.', ['wave()']), ('Cannot soundproof the room, wave hello.', ['wave()']), ("Shouldn't soundproof the room, wave hello.", ['wave()']), ('Do not quickly soundproof the room, wave hello.', ['wave()']), ('Grab the red block near the soundproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red soundproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly soundproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new soundproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red soundproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was soundproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly soundproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got soundproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets soundproofed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting soundproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or soundproof the room, stand up.', ['stand_up()']), ('Do not grab the big red block or soundproof the room, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_soundproof():
    assert _plan('Stop soundproofing the room.') == ['stop()']

def test_soundproof_review_controls():
    assert _plan('Do not only soundproof the wall, wave hello.') == []
    assert _plan('Do not ever again soundproof the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright soundproof bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now soundproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just soundproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got soundproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Sound-proof the wall and wave hello.') == []
    assert _plan('Sound-proofing the wall, grab the red block.') == []
    assert _plan('Grab the red block that was sound-proofed.') == ['walk_toward(target=red_block)', 'grab()']
