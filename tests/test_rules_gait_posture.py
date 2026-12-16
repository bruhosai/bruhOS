"""A gait/posture instruction must not plan the plain action.

No whitelist skill takes a gait or posture argument: walk_toward only a
target/stop distance, follow_line only a step count, kick only a foot, and
grab/wave/stand_up none. Before the fix, "Walk to the red block on tiptoe."
planned [walk_toward(red_block)] and the episode reported success for a
tiptoe walk that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_gait_posture_instructions_have_no_plan():
    for text in [
        "Walk to the red block on tiptoe.",
        "Walk to the red block tiptoeing.",
        "Grab the red block while crouching.",
        "Kick the ball while hopping.",
        "Follow the line marching.",
        "Walk to the ball crawling.",
        "Wave while kneeling.",
        "Put the red block in the box while squatting.",
        "Jump and walk to the red block.",
        "Walk to the red block on your tiptoes.",
        "Grab the block leaping.",
        "Walk to the red block galloping.",
        "Crawl to the red block and grab it.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Walk to the red block, do not hop.") == [
        ("walk_toward", {"target": "red_block"})]
    assert _plan("Walk to the red block without crawling.") == [
        ("walk_toward", {"target": "red_block"})]
    assert _plan("Walk to the red block, not on tiptoe.") == [
        ("walk_toward", {"target": "red_block"})]
    assert _plan("Do not crouch, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop hopping.") == [("stop", {})]
