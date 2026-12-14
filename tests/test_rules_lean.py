"""A lean instruction must not plan the plain action.

No whitelist skill tilts the torso: wave/walk_toward/grab/kick/
follow_line/stand_up/release take no lean argument, and stand_up only
recovers to upright. Before the fix, "Lean forward and wave hello."
planned [wave] and "Leaning over the box, grab the red block."
planned [walk_toward, grab], so the episode reported success for a
lean that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_lean_instructions_have_no_plan():
    for text in [
        "Lean forward and wave hello.",
        "Lean back, then wave hello.",
        "Wave hello and lean to the left.",
        "Stand up and lean forward.",
        "Leaning over the box, grab the red block.",
        "Kick the ball after leaning forward.",
        "Look at the red block and lean toward it.",
        "Grab the red block while leaning forward.",
        "Follow the line, then lean back.",
        "Put the red block in the box, then lean forward.",
        "Leaned forward, wave hello.",
        "She leans forward, then wave hello.",
        "Lean forward, then drop it.",
        "Hold the red block and lean back.",
        "Never wave, lean forward and grab the red block.",
        "Without leaning first, lean forward and wave hello.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not lean forward, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without leaning forward.") == [("wave", {})]
    assert _plan("Grab the red block, never lean forward.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No leaning, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever lean forward, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop leaning forward.") == [("stop", {})]
