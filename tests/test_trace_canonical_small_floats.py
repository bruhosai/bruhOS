"""canonical() must spell small floats the way JSON.stringify does.

A verifier in another language (e.g. JS) canonicalizes the parsed trace with
JSON.stringify; Python's json spells 1e-05 / 1e-07 where JS emits 0.00001 /
1e-7, so the recomputed step hash differs and a sealed trace reads TAMPERED.
"""
import pytest

from bruhos.schemas import Episode, Step
from bruhos.trace import canonical, verify_episode
from bruhos.trace.hashing import seal


@pytest.mark.parametrize("value,spelling", [
    (9.9e-5, "0.000099"),
    (1e-5, "0.00001"),
    (1.23e-6, "0.00000123"),
    (1e-6, "0.000001"),
    (-1e-5, "-0.00001"),
    (9.9e-7, "9.9e-7"),
    (1e-7, "1e-7"),
    (2.5e-8, "2.5e-8"),
    # Already JS-stable spellings stay untouched.
    (1e-4, "0.0001"),
    (0.000123, "0.000123"),
    (1e-10, "1e-10"),
    (1.0, "1.0"),
    (0.0, "0.0"),
    (42, "42"),
])
def test_canonical_small_float_spelling_matches_json_stringify(value, spelling):
    assert canonical({"offset": value}) == f'{{"offset":{spelling}}}'.encode()


def test_canonical_leaves_number_like_strings_alone():
    assert canonical({"detail": "offset 1e-05 and 2.5e-08"}) == \
        b'{"detail":"offset 1e-05 and 2.5e-08"}'


def test_episode_with_small_floats_seals_and_verifies():
    ep = Episode(episode_id="ep-small", instruction="Follow the line.", brain="rules",
                 body="sim", started_at=1.0, success=True, end_reason="completed")
    ep.steps.append(Step(
        index=0, t=0.0, call={"skill": "follow_line", "args": {}},
        outcome={"status": "ok", "detail": "end of line", "data": {}},
        obs_before={"line": {"visible": True, "offset": 1e-5}},
        obs_after={"line": {"visible": True, "offset": 2.5e-8}},
    ))
    seal(ep)
    assert verify_episode(ep)
