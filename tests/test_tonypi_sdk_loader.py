"""The TonyPi SDK loader must not mask a broken SDK install as "not found"."""

import sys

import pytest

from bruhos.body.tonypi import _load_agc

SDK_NAMES = ("hiwonder", "hiwonder.ActionGroupControl", "HiwonderSDK",
             "HiwonderSDK.ActionGroupControl", "ActionGroupControl")


@pytest.fixture
def sdk_dir(tmp_path):
    for name in SDK_NAMES:
        sys.modules.pop(name, None)
    yield tmp_path
    for name in SDK_NAMES:
        sys.modules.pop(name, None)
    if str(tmp_path) in sys.path:
        sys.path.remove(str(tmp_path))


def test_internal_sdk_import_failure_surfaces_instead_of_loading_fallback(sdk_dir):
    pkg = sdk_dir / "hiwonder"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    # The configured SDK is present, but one of its own dependencies is not.
    (pkg / "ActionGroupControl.py").write_text("import bruhos_missing_sdk_dep_xyz\n")
    # A stale bare fallback on the same path must not be loaded instead.
    (sdk_dir / "ActionGroupControl.py").write_text("MARKER = 'wrong driver'\n")

    with pytest.raises(ModuleNotFoundError, match="bruhos_missing_sdk_dep_xyz"):
        _load_agc(str(sdk_dir))
    assert "ActionGroupControl" not in sys.modules


def test_missing_sdk_still_reports_not_found(sdk_dir):
    with pytest.raises(ImportError, match="ActionGroupControl not found"):
        _load_agc(str(sdk_dir))
