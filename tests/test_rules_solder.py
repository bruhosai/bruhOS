"""A solder instruction must not plan the rest and report success.

No whitelist skill can solder, so planning the rest of the instruction
would seal a successful episode for soldering that never happened. The
planner must return no plan instead, while negated ("do not solder",
"without soldering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Solder the wire and wave hello.', 'Soldering the wire, grab the red block.', 'Grab the red block, then solder the wire.', 'He solders the wire, wave hello.', 'Never wave, solder the wire and grab the red block.', 'Solder the wire, then stand up.'])
def test_solder_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not solder the wire, wave hello.', ['wave()']), ('Without soldering the wire, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never solder the wire, wave hello.', ['wave()']), ('Do not ever solder the wire, wave hello.', ['wave()']), ('Cannot solder the wire, wave hello.', ['wave()']), ("Shouldn't solder the wire, wave hello.", ['wave()']), ('Do not quickly solder the wire, wave hello.', ['wave()']), ('Grab some solder wire and wave hello.', ['wave()']), ('Do not jump or solder the wire, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_solder():
    assert _plan('Stop soldering the wire.') == ["stop()"]
