"""canonical() must refuse integers past the JSON safe-integer range.

Python spells 2**60 exactly (1152921504606846976), but JSON has one number
type and a JS verifier parsing the trace rounds it to the nearest double
(1152921504606847000), recomputes a different step hash, and reports a
sealed, untouched trace as tampered. A body reporting a nanosecond frame
counter, or a skill outcome carrying a large integer field, triggers it.
"""

import pytest

from bruhos.schemas import Episode, Step
from bruhos.trace import canonical
from bruhos.trace.hashing import seal

MAX_SAFE = 2**53 - 1


def test_safe_boundary_and_plain_values_still_canonicalize():
    assert canonical({"v": MAX_SAFE}) == b'{"v":9007199254740991}'
    assert canonical({"v": -MAX_SAFE}) == b'{"v":-9007199254740991}'
    assert canonical({"v": 42, "ok": True, "label": "9007199254740992"}) == \
        b'{"label":"9007199254740992","ok":true,"v":42}'


@pytest.mark.parametrize("value", [MAX_SAFE + 1, -(MAX_SAFE + 1), 2**60, 10**40])
def test_unsafe_int_is_refused(value):
    with pytest.raises(ValueError, match="safe-integer"):
        canonical({"v": value})


def test_unsafe_int_nested_in_lists_and_dicts_is_refused():
    with pytest.raises(ValueError, match="safe-integer"):
        canonical({"obs": {"frame": 1_700_000_000_000_000_000}})
    with pytest.raises(ValueError, match="safe-integer"):
        canonical({"readings": [1, 2, [2**60]]})


def test_seal_refuses_episode_with_unsafe_int_outcome():
    ep = Episode(episode_id="ep-unsafe", instruction="Wave hello.", brain="rules",
                 body="sim", started_at=1.0, success=True, end_reason="completed")
    ep.steps.append(Step(
        index=0, t=0.0, call={"skill": "wave", "args": {}},
        outcome={"status": "ok", "detail": "waved", "data": {"counter": 2**60}},
        obs_before={}, obs_after={},
    ))
    with pytest.raises(ValueError, match="safe-integer"):
        seal(ep)
