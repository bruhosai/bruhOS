"""LEROBOT_FEATURES must not alias the module-level name lists.

The feature spec stored STATE_NAMES / ACTION_NAMES by reference, so
appending to the exported spec's names (or to the module list) silently
desynced `names` from the declared `shape` and from the vectors
to_lerobot_frames actually emits.
"""

from bruhos.trace.lerobot import ACTION_NAMES, LEROBOT_FEATURES, STATE_NAMES


def test_feature_names_are_copies_not_the_module_lists():
    state = LEROBOT_FEATURES["observation.state"]
    action = LEROBOT_FEATURES["action"]
    assert state["names"] == STATE_NAMES and state["names"] is not STATE_NAMES
    assert action["names"] == ACTION_NAMES and action["names"] is not ACTION_NAMES
    assert len(state["names"]) == state["shape"][0]
    assert len(action["names"]) == action["shape"][0]
    state["names"].append("extra")
    try:
        assert "extra" not in STATE_NAMES
    finally:
        state["names"].pop()
