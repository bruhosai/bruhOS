"""SpeechConfig is frozen: the English-first gate in __post_init__ cannot be
bypassed by mutating fields after construction. Stdlib-only; run directly
with ``python3 tests/test_speech_config_immutable.py`` or under pytest.
"""

import dataclasses
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bruhos.speech import SpeechConfig


def test_fields_cannot_be_mutated_past_the_gate():
    cfg = SpeechConfig()
    for field, value in [("language", "zh"), ("asr_model", "large"),
                         ("tts_voice", "-w/tmp/pwned"), ("allow_non_english", True)]:
        try:
            setattr(cfg, field, value)
        except dataclasses.FrozenInstanceError:
            pass
        else:
            raise AssertionError(f"SpeechConfig.{field} was mutable")
    assert cfg == SpeechConfig()


def test_replace_still_goes_through_validation():
    cfg = SpeechConfig()
    try:
        dataclasses.replace(cfg, language="zh")
    except ValueError:
        pass
    else:
        raise AssertionError("replace(language='zh') bypassed the English-first gate")
    assert dataclasses.replace(cfg, language="zh", allow_non_english=True).language == "zh"


if __name__ == "__main__":
    test_fields_cannot_be_mutated_past_the_gate()
    test_replace_still_goes_through_validation()
    print("ok: 2 tests passed")
