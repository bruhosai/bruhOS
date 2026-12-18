"""LFM few-shot examples must only demonstrate skills in the episode catalog.

The constrained-decoding schema and the system prompt are both built from the
catalog passed to ``plan()``, but the worked examples were inserted verbatim.
With a restricted catalog (say a skillpack without ``grab``/``kick``) the
examples still taught the model to emit those calls; with ``constrain=False``
nothing stops it copying them, and ``validate()`` then rejects the whole plan.
"""

import json

from bruhos.brain.adapters.lfm3_omni import LFM3OmniPlanner
from bruhos.schemas import Observation
from bruhos.skills import CATALOG


def _assistant_plans(catalog):
    msgs = LFM3OmniPlanner().messages("Wave hello.", Observation(t=0.0, frame=0), catalog)
    return [json.loads(m["content"])["plan"] for m in msgs if m["role"] == "assistant"]


def test_examples_never_demonstrate_skills_outside_the_catalog():
    plans = _assistant_plans([{"skill": "wave", "args": {}}])
    demonstrated = {call["skill"] for plan in plans for call in plan}
    assert demonstrated <= {"wave"}
    # The no-plan example ("Sing a song." -> empty plan) demonstrates no skill
    # at all, so it stays: refusing out-of-scope instructions is still taught.
    assert [] in plans


def test_full_catalog_keeps_every_example():
    plans = _assistant_plans(CATALOG)
    assert len(plans) == 5
    assert [call["skill"] for call in plans[0]] == [
        "detect", "walk_toward", "grab", "walk_toward", "release",
    ]
