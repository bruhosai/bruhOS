"""A blink/sneeze/cough/yawn instruction must not plan the plain action.

No whitelist skill blinks or makes a bodily reflex: there is no eye/face
skill (look_at only turns toward a target) and wave/walk_toward/grab/
kick/follow_line/stand_up take no reflex argument. Before the fix,
"Blink and wave hello." planned [wave] and the episode reported success
for a blink that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_bodily_reflex_instructions_have_no_plan():
    for text in [
        "Blink and wave hello.",
        "Sneeze, then walk to the red block.",
        "Wave hello and cough.",
        "Yawn and wave hello.",
        "Stand up and blink.",
        "Blinking, grab the red block.",
        "Kick the ball after sneezing.",
        "Look at the red block and cough.",
        "Grab the red block while yawning.",
        "Follow the line, then sneeze.",
        "Put the red block in the box, then yawn.",
        "Coughing, wave hello.",
        "Yawning, kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not blink, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without yawning.") == [("wave", {})]
    assert _plan("Grab the red block, never cough.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No sneezing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not yawn, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop coughing.") == [("stop", {})]
