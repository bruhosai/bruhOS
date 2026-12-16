"""A wink/smile/grin/frown instruction must not plan the plain action.

wave is the only expressive whitelist skill and it takes no facial
argument; walk_toward/grab/kick/follow_line/stand_up cannot wink, smile,
grin, or frown either. Before the fix, "Wink and wave hello." planned
[wave] and the episode reported success for a wink that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_facial_expression_instructions_have_no_plan():
    for text in [
        "Wink and wave hello.",
        "Smile, then walk to the red block.",
        "Wave hello and grin.",
        "Frown and wave hello.",
        "Stand up and smile.",
        "Winking, grab the red block.",
        "Kick the ball after winking.",
        "Look at the red block and smile.",
        "Grab the red block while smiling.",
        "Follow the line, then grin.",
        "Put the red block in the box, then wink.",
        "Grinning, wave hello.",
        "Frowning, kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not wink, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without smiling.") == [("wave", {})]
    assert _plan("Grab the red block, never grin.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No frowning, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not smile, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop smiling.") == [("stop", {})]
