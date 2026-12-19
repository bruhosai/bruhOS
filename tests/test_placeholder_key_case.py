import json

from bruhos.brain.adapters.openai import OpenAICompatPlanner
from bruhos.schemas import Observation


def test_lowercase_empty_placeholder_is_no_key():
    seen = {}

    def transport(url, headers, body, timeout):
        seen.update(headers)
        return json.dumps({"choices": [{"message": {"content": '{"plan": []}'}}]}).encode()

    # A LAN endpoint over plain http: a real key would be refused, the
    # placeholder every spelling of "empty" is not a key at all.
    planner = OpenAICompatPlanner(base_url="http://192.168.1.50:8000/v1", api_key="empty",
                                  transport=transport)
    assert planner.api_key == ""
    assert planner.plan("wave", Observation(t=0, frame=0), []) == []
    assert "Authorization" not in seen
