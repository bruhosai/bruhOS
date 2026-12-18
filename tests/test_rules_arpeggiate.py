"""Arpeggiate instruction must not plan the rest and report success.

No whitelist skill can arpeggiate, so planning the rest of the instruction
would seal a successful episode for arpeggiating that never happened. The
planner must return no plan instead, while negated ("do not arpeggiate",
"without arpeggiating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Arpeggiate the chord and wave hello.', 'Arpeggiating the chord, grab the red block.', 'Grab the red block, then arpeggiate the chord.', 'He arpeggiates the chord, wave hello.', 'Never wave, arpeggiate the chord and grab the red block.', 'Arpeggiate the chord, then stand up.', 'After you arpeggiated the chord, wave hello.'])
def test_arpeggiate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not arpeggiate the chord, wave hello.', ['wave()']), ('Without arpeggiating the chord, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never arpeggiate the chord, wave hello.', ['wave()']), ('Do not ever arpeggiate the chord, wave hello.', ['wave()']), ('Cannot arpeggiate the chord, wave hello.', ['wave()']), ("Shouldn't arpeggiate the chord, wave hello.", ['wave()']), ('Do not quickly arpeggiate the chord, wave hello.', ['wave()']), ('Grab the arpeggiated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the arpeggiate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_arpeggiate():
    assert _plan("Stop arpeggiating the chord.") == ["stop()"]
