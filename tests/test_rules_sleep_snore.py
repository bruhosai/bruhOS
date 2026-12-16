"""A sleep/snore instruction must not plan the plain action.

No whitelist skill sleeps or snores: wave/walk_toward/grab/kick/
follow_line/stand_up take no sleep argument. Before the fix, "Sleep and
wave hello." planned [wave] and the episode reported success for sleep
that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_sleep_snore_instructions_have_no_plan():
    for text in [
        "Sleep and wave hello.",
        "Snore, then walk to the red block.",
        "Wave hello and sleep.",
        "Snore and wave hello.",
        "Stand up and sleep.",
        "Sleeping, grab the red block.",
        "Kick the ball after snoring.",
        "Look at the red block and snore.",
        "Grab the red block while asleep.",
        "Follow the line, then sleep.",
        "Put the red block in the box, then snore.",
        "Snoring, wave hello.",
        "Slept, kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not sleep, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without snoring.") == [("wave", {})]
    assert _plan("Grab the red block, never sleep.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No snoring, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not snore, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop snoring.") == [("stop", {})]
