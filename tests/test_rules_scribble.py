"""Scribble instruction must not plan the rest and report success.

No whitelist skill can scribble, so planning the rest of the instruction
would seal a successful episode for scribbling that never happened. The
planner must return no plan instead, while negated ("do not scribble",
"without scribbling", coordinated "do not grab or scribble"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
scribble bin", "my red scribble bin", "the freshly scribbled red block") --
and passive descriptions ("the red block that was scribbled", "was freshly
scribbled") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scribble the note and wave hello.', 'Scribbling the note, grab the red block.', 'Grab the red block, then scribble the note.', 'He scribbles the note, wave hello.', 'Never wave, scribble the note and grab the red block.', 'Scribble the note, then stand up.'])
def test_scribble_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scribble the note, wave hello.', ['wave()']), ('Without scribbling the note, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scribble the note, wave hello.', ['wave()']), ('Do not ever scribble the note, wave hello.', ['wave()']), ('Cannot scribble the note, wave hello.', ['wave()']), ("Shouldn't scribble the note, wave hello.", ['wave()']), ('Do not quickly scribble the note, wave hello.', ['wave()']), ('Grab the red block near the scribble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red scribble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly scribbled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new scribble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red scribble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was scribbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly scribbled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or scribble the note, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scribble():
    assert _plan('Stop scribbling the note.') == ['stop()']


def test_scribble_not_only_is_an_instruction():
    assert _plan('Not only Scribble the cabinet, also wave hello.') == []


def test_scribble_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new scribble bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now scribbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets scribbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Do not grab the big red block or scribble the thing, stand up.') == ['stand_up()']
