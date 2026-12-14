"""The catalog handed to planners (and hashed as the skillpack identity) must
describe every constraint ``validate()`` enforces.

Failing-test-first for a reproduced defect: ``SkillSpec.describe()`` omitted
``Arg.minimum`` and ``SkillSpec.positional``, so the catalog for
``follow_line``/``walk_toward`` never told the planner that ``steps`` and
``stop_distance_m`` must be >= 0 even though ``validate()`` rejects negatives
(the whole plan is then refused at runtime), and two whitelists differing only
in an enforced minimum or in shorthand positional mapping produced identical
catalogs — and therefore the same ``catalog_hash()`` anchored in traces.
"""

from bruhos.skills import CATALOG
from bruhos.skills.registry import Arg, SkillSpec


def _entry(name):
    return next(c for c in CATALOG if c["skill"] == name)


def test_catalog_exposes_enforced_minimums():
    assert _entry("follow_line")["args"]["steps"]["minimum"] == 0
    assert _entry("walk_toward")["args"]["stop_distance_m"]["minimum"] == 0.0


def test_catalog_exposes_positional_shorthand():
    assert _entry("walk_toward")["positional"] == "target"
    assert _entry("kick")["positional"] == "foot"
    assert "positional" not in _entry("wave")


def test_specs_differing_only_in_minimum_or_positional_describe_differently():
    base = SkillSpec("x", "d", {"steps": Arg(int, default=20, minimum=0)}, positional="steps")
    other_min = SkillSpec("x", "d", {"steps": Arg(int, default=20, minimum=5)}, positional="steps")
    no_pos = SkillSpec("x", "d", {"steps": Arg(int, default=20, minimum=0)})
    assert base.describe() != other_min.describe()
    assert base.describe() != no_pos.describe()
