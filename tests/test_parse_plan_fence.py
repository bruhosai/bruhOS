"""Regression tests for parse_plan() stripping uppercase ```JSON and whitespace-padded markdown fences."""

from bruhos.brain.base import parse_plan


def test_parse_plan_strips_uppercase_json_and_whitespace_padded_fences():
    samples = [
        '```JSON\n{"plan": [{"skill": "wave", "args": {}}]}\n```',
        '  ```json\n{"plan": [{"skill": "wave", "args": {}}]}\n```',
        '\n  ```JSON\n{"plan": [{"skill": "wave", "args": {}}]}\n```  \n',
    ]
    for s in samples:
        plan = parse_plan(s)
        assert len(plan) == 1 and plan[0].skill == "wave", f"failed on {s!r}: {plan!r}"


def test_parse_plan_handles_tagged_fences_preamble_and_unclosed_fence():
    plan_json = '{"plan": [{"skill": "wave", "args": {}}]}'
    samples = [
        # Language tags beyond plain "json": the old strip had no boundary
        # after the tag, so ```jsonl kept its trailing "l" and broke.
        f'```jsonl\n{plan_json}\n```',
        f'```jsonc\n{plan_json}\n```',
        # A preamble before the fence used to fail the parse outright.
        f'Here is the plan:\n```json\n{plan_json}\n```',
        # An unclosed fence (truncated stream) still parses.
        f'```json\n{plan_json}',
    ]
    for s in samples:
        plan = parse_plan(s)
        assert len(plan) == 1 and plan[0].skill == "wave", f"failed on {s!r}: {plan!r}"


def test_parse_plan_keeps_fence_like_lines_inside_string_values():
    import json as _json
    text = "a\n```\nb"
    plan_json = _json.dumps({"plan": [{"skill": "say", "args": {"text": text}}]})
    plan = parse_plan(f"```json\n{plan_json}\n```")
    assert len(plan) == 1 and plan[0].skill == "say"
    assert plan[0].args["text"] == text


def test_parse_plan_handles_crlf_fences():
    plan_json = '{"plan": [{"skill": "wave", "args": {}}]}'
    samples = [
        # Windows line endings: the fence patterns required a bare \n
        # after the tag, so a closed CRLF block fell through to the
        # opening-strip candidate and died on the trailing fence with
        # "JSONDecodeError: Extra data".
        f'```json\r\n{plan_json}\r\n```',
        f'```json\r\n{plan_json}\r\n```\r\n',
        f'```JSON\r\n{plan_json}\r\n```',
        f'Here is the plan:\r\n```json\r\n{plan_json}\r\n```',
        f'```json\r\n{plan_json}',
    ]
    for s in samples:
        plan = parse_plan(s)
        assert len(plan) == 1 and plan[0].skill == "wave", f"failed on {s!r}: {plan!r}"
    # Bytes input with CRLF takes the same path.
    plan = parse_plan(f'```json\r\n{plan_json}\r\n```'.encode())
    assert len(plan) == 1 and plan[0].skill == "wave"


def test_parse_plan_handles_payload_on_fence_line():
    plan_json = '{"plan": [{"skill": "wave", "args": {}}]}'
    samples = [
        # Payload starting on the opening fence line: the patterns
        # required a newline after the tag, so these also died with
        # "Extra data" on the leftover closing fence.
        f'```json {plan_json}\n```',
        f'```json {plan_json} ```',
        f'```json{plan_json}```',
        f'```json {plan_json}```',
    ]
    for s in samples:
        plan = parse_plan(s)
        assert len(plan) == 1 and plan[0].skill == "wave", f"failed on {s!r}: {plan!r}"


if __name__ == "__main__":
    test_parse_plan_strips_uppercase_json_and_whitespace_padded_fences()
    print("B5_TEST_PASS")
