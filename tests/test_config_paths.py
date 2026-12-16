"""Paths written inside a config file get no shell expansion, so ``~`` must be
expanded by bruhOS itself -- otherwise ``root = "~/bruhos-traces"`` creates a
literal ``./~/bruhos-traces`` directory and the dashboard/verify commands
(which the shell does expand) never find the episode.
"""

from __future__ import annotations

import argparse
import sys

from bruhos.body.tonypi import TonyPiBody
from bruhos.cli import cmd_run
from bruhos.dashboard import status_data
from bruhos.trace import load_episode


def test_trace_root_tilde_in_config_expands_to_home(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(tmp_path)
    cfg = tmp_path / "robot.toml"
    cfg.write_text('[trace]\nroot = "~/bruhos-traces"\n')

    args = argparse.Namespace(instruction="Wave hello.", config=str(cfg), body="sim",
                              brain=None, traces=None, fall_prob=0.0, seed=0)
    assert cmd_run(args) == 0

    episodes = list((home / "bruhos-traces").glob("*/episode.json"))
    assert len(episodes) == 1
    assert not (tmp_path / "~").exists()
    # The same "~/..." spelling reads the episode back everywhere.
    assert load_episode("~/bruhos-traces/" + episodes[0].parent.name).success
    assert len(status_data("~/bruhos-traces")["episodes"]) == 1


def test_tonypi_sdk_and_action_path_tilde_expand(tmp_path, monkeypatch):
    home = tmp_path / "home"
    sdk = home / "TonyPi" / "hiwonder"
    sdk.mkdir(parents=True)
    (sdk / "__init__.py").write_text("")
    (sdk / "ActionGroupControl.py").write_text(
        "def runActionGroup(name, path=None):\n    pass\n")
    monkeypatch.setenv("HOME", str(home))
    for mod in [m for m in sys.modules if m.startswith("hiwonder")]:
        del sys.modules[mod]

    body = TonyPiBody({
        "body": {"sdk_path": "~/TonyPi", "action_path": "~/TonyPi/ActionGroups"},
        "actions": {"stand": "stand"},
        "camera": {"enabled": False},
        "imu": {"enabled": False},
    })
    try:
        assert body.action_path == str(home / "TonyPi" / "ActionGroups")
        assert body.act("stand")
    finally:
        body.close()
        sys.path.remove(str(home / "TonyPi"))
