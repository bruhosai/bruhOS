"""A balance/circle instruction must not plan the plain action.

No whitelist skill can express balancing or a circular path: walk_toward
only a target/stop distance, follow_line only a step count, kick only a
foot, and grab/wave/stand_up none. Before the fix, "Balance on one leg
and wave hello." planned [wave] and the episode reported success for a
balance that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_balance_circle_instructions_have_no_plan():
    for text in [
        "Balance on one leg and wave hello.",
        "Wave while balancing on one foot.",
        "Stand on one leg and grab the red block.",
        "Walk to the red block balancing on your left leg.",
        "Kick the ball while balancing.",
        "Follow the line in a circle.",
        "Walk in a circle to the red block.",
        "Walk around in circles then grab the red block.",
        "Go to the red block in a circular path.",
        "Circle around the red block and wave hello.",
        "Grab the red block, then circle the box.",
        "Walk to the ball on one foot.",
        "Put the red block in the box while balancing.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Walk to the red block, do not balance.") == [
        ("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello without balancing.") == [("wave", {})]
    assert _plan("Grab the red block, never walk in a circle.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not circle the box, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop balancing.") == [("stop", {})]
