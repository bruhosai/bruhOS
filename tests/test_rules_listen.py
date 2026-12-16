"""Listen instruction must not plan the rest and report success.

No whitelist skill can listen, so planning the rest of the instruction
would seal a successful episode for listening that never happened. The
planner must return no plan instead, while negated ("do not listen",
"without listening") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Listen to the music and wave hello.', 'Listening to the music, grab the red block.', 'Grab the red block, then listen to the music.', 'He listens to the music, wave hello.', 'Never wave, listen to the music and grab the red block.', 'Listen to the music, then stand up.'])
def test_listen_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not listen to the music, wave hello.', ['wave()']), ('Without listening to the music, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never listen to the music, wave hello.', ['wave()']), ('Do not ever listen to the music, wave hello.', ['wave()']), ('Cannot listen to the music, wave hello.', ['wave()']), ("Shouldn't listen to the music, wave hello.", ['wave()']), ('Do not quickly listen to the music, wave hello.', ['wave()']), ('Grab the red block near the listening post.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_listen():
    assert _plan('Stop listening to the music.') == ["stop()"]
