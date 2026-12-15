"""LeRobot policy-service adapter — interface in v0.1.

Talks to a policy server over HTTP: ``POST {url}`` with ``{"instruction", "observation"}`` and
expects skill JSON back (``{"plan": [...]}``). Policies that emit continuous actions are for arms
(v0.3, SO-ARM101 / NexArm) and are rejected here by the shared guard.
"""

from __future__ import annotations

import json
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from bruhos.brain.base import Planner, parse_plan
from bruhos.schemas import Observation, SkillCall

from .openai import Transport, http_post


def _endpoint(url: str) -> str:
    """Scheme/host/port/path only: version is persisted in traces and sink payloads,
    so URL userinfo, query and fragment (where credentials live) must not ride along."""
    try:
        u = urlsplit(url)
        host, port = u.hostname, u.port
    except ValueError:
        return ""
    if not u.scheme or not host:
        return ""
    netloc = f"[{host}]" if ":" in host else host
    if port:
        netloc = f"{netloc}:{port}"
    return urlunsplit((u.scheme, netloc, u.path, "", ""))


class LeRobotPolicyPlanner(Planner):
    name = "lerobot_policy"

    def __init__(self, url: str = "http://127.0.0.1:8100/plan", timeout: float = 10.0,
                 transport: Transport | None = None):
        self.url = url
        self.timeout = timeout
        self.transport = transport or http_post
        endpoint = _endpoint(url)
        self.version = f"lerobot_policy:{endpoint}" if endpoint else "lerobot_policy"

    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        body = json.dumps({"instruction": instruction, "observation": obs.to_dict(), "skills": catalog}).encode()
        raw = self.transport(self.url, {"Content-Type": "application/json"}, body, self.timeout)
        return parse_plan(raw)
