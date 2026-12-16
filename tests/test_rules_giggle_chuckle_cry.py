"""A giggle/chuckle/cry instruction must not plan the plain action.

No whitelist skill makes a vocal/emotional sound: wave/walk_toward/
grab/kick/follow_line/stand_up take no sound argument. Before the fix,
"Giggle and wave hello." planned [wave] and the episode reported
success for a giggle that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_giggle_chuckle_cry_instructions_have_no_plan():
    for text in [
        "Giggle and wave hello.",
        "Chuckle, then walk to the red block.",
        "Wave hello and cry.",
        "Cry and wave hello.",
        "Stand up and giggle.",
        "Giggling, grab the red block.",
        "Kick the ball after chuckling.",
        "Look at the red block and cry.",
        "Grab the red block while crying.",
        "Follow the line, then giggle.",
        "Put the red block in the box, then chuckle.",
        "Chuckling, wave hello.",
        "Crying, kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not cry, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without giggling.") == [("wave", {})]
    assert _plan("Grab the red block, never chuckle.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No crying, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not giggle, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop crying.") == [("stop", {})]
