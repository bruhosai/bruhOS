"""[body] text settings (name/url/sdk_path/action_path) must fail at load.

On main a wrong-typed value failed far from the typo or not at all: a
non-string name was sealed into every trace header (the dashboard then
skipped the episode as wrong-typed), a non-string sdk_path was inserted
into sys.path and silently ignored by the import system, a non-string
action_path made the SDK raise TypeError so act() retried without the
configured directory, and a non-string/blank bridge url blew up inside
urlsplit/websockets. Rejection happens before any SDK load or connect,
so these tests need no hardware.
"""

import pytest

from bruhos.body.base import body_config_text
from bruhos.body.eliza_bridge import ElizaBridgeBody
from bruhos.body.tonypi import TonyPiBody


@pytest.mark.parametrize("cfg", [
    {"body": {"name": 123}},
    {"body": {"name": "  "}},
    {"body": {"sdk_path": 123}},
    {"body": {"sdk_path": ""}},
    {"body": {"action_path": 123}},
    {"body": {"action_path": " /home/pi/TonyPi/ActionGroups "}},
])
def test_tonypi_rejects_wrong_typed_body_text(cfg):
    with pytest.raises(ValueError, match=r"\[body\]"):
        TonyPiBody(cfg)


@pytest.mark.parametrize("cfg", [
    {"body": {"name": 123}},
    {"body": {"name": ""}},
    {"body": {"url": 123}},
    {"body": {"url": ""}},
    {"body": {"url": "  ws://127.0.0.1:9100  "}},
])
def test_bridge_rejects_wrong_typed_body_text(cfg):
    with pytest.raises(ValueError, match=r"\[body\]"):
        ElizaBridgeBody(cfg)


def test_body_config_text_defaults_and_optional_paths():
    assert body_config_text({}, "name", "tonypi") == "tonypi"
    assert body_config_text({"name": "my robot"}, "name", "tonypi") == "my robot"
    assert body_config_text({}, "sdk_path") is None
    assert body_config_text({"sdk_path": "/home/pi/TonyPi"}, "sdk_path") == "/home/pi/TonyPi"
