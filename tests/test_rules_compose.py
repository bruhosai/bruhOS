"""Compose instruction must not plan the rest and report success.

No whitelist skill can compose, so planning the rest of the instruction
would seal a successful episode for composing that never happened. The
planner must return no plan instead, while negated ("do not compose",
"without composing") and noun/adjective uses -- including modified ones
("the red compose bin", "the freshly composed red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Compose the song and wave hello.', 'Composing the song, grab the red block.', 'Grab the red block, then compose the song.', 'He composes the song, wave hello.', 'Never wave, compose the song and grab the red block.', 'Compose the song, then stand up.'])
def test_compose_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not compose the song, wave hello.', ['wave()']), ('Without composing the song, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never compose the song, wave hello.', ['wave()']), ('Do not ever compose the song, wave hello.', ['wave()']), ('Cannot compose the song, wave hello.', ['wave()']), ("Shouldn't compose the song, wave hello.", ['wave()']), ('Do not quickly compose the song, wave hello.', ['wave()']), ('Grab the red block near the compose bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red compose bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly composed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was composed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly composed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new compose bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_compose():
    assert _plan('Stop composing the song.') == ['stop()']
