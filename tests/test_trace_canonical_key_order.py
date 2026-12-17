"""canonical() must order object keys the way a JS canonicalizer does.

JavaScript's default string sort compares UTF-16 code units: an astral
key such as U+10000 (surrogates D800 DC00) sorts before the BMP key
U+E000. Python's ``sort_keys`` compares code points and emits U+E000
first, so a JS verifier canonicalizing the same parsed trace recomputed
a different step hash and a sealed trace read as tampered.
"""

import pytest

from bruhos.schemas import Episode, Step
from bruhos.trace import canonical, verify_episode
from bruhos.trace.hashing import seal

ASTRAL = "\U00010000"
PRIVATE_USE = "\ue000"


def test_astral_key_sorts_before_high_bmp_key_like_javascript():
    assert canonical({PRIVATE_USE: 2, ASTRAL: 1}) == \
        ('{"' + ASTRAL + '":1,"' + PRIVATE_USE + '":2}').encode()
    assert canonical({PRIVATE_USE: 2, "\U0001f600": 1}) == \
        ('{"\U0001f600":1,"' + PRIVATE_USE + '":2}').encode()


def test_nested_keys_use_the_same_order():
    value = {"outer": [{PRIVATE_USE: 2, ASTRAL: 1}]}
    assert canonical(value) == \
        ('{"outer":[{"' + ASTRAL + '":1,"' + PRIVATE_USE + '":2}]}').encode()


def test_ascii_and_bmp_key_order_is_unchanged():
    assert canonical({"b": 1, "a": 2}) == b'{"a":2,"b":1}'
    assert canonical({"é": 1, "z": 2}) == '{"z":2,"é":1}'.encode()
    assert canonical({2: "b", 1: "a"}) == b'{"1":"a","2":"b"}'


def test_shared_subdicts_still_canonicalize_and_cycles_still_refuse():
    shared = {"b": 1, "a": 2}
    assert canonical({"x": shared, "y": shared}) == \
        b'{"x":{"a":2,"b":1},"y":{"a":2,"b":1}}'
    cyclic: dict = {}
    cyclic["self"] = cyclic
    with pytest.raises(ValueError):
        canonical(cyclic)


def test_episode_with_astral_outcome_keys_seals_and_verifies():
    ep = Episode(episode_id="ep-key-order", instruction="Wave hello.",
                 brain="rules", body="sim", started_at=1.0,
                 success=True, end_reason="completed")
    ep.steps.append(Step(
        index=0, t=0.0, call={"skill": "wave", "args": {}},
        outcome={"status": "ok", "detail": "waved",
                 "data": {PRIVATE_USE: 2, ASTRAL: 1}},
        obs_before={}, obs_after={},
    ))
    seal(ep)
    assert verify_episode(ep)
    body = canonical(ep.steps[0].body())
    assert body.index(ASTRAL.encode()) < body.index(PRIVATE_USE.encode())
