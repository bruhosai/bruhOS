"""Heat instruction must not plan the rest and report success.

No whitelist skill can heat, so planning the rest of the instruction
would seal a successful episode for heating that never happened. The
planner must return no plan instead, while negated ("do not heat",
"without heating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Heat the soup and wave hello.', 'Heating the soup, grab the red block.', 'Grab the red block, then heat the soup.', 'He heats the soup, wave hello.', 'Never wave, heat the soup and grab the red block.', 'Heat the soup, then stand up.'])
def test_heat_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not heat the soup, wave hello.', ['wave()']), ('Without heating the soup, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never heat the soup, wave hello.', ['wave()']), ('Do not ever heat the soup, wave hello.', ['wave()']), ('Cannot heat the soup, wave hello.', ['wave()']), ("Shouldn't heat the soup, wave hello.", ['wave()']), ('Do not quickly heat the soup, wave hello.', ['wave()']), ('Grab the red block near the heat lamp.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_heat():
    assert _plan('Stop heating the soup.') == ["stop()"]
