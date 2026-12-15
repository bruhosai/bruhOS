"""A TonyPi SDK already loaded from elsewhere must not silently override sdk_path."""

import sys
import types

import pytest

from bruhos.body.tonypi import _load_agc


def _fake_sdk(path):
    mod = types.ModuleType("ActionGroupControl")
    mod.__file__ = str(path)
    return mod


def test_cached_sdk_from_elsewhere_is_refused(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, "ActionGroupControl",
                        _fake_sdk(tmp_path / "elsewhere" / "ActionGroupControl.py"))
    with pytest.raises(ImportError, match="already loaded"):
        _load_agc(str(tmp_path / "sdk"))


def test_cached_sdk_from_sdk_path_is_reused(monkeypatch, tmp_path):
    mod = _fake_sdk(tmp_path / "sdk" / "ActionGroupControl.py")
    monkeypatch.setitem(sys.modules, "ActionGroupControl", mod)
    assert _load_agc(str(tmp_path / "sdk")) is mod
