"""Rehearse instruction must not plan the rest and report success.

No whitelist skill can rehearse, so planning the rest of the instruction
would seal a successful episode for rehearsing that never happened. The
planner must return no plan instead, while negated ("do not rehearse",
"without rehearsing") and noun/adjective uses -- including modified ones
("the red rehearse bin", "the freshly rehearsed red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rehearse the play and wave hello.', 'Rehearsing the play, grab the red block.', 'Grab the red block, then rehearse the play.', 'He rehearses the play, wave hello.', 'Never wave, rehearse the play and grab the red block.', 'Rehearse the play, then stand up.'])
def test_rehearse_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rehearse the play, wave hello.', ['wave()']), ('Without rehearsing the play, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rehearse the play, wave hello.', ['wave()']), ('Do not ever rehearse the play, wave hello.', ['wave()']), ('Cannot rehearse the play, wave hello.', ['wave()']), ("Shouldn't rehearse the play, wave hello.", ['wave()']), ('Do not quickly rehearse the play, wave hello.', ['wave()']), ('Grab the red block near the rehearse bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red rehearse bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly rehearsed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was rehearsed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly rehearsed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new rehearse bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rehearse():
    assert _plan('Stop rehearsing the play.') == ['stop()']
