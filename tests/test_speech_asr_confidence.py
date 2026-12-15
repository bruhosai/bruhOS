"""WhisperASR must not return likely-silence hallucinated segments as speech."""

from collections import namedtuple

import bruhos.speech as speech

Seg = namedtuple("Seg", "text no_speech_prob avg_logprob")


class _FakeModel:
    def __init__(self, segments):
        self._segments = segments

    def transcribe(self, wav_path, **kwargs):
        return iter(self._segments), None


def _transcribe(segments):
    asr = speech.WhisperASR.__new__(speech.WhisperASR)
    asr.cfg = speech.SpeechConfig()
    asr.model = _FakeModel(segments)
    return asr.transcribe("command.wav")


def test_silence_hallucination_is_not_returned_as_a_command():
    assert _transcribe([Seg(" Stop.", 0.98, -2.5)]) == ""


def test_hallucinated_tail_segment_is_dropped_real_speech_kept():
    segments = [Seg(" Pick up the red block.", 0.02, -0.2), Seg(" Thank you.", 0.95, -2.1)]
    assert _transcribe(segments) == "Pick up the red block."


def test_quiet_real_speech_with_good_logprob_is_kept():
    assert _transcribe([Seg(" Wave.", 0.8, -0.3)]) == "Wave."


def test_low_confidence_speech_without_no_speech_flag_is_kept():
    assert _transcribe([Seg(" Wave hello.", 0.1, -2.0)]) == "Wave hello."


def test_normal_transcript_unchanged():
    assert _transcribe([Seg(" Wave hello.", 0.01, -0.1)]) == "Wave hello."
