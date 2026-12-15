import importlib
import sys

import pytest

from bruhos.body import tonypi
from bruhos.body.tonypi import _load_agc


@pytest.fixture(autouse=True)
def clean_import_state():
    before = list(sys.path)
    yield
    sys.path[:] = before
    for name in ("ActionGroupControl", "sdk_helper_probe"):
        sys.modules.pop(name, None)
    importlib.invalidate_caches()


def _make_sdk(root, marker):
    sdk = root / "sdk"
    sdk.mkdir(parents=True)
    (sdk / "ActionGroupControl.py").write_text(
        "def load_helper():\n"
        "    import sdk_helper_probe\n"
        "    return sdk_helper_probe.MARKER\n"
    )
    (sdk / "sdk_helper_probe.py").write_text(f"MARKER = {marker!r}\n")
    return sdk


def test_relative_sdk_path_is_resolved_before_joining_sys_path(tmp_path, monkeypatch):
    sdk = _make_sdk(tmp_path / "a", "original")
    _make_sdk(tmp_path / "b", "hijacked")
    monkeypatch.chdir(tmp_path / "a")

    agc = _load_agc("sdk")

    assert "sdk" not in sys.path
    assert sys.path[0] == str(sdk.resolve())
    # A lazy sibling import after the process moves elsewhere must still come
    # from the SDK that was loaded, not from a same-named directory there.
    monkeypatch.chdir(tmp_path / "b")
    importlib.invalidate_caches()
    assert agc.load_helper() == "original"


def test_failed_sdk_load_leaves_no_sys_path_entry(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def missing(name):
        raise ImportError(f"No module named {name!r}")

    monkeypatch.setattr(tonypi.importlib, "import_module", missing)
    with pytest.raises(ImportError, match="ActionGroupControl not found"):
        _load_agc("missing-sdk")

    assert "missing-sdk" not in sys.path
    assert str((tmp_path / "missing-sdk").resolve()) not in sys.path
