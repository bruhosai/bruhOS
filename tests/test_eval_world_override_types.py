"""Wrong-typed eval world overrides must be refused before any episode runs.

Overrides are applied with ``setattr``, so a quoted ``fallen = "false"`` in a
prompt file is a truthy string -- the robot starts fallen in a prompt that
meant upright, and the fall/recovery counts are credited for a scenario that
was never set up -- while a quoted ``line_m = "0.6"`` only crashes inside
``observe()`` mid-eval.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval import run_eval


def _no_brain():
    pytest.fail("no episode may run when a world override is wrong-typed")


@pytest.mark.parametrize("world", [
    {"fallen": "false"},
    {"fell_forward": "false"},
    {"line_m": "0.6"},
    {"line_m": -0.1},
    {"heading_deg": float("nan")},
    {"x": "0.5"},
])
def test_wrong_typed_world_override_is_refused_before_any_episode(world):
    with pytest.raises(ValueError, match="world override"):
        run_eval(_no_brain, prompts=[{"text": "Wave hello.", "expect": ["success"], "world": world}])


def test_typed_world_overrides_still_run():
    report = run_eval(RulesPlanner, prompts=[
        {"text": "Stand up.", "expect": ["event:stood_up", "success"],
         "world": {"fallen": True, "fell_forward": False}},
    ])
    assert report.results[0].passed
