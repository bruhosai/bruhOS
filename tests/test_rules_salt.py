"""Salt instruction must not plan the rest and report success.

No whitelist skill can salt, so planning the rest of the instruction
would seal a successful episode for salting that never happened. The
planner must return no plan instead, while negated ("do not salt",
"without salting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Salt the soup and wave hello.', 'Salting the soup, grab the red block.', 'Grab the red block, then salt the soup.', 'He salts the soup, wave hello.', 'Never wave, salt the soup and grab the red block.', 'Salt the soup, then stand up.'])
def test_salt_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not salt the soup, wave hello.', ['wave()']), ('Without salting the soup, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never salt the soup, wave hello.', ['wave()']), ('Do not ever salt the soup, wave hello.', ['wave()']), ('Cannot salt the soup, wave hello.', ['wave()']), ("Shouldn't salt the soup, wave hello.", ['wave()']), ('Do not quickly salt the soup, wave hello.', ['wave()']), ('Grab the red block near the salt.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the sea salt, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_salt():
    assert _plan('Stop salting the soup.') == ["stop()"]
