"""Arg minimums enforced by validate() must reach brains via the catalog and LFM schema."""
from dataclasses import replace

from bruhos.brain.adapters.lfm3_omni import plan_schema
from bruhos.skills import CATALOG, SKILLS, catalog_hash
from bruhos.skills.registry import Arg


def _catalog_arg(skill, arg):
    return next(s for s in CATALOG if s["skill"] == skill)["args"][arg]


def _schema_arg(skill, arg):
    calls = plan_schema(CATALOG)["properties"]["plan"]["items"]["anyOf"]
    call = next(c for c in calls if c["properties"]["skill"]["const"] == skill)
    return call["properties"]["args"]["properties"][arg]


def test_catalog_describes_arg_minimums():
    assert _catalog_arg("follow_line", "steps")["minimum"] == 0
    assert _catalog_arg("walk_toward", "stop_distance_m")["minimum"] == 0.0


def test_plan_schema_carries_arg_minimums():
    assert _schema_arg("follow_line", "steps")["minimum"] == 0
    assert _schema_arg("walk_toward", "stop_distance_m")["minimum"] == 0.0


def test_catalog_hash_commits_to_minimum(monkeypatch):
    before = catalog_hash()
    spec = SKILLS["follow_line"]
    monkeypatch.setitem(
        SKILLS, "follow_line",
        replace(spec, args={"steps": Arg(int, default=20, minimum=5)}),
    )
    assert catalog_hash() != before
