"""Extract instruction must not plan the rest and report success.

No whitelist skill can extract, so planning the rest of the instruction
would seal a successful episode for extracting that never happened. The
planner must return no plan instead, while negated ("do not extract",
"without extracting", coordinated "do not grab or extract"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
extract bin", "my red extract bin", "the freshly extracted red block") --
and passive descriptions ("the red block that was extracted", "was freshly
extracted") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Extract the juice and wave hello.', 'Extracting the juice, grab the red block.', 'Grab the red block, then extract the juice.', 'He extracts the juice, wave hello.', 'Never wave, extract the juice and grab the red block.', 'Extract the juice, then stand up.'])
def test_extract_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not extract the juice, wave hello.', ['wave()']), ('Without extracting the juice, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never extract the juice, wave hello.', ['wave()']), ('Do not ever extract the juice, wave hello.', ['wave()']), ('Cannot extract the juice, wave hello.', ['wave()']), ("Shouldn't extract the juice, wave hello.", ['wave()']), ('Do not quickly extract the juice, wave hello.', ['wave()']), ('Grab the red block near the extract bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red extract bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly extracted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new extract bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red extract bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was extracted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly extracted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or extract the juice, stand up.', ['stand_up()']), ('Grab the red block that gets extracted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or extract the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_extract():
    assert _plan('Stop extracting the juice.') == ['stop()']
