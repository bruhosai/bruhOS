import pytest

from bruhos.brain.adapters.openai import OpenAICompatPlanner


@pytest.mark.parametrize("bad", ["", " ", None, 123])
def test_blank_or_non_string_api_key_env_is_refused(bad):
    with pytest.raises(ValueError, match="api_key_env"):
        OpenAICompatPlanner(api_key_env=bad)
