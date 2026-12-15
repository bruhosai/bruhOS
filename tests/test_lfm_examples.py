import json

from bruhos.brain.adapters.lfm3_omni import EXAMPLES


def test_lfm_examples_only_target_observed_objects():
    """Few-shot plans must not teach the model to target objects absent from the observation."""
    for ask, plan in EXAMPLES:
        obs = json.loads(ask.splitlines()[0].removeprefix("Observation: "))
        names = {o["name"] for o in obs["objects"]}
        if obs.get("holding"):
            names.add(obs["holding"])
        for call in json.loads(plan)["plan"]:
            target = call["args"].get("target")
            assert target is None or target in names, (ask, plan)
