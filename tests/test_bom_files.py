"""UTF-8 BOMs in user-facing files must not make valid content unreadable.

Windows editors and PowerShell 5.1 ``Out-File -Encoding utf8`` commonly save
text with a BOM. Before this fix, a BOM'd ``--config`` crashed ``bruhos run``
with ``TOMLDecodeError: Invalid statement (at line 1, column 1)``, a BOM'd
trace crashed ``load_episode`` (so ``bruhos verify``/``lerobot``) with
``JSONDecodeError: Unexpected UTF-8 BOM``, and the dashboard silently skipped
the same trace as unreadable.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.cli import main
from bruhos.dashboard import status_data
from bruhos.eval import load_prompts
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.trace import LocalSink, load_episode, verify_episode

BOM = b"\xef\xbb\xbf"


def test_run_accepts_config_saved_with_utf8_bom(tmp_path):
    cfg = tmp_path / "config.toml"
    cfg.write_bytes(BOM + b'[brain]\nname = "rules"\n')
    assert main(["run", "Wave hello.", "--config", str(cfg),
                 "--traces", str(tmp_path / "traces")]) == 0


def test_load_prompts_accepts_utf8_bom(tmp_path):
    prompts = tmp_path / "prompts.toml"
    prompts.write_bytes(BOM + b'[[prompt]]\ntext = "Wave hello."\nexpect = ["success"]\n')
    assert load_prompts(prompts)[0]["text"] == "Wave hello."


def _bom_trace(tmp_path):
    ep = Runtime(SimBody(), RulesPlanner()).run("Wave hello.")
    d = LocalSink(tmp_path).emit(ep)["path"]
    for name in ("episode.json", "steps.jsonl"):
        p = tmp_path / ep.episode_id / name
        p.write_bytes(BOM + p.read_bytes())
    return ep, d


def test_load_episode_accepts_utf8_bom(tmp_path):
    ep, d = _bom_trace(tmp_path)
    loaded = load_episode(d)
    assert loaded.episode_id == ep.episode_id
    assert verify_episode(loaded)


def test_dashboard_status_accepts_utf8_bom_trace(tmp_path):
    ep, _ = _bom_trace(tmp_path)
    data = status_data(tmp_path)
    assert data["skipped"] == 0
    assert [e["episode_id"] for e in data["episodes"]] == [ep.episode_id]
    assert data["episodes"][0]["verified"]
