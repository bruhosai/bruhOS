"""A polish instruction must not plan the plain action.

No whitelist skill polishes anything: wave/walk_toward/grab/kick/
follow_line/stand_up/release take no polish argument. Before the fix,
"Polish the red block and wave hello." planned [wave] and "Polishing
the red block, grab it." planned [walk_toward, grab], so the episode
reported success for polishing that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_polish_instructions_have_no_plan():
    for text in [
        "Polish the red block and wave hello.",
        "Wave hello and polish the red block.",
        "Stand up and polish the floor.",
        "Polishing the red block, grab it.",
        "Kick the ball after polishing the floor.",
        "Look at the red block and polish it.",
        "Grab the red block while polishing it.",
        "Follow the line, then polish the floor.",
        "Put the red block in the box, then polish the floor.",
        "She polishes the red block, then wave hello.",
        "Polish the floor, then drop it.",
        "Hold the red block and polish it.",
        "Never wave, polish the red block and grab it.",
        "Without polishing first, polish the red block and wave hello.",
        "Walk to the red block and polish it.",
        "Polish the floor and kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_negated_and_noun_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not polish the red block, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without polishing anything.") == [("wave", {})]
    assert _plan("Grab the red block, never polish it.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No polishing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever polish the red block, wave hello.") == [("wave", {})]
    assert _plan("Grab the red block next to your polish.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Grab the polished red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Grab the red block next to your polishes.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]


def test_stop_still_wins():
    assert _plan("Stop polishing the floor.") == [("stop", {})]
