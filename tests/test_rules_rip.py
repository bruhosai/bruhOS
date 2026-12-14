"""A rip instruction must not plan the rest and report success.

No whitelist skill rips, so "Rip the paper and wave hello." planning
[wave] would seal a successful episode for ripping that never
happened. The planner must return no plan instead, while negated
("do not rip"), noun ("a rip") and adjective ("the ripped red
block") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Rip the paper and wave hello.",
    "Ripping the paper, grab the red block.",
    "Put the red block in the box, then rip the paper.",
    "Rip up the paper and wave hello.",
    "Rip off the sticker and wave hello.",
    "He rips the paper, wave hello.",
    "Never wave, rip the paper and grab the red block.",
    "Rip the paper, then stand up.",
    "Rip the paper and kick the ball.",
    "Rip the paper and follow the line.",
])
def test_rip_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not rip the paper, wave hello.", ["wave()"]),
    ("Without ripping the paper, grab the red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Never rip the paper, wave hello.", ["wave()"]),
    ("Do not ever rip the paper, wave hello.", ["wave()"]),
    ("Look at the red block, there is a rip in it.",
     ["look_at(target=red_block)"]),
    ("Grab the ripped red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Look at the red block and count the rips.",
     ["look_at(target=red_block)"]),
    ("Put the red block in the box.",
     ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rip():
    assert _plan("Stop ripping.") == ["stop()"]
