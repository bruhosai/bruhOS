from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim import SimBody


def _plan(text):
    return RulesPlanner().plan(text, SimBody().observe(), [])


def test_duration_wait_does_not_run_trailing_action_immediately():
    for text in [
        "Wait 5 seconds then wave hello.",
        "Wait five seconds, then wave.",
        "Pause for 2 minutes then pick up the red block.",
        "Hold still for 10 seconds then wave.",
        "Stay still for a minute then wave.",
        "Wait a minute then wave.",
    ]:
        assert _plan(text) == [], text


def test_undelayed_instructions_unchanged():
    assert [c.skill for c in _plan("Wave hello.")] == ["wave"]
    assert [c.skill for c in _plan("Pick up the red block.")] == ["walk_toward", "grab"]
    # No duration: not this guard's case.
    assert [c.skill for c in _plan("Wait for the red block then wave.")] == ["wave"]
