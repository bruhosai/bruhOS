import shutil

from bruhos.brain import make_planner
from bruhos.dashboard import status_data
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.trace import TraceWriter


def test_copied_trace_directory_is_not_listed_twice(tmp_path):
    ep = Runtime(SimBody(), make_planner('rules')).run('Wave hello.')
    TraceWriter(tmp_path).write(ep)
    # A backup/copy of the same sealed trace under another directory name must
    # not appear as a second episode with the same episode_id.
    shutil.copytree(tmp_path / ep.episode_id, tmp_path / 'copy-of-episode')
    data = status_data(tmp_path)
    assert [e['episode_id'] for e in data['episodes']] == [ep.episode_id]
    assert data['episodes'][0]['verified']
    assert data['skipped'] == 1


def test_renamed_trace_directory_is_skipped(tmp_path):
    ep = Runtime(SimBody(), make_planner('rules')).run('Wave hello.')
    written = TraceWriter(tmp_path).write(ep)
    written.rename(tmp_path / 'renamed-episode')
    data = status_data(tmp_path)
    assert data['episodes'] == []
    assert data['skipped'] == 1
