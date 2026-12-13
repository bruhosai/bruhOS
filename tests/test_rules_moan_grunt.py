"""A moan/grunt instruction must not plan the plain action.

No whitelist skill moans or grunts: wave/walk_toward/grab/kick/
follow_line/stand_up take no moan argument. Before the fix, "Moan and
wave hello." planned [wave] and the episode reported success for a
moan that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_moan_grunt_instructions_have_no_plan():
    for text in [
        "Moan and wave hello.",
        "Grunt, then walk to the red block.",
        "Wave hello and moan.",
        "Grunt and wave hello.",
        "Stand up and moan.",
        "Moaning, grab the red block.",
        "Kick the ball after grunting.",
        "Look at the red block and grunt.",
        "Grab the red block while moaning.",
        "Follow the line, then moan.",
        "Put the red block in the box, then grunt.",
        "Grunting, wave hello.",
        "Moaned, kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not moan, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without grunting.") == [("wave", {})]
    assert _plan("Grab the red block, never grunt.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No moaning, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not grunt, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop grunting.") == [("stop", {})]
