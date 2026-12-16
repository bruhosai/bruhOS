"""A wring instruction must not plan the plain action.

No whitelist skill twists a held object to squeeze liquid out of it:
wave/walk_toward/grab/kick/follow_line/stand_up/release take no
twist/wring argument, and grab/hold only hold while release lets go.
Before the fix, "Wring the cloth and wave hello." planned [wave] and
"Wringing the cloth, grab the red block." planned [walk_toward, grab],
so the episode reported success for a wringing that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_wring_instructions_have_no_plan():
    for text in [
        "Wring the cloth and wave hello.",
        "Wring the cloth over the box, then wave hello.",
        "Wave hello and wring the cloth.",
        "Stand up and wring the cloth.",
        "Wringing the cloth, grab the red block.",
        "Kick the ball after wringing the cloth.",
        "Look at the red block and wring the cloth.",
        "Grab the red block while wringing the cloth.",
        "Follow the line, then wring the cloth.",
        "Put the red block in the box, then wring the cloth.",
        "Wrung the cloth, wave hello.",
        "She wrings the cloth, then wave hello.",
        "Wring the cloth, then drop it.",
        "Hold the red block and wring the cloth.",
        "Never wave, wring the cloth and grab the red block.",
        "Without wringing it first, wring the cloth and wave hello.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not wring the cloth, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without wringing the cloth.") == [("wave", {})]
    assert _plan("Grab the red block, never wring the cloth.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No wringing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever wring the cloth, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop wringing the cloth.") == [("stop", {})]
