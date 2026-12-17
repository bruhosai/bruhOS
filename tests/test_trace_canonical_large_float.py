"""canonical() must spell large floats the way JSON.stringify does.

Python's json switches to exponent spelling at 1e16 (``1e+20``), while
ECMAScript keeps fixed notation below 1e21 (``100000000000000000000``).
A verifier in JS canonicalizing the parsed trace therefore recomputes a
different step hash for any value in [1e16, 1e21) — e.g. a skill arg or
outcome field carrying a large magnitude — and a sealed trace reads as
tampered.
"""

import pytest

from bruhos.schemas import Episode, Step
from bruhos.trace import canonical, verify_episode
from bruhos.trace.hashing import seal


@pytest.mark.parametrize("value,spelling", [
    (1e16, "10000000000000000"),
    (1e20, "100000000000000000000"),
    (-1.5e20, "-150000000000000000000"),
    (1.2345678901234568e20, "123456789012345680000"),
    # Already JS-stable spellings stay untouched.
    (1e21, "1e+21"),
    (1.5, "1.5"),
    (42, "42"),
])
def test_canonical_large_float_spelling_matches_json_stringify(value, spelling):
    assert canonical({"value": value}) == f'{{"value":{spelling}}}'.encode()


def test_canonical_normalizes_nested_large_floats_and_leaves_strings_alone():
    assert canonical({"a": [1e20], "detail": "offset 1e+20"}) == \
        b'{"a":[100000000000000000000],"detail":"offset 1e+20"}'


def test_episode_with_large_float_seals_and_verifies():
    ep = Episode(episode_id="ep-large", instruction="Wave hello.", brain="rules",
                 body="sim", started_at=1.0, success=True, end_reason="completed")
    ep.steps.append(Step(
        index=0, t=0.0, call={"skill": "wave", "args": {}},
        outcome={"status": "ok", "detail": "waved", "data": {"reading": 1e20}},
        obs_before={}, obs_after={},
    ))
    seal(ep)
    assert verify_episode(ep)
