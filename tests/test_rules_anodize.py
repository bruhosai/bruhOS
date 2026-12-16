"""Anodize instruction must not plan the rest and report success.

No whitelist skill can anodize, so planning the rest of the instruction
would seal a successful episode for anodizing that never happened. The
planner must return no plan instead, while negated ("do not anodize",
"without anodizing", coordinated "do not grab or anodize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
anodize bin", "my red anodize bin", "the freshly anodized red block") --
and passive descriptions ("the red block that was anodized", "was freshly
anodized", "that got anodized", "that is getting anodized") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Anodize the metal and wave hello.', 'Anodizing the metal, grab the red block.', 'Grab the red block, then anodize the metal.', 'He anodizes the metal, wave hello.', 'Never wave, anodize the metal and grab the red block.', 'Anodize the metal, then stand up.'])
def test_anodize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not anodize the metal, wave hello.', ['wave()']), ('Without anodizing the metal, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never anodize the metal, wave hello.', ['wave()']), ('Do not ever anodize the metal, wave hello.', ['wave()']), ('Cannot anodize the metal, wave hello.', ['wave()']), ("Shouldn't anodize the metal, wave hello.", ['wave()']), ('Do not quickly anodize the metal, wave hello.', ['wave()']), ('Grab the red block near the anodize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red anodize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly anodized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new anodize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red anodize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was anodized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly anodized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got anodized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets anodized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting anodized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or anodize the metal, stand up.', ['stand_up()']), ('Do not grab the big red block or anodize the metal, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_anodize():
    assert _plan('Stop anodizing the metal.') == ['stop()']

def test_anodize_review_controls():
    assert _plan('Do not only anodize the wall, wave hello.') == []
    assert _plan('Do not ever again anodize the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright anodize bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now anodized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just anodized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got anodized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Anodise the panel and wave hello.') == []
    assert _plan('Anodising the panel, grab the red block.') == []
    assert _plan('Grab the red block that was anodised.') == ['walk_toward(target=red_block)', 'grab()']
