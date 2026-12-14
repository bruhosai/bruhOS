"""A fly instruction must not plan the plain action.

No whitelist skill flies: wave/walk_toward/grab/kick/follow_line/
stand_up/release take no fly argument. Before the fix, "Fly to the
red block and wave hello." planned [wave] and "Flying to the red
block, grab it." planned [walk_toward, grab], so the episode reported
success for flying that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_fly_instructions_have_no_plan():
    for text in [
        "Fly to the red block and wave hello.",
        "Wave hello and fly to the red block.",
        "Stand up and fly over the line.",
        "Flying to the red block, grab it.",
        "Kick the ball after flying over the line.",
        "Look at the red block and fly to it.",
        "Grab the red block while flying.",
        "Follow the line, then fly home.",
        "Put the red block in the box, then fly home.",
        "She flies to the red block, then wave hello.",
        "Fly home, then drop it.",
        "Hold the red block and fly.",
        "Never wave, fly to the red block and grab it.",
        "Without flying first, fly to the red block and wave hello.",
        "Walk to the red block and fly home.",
        "Fly over the line and kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_negated_and_noun_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not fly, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without flying.") == [("wave", {})]
    assert _plan("Grab the red block, never fly.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No flying, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever fly, wave hello.") == [("wave", {})]
    assert _plan("Grab the red block next to your fly.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Grab the red block next to the flies.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Grab the flying red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Grab the red block next to the fly swatter.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]


def test_stop_still_wins():
    assert _plan("Stop flying.") == [("stop", {})]
