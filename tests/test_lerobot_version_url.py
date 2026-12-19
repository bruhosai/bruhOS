"""The recorded brain version must not carry policy-URL credentials."""

from bruhos.brain.adapters.lerobot_policy import LeRobotPolicyPlanner


def test_version_strips_userinfo_query_and_fragment():
    planner = LeRobotPolicyPlanner(
        url="https://user:secret@policy.example:8100/plan?token=abc#frag",
        transport=lambda *args: b"{}",
    )
    assert planner.version == "lerobot_policy:https://policy.example:8100/plan"
    assert "secret" not in planner.version
    assert "abc" not in planner.version


def test_version_keeps_the_default_loopback_endpoint():
    planner = LeRobotPolicyPlanner(transport=lambda *args: b"{}")
    assert planner.version == "lerobot_policy:http://127.0.0.1:8100/plan"
