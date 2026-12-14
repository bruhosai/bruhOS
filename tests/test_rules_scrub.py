"""A scrub instruction must not plan the plain action.

No whitelist skill scrubs or cleans a surface: wave/walk_toward/grab/
kick/follow_line/stand_up/release take no scrub argument. Before the
fix, "Scrub the red block and wave hello." planned [wave] and
"Scrubbing the floor, grab the red block." planned
[walk_toward, grab], so the episode reported success for scrubbing
that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_scrub_instructions_have_no_plan():
    for text in [
        "Scrub the red block and wave hello.",
        "Wave hello and scrub the red block.",
        "Stand up and scrub the floor.",
        "Scrubbing the floor, grab the red block.",
        "Kick the ball after scrubbing the floor.",
        "Look at the red block and scrub it.",
        "Grab the red block while scrubbing it.",
        "Follow the line, then scrub the floor.",
        "Put the red block in the box, then scrub it.",
        "She scrubs the red block, then wave hello.",
        "Scrub the red block, then drop it.",
        "Hold the red block and scrub it.",
        "Never wave, scrub the red block and grab it.",
        "Without scrubbing first, scrub the red block and wave hello.",
        "Walk to the red block and scrub it.",
        "Scrub the ball and kick it.",
    ]:
        assert _plan(text) == [], text


def test_plain_negated_and_noun_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not scrub the red block, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without scrubbing anything.") == [("wave", {})]
    assert _plan("Grab the red block, never scrub it.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No scrubbing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever scrub the floor, wave hello.") == [("wave", {})]
    assert _plan("Wave hello in your scrubs.") == [("wave", {})]
    assert _plan("Grab the scrubbed red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]


def test_stop_still_wins():
    assert _plan("Stop scrubbing the floor.") == [("stop", {})]
