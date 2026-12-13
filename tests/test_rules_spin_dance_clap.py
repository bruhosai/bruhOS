"""A spin/twirl/dance/clap instruction must not plan the plain action.

No whitelist skill can express spinning, twirling, dancing, or clapping:
walk_toward only a target/stop distance, follow_line only a step count,
kick only a foot, and grab/wave/stand_up none. Before the fix, "Spin around
and wave hello." planned [wave] and the episode reported success for a spin
that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_spin_dance_clap_instructions_have_no_plan():
    for text in [
        "Spin around and wave hello.",
        "Wave while spinning.",
        "Twirl then walk to the red block.",
        "Dance and then grab the red block.",
        "Wave while dancing.",
        "Clap your hands and wave hello.",
        "Kick the ball while clapping.",
        "Follow the line dancing.",
        "Put the red block in the box after you spin.",
        "Grab the red block, then twirl.",
        "Walk to the ball and dance.",
        "Spin and kick the ball.",
        "Clap and follow the line.",
    ]:
        assert _plan(text) == [], text


def test_plain_negated_and_descriptor_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Walk to the red block, do not spin.") == [
        ("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello without dancing.") == [("wave", {})]
    assert _plan("Grab the red block, never clap.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not twirl, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    # A spinning object being named is a descriptor, not a command to spin.
    assert _plan("Grab the spinning red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Walk to the spinning ball.") == [("walk_toward", {"target": "ball"})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop spinning.") == [("stop", {})]
