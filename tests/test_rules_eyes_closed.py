"""An eyes-closed/blindfolded condition must not plan the plain action.

No whitelist skill can close the robot's eyes or wear a blindfold, and the
perception-driven skills need the camera. Before the fix, "Walk to the red
block with your eyes closed." planned [walk_toward(red_block)] and the
episode reported success while driving blind.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_eyes_closed_instructions_have_no_plan():
    for text in [
        "Walk to the red block with your eyes closed.",
        "Grab the red block with your eyes shut.",
        "Kick the ball blindfolded.",
        "Follow the line with your eyes closed.",
        "Wave with your eyes closed.",
        "Put the red block in the box with your eyes closed.",
        "Close your eyes and walk to the red block.",
        "Walk to the red block without looking.",
        "Keep your eyes closed and wave.",
        "Walk to the ball wearing a blindfold.",
        "Stand up with your eyes covered.",
        "Grab the block without seeing it.",
        "Shut your eyes and kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Walk to the red block with your eyes open.") == [
        ("walk_toward", {"target": "red_block"})]
    assert _plan("Do not close your eyes, walk to the red block.") == [
        ("walk_toward", {"target": "red_block"})]
    assert _plan("Walk to the red block, not blindfolded.") == [
        ("walk_toward", {"target": "red_block"})]
    assert _plan("Walk to the red block without a blindfold.") == [
        ("walk_toward", {"target": "red_block"})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop with your eyes closed.") == [("stop", {})]
