"""A shiver/tremble instruction must not plan the plain action.

No whitelist skill shivers or trembles: wave/walk_toward/grab/kick/
follow_line/stand_up take no body-motion argument. Before the fix,
"Shiver and wave hello." planned [wave] and "Tremble, then walk to the
red block." planned [walk_toward], so the episode reported success for
shivering/trembling that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_shiver_tremble_instructions_have_no_plan():
    for text in [
        "Shiver and wave hello.",
        "Tremble, then walk to the red block.",
        "Wave hello and shiver.",
        "Stand up and tremble.",
        "Shivering, grab the red block.",
        "Kick the ball after trembling.",
        "Look at the red block and shiver.",
        "Grab the red block while trembling.",
        "Follow the line, then shiver.",
        "Put the red block in the box, then tremble.",
        "Trembling, wave hello.",
        "Shivered, kick the ball.",
        "Trembled, wave hello.",
        "Shivers, grab the red block.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not shiver, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without trembling.") == [("wave", {})]
    assert _plan("Grab the red block, never shiver.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No trembling, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not tremble, wave hello.") == [("wave", {})]
    assert _plan("Without shivering, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop shivering.") == [("stop", {})]
