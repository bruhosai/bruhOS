"""A hug/kiss instruction must not plan the plain action.

No whitelist skill hugs or kisses: wave/walk_toward/grab/kick/
follow_line/stand_up take no embrace/kiss argument. Before the fix,
"Hug the red block and wave hello." planned [wave] and "Kiss the ball,
then kick it." planned [walk_toward, kick], so the episode reported
success for a hug/kiss that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_hug_kiss_instructions_have_no_plan():
    for text in [
        "Hug the red block and wave hello.",
        "Kiss the ball, then kick it.",
        "Wave hello and hug me.",
        "Stand up and kiss the red block.",
        "Hugging the box, grab the red block.",
        "Kick the ball after kissing it.",
        "Look at the red block and hug it.",
        "Grab the red block while hugging it.",
        "Follow the line, then kiss the ball.",
        "Put the red block in the box, then hug it.",
        "Hugging, wave hello.",
        "Hugged the ball, kick it.",
        "Kissed, wave hello.",
        "Kisses, grab the red block.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not hug, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without kissing.") == [("wave", {})]
    assert _plan("Grab the red block, never kiss it.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No hugging, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not kiss, wave hello.") == [("wave", {})]
    assert _plan("Without hugging, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop hugging.") == [("stop", {})]
