"""LeRobot policy-service adapter — interface in v0.1.

Talks to a policy server over HTTP: ``POST {url}`` with ``{"instruction", "observation"}`` and
expects skill JSON back (``{"plan": [...]}``). Policies that emit continuous actions are for arms
(v0.3, SO-ARM101 / NexArm) and are rejected here by the shared guard.
"""

from __future__ import annotations

import json
from typing import Any
from urllib.parse import urlsplit

from bruhos.brain.base import Planner, parse_plan
from bruhos.schemas import Observation, SkillCall

from .openai import Transport, http_post


def _version_url(url: str) -> str:
    """The endpoint as recorded in traces: scheme/host/path, never credentials."""
    parts = urlsplit(url)
    if not parts.scheme or not parts.hostname:
        return "configured"
    host = f"[{parts.hostname}]" if ":" in parts.hostname else parts.hostname
    try:
        port = parts.port
    except ValueError:
        return "configured"
    if port is not None:
        host = f"{host}:{port}"
    return f"{parts.scheme}://{host}{parts.path}"


class LeRobotPolicyPlanner(Planner):
    name = "lerobot_policy"

    def __init__(self, url: str = "http://127.0.0.1:8100/plan", timeout: float = 10.0,
                 transport: Transport | None = None):
        self.url = url
        self.timeout = timeout
        self.transport = transport or http_post
        self.version = f"lerobot_policy:{_version_url(url)}"

    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        body = json.dumps({"instruction": instruction, "observation": obs.to_dict(), "skills": catalog}).encode()
        raw = self.transport(self.url, {"Content-Type": "application/json"}, body, self.timeout)
        return parse_plan(raw)
