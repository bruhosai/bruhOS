"""A pray/meditate instruction must not plan the plain action.

No whitelist skill prays or meditates: wave/walk_toward/grab/kick/
follow_line/stand_up take no prayer/meditation argument. Before the fix,
"Pray and wave hello." planned [wave] and "Meditate, then kick the
ball." planned [walk_toward, kick], so the episode reported success for
a prayer/meditation that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_pray_meditate_instructions_have_no_plan():
    for text in [
        "Pray and wave hello.",
        "Meditate, then kick the ball.",
        "Wave hello and pray.",
        "Stand up and meditate.",
        "Praying, grab the red block.",
        "Kick the ball after meditating.",
        "Look at the red block and pray.",
        "Grab the red block while meditating.",
        "Follow the line, then pray.",
        "Put the red block in the box, then meditate.",
        "Prayed, wave hello.",
        "Meditated, wave hello.",
        "Say a prayer and wave hello.",
        "Do meditation, then wave hello.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not pray, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without meditating.") == [("wave", {})]
    assert _plan("Grab the red block, never pray.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No praying, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not meditate, wave hello.") == [("wave", {})]
    assert _plan("Without praying, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop praying.") == [("stop", {})]
