"""OpenAI-compatible servers may return message content as text parts.

The chat-completions response ``message.content`` is a plain string from
OpenAI itself, but OpenAI-compatible servers (the planner explicitly targets
vLLM, llama.cpp server, Ollama, ...) also emit the content-parts form
``[{"type": "text", "text": "..."}]``. ``_complete`` handed that list
straight to ``parse_plan``, which read it as a plan list and rejected the
whole plan with ``not a skill call: {'type': 'text', ...}`` -- a valid plan
from the brain was thrown away and the robot did nothing.
"""

import json

from bruhos.brain.adapters.openai import OpenAICompatPlanner
from bruhos.schemas import Observation

PLAN = '{"plan": [{"skill": "wave", "args": {}}]}'


def _planner(content):
    def transport(url, headers, body, timeout):
        return json.dumps({"choices": [{"message": {"content": content}}]}).encode()

    return OpenAICompatPlanner(base_url="http://127.0.0.1:8000/v1", api_key="", transport=transport)


def test_content_as_text_parts_is_parsed_as_the_plan():
    planner = _planner([{"type": "text", "text": PLAN}])
    calls = planner.plan("Wave hello.", Observation(t=0.0, frame=0), [])
    assert [c.skill for c in calls] == ["wave"]


def test_content_split_across_text_parts_is_joined():
    planner = _planner([{"type": "text", "text": PLAN[:20]}, {"type": "text", "text": PLAN[20:]}])
    calls = planner.plan("Wave hello.", Observation(t=0.0, frame=0), [])
    assert [c.skill for c in calls] == ["wave"]


def test_plain_string_content_still_parses():
    planner = _planner(PLAN)
    calls = planner.plan("Wave hello.", Observation(t=0.0, frame=0), [])
    assert [c.skill for c in calls] == ["wave"]
