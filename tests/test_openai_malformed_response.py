"""Regression tests for OpenAICompatPlanner._complete() raising ValueError on malformed responses."""

from bruhos.brain.adapters.openai import OpenAICompatPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Status
from bruhos.sim.kinematic import SimBody


def test_malformed_openai_responses_raise_value_error_and_record_rejected_step():
    for body in (
        b'{"choices": []}',
        b'{"error": {"message": "rate limit"}}',
        b'{"choices": [{}]}',
        b'{"choices": [{"message": {}}]}',
    ):
        planner = OpenAICompatPlanner(api_key="EMPTY", transport=lambda u, h, b, t, _b=body: _b)
        try:
            planner.plan("wave", SimBody().observe(), [])
            raise AssertionError(f"Expected ValueError for {body!r}")
        except ValueError:
            pass
        ep = Runtime(SimBody(), planner).run("wave")
        assert len(ep.steps) == 1 and ep.steps[0].kind == "rejected"
        assert ep.steps[0].outcome["status"] == Status.REJECTED.value


if __name__ == "__main__":
    test_malformed_openai_responses_raise_value_error_and_record_rejected_step()
    print("B3_TEST_PASS")
