import pytest

from bruhos.brain import make_planner
from bruhos.brain.adapters.rules import RulesPlanner


def test_rules_planner_without_config():
    assert isinstance(make_planner("rules"), RulesPlanner)


def test_rules_planner_rejects_config_it_would_ignore():
    with pytest.raises(ValueError, match="takes no config"):
        make_planner("rules", base_url="http://127.0.0.1:8000/v1")
