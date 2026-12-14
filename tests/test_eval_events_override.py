"""A prompt must not pass by pre-seeding the world event log.

check("event:wave") reads world.events, and run_eval applied every
``world`` override with setattr — including ``events`` itself. A prompt
could therefore seed the very outcome it expects and pass with no plan
and no motion. Scene overrides (line_m, fallen, ...) stay legal.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval import run_eval


def test_preseeded_events_are_refused():
    prompts = [{"text": "Do a backflip.", "expect": ["event:wave"],
                "world": {"events": ["wave"]}}]
    with pytest.raises(ValueError, match="events"):
        run_eval(lambda: RulesPlanner(), prompts=prompts)


def test_event_check_still_passes_when_the_robot_acts():
    prompts = [{"text": "Wave hello.", "expect": ["event:wave"]}]
    report = run_eval(lambda: RulesPlanner(), prompts=prompts)
    assert report.results[0].passed


def test_scene_overrides_still_work():
    prompts = [{"text": "Stand up.", "expect": ["event:stood_up", "success"],
                "world": {"fallen": True, "fell_forward": False}}]
    report = run_eval(lambda: RulesPlanner(), prompts=prompts)
    assert report.results[0].passed
