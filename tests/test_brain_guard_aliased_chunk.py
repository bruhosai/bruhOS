import time

import pytest

from bruhos.brain import IntegrationError, parse_plan


def test_aliased_nested_chunk_is_rejected_without_exponential_walk():
    chunk = [0.1]
    for _ in range(30):
        chunk = [chunk, chunk]  # one shared list nested 30 deep: 2**30 leaves if re-expanded
    start = time.monotonic()
    with pytest.raises(IntegrationError):
        parse_plan(chunk)
    assert time.monotonic() - start < 2


def test_self_referential_chunk_is_integration_error_not_recursion_error():
    chunk = [0.1]
    chunk.append(chunk)
    with pytest.raises(IntegrationError):
        parse_plan(chunk)


def test_aliased_skill_plan_still_parses():
    step = {"skill": "wave", "args": {}}
    assert [c.skill for c in parse_plan([step, step])] == ["wave", "wave"]


def test_mixed_cycle_is_not_a_chunk():
    plan = [{"skill": "wave", "args": {}}]
    plan.append(plan)
    with pytest.raises(ValueError):
        parse_plan(plan)
