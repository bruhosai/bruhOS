"""Canonical JSON must not hash different dicts to the same bytes.

json.dumps stringifies non-string keys, so {1: "a"} and {"1": "a"} used to
canonicalize identically -- two different step bodies shared a step hash.
"""

import pytest

from bruhos.schemas import Episode, Step
from bruhos.trace.hashing import canonical, seal


@pytest.mark.parametrize("obj", [
    {1: "a"},
    {True: "a"},
    {None: "a"},
    {1.5: "a"},
    {"outer": [{2: "b"}]},
])
def test_canonical_rejects_non_string_keys(obj):
    with pytest.raises(TypeError):
        canonical(obj)


def test_canonical_string_keys_unchanged():
    assert canonical({"b": 1, "a": [2, {"c": None}]}) == b'{"a":[2,{"c":null}],"b":1}'


def test_seal_rejects_step_with_non_string_key():
    ep = Episode(episode_id="e1", instruction="Wave.", brain="rules", body="sim",
                 started_at=0.0)
    ep.steps.append(Step(index=0, t=0.0, call={"skill": "wave", "args": {}},
                         outcome={"status": "ok", "detail": "", "data": {1: "x"}},
                         obs_before={}))
    with pytest.raises(TypeError):
        seal(ep)
